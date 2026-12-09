"""Offline study. Blender background arguments: -- <October checkpoint> <output directory>."""

import copy
import hashlib
import json
import math
import os
import statistics
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retarget_spine_sampling_probe as previous


NATIVE = (*previous.SOURCE_SPINE, "Neck")
TARGET = (*previous.SPINE, "neck")
EVAL_BONES = (*previous.AXIAL, *previous.LIMBS, "left_forearm", "right_forearm")
SYNTH_FRAMES = 121
Z_AXIS = Vector((0, 0, 1))


def anatomical_axes(tangent, lateral):
    """Rest x is lateral, y anterior/posterior, and z follows the spine."""
    z = tangent.normalized()
    x = lateral - z * lateral.dot(z)
    if x.length < 1e-6 or tangent.length < 1e-6:
        raise ValueError("Degenerate torso landmarks")
    x.normalize()
    return Matrix((x, z.cross(x), z)).transposed().to_quaternion()


def rotvec(q):
    """Signed shortest rotation in radians, in the quaternion's input axes."""
    q = q.normalized()
    if q.w < 0:
        q.negate()
    v = Vector((q.x, q.y, q.z))
    return v * (2 * math.atan2(v.length, q.w) / v.length) if v.length > 1e-9 else 2 * v


def from_rotvec(values):
    v = Vector(values)
    return Quaternion(v / v.length, v.length) if v.length > 1e-9 else Quaternion()


@dataclass
class Chain:
    stations: list
    bones: list
    anatomical: list
    neutral_relative: list

    @classmethod
    def from_rest(cls, spine_and_neck, left_right):
        heads = [m.translation for m in spine_and_neck]
        lateral = left_right[0] - left_right[1]
        anatomy = [anatomical_axes(b - a, lateral) for a, b in zip(heads, heads[1:])]
        return cls(
            previous.stations(heads[:-1]),
            [m.to_quaternion().normalized() for m in spine_and_neck[:-1]],
            anatomy,
            [a.inverted() @ b for a, b in zip(anatomy, anatomy[1:])],
        )

    def evaluate(self, orientations):
        frames = self.frames(orientations)
        tangents = [frame @ Z_AXIS for frame in frames]
        signed = np.array([tuple(rotvec(a.inverted() @ b @ rest.inverted()))
                           for a, b, rest in zip(frames, frames[1:], self.neutral_relative)])
        return signed, tangents

    def frames(self, orientations):
        return [q @ r.inverted() @ basis
                for q, r, basis in zip(orientations, self.bones, self.anatomical, strict=True)]

    def with_calibrated_reference(self, orientations):
        frames = self.frames(orientations)
        return replace(self, neutral_relative=[a.inverted() @ b for a, b in zip(frames, frames[1:])])

    def transported_twist(self, orientations):
        frames = self.frames(orientations)
        return wrap(np.array([twist_angle(a.inverted() @ b) - twist_angle(rest)
                              for a, b, rest in zip(frames, frames[1:], self.neutral_relative)]))


def twist_angle(relative):
    """Remove the shortest rotation aligning adjacent tangents, leaving roll."""
    swing = Z_AXIS.rotation_difference(relative @ Z_AXIS)
    return rotvec(swing.inverted() @ relative).z


def wrap(radians):
    return (radians + np.pi) % (2 * np.pi) - np.pi


def overlap_matrix(source_stations, target_stations):
    """Integrate each source region's angular density over each target interval."""
    return np.array([[max(0.0, min(b, d) - max(a, c)) / (d - c)
                      for c, d in zip(source_stations, source_stations[1:])]
                     for a, b in zip(target_stations, target_stations[1:])])


def turns(tangents):
    return np.array([math.atan2(a.cross(b).length, a.dot(b))
                     for a, b in zip(tangents, tangents[1:])])


def fit(chain, production, wanted, source_turn, *, protect_shape):
    """Vary only interior rotations. Each frame starts from production independently."""
    widths = np.diff(chain.stations)
    variables = 3 * (len(production) - 2)
    zero = np.zeros(variables)
    if not variables:
        return production, 0.0

    def orientation(x):
        return [production[0], *[basis @ from_rotvec(v) for basis, v in
                 zip(production[1:-1], x.reshape(-1, 3), strict=True)], production[-1]]

    def errors(x):
        signed, tangents = chain.evaluate(orientation(x))
        delta = ((signed - wanted) / np.sqrt(widths[:, None])).ravel()
        if protect_shape:
            # Total angular travel is a separate physical posture measurement.
            # Compare it in radians to the integrated signed residuals above.
            delta = np.append(delta, sum(turns(tangents)) - source_turn)
        return delta

    x = zero.copy()
    eye = np.eye(variables)
    step = 0.0003
    residual = errors(x)
    for _ in range(12):
        jac = np.column_stack([(errors(x + step * e) - errors(x - step * e)) / (2 * step) for e in eye])
        update = np.linalg.solve(jac.T @ jac + 1e-5 * eye, -jac.T @ residual)
        if np.linalg.norm(update) < 1e-5:
            break
        value = np.dot(residual, residual)
        for fraction in (1.0, 0.5, 0.25, 0.125, 0.0625):
            trial = x + fraction * update
            error = errors(trial)
            if np.dot(error, error) < value:
                x, residual = trial, error
                break
        else:
            break
    return orientation(x), float(np.linalg.norm(residual))


def set_digest(motion):
    motion["provenance"]["digest"] = hashlib.sha256(json.dumps(motion, sort_keys=True).encode()).hexdigest()


def project_to_posture(chain, production, fitted, desired_turn):
    """Select the reachable interval from production without increasing turn error."""
    def error(q):
        return abs(sum(turns(chain.evaluate(q)[1])) - desired_turn)

    limit = error(production) + math.radians(.002)
    def at(fraction):
        return [production[0], *[a.slerp(b, fraction) for a, b in
                zip(production[1:-1], fitted[1:-1], strict=True)], production[-1]]

    safe = 0.0
    for step in range(1, 17):
        sample = step / 16
        if error(at(sample)) > limit:
            for _ in range(12):
                middle = (safe + sample) * .5
                if error(at(middle)) > limit:
                    sample = middle
                else:
                    safe = middle
            return at(safe), safe
        safe = sample
    return fitted, safe


def fit_axial(chain, production, wanted):
    """Redistribute twist in the null space of all measured spine chord directions."""
    widths = np.sqrt(np.diff(chain.stations))
    influence = np.diff(np.eye(len(production)), axis=0)[:, 1:-1] / widths[:, None]
    difference = wrap(wanted - chain.transported_twist(production)) / widths
    angles = np.linalg.lstsq(influence, difference, rcond=None)[0]
    frames = chain.frames(production)
    output = [q if angle == 0.0 else Quaternion(frame @ Z_AXIS, angle) @ q
              for q, frame, angle in zip(production, frames, [0.0, *angles, 0.0], strict=True)]
    return output


def variant_motions(motion, source, job, source_chain, target_chain, measured_chain, *, axial_only=False):
    overlap = overlap_matrix(source_chain.stations, target_chain.stations)
    modes = ("axial",) if axial_only else ("bind_regional", "regional", "curvature", "guarded", "axial")
    variants = {key: copy.deepcopy(motion) for key in modes}
    preview = {key: [] for key in variants}
    for row_index, (sample, reference) in enumerate(zip(motion["samples"], source["source_full"], strict=True)):
        desired_rotations = [Matrix(reference["bones"][name]["world"]).to_quaternion() for name in NATIVE[:-1]]
        signed, tangent = source_chain.evaluate(desired_rotations)
        expected = overlap @ signed
        expected_twist = overlap @ source_chain.transported_twist(desired_rotations)
        turn = sum(turns(tangent))
        production = [Matrix(sample["poses"][s]).to_quaternion().normalized() @ job.offsets[s]
                      for s in TARGET[:-1]]
        unguarded = None
        for mode, edited in variants.items():
            if mode == "guarded":
                fitted, accepted = project_to_posture(measured_chain, production, unguarded, turn)
            elif mode == "axial":
                fitted, accepted = fit_axial(measured_chain, production, expected_twist), 1.0
            else:
                chain = target_chain if mode == "bind_regional" else measured_chain
                fitted, _ = fit(chain, production, expected, turn, protect_shape=mode == "curvature")
                accepted = 1.0
                if mode == "regional":
                    unguarded = fitted
            preview[mode].append((list(fitted[1]), accepted))
            for semantic, q in zip(TARGET[1:-2], fitted[1:-1], strict=True):
                original = Matrix(sample["poses"][semantic])
                encoded = q @ job.offsets[semantic].inverted()
                edited["samples"][row_index]["poses"][semantic] = [list(r) for r in Matrix.LocRotScale(
                    original.translation, encoded, original.to_scale())]
    for motion_variant in variants.values():
        set_digest(motion_variant)
    return variants, preview


def native_control(source, chain):
    max_error = 0.0
    for reference in source["source_full"]:
        rotations = [Matrix(reference["bones"][name]["world"]).to_quaternion() for name in NATIVE[:-1]]
        signed, tangent = chain.evaluate(rotations)
        fitted, _ = fit(chain, rotations, signed, sum(turns(tangent)), protect_shape=True)
        max_error = max(max_error, *(previous.angular_error(a, b) for a, b in zip(rotations, fitted)))
        axial = fit_axial(chain, rotations, chain.transported_twist(rotations))
        max_error = max(max_error, *(previous.angular_error(a, b) for a, b in zip(rotations, axial)))
    return max_error


def spatial_tangents(points):
    return [(b - a).normalized() for a, b in zip(points, points[1:])]


def source_metrics(source):
    return [{"heads": {name: Vector(bone["head"]) for name, bone in row["bones"].items()},
             "rotations": [Matrix(row["bones"][name]["world"]).to_quaternion() for name in NATIVE[:-1]]}
            for row in source["source_full"]]


def evaluated_metrics(rows, source, source_chain, target_chain, other, predictions, masks):
    overlap = overlap_matrix(source_chain.stations, target_chain.stations)
    statistics_rows = []
    correction_q = []
    for i, (row, ref) in enumerate(zip(rows, source, strict=True)):
        src_signed, src_tangents = source_chain.evaluate(ref["rotations"])
        target_q = [Quaternion(row["axes"][s]) for s in TARGET[:-1]]
        trg_signed, trg_tangents = target_chain.evaluate(target_q)
        target_heads = {s: Vector(v) for s, v in row["heads"].items()}
        source_heads = ref["heads"]
        trg_actual = spatial_tangents([target_heads[s] for s in TARGET])
        src_actual = spatial_tangents([source_heads[s] for s in NATIVE])
        residual = trg_signed - overlap @ src_signed
        signed = np.degrees(np.sqrt(np.sum(np.square(residual) / np.diff(target_chain.stations)[:, None], axis=0)))
        target_turn = sum(turns(trg_actual))
        source_turn = sum(turns(src_actual))
        twist_residual = wrap(target_chain.transported_twist(target_q) - overlap @
                              source_chain.transported_twist(ref["rotations"]))
        endpoint_error = {}
        for semantics, names in ((("chest",), ("Spine3",)), (("head",), ("Head",)),
                                 (("left_upper_arm", "right_upper_arm"), ("LeftArm", "RightArm")),
                                 (("left_hand", "right_hand"), ("LeftHand", "RightHand"))):
            positions = []
            for semantic, name in zip(semantics, names, strict=True):
                positions.append((target_heads[semantic] - target_heads["hips"]) -
                                 (source_heads[name] - source_heads["Hips"]))
            endpoint_error[semantics[0] + "_cm"] = 100 * (sum(positions, Vector()) / len(positions)).length
        stats = {
            **dict(zip(("flexion_deg", "lateral_deg", "twist_deg"), signed, strict=True)),
            "combined_deg": float(np.linalg.norm(signed)),
            "transported_twist_deg": math.degrees(np.linalg.norm(twist_residual / np.sqrt(np.diff(target_chain.stations)))),
            "raw_turn_deg": math.degrees(abs(target_turn - source_turn)),
            "net_bend_deg": math.degrees(abs(math.acos(max(-1.0, min(1.0, trg_actual[0].dot(trg_actual[-1]))))
                                                - math.acos(max(-1.0, min(1.0, src_actual[0].dot(src_actual[-1])))))),
            "actual_chord_prediction_deg": math.degrees(max(float(np.max(turns((a, b)))) for a, b in zip(trg_actual, trg_tangents))),
            "native_chord_prediction_deg": math.degrees(max(float(np.max(turns((a, b)))) for a, b in zip(src_actual, src_tangents))),
            **endpoint_error,
        }
        if predictions:
            stats["bake_aim_error_deg"] = previous.angular_error(target_q[1], Quaternion(predictions[i][0]))
            stats["applied_fraction"] = predictions[i][1]
        statistics_rows.append(stats)
        if other:
            prior_heads = other[i]["heads"]
            prior_chords = spatial_tangents([Vector(prior_heads[s]) for s in TARGET])
            stats["chord_delta_from_production_deg"] = math.degrees(max(turns((a, b))[0]
                                                                            for a, b in zip(trg_actual, prior_chords)))
            reference_rot = Quaternion(other[i]["axes"]["spine_middle"])
            correction_q.append(reference_rot.inverted() @ target_q[1])
    summary = {}
    for name, indexes in masks.items():
        selected = [statistics_rows[index] for index in indexes]
        summary[name] = {key: {"mean": statistics.mean(s[key] for s in selected),
                               "p95": previous.percentile([s[key] for s in selected]),
                               "max": max(s[key] for s in selected)} for key in selected[0]}
    motion_step = [previous.angular_error(Quaternion(a["axes"]["spine_middle"]),
                                          Quaternion(b["axes"]["spine_middle"]))
                   for a, b in zip(rows, rows[1:])]
    temporal = {"middle_step_p95_deg": previous.percentile(motion_step), "middle_step_max_deg": max(motion_step)}
    rates = [Quaternion(a["axes"]["spine_middle"]).inverted() @ Quaternion(b["axes"]["spine_middle"])
             for a, b in zip(rows, rows[1:])]
    temporal["middle_accel_p95_deg_per_frame2"] = previous.percentile(
        [previous.angular_error(a, b) for a, b in zip(rates, rates[1:])])
    if other:
        change = [previous.angular_error(a, b) for a, b in zip(correction_q, correction_q[1:])]
        temporal.update(correction_step_p95_deg=previous.percentile(change), correction_step_max_deg=max(change))
        temporal["new_over_90_steps"] = sum(
            b >= 90 and previous.angular_error(Quaternion(old_a["axes"]["spine_middle"]),
                                                Quaternion(old_b["axes"]["spine_middle"])) < 90
            for b, old_a, old_b in zip(motion_step, other, other[1:]))
    return {"summary": summary, "temporal": temporal, "frames": statistics_rows}


def synthetic_motion(motion, source):
    """Analytical holdout with separate bend/twist sections and a co-varying torso."""
    result = copy.deepcopy(motion)
    result["samples"] = []
    result["frame_range"] = [1, SYNTH_FRAMES]
    rest = {name: Matrix(m) for name, m in source["source_rest"].items()}
    joint_rest = {row["id"]: Matrix(row["rest"]) for row in motion["joints"]}
    joints = {row["id"]: row for row in motion["joints"]}
    torso_mapping = dict(zip(previous.AXIAL, ("Hips", "Spine", "Spine1", "Spine3", "Neck", "Head")))
    chain = ("Hips", *NATIVE, "Head")
    predicted = Chain.from_rest([rest[s] for s in NATIVE],
                               [rest[s].translation for s in ("LeftArm", "RightArm")])
    poses = []
    masks = {"all": list(range(SYNTH_FRAMES)), "sagittal": [], "lateral": [], "twist": [], "combined": []}
    for i in range(SYNTH_FRAMES):
        section = min(3, i // 30)
        label = ("sagittal", "lateral", "twist", "combined")[section]
        masks[label].append(i)
        phase = min(1.0, (i - 30 * section) / 30)
        envelope = math.sin(math.pi * phase) ** 2 * math.cos(2 * math.pi * phase)
        angle = math.radians(18) * envelope
        directions = np.array([[1.0, 0.0, 0.0], [-0.4, 0.0, 0.0], [0.8, 0.0, 0.0]])
        if section < 3:
            directions = np.roll(directions, section, axis=1)
        else:
            directions = np.array([[0.8, 1.0, -0.6], [-1.1, 0.2, 0.9], [0.5, -0.6, 1.1]])
        pivot = rest["Hips"].translation
        root_yaw = Quaternion((0, 0, 1), .3 * math.sin(i / 31))
        root = Matrix.LocRotScale(pivot + Vector((i * .004, 0, 0)), root_yaw @ rest["Hips"].to_quaternion(), (1, 1, 1))
        world = {"Hips": root}
        for a, b in zip(chain, chain[1:]):
            neutral = world[a] @ rest[a].inverted() @ rest[b]
            if b in NATIVE[1:-1]:
                index = NATIVE.index(b)
                incoming = predicted.anatomical[index - 1]
                neutral_axes = (world[a] @ rest[a].inverted()).to_quaternion() @ incoming
                delta = neutral_axes @ from_rotvec(angle * directions[index - 1]) @ neutral_axes.inverted()
                neutral = Matrix.LocRotScale(neutral.translation, delta @ neutral.to_quaternion(), (1, 1, 1))
            world[b] = neutral
        semantic = {}
        for name in joints:
            attachment = name
            while attachment not in torso_mapping:
                attachment = joints[attachment]["parent"]
            native = torso_mapping[attachment]
            semantic[name] = world[native] @ rest[native].inverted() @ joint_rest[name]
        result["samples"].append({"frame": i + 1, "available": True,
                                  "poses": {s: [list(r) for r in m] for s, m in semantic.items()}})
        for key, native in previous.LIMBS.items():
            world[native] = semantic[key]
        poses.append({"frame": i + 1, "bones": {
            name: {"world": [list(r) for r in m], "head": list(m.translation)} for name, m in world.items()}})
    set_digest(result)
    return result, {**source, "source_full": poses}, masks


def run_case(scene, camera, case, target_name, profile, motion, source, masks, frames=(), *, axial_only=False):
    owner = scene.objects[target_name]
    meshes = [obj for obj in scene.objects if obj.type == "MESH" and obj.find_armature() == owner]
    scene.frame_set(0)
    rig, bound = previous.clone(scene, owner, meshes, case + "_baseline")
    setup = previous.rt.RetargetJob(scene, rig, motion, profile_id=profile)
    source_rest = {s: Matrix(m) for s, m in source["source_rest"].items()}
    source_chain = Chain.from_rest([source_rest[s] for s in NATIVE],
                                   [source_rest[s].translation for s in ("LeftArm", "RightArm")])
    target_chain = Chain.from_rest([setup.rest[s] for s in TARGET],
                                   [setup.rest[s].translation for s in ("left_upper_arm", "right_upper_arm")])
    calibrated_neutral = [Matrix(setup.joints[s]["rest"]).to_quaternion() @ setup.offsets[s] for s in TARGET[:-1]]
    measured_chain = target_chain.with_calibrated_reference(calibrated_neutral)
    names = (setup.adapter.observations if setup.adapter else setup.mapping)
    names = {key: names[key] for key in EVAL_BONES}
    spatial, _, _ = previous.motion_with_spatial_sampling(motion, source, target_chain.stations[1])
    candidates, fit_predictions = variant_motions(
        motion, source, setup, source_chain, target_chain, measured_chain, axial_only=axial_only
    )
    variants = {"baseline": motion, "spatial": spatial, **candidates}
    records = {}
    sampled_mesh = {}
    invariants = {}
    scan_frames = [0, *frames] if frames else [0, 31, 68, 106]
    for name, data in variants.items():
        scene.frame_set(0)
        if name != "baseline":
            rig, bound = previous.clone(scene, owner, meshes, case + "_" + name)
        bpy.context.view_layer.update()
        bake = previous.rt.RetargetJob(scene, rig, data, profile_id=profile)
        for _ in bake.steps():
            pass
        assert bake._rest_signature() == bake.rest_signature
        records[name] = [previous.read_pose(scene, rig, names, row["frame"]) for row in data["samples"]]
        sampled_mesh[name] = {}
        for frame in scan_frames:
            scene.frame_set(frame)
            sampled_mesh[name][frame] = previous.mesh_positions(bound, bpy.context.evaluated_depsgraph_get())
        if frames:
            previous.render_comparison(scene, camera, case + "_" + name, bound, records["baseline"], frames)
        bpy.data.objects.remove(rig, do_unlink=True)
        for obj in bound:
            bpy.data.objects.remove(obj, do_unlink=True)
        baseline = records["baseline"]
        invariants[name] = {
            "pelvis_max_delta_m": max((Vector(a["heads"]["hips"]) - Vector(b["heads"]["hips"])).length
                                      for a, b in zip(baseline, records[name])),
            "fixed_orientations_max_deg": {s: max(previous.angular_error(Quaternion(a["axes"][s]),
                                                      Quaternion(b["axes"][s])) for a, b in zip(baseline, records[name]))
                                           for s in EVAL_BONES if s != "spine_middle"},
            "first_pose_mesh_max_delta_m": mesh_delta(sampled_mesh["baseline"][0], sampled_mesh[name][0])["max_m"],
            "surface_at_frames": {frame: mesh_delta(sampled_mesh["baseline"][frame], sampled_mesh[name][frame])
                                  for frame in scan_frames[1:]},
        }
    references = source_metrics(source)
    metrics = {name: evaluated_metrics(rows, references, source_chain, measured_chain,
                                      records["baseline"] if name != "baseline" else None,
                                      fit_predictions.get(name), masks) for name, rows in records.items()}
    return {"source_stations": source_chain.stations, "target_stations": target_chain.stations,
            "calibrated_neutral_bend_deg": np.degrees(target_chain.evaluate(calibrated_neutral)[0]).tolist(),
            "native_control_max_deg": native_control(source, source_chain),
            "input": {"target": target_name, "mesh_objects": [o.name for o in meshes], "frames": len(references)},
            "metrics": metrics, "invariants": invariants}


def mesh_delta(a, b):
    distances = [math.dist(p, q) for m, n in zip(a, b, strict=True) for p, q in zip(m, n, strict=True)]
    assert distances and all(math.isfinite(d) for d in distances)
    return {"vertices": len(distances), "max_m": max(distances), "p95_m": previous.percentile(distances)}


def joint_count_controls():
    def make_chain(lengths, directions, roll):
        lateral = Vector((1, 0, 0))
        head = Vector()
        matrices = []
        for i, (length, direction) in enumerate(zip(lengths, directions, strict=True)):
            direction = Vector(direction).normalized()
            rotation = anatomical_axes(direction, lateral) @ Quaternion(Z_AXIS, i * roll)
            matrices.append(Matrix.LocRotScale(head, rotation, (1, 1, 1)))
            head += length * direction
        matrices.append(Matrix.Translation(head))
        return Chain.from_rest(matrices, [lateral, -lateral])

    source = make_chain((.14, .12, .22, .19),
                        ((0, -.14, 1), (.02, .15, 1), (0, .24, 1), (.09, -.09, 1)), .2)
    source_rest_twist = np.radians([0, 8, -4, 25])
    body = Quaternion((0, 0, 1), .43) @ Quaternion((1, 0, 0), -.31)
    source_pose = [body @ Quaternion(anatomy @ Z_AXIS, angle) @ q
                   for angle, anatomy, q in zip(source_rest_twist, source.anatomical, source.bones)]
    source_twist = source.transported_twist(source_pose)
    controls = {}
    for lengths, directions, roll in (
        ((.19, .22, .16), ((.11, -.18, 1), (0, .1, 1), (.08, .14, 1)), -.3),
        ((.12, .21, .1, .12), ((.07, -.24, 1), (-.08, -.02, 1), (.15, .08, 1), (0, .31, 1)), .25),
        ((.13, .095, .23, .1, .14), ((0, -.22, 1), (.1, -.07, 1), (.09, .14, 1),
                                      (.07, .18, 1), (0, .12, 1)), -.21),
    ):
        target = make_chain(lengths, directions, roll)
        wanted = overlap_matrix(source.stations, target.stations) @ source_twist
        seeded = [body @ q for q in target.bones]
        seeded[-1] = body @ Quaternion(target.anatomical[-1] @ Z_AXIS, float(sum(wanted))) @ target.bones[-1]
        solved = fit_axial(target, seeded, wanted)
        chord_error = math.degrees(max(turns((a, b))[0] for a, b in
                                      zip(target.evaluate(seeded)[1], target.evaluate(solved)[1])))
        twist_residual = np.degrees(wrap(target.transported_twist(solved) - wanted))
        controls[len(lengths)] = {
            "stations": target.stations, "max_chord_change_deg": chord_error,
            "before_max_twist_error_deg": float(max(abs(np.degrees(target.transported_twist(seeded) - wanted)))),
            "after_max_twist_error_deg": float(max(abs(twist_residual))),
        }
        assert chord_error < .001 and max(abs(twist_residual)) < .001
    return controls


def main():
    bpy.types.Scene.blendcap_retarget_source_prefix = bpy.props.StringProperty(default="")
    bpy.types.Scene.blendcap_retarget_namespace_strip = bpy.props.StringProperty(default="")
    bpy.ops.wm.open_mainfile(filepath=str(previous.CHECKPOINT / "owner-before/QA.blend"), load_ui=False, use_scripts=False)
    scene = bpy.data.scenes["VTA - Wrestling1_altAngle"]
    bpy.context.window.scene = scene
    motions = json.loads((previous.CHECKPOINT / "motions.json").read_text(encoding="utf-8"))
    samples = json.loads((previous.CHECKPOINT / "prototype_samples.json").read_text(encoding="utf-8"))
    camera = previous.make_camera(scene)
    result = {}
    structural = os.environ.get("REGIONAL_STRUCTURAL") == "1"
    if structural:
        (previous.OUT / "joint-count-controls.json").write_text(json.dumps(joint_count_controls(), indent=2),
                                                                  encoding="utf-8")
    cases = previous.CASES[2:] if structural else previous.CASES[:2]
    for case, color, target, profile in cases:
        motion, source = motions[color], samples[color]
        segments = {"all": list(range(len(motion["samples"])))}
        render_frames = previous.RENDER_FRAMES.get(case, ())
        tests = ((case, motion, source, segments, render_frames),)
        if not structural:
            tests += ((case + "_holdout", *synthetic_motion(motion, source), ()),)
        for name, data, native, masks, frames in tests:
            print("REGIONAL START", name, flush=True)
            result[name] = run_case(scene, camera, name, target, profile, data, native, masks, frames,
                                    axial_only=structural)
            (previous.OUT / ("structural.json" if structural else "comparison.json")).write_text(
                json.dumps(result, indent=2), encoding="utf-8")
            print("REGIONAL DONE", name, flush=True)


if __name__ == "__main__":
    main()
