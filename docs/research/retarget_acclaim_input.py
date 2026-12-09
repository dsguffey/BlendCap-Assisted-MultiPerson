"""Read CMU Acclaim samples for offline retarget research in Blender."""

import math

import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector


def rotation(xyz):
    return Euler(tuple(math.radians(x) for x in xyz), "XYZ").to_quaternion()


def read_skeleton(path):
    bones = {"root": {}}
    parents = {}
    section = ""
    for line in path.read_text(encoding="ascii").splitlines():
        fields = line.split("#", 1)[0].split()
        if not fields:
            continue
        key, *values = fields
        if key.startswith(":"):
            section = key[1:]
        elif section == "units" and key == "length":
            metres = .0254 / float(values[0])
        elif section == "root":
            bones["root"][key] = values
        elif section == "bonedata":
            if key == "begin":
                spec = {}
            elif key == "end":
                bones[spec.pop("name")[0]] = spec
            else:
                spec[key] = values
        elif section == "hierarchy" and key not in ("begin", "end"):
            parents.update((child, key) for child in values)
    root = bones["root"]
    if root["axis"] != ["XYZ"] or root["order"] != ["TX", "TY", "TZ", "RX", "RY", "RZ"]:
        raise ValueError("Unsupported Acclaim root convention")
    root["orientation"] = rotation(map(float, root["orientation"]))
    root["position"] = Vector(list(map(float, root["position"]))) * metres
    for name, spec in bones.items():
        if name == "root":
            continue
        if spec["axis"][-1] != "XYZ":
            raise ValueError("Unsupported Acclaim rotation order")
        spec["basis"] = rotation(map(float, spec["axis"][:3]))
        spec["offset"] = Vector(list(map(float, spec["direction"]))) * float(spec["length"][0]) * metres
    return bones, parents, metres


def amc_samples(path, stride):
    samples = []
    active = None
    with path.open(encoding="ascii") as stream:
        for line in stream:
            fields = line.split()
            if not fields or fields[0].startswith(("#", ":")):
                continue
            name, *values = fields
            if name.isdecimal():
                frame = int(name)
                active = {} if (frame - 1) % stride == 0 else None
                if active is not None:
                    samples.append((frame, active))
            elif active is not None:
                active[name] = tuple(map(float, values))
    return samples


def world_pose(bones, parents, metres, channels):
    """Column-vector Acclaim FK. An ASF segment is pivot-to-child, in parent space."""
    root = bones["root"]
    incoming = channels.get("root", (0,) * 6)
    positions = {"root": root["position"] + Vector(incoming[:3]) * metres}
    delta = {"root": root["orientation"] @ rotation(incoming[3:])}
    frames = {"root": delta["root"]}
    endpoints = dict(positions)
    for name, parent in parents.items():
        spec = bones[name]
        local = dict(zip(spec.get("dof", ()), channels.get(name, ())))
        relative = rotation(local.get(axis, 0) for axis in ("rx", "ry", "rz"))
        basis = spec["basis"]
        delta[name] = delta[parent] @ basis @ relative @ basis.inverted()
        frames[name] = delta[name] @ basis
        positions[name] = endpoints[parent]
        endpoints[name] = positions[name] + delta[name] @ spec["offset"]
    y_to_z = Quaternion((1, 0, 0), math.pi * .5)
    return {name: Matrix.LocRotScale(y_to_z @ positions[name], y_to_z @ q, (1, 1, 1))
            for name, q in frames.items()}


def load_cmu(template, asf, amc, *, sample_fps=30, source_fps=120, seconds=12):
    """Select a donor-only window with the highest balanced three-axis movement."""
    stride, remainder = divmod(source_fps, sample_fps)
    if remainder:
        raise ValueError("The experiment only uses exact temporal decimation")
    bones, parents, metres = read_skeleton(asf)
    samples = amc_samples(amc, stride)
    if samples[-1][1].keys() != samples[0][1].keys():
        raise ValueError("Truncated AMC file")
    source_chain = ("lowerback", "upperback", "thorax", "lowerneck")
    direction = np.array([[row[name][i] for name in source_chain[:-1] for i in range(3)] for _, row in samples])
    window = min(seconds * sample_fps, len(samples))
    # No target or candidate is used in choosing this evaluation section.
    squares = [np.mean(np.var(direction[i:i + window], axis=0).reshape(3, 3), axis=0)
               for i in range(0, len(samples) - window + 1, sample_fps)]
    selected = sample_fps * int(np.argmax([np.sum(np.log1p(s)) for s in squares]))
    poses = [world_pose(bones, parents, metres, channels) for _, channels in samples[selected:selected + window]]
    rest = world_pose(bones, parents, metres, {})
    semantics = {"hips": "root", "spine_lower": "lowerback", "spine_middle": "upperback",
                 "chest": "thorax", "neck": "lowerneck", "head": "head"}
    for side in ("left", "right"):
        for key, joint in (("clavicle", "clavicle"), ("upper_arm", "humerus"), ("forearm", "radius"),
                           ("hand", "wrist"), ("thigh", "femur"), ("shin", "tibia"),
                           ("foot", "foot"), ("toe", "toes")):
            semantics[side + "_" + key] = side[0] + joint
    rig_names = [row for row in template["joints"] if row["id"] in semantics]
    encoded = []
    for row in rig_names:
        semantic = row["id"]
        endpoints = {"spine_lower": "spine_middle", "spine_middle": "chest", "chest": "neck", "neck": "head"}
        end = endpoints.get(semantic)
        if not end and "_" in semantic:
            side, role = semantic.split("_", 1)
            next_role = dict(clavicle="upper_arm", upper_arm="forearm", forearm="hand",
                             thigh="shin", shin="foot", foot="toe").get(role)
            end = side + "_" + next_role if next_role else None
        matrix = rest[semantics[semantic]]
        vector = rest[semantics[end]].translation - matrix.translation if end else None
        if semantic.endswith("_hand"):
            vector = rest[semantic[0] + "hand"].translation - matrix.translation
        encoded.append({**row, "rest": [list(r) for r in matrix], "direction": list(vector) if vector else None})
    data = {**template, "fps": sample_fps, "frame_range": [1, len(poses)], "joints": encoded,
            "character_id": "optical-cmu-15", "source_id": amc.stem, "provenance": {**template["provenance"]}}
    data["samples"] = [{"frame": i, "available": True,
                        "poses": {s: [list(r) for r in pose[n]] for s, n in semantics.items()}}
                       for i, pose in enumerate(poses, 1)]
    descriptor = {"source": amc.name, "source_fps": source_fps, "sample_fps": sample_fps,
                  "decoded_capture_samples": len(samples), "first_acclaim_frame": samples[selected][0],
                  "last_acclaim_frame": samples[selected + window - 1][0],
                  "channel_std_deg": np.sqrt(squares[selected // sample_fps]).tolist()}
    return data, rest, poses, source_chain, (semantics["left_upper_arm"], semantics["right_upper_arm"]), descriptor
