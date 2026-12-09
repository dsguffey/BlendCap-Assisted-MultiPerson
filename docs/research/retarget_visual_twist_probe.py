"""CC0 skinned character and independent optical capture A/B, Blender background."""

import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retarget_spine_constraints_probe as constraints


regional = constraints.regional
previous = regional.previous
rt = previous.rt
OUTPUT = previous.OUT
TRIALS = (("Golf swing", "64", "64_01", 120, 8), ("Salsa turning", "60", "60_05", 60, 12))
ANCHORS = ("hips", "spine_lower", "chest", "neck", "left_clavicle", "right_clavicle", "left_upper_arm", "right_upper_arm")


def setup_properties():
    bpy.types.Scene.blendcap_retarget_source_prefix = bpy.props.StringProperty(default="")
    bpy.types.Scene.blendcap_retarget_namespace_strip = bpy.props.StringProperty(default="")


def template():
    joints = [{"id": semantic, "parent": rt.PARENTS[semantic]} for semantic in rt.PROFILE]
    return {"schema": "vta-final-motion", "version": 2, "root_policy": "composite-pelvis-once",
            "transform_space": "global", "coordinates": "right-handed-z-up-metres",
            "joints": joints, "provenance": {"digest": "visual-twist-research"}}


def optical_trial(subject, name, fps, seconds):
    data = constraints.load_cmu(template(), OUTPUT / f"{subject}.asf", OUTPUT / f"{name}.amc",
                                source_fps=fps, seconds=seconds)
    regional.set_digest(data[0])
    return data


def public_asset(scene):
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(OUTPUT / "quaternius-character.glb"))
    added = set(scene.objects) - before
    rig = next(o for o in added if o.type == "ARMATURE")
    rig.animation_data_clear()
    meshes = sorted((o for o in added if o.type == "MESH" and o.find_armature() == rig), key=lambda o: o.name)
    if len(meshes) < 1:
        raise ValueError("Expected the published attached skin")
    # Normalize the public GLB's one casing difference on the disposable
    # import so the unchanged production UE4 name check can consume it.
    if "Head" in rig.data.bones and "head" not in rig.data.bones:
        rig.data.bones["Head"].name = "head"
        for mesh in meshes:
            if "Head" in mesh.vertex_groups:
                mesh.vertex_groups["Head"].name = "head"
    return rig, meshes


def read_vertices(obj, graph):
    ev = obj.evaluated_get(graph)
    vertices = np.empty(3 * len(ev.data.vertices), dtype=np.float32)
    ev.data.vertices.foreach_get("co", vertices)
    world = np.asarray(ev.matrix_world)
    return vertices.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]


def skin_description(mesh, rig, joint_names):
    names = [joint_names[s] for s in ("hips", *previous.SPINE)]
    group_names = {g.index: g.name for g in mesh.vertex_groups}
    full = []
    for vertex in mesh.data.vertices:
        weights = {group_names[g.group]: g.weight for g in vertex.groups}
        full.append([weights.get(name, 0) for name in names])
    weights = np.asarray(full)
    middle = weights[:, 2]
    torso = weights.sum(axis=1) >= .65
    mixed = np.sum(weights > .05, axis=1) > 1
    if not np.any(torso):
        raise ValueError("No torso vertices identified")
    scene = bpy.context.scene
    scene.frame_set(0)
    graph = bpy.context.evaluated_depsgraph_get()
    points = read_vertices(mesh, graph)
    lower = rig.matrix_world @ rig.data.bones[names[1]].head_local
    upper = rig.matrix_world @ rig.data.bones[names[3]].head_local
    axis = np.array(upper - lower)
    station = (points - np.array(lower)) @ axis / (axis @ axis)
    bands = {}
    for label, a, b in (("lower", -.15, .25), ("middle", .25, .65), ("upper", .65, 1.25)):
        mask = torso & (station >= a) & (station < b)
        bands[label] = {"torso_vertices": int(np.sum(mask)),
                        "middle_over_5pct": int(np.sum(mask & (middle > .05))),
                        "mixed_torso_vertices": int(np.sum(mask & mixed))}
    lines = np.array([list(e.vertices) for e in mesh.data.edges])
    lines = lines[np.all(torso[lines], axis=1)]
    lengths = np.linalg.norm(points[lines[:, 0]] - points[lines[:, 1]], axis=1)
    valid = lengths > .00001
    return torso, lines[valid], lengths[valid], {
        "mesh_vertices": len(weights), "torso_vertices": int(np.sum(torso)),
        "middle_over_5pct": int(np.sum(torso & (middle > .05))),
        "mixed_torso_vertices": int(np.sum(torso & mixed)), "bands": bands,
    }


def rig_rows(scene, rig, setup, frames, main_mesh):
    keys = {s: setup.mapping[s] for s in set((*regional.TARGET, "head", *ANCHORS))}
    result = []
    mesh = []
    for i in (0, *frames):
        result.append(previous.read_pose(scene, rig, keys, i))
        mesh.append(read_vertices(main_mesh, bpy.context.evaluated_depsgraph_get()))
    return result, np.asarray(mesh)


def bake(scene, target, motion, expected=None):
    scene.frame_set(0)
    bpy.context.view_layer.update()
    job = rt.RetargetJob(scene, target, motion, profile_id="EPIC_UE4")
    for _ in job.steps():
        pass
    assert job._rest_signature() == job.rest_signature
    if expected:
        assert job._rest_signature() == expected
    return job


def stats(a):
    return {"p50": float(np.percentile(a, 50)), "p95": float(np.percentile(a, 95)), "max": float(np.max(a))}


def measure(scene, donor, target, neutral, projected, orientations, rows, skin, descriptor):
    torso, edges, rest_len, weights = descriptor
    production = np.asarray(skin["baseline"])
    axial = np.asarray(skin["continuous"])
    difference = np.linalg.norm(production - axial, axis=2)
    measures = constraints.variants_summary({mode: value[1:] for mode, value in rows.items()},
                                          target, neutral, donor, projected, orientations,
                                          {"all": list(range(len(axial) - 1))})
    invariants = constraints.invariants(rows)
    def surface(points):
        length = np.linalg.norm(points[:, edges[:, 0]] - points[:, edges[:, 1]], axis=2)
        strain = 100 * np.abs(length / rest_len - 1)
        accel = np.linalg.norm(np.diff(points[1:, torso, :], n=2, axis=0), axis=2) * 1000
        return {"absolute_torso_edge_strain_pct": stats(strain[1:, :]),
                "torso_vertex_accel_mm_per_frame2": stats(accel)}
    shoulders = ("left_upper_arm", "right_upper_arm")
    shoulder_delta = [math.dist(a["heads"][s], b["heads"][s]) for a, b in zip(rows["baseline"], rows["continuous"])
                      for s in shoulders]
    correction = np.asarray(orientations["continuous"])
    if np.max(difference[0]) >= 1e-5:
        raise ValueError("Bind-frame geometry changed")
    return {"weights": weights, "metrics": measures, "invariants": invariants,
            "shoulder_position_change_mm": stats(np.array(shoulder_delta) * 1000),
            "skin_rest_max_m": float(np.max(difference[0])),
            "torso_displacement_mm": stats(difference[1:, torso] * 1000),
            "torso_displacement_p95_per_frame_mm": (1000 * np.percentile(difference[1:, torso], 95, axis=1)).tolist(),
            "baseline_surface": surface(production), "axial_surface": surface(axial),
            "correction_angle_max_deg": max(abs(correction)), "correction_angle_p95_deg": float(np.percentile(abs(correction), 95)),
            "frame_largest_surface_change": int(np.argmax(np.max(difference[1:, torso], axis=1))) + 1,
            "fps": scene.render.fps}


def add_caption(scene, camera, label, x, y, size):
    data = bpy.data.curves.new(label, "FONT")
    text = bpy.data.objects.new(label, data)
    scene.collection.objects.link(text)
    text.parent = camera
    text.location = (x, y, -2)
    data.body = label
    data.align_x = "CENTER"
    data.size = size
    text.color = (.86, .91, .95, 1)


def presentation(scene, rigs, rows, key_frame):
    camera = previous.make_camera(scene)
    camera.name = "Synchronized comparison camera"
    camera.data.ortho_scale = 3.56
    scene.render.resolution_x = 1152
    scene.render.resolution_y = 820
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.background_type = "WORLD"
    scene.world = bpy.data.worlds.new(scene.name + " background")
    scene.world.color = (.057, .065, .077)
    scene.view_settings.view_transform = "Standard"
    mark = rows[key_frame]["heads"]
    across = Vector(mark["left_upper_arm"]) - Vector(mark["right_upper_arm"])
    across.z = 0
    across.normalize()
    toward = Vector((0, 0, 1)).cross(across)
    direction = toward * 4.8 - across * 2.5 + Vector((0, 0, .75))
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    right = camera.rotation_euler.to_quaternion() @ Vector((1, 0, 0))
    right.z = 0
    right.normalize()
    for index, (rig, meshes) in enumerate(rigs):
        label = ("Production", "Axial twist + phase continuity")[index]
        parent = bpy.data.objects.new(label, None)
        scene.collection.objects.link(parent)
        parent["comparison_role"] = label
        rig.parent = parent
        parent.location = right * (-.9 if index == 0 else .9)
        parent.empty_display_size = .02
        rig.hide_set(True)
        for obj in meshes:
            obj.color = (.57, .73, .67, 1)
            obj.hide_render = False
            obj.hide_set(False)
    for f, row in enumerate(rows[1:], 1):
        pelvis = Vector(row["heads"]["hips"])
        centre = pelvis + Vector((0, 0, .22))
        camera.location = centre + direction
        camera.keyframe_insert("location", frame=f, group="Common follow camera")
    add_caption(scene, camera, "Production", -.9, 1.11, .103)
    add_caption(scene, camera, "Axial twist + phase continuity", .9, 1.11, .091)
    add_caption(scene, camera, scene.name, 0, -1.18, .085)
    scene.frame_set(key_frame)
    return camera


def compare_clip(title, input_data):
    scene = bpy.data.scenes.new(title)
    bpy.context.window.scene = scene
    motion, rest, poses, spine, shoulders, metadata = input_data
    scene.render.fps = int(motion["fps"])
    scene.frame_start, scene.frame_end = motion["frame_range"]
    donor = constraints.donor_data(rest, poses, spine, shoulders)
    owner, meshes = public_asset(scene)
    profile = rt.target_profile(owner, "EPIC_UE4").profile.id
    if profile != "EPIC_UE4":
        raise ValueError("Unexpected target rig")
    host, rest_skin = previous.clone(scene, owner, meshes, "Production FK")
    baseline = rt.RetargetJob(scene, host, motion, profile_id=profile)
    target, neutral = constraints.calibrated_chain(baseline)
    bone_matrices = [[Matrix(row["poses"][s]).to_quaternion() @ baseline.offsets[s] for s in regional.TARGET[:-1]]
                     for row in motion["samples"]]
    data, tracks, projected, _, ambiguous = constraints.generate(motion, donor, target, neutral, bone_matrices, bends=False)
    equivalent = max(previous.angular_error(a, b) for a, b in zip(data["axial"], data["continuous"]))
    edited = constraints.encoded_motion(motion, data["continuous"], baseline.offsets)
    changed, altered_skin = previous.clone(scene, owner, meshes, "Axial + continuous FK")
    frames = list(range(1, len(poses) + 1))
    largest = lambda parts: max(parts, key=lambda p: len(p.data.vertices))
    coverage = skin_description(largest(rest_skin), host, baseline.mapping)
    if coverage[3]["middle_over_5pct"] < coverage[3]["torso_vertices"] * .30:
        raise ValueError("The selected character does not provide broad middle-spine coverage")
    before_bake = bake(scene, host, motion)
    after_bake = bake(scene, changed, edited, before_bake.rest_signature)
    entries = {"baseline": (host, before_bake, largest(rest_skin)),
               "continuous": (changed, after_bake, largest(altered_skin))}
    all_rows = {}
    meshes_at_frame = {}
    for key, (rig, job, skin) in entries.items():
        all_rows[key], meshes_at_frame[key] = rig_rows(scene, rig, job, frames, skin)
    result = measure(scene, donor, target, neutral, projected, tracks, all_rows, meshes_at_frame, coverage)
    result["input"] = metadata
    result["native_control_max_deg"] = max(previous.angular_error(a, b) for pose in donor[1] for a, b in
                                          zip(pose, regional.fit_axial(donor[0], pose, donor[0].transported_twist(pose))))
    result["phase_difference_max_deg"] = equivalent
    result["ambiguous_samples"] = ambiguous
    result["source_stations"] = donor[0].stations
    result["target_stations"] = target.stations
    for mesh in meshes:
        bpy.data.objects.remove(mesh, do_unlink=True)
    bpy.data.objects.remove(owner, do_unlink=True)
    peak_twist = 1 + int(np.argmax(np.linalg.norm(donor[-1], axis=1)))
    prediction = result["frame_largest_surface_change"]
    presentation(scene, ((host, rest_skin), (changed, altered_skin)), all_rows["baseline"], peak_twist)
    result["render_frames"] = sorted({peak_twist, prediction, max(1, peak_twist - scene.render.fps // 5)})
    for f in result["render_frames"]:
        scene.timeline_markers.new("Peak donor twist" if f == peak_twist else "Inspect torso", frame=f)
    scene["research_state"] = "Diagnostic comparison only. Both sides use the same captured movement and original weights."
    scene["source_capture"] = metadata["source"]
    # These are algebraic invariants, checked again on reopening the handoff.
    assert result["shoulder_position_change_mm"]["max"] < .05
    assert result["metrics"]["continuous"]["stats"]["all"]["direction_change_deg"]["max"] < .001
    assert result["native_control_max_deg"] < .001
    assert result["invariants"]["continuous"]["pelvis_max_m"] < 1e-5
    return scene, result


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_properties()
    empty = bpy.context.scene
    all_results = {}
    scenes = []
    single = os.environ.get("VISUAL_TWIST_QUICK") == "1"
    cases = [(title, optical_trial(subject, clip, fps, seconds))
             for title, subject, clip, fps, seconds in (TRIALS[:1] if single else TRIALS)]
    if not single and os.environ.get("VISUAL_TWIST_PUBLIC_ONLY") != "1":
        motion_path = previous.CHECKPOINT / "motions.json"
        source_path = previous.CHECKPOINT / "prototype_samples.json"
        if motion_path.is_file() and source_path.is_file():
            motion = json.loads(motion_path.read_text(encoding="utf-8"))["white"]
            source = json.loads(source_path.read_text(encoding="utf-8"))["white"]
            data = constraints.inputs_from_checkpoint(motion, source, {"source": "white-wrestling", "scope": "local archive"})
            cases.append(("Wrestling twist stress comparison", data[:6]))
    for title, data in cases:
        print("START", title, flush=True)
        scene, info = compare_clip(title, data)
        scenes.append(scene)
        all_results[title] = info
        (OUTPUT / "visual-twist-results.json").write_text(json.dumps(all_results, indent=2), encoding="utf-8")
        print("DONE", title, flush=True)
    if single:
        return
    bpy.context.window.scene = scenes[0]
    bpy.data.scenes.remove(empty)
    help_text = bpy.data.texts.new("READ ME — comparison and sources")
    help_text.write("Offline research comparison. Play both sides with Space. Switch captures in the scene list.\n"
                    "Quaternius Superhero Male, Universal Base Characters Standard (CC0), original geometry and skin.\n"
                    "Carnegie Mellon Graphics Lab motion capture trials 64_01 and 60_05. NSF EIA-0196217.\n"
                    "If present, the wrestling scene uses the local archived White motion without its footage.\n"
                    "Each scene uses identical source samples and frame timing for production and the twist-only experiment.\n"
                    "Presentation adds a common follow camera and a fixed separation. No tracking or production data.\n")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = "OBJECT"
                space.region_3d.view_perspective = "CAMERA"
                space.region_3d.view_camera_zoom = 17
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "Twist_Visual_Comparison.blend"))
    for scene in scenes:
        bpy.context.window.scene = scene
        result = all_results[scene.name]
        for frame in result["render_frames"]:
            scene.frame_set(frame)
            scene.render.filepath = str(OUTPUT / f"{result['input']['source'].split('.')[0]}_{frame:04}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
