"""Offline neutral-calibrated Rigify response, tested on held-out real poses."""

import copy
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retarget_visual_twist_probe as visual


constraints = visual.constraints
regional = constraints.regional
previous = constraints.previous
rt = previous.rt


def rest_packet(motion, count):
    packet = copy.deepcopy(motion)
    packet["frame_range"] = [1, count]
    packet["samples"] = [{"frame": f, "available": True,
                          "poses": {joint["id"]: joint["rest"] for joint in packet["joints"]}}
                         for f in range(1, count + 1)]
    regional.set_digest(packet)
    return packet


def subset_packet(motion, sample_frames):
    packet = copy.deepcopy(motion)
    packet["samples"] = [{**copy.deepcopy(motion["samples"][old - 1]), "frame": i}
                         for i, old in enumerate(sample_frames, 1)]
    packet["frame_range"] = [1, len(sample_frames)]
    regional.set_digest(packet)
    return packet


def encoded_rotation(row, offsets):
    return [Matrix(row["poses"][s]).to_quaternion() @ offsets[s] for s in regional.TARGET[:-1]]


def rotate_middle(chain, control_pose, angle):
    direction = chain.frames(control_pose)[1] @ regional.Z_AXIS
    return Quaternion(direction, angle) @ control_pose[1]


def local_adapter(scene, owner, first_motion, trained=None):
    scene.frame_set(0)
    reference, _ = previous.clone(scene, owner, [], "Adapter reference clone")
    setup = rt.RetargetJob(scene, reference, first_motion, profile_id="RIGIFY")
    bind = setup._rest_signature()
    names = {s: setup.adapter.observations[s] for s in ("hips", "head", *regional.TARGET,
                                                       "left_upper_arm", "right_upper_arm")}
    chain, _ = constraints.calibrated_chain(setup)
    bpy.data.objects.remove(reference, do_unlink=True)

    def observe(packet):
        scene.frame_set(0)
        target, _ = previous.clone(scene, owner, [], "Adapter temporary bake")
        job = rt.RetargetJob(scene, target, packet, profile_id="RIGIFY")
        for _ in job.steps():
            pass
        assert job._rest_signature() == bind
        records = constraints.read_rig(scene, target, names, [r["frame"] for r in packet["samples"]])
        bpy.data.objects.remove(target, do_unlink=True)
        return records

    def rotations(rows):
        return [[Quaternion(row["axes"][s]) for s in regional.TARGET[:-1]] for row in rows]

    neutral_motion = rest_packet(first_motion, 5 if trained is None else 1)
    if trained is not None:
        neutral = rotations(observe(neutral_motion))[0]
        return setup.offsets, chain, chain.with_calibrated_reference(neutral), observe, rotations, *trained
    neutral_pose = encoded_rotation(neutral_motion["samples"][0], setup.offsets)
    offsets = np.radians([0, .25, -.25, .5, -.5])
    encoded = constraints.encoded_motion(neutral_motion, [rotate_middle(chain, neutral_pose, a) for a in offsets], setup.offsets)
    neutral, plus_small, minus_small, plus, minus = rotations(observe(encoded))
    observed_chain = chain.with_calibrated_reference(neutral)
    twist = observed_chain.transported_twist
    slope_small = regional.wrap(twist(plus_small) - twist(minus_small)) / (2 * offsets[1])
    slopes = regional.wrap(twist(plus) - twist(minus)) / (2 * offsets[3])
    span_weights = 1 / np.diff(chain.stations)
    capacity = np.dot(slopes ** 2, span_weights)
    if capacity < .01 or max(abs(slopes - slope_small)) > .02:
        raise ValueError("Rigify neutral twist response is insensitive or inconsistent")
    return setup.offsets, chain, observed_chain, observe, rotations, slopes, slope_small, offsets[3]


def verify_capture(scene, owner, packet, donor, calibrated):
    offsets, drive_chain, observed_chain, observe, read_angles, slope, _, delta = calibrated
    baseline = observe(packet)
    frames = [row["frame"] for row in packet["samples"]]
    control = [encoded_rotation(row, offsets) for row in packet["samples"]]
    twist = observed_chain.transported_twist
    capture_twist = donor[-1] @ regional.overlap_matrix(donor[0].stations, observed_chain.stations).T
    before = np.array([twist(q) for q in read_angles(baseline)])
    residual = regional.wrap(capture_twist - before)
    weights = 1 / np.diff(observed_chain.stations)
    gain = np.sum(slope ** 2 * weights)
    angle = (residual @ (slope * weights)) / gain
    if np.max(abs(angle)) > math.radians(60):
        raise ValueError("Calibration extrapolates beyond the bounded neutral response")
    solved = constraints.encoded_motion(packet, [rotate_middle(drive_chain, p, a)
                                                for p, a in zip(control, angle)], offsets)
    after = observe(solved)
    achieved = np.array([twist(q) for q in read_angles(after)])
    actual_after = regional.wrap(capture_twist - achieved)
    oracle_rows = sorted({1, *(int(i) for i in np.linspace(1, len(frames), 9)),
                          int(np.argmax(np.abs(angle))) + 1})
    sample_packet = subset_packet(packet, [f for f in oracle_rows for _ in (0, 1)])
    perturb = [rotate_middle(drive_chain, control[f - 1], step) for f in oracle_rows for step in (delta, -delta)]
    response_rows = read_angles(observe(constraints.encoded_motion(sample_packet, perturb, offsets)))
    j_plus = np.array([twist(p) for p in response_rows[0::2]])
    j_minus = np.array([twist(p) for p in response_rows[1::2]])
    frame_slopes = regional.wrap(j_plus - j_minus) / (2 * delta)
    oracle_gain = np.sum(frame_slopes ** 2 * weights, axis=1)
    held_out_residual = residual[np.array(oracle_rows) - 1]
    if np.min(oracle_gain) < .01:
        raise ValueError("A validation pose produced a vanishing control response")
    oracle_correction = np.sum(frame_slopes * held_out_residual * weights, axis=1) / oracle_gain
    oracle_floor_residual = held_out_residual - frame_slopes * oracle_correction[:, None]
    neutral_prediction = residual - slope * angle[:, None]

    def mean_error(rows):
        return float(np.mean(np.degrees(np.linalg.norm(rows * np.sqrt(weights), axis=1))))

    def chords(rows):
        return [regional.spatial_tangents([Vector(r["heads"][s]) for s in regional.TARGET]) for r in rows]

    qa, qb = ([q[1] for q in read_angles(rows)] for rows in (baseline, after))
    temporal = {mode: constraints.series_stats(q, qa, np.degrees(angle).tolist() if mode == "adapted" else None)
                for mode, q in (("baseline", qa), ("adapted", qb))}
    skin_guard = constraints.invariants({"baseline": baseline, "adapted": after})["adapted"]
    return {"frames": len(frames), "sample_probes": oracle_rows,
            "rest_station": observed_chain.stations, "response_slope_per_pose": frame_slopes.tolist(),
            "response_delta_max": float(np.max(abs(frame_slopes - slope))),
            "rest_vs_pose_correction_max_deg": float(np.max(abs(np.degrees(
                oracle_correction - angle[np.array(oracle_rows) - 1])))),
            "baseline_twist_error_deg": mean_error(residual), "adapted_twist_error_deg": mean_error(actual_after),
            "neutral_model_predicted_error_deg": mean_error(neutral_prediction),
            "actual_sampled_error_deg": mean_error(actual_after[np.array(oracle_rows) - 1]),
            "per_pose_oracle_floor_error_deg": mean_error(oracle_floor_residual),
            "correction_max_deg": float(np.max(np.abs(np.degrees(angle)))),
            "maximum_spine_chord_change_deg": math.degrees(max(regional.turns((a, b))[0]
                for row_a, row_b in zip(chords(baseline), chords(after)) for a, b in zip(row_a, row_b))),
            "temporal": temporal, "invariants": skin_guard}


def generated_fit():
    import addon_utils

    addon_utils.enable("rigify", default_set=True, persistent=False)
    scene = bpy.data.scenes.new("Rigify alternate torso proportions")
    bpy.context.window.scene = scene
    bpy.ops.object.armature_human_metarig_add()
    blueprint = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bones = blueprint.data.edit_bones
    floor = bones["spine"].head.z
    ceiling = bones["spine.004"].head.z
    height = ceiling - floor

    def reshape(point):
        fraction = np.clip((point.z - floor) / height, 0, 1)
        return Vector((point.x, point.y + .045 * math.sin(math.pi * fraction),
                       point.z + .2 * fraction * height))

    points = [(b, reshape(b.head), reshape(b.tail)) for b in bones]
    for bone, head, tail in points:
        bone.head, bone.tail = head, tail
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.pose.rigify_generate()
    rig = bpy.context.object
    assert rig.type == "ARMATURE" and rig.data.get("rig_id")
    return scene, rig


def main():
    visual.setup_properties()
    bpy.ops.wm.open_mainfile(filepath=str(previous.CHECKPOINT / "owner-before/QA.blend"), load_ui=False, use_scripts=False)
    archive = bpy.data.scenes["VTA - Wrestling1_altAngle"]
    reference = archive.objects["VTA Rigify QA"]
    clips = []
    for title, subject, trial, rate, seconds in visual.TRIALS:
        packet, rest, poses, spine, shoulders, _ = visual.optical_trial(subject, trial, rate, seconds)
        clips.append((title, packet, constraints.donor_data(rest, poses, spine, shoulders)))
    archived = json.loads((previous.CHECKPOINT / "motions.json").read_text())["white"]
    source = json.loads((previous.CHECKPOINT / "prototype_samples.json").read_text())["white"]
    _, rest, poses, spine, shoulders, _, _ = constraints.inputs_from_checkpoint(archived, source, {})
    clips.append(("White wrestling", archived, constraints.donor_data(rest, poses, spine, shoulders)))
    result = {}
    for label, get_scene in (("Historical standard mannequin", lambda: (archive, reference)),
                             ("Fresh stock rig with 20 percent longer curved torso", generated_fit)):
        scene, rig = get_scene()
        bpy.context.window.scene = scene
        print("CALIBRATE", label, flush=True)
        state = local_adapter(scene, rig, clips[0][1])
        result[label] = {"neutral_response": state[5].tolist(), "half_step_response": state[6].tolist(),
                         "cases": {}}
        for name, packet, donor in clips:
            print("VERIFY", name, flush=True)
            source_state = state if packet is clips[0][1] else local_adapter(scene, rig, packet, trained=state[5:])
            result[label]["cases"][name] = verify_capture(scene, rig, packet, donor, source_state)
            (previous.OUT / "rigify-neutral-calibration.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("CALIBRATION CHECK COMPLETE", flush=True)


if __name__ == "__main__":
    main()
