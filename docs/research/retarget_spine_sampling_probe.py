"""Offline Blender A/B. Run headless with -- <October checkpoint> <output directory>."""

import copy
import hashlib
import importlib
import importlib.util
import json
import math
import statistics
import sys
from bisect import bisect_right
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector


ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT, OUT = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:])
OUT.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT.parent / "Video-to-Animation")]
spec = importlib.util.spec_from_file_location(
    "spine_probe_addon", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)]
)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
rt = importlib.import_module(spec.name + ".blendcap.vta_retarget")

SOURCE_SPINE = ("Spine", "Spine1", "Spine2", "Spine3")
SPINE = ("spine_lower", "spine_middle", "chest")
AXIAL = ("hips", *SPINE, "neck", "head")
SOURCE_AXIAL = ("Hips", *SOURCE_SPINE, "Neck", "Head")
LIMBS = {
    "left_upper_arm": "LeftArm", "right_upper_arm": "RightArm",
    "left_hand": "LeftHand", "right_hand": "RightHand",
    "left_foot": "LeftFoot", "right_foot": "RightFoot",
}
CASES = (
    ("mixamo_white", "white", "Mixamo 2", "MIXAMO"),
    ("mixamo_yellow", "yellow", "Mixamo 1", "MIXAMO"),
    ("rigify", "white", "VTA Rigify QA", "RIGIFY"),
    ("ue4", "white", "VTA QA - UE4", "EPIC_UE4"),
    ("ue5", "white", "VTA QA - UE5 Manny-Quinn", "EPIC_UE5"),
    ("godot", "white", "VTA QA - Godot Humanoid", "GODOT_HUMANOID"),
)
RENDER_FRAMES = {"mixamo_white": (16, 87), "mixamo_yellow": (16, 93)}


def stations(points):
    cumulative = [0.0]
    for a, b in zip(points, points[1:]):
        cumulative.append(cumulative[-1] + (b - a).length)
    if any(b - a < 1e-6 for a, b in zip(cumulative, cumulative[1:])):
        raise ValueError("A rest spine segment is degenerate")
    return [distance / cumulative[-1] for distance in cumulative]


def spatial_rotation(positions, rotations, position):
    i = min(len(positions) - 2, max(0, bisect_right(positions, position) - 1))
    fraction = (position - positions[i]) / (positions[i + 1] - positions[i])
    return rotations[i].slerp(rotations[i + 1], fraction).normalized()


def angular_error(a, b):
    q = a.rotation_difference(b)
    return math.degrees(2 * math.atan2(Vector((q.x, q.y, q.z)).length, abs(q.w)))


def motion_with_spatial_sampling(motion, source, target_station):
    rest = [Matrix(source["source_rest"][name]) for name in SOURCE_SPINE]
    source_stations = stations([m.translation for m in rest])
    rest_axes = [m.to_quaternion() for m in rest]
    sampled_motion = copy.deepcopy(motion)
    control_max = 0.0
    for row, reference in zip(sampled_motion["samples"], source["source_full"], strict=True):
        assert row["frame"] == reference["frame"]
        poses = [Matrix(reference["bones"][name]["world"]).to_quaternion() for name in SOURCE_SPINE]
        deltas = [pose @ base.inverted() for pose, base in zip(poses, rest_axes)]
        for station, pose, base in zip(source_stations, poses, rest_axes):
            control_max = max(control_max, angular_error(
                spatial_rotation(source_stations, deltas, station) @ base, pose))
        # Keep the existing production middle bone's anatomical calibration.
        # Only substitute its evaluated rest-relative rotation. Other DTO,
        # especially positions, placement, flags and channels, remains intact.
        original = Matrix(row["poses"]["spine_middle"])
        output = spatial_rotation(source_stations, deltas, target_station) @ rest_axes[1]
        row["poses"]["spine_middle"] = [list(r) for r in Matrix.LocRotScale(
            original.translation, output, original.to_scale())]
    payload = json.dumps(sampled_motion, sort_keys=True).encode()
    sampled_motion["provenance"]["digest"] = hashlib.sha256(payload).hexdigest()
    return sampled_motion, source_stations, control_max


def clone(scene, owner, meshes, label):
    _, reference_world = rt._import_reference(owner)
    rig = owner.copy()
    rig.data = owner.data.copy()
    rig.name = label
    scene.collection.objects.link(rig)
    rig.parent = None
    rig.constraints.clear()
    if rig.data.get("rig_id"):
        rig.animation_data.action = None
        for data in (rig, rig.data):
            for fcurve in data.animation_data.drivers if data.animation_data else ():
                for variable in fcurve.driver.variables:
                    for target in variable.targets:
                        if target.id == owner:
                            target.id = rig
                        elif target.id == owner.data:
                            target.id = rig.data
    else:
        rig.animation_data_clear()
    rig.matrix_world = reference_world
    rig.hide_viewport = False
    rig.hide_set(False)
    bound = []
    for mesh in meshes:
        obj = mesh.copy()
        scene.collection.objects.link(obj)
        if obj.parent == owner:
            obj.parent = rig
        for modifier in obj.modifiers:
            if modifier.type == "ARMATURE" and modifier.object == owner:
                modifier.object = rig
        obj.hide_viewport = False
        obj.hide_set(False)
        obj.hide_render = True
        bound.append(obj)
    bpy.context.view_layer.update()
    return rig, bound


def read_pose(scene, rig, names, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(graph)
    world = ev.matrix_world
    bones = {s: ev.pose.bones[name] for s, name in names.items()}
    return {
        "heads": {s: list(world @ bone.head) for s, bone in bones.items()},
        "tails": {s: list(world @ bone.tail) for s, bone in bones.items()},
        "axes": {s: list((world @ bone.matrix).to_quaternion()) for s, bone in bones.items()},
    }


def mesh_positions(meshes, graph):
    return [[tuple(ev.matrix_world @ v.co) for v in ev.data.vertices]
            for ev in (mesh.evaluated_get(graph) for mesh in meshes)]


def vectors(points):
    return [b - a for a, b in zip(points, points[1:])]


def bend(segments):
    return [math.degrees(a.angle(b)) for a, b in zip(segments, segments[1:])]


def percentile(values, pct=0.95):
    return sorted(values)[math.ceil(pct * len(values)) - 1]


def measurements(rows, source_rows, extra_spine=()):
    result = []
    tracks = {s: [] for s in ("chest", "head", "shoulders", "wrists")}
    chain = ("hips", "spine_lower", *extra_spine[:1], "spine_middle",
             *extra_spine[1:], "chest", "neck", "head")
    for row, source in zip(rows, source_rows, strict=True):
        sh = {k: Vector(v["head"]) for k, v in source["bones"].items()}
        th = {k: Vector(v) for k, v in row["heads"].items()}
        s = {name: value - sh["Hips"] for name, value in sh.items()}
        t = {name: value - th["hips"] for name, value in th.items()}
        s_segments = vectors([s[k] for k in SOURCE_AXIAL])
        t_segments = vectors([t[k] for k in chain])
        shoulder = lambda points, left, right: (points[left] + points[right]) * 0.5
        t_shoulder = shoulder(t, "left_upper_arm", "right_upper_arm")
        s_shoulder = shoulder(s, "LeftArm", "RightArm")
        wrist = statistics.mean((t[k] - s[LIMBS[k]]).length for k in ("left_hand", "right_hand"))
        totals = {
            "pelvis_cm": 100 * (th["hips"] - sh["Hips"]).length,
            "lower_attachment_deg": math.degrees(t_segments[0].angle(s_segments[0])),
            "chest_cm": 100 * (t["chest"] - s["Spine3"]).length,
            "head_cm": 100 * (t["head"] - s["Head"]).length,
            "shoulders_cm": 100 * (t_shoulder - s_shoulder).length,
            "wrists_cm": 100 * wrist,
            "feet_cm": 100 * statistics.mean((t[k] - s[LIMBS[k]]).length for k in ("left_foot", "right_foot")),
            "pelvis_chest_axis_deg": math.degrees(t["chest"].angle(s["Spine3"])),
            "spine_total_turn_error_deg": abs(sum(bend(t_segments[1:-1])) - sum(bend(s_segments[1:-1]))),
            "spine_net_bend_error_deg": abs(math.degrees(t_segments[1].angle(t_segments[-2]))
                                             - math.degrees(s_segments[1].angle(s_segments[-2]))),
            "source_turn_deg": bend(s_segments[1:-1]),
            "target_turn_deg": bend(t_segments[1:-1]),
        }
        for name, v in (("chest", t["chest"]), ("head", t["head"]), ("shoulders", t_shoulder),
                        ("wrists", (t["left_hand"] + t["right_hand"]) * 0.5)):
            tracks[name].append(v)
        result.append(totals)
    summary = {key: {"mean": statistics.mean(row[key] for row in result),
                     "p95": percentile([row[key] for row in result])}
               for key in result[0] if not isinstance(result[0][key], list)}
    summary["temporal_cm"] = {
        name: 100 * percentile([(c - 2 * b + a).length for a, b, c in zip(p, p[1:], p[2:])])
        for name, p in tracks.items()
    }
    return {"summary": summary, "frames": result}


def make_camera(scene):
    data = bpy.data.cameras.new("Probe camera")
    camera = bpy.data.objects.new("Probe camera", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1.48
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 520
    scene.render.resolution_y = 520
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_sequencer = False
    scene.render.use_compositing = False
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = False
    shading.show_cavity = True
    shading.background_type = "WORLD"
    return camera


def render_comparison(scene, camera, label, meshes, base_rows, frames):
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.hide_render = obj not in meshes
    for frame in frames:
        scene.frame_set(frame)
        p = {k: Vector(v) for k, v in base_rows[frame - 1]["heads"].items()}
        lateral = p["left_upper_arm"] - p["right_upper_arm"]
        lateral.z = 0
        lateral.normalize()
        forward = Vector((0, 0, 1)).cross(lateral)
        centre = (p["hips"] + p["head"]) * 0.5
        camera.location = centre + 2.3 * lateral + 1.0 * forward + Vector((0, 0, .2))
        camera.rotation_euler = (centre - camera.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(OUT / f"{label}_{frame:03}.png")
        bpy.ops.render.render(write_still=True)


def compare(scene, camera, case, color, target, profile, motion, source):
    owner = scene.objects[target]
    meshes = [o for o in scene.objects if o.type == "MESH" and o.find_armature() == owner]
    scene.frame_set(0)
    base_rig, base_meshes = clone(scene, owner, meshes, case + " baseline")
    baseline = rt.RetargetJob(scene, base_rig, motion, profile_id=profile)
    names = (baseline.adapter.observations if baseline.adapter else
             {k: baseline.mapping[k] for k in (*AXIAL, *LIMBS)})
    if baseline.adapter:
        names = {k: names[k] for k in (*AXIAL, *LIMBS)}
    extra = ()
    if profile == "EPIC_UE5":
        extra = ("intermediate_lower", "intermediate_upper")
        names.update({extra[0]: baseline.match.prefix + "spine_02",
                      extra[1]: baseline.match.prefix + "spine_04"})
    if baseline.adapter:
        rest = [baseline.import_world @ base_rig.data.bones[names[s]].head_local for s in SPINE]
    else:
        rest = [baseline.rest[s].translation for s in SPINE]
    target_station = stations(rest)[1]
    modified, source_stations, control_max = motion_with_spatial_sampling(motion, source, target_station)
    assert control_max < .001
    alt_rig, alt_meshes = clone(scene, owner, meshes, case + " spatial sample")
    records = {}
    skin = {}
    render_frames = RENDER_FRAMES.get(case, ())
    for mode, rig, bound, data in (("baseline", base_rig, base_meshes, motion),
                                    ("spatial", alt_rig, alt_meshes, modified)):
        scene.frame_set(0)
        bpy.context.view_layer.update()
        job = rt.RetargetJob(scene, rig, data, profile_id=profile)
        for _ in job.steps():
            pass
        assert job._rest_signature() == job.rest_signature
        records[mode] = [read_pose(scene, rig, names, f) for f in range(1, 164)]
        skin[mode] = {}
        for frame in (0, 16, 54, 87, 93, 131):
            scene.frame_set(frame)
            skin[mode][frame] = mesh_positions(bound, bpy.context.evaluated_depsgraph_get())
    invariants = {
        s: max(angular_error(Quaternion(a["axes"][s]), Quaternion(b["axes"][s]))
               for a, b in zip(records["baseline"], records["spatial"]))
        for s in (*AXIAL, *LIMBS)
    }
    deformation = {}
    for frame in skin["baseline"]:
        distances = [(Vector(a) - Vector(b)).length
                     for baseline_mesh, spatial_mesh in zip(skin["baseline"][frame], skin["spatial"][frame], strict=True)
                     for a, b in zip(baseline_mesh, spatial_mesh, strict=True)]
        assert all(math.isfinite(v) for v in distances)
        if distances:
            edge_ratios = []
            for obj, before, after in zip(meshes, skin["baseline"][frame], skin["spatial"][frame], strict=True):
                if len(obj.data.vertices) != len(before):
                    continue
                before = [Vector(v) for v in before]
                after = [Vector(v) for v in after]
                for edge in obj.data.edges:
                    a, b = edge.vertices
                    old = (before[b] - before[a]).length
                    new = (after[b] - after[a]).length
                    if min(old, new) > 1e-6:
                        edge_ratios.append(abs(math.log(new / old)))
            deformation[frame] = {"vertices": len(distances), "p95_cm": 100 * percentile(distances),
                                  "max_cm": 100 * max(distances),
                                  "edge_relative_change_p95_pct":
                                      100 * math.expm1(percentile(edge_ratios)) if edge_ratios else None}
    if render_frames:
        render_comparison(scene, camera, case + "_baseline", base_meshes, records["baseline"], render_frames)
        render_comparison(scene, camera, case + "_spatial", alt_meshes, records["baseline"], render_frames)
    bpy.data.objects.remove(base_rig, do_unlink=True)
    bpy.data.objects.remove(alt_rig, do_unlink=True)
    for obj in base_meshes + alt_meshes:
        bpy.data.objects.remove(obj, do_unlink=True)
    return {
        "color": color, "profile": profile, "source_stations": source_stations,
        "target_station": target_station, "control_max_deg": control_max,
        "sources": {"fixture": owner.name, "meshes": [o.name for o in meshes]},
        "orientations_baseline_to_spatial_max_deg": invariants,
        "deformation_baseline_to_spatial": deformation,
        **{key: measurements(value, source["source_full"], extra) for key, value in records.items()},
    }


def main():
    bpy.types.Scene.blendcap_retarget_source_prefix = bpy.props.StringProperty(default="")
    bpy.types.Scene.blendcap_retarget_namespace_strip = bpy.props.StringProperty(default="")
    bpy.ops.wm.open_mainfile(filepath=str(CHECKPOINT / "owner-before/QA.blend"), load_ui=False, use_scripts=False)
    scene = bpy.data.scenes["VTA - Wrestling1_altAngle"]
    bpy.context.window.scene = scene
    motions = json.loads((CHECKPOINT / "motions.json").read_text(encoding="utf-8"))
    samples = json.loads((CHECKPOINT / "prototype_samples.json").read_text(encoding="utf-8"))
    camera = make_camera(scene)
    output = {}
    for case, color, target, profile in CASES:
        try:
            print("PROBE START", case, flush=True)
            outcome = compare(scene, camera, case, color, target, profile, motions[color], samples[color])
        except (ValueError, KeyError, RuntimeError) as error:
            import traceback
            traceback.print_exc()
            outcome = {"error": str(error)}
        output[case] = outcome
        (OUT / "comparison.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
        print("PROBE DONE", case, "error" if "error" in outcome else "163 frames", flush=True)


if __name__ == "__main__":
    main()
