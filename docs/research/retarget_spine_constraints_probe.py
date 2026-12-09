"""Offline spine and Rigify experiments. Args after --: October checkpoint, output directory."""

import copy
import json
import math
import os
import statistics
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retarget_regional_spine_probe as regional
from retarget_acclaim_input import load_cmu


previous = regional.previous
X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))
Z = regional.Z_AXIS
AXES = {"flexion": X, "lateral": Y}
TOLERANCE = math.radians(.002)


def encoded_motion(motion, orientations, offsets):
    """Keep production channels untouched except the middle rotation."""
    result = copy.deepcopy(motion)
    for sample, q in zip(result["samples"], orientations, strict=True):
        matrix = Matrix(sample["poses"]["spine_middle"])
        value = Matrix.LocRotScale(matrix.translation, q @ offsets["spine_middle"].inverted(), matrix.to_scale())
        sample["poses"]["spine_middle"] = [list(row) for row in value]
    regional.set_digest(result)
    return result


def unwrap_spans(values, continuation):
    """Choose an equivalent phase at each sample. Reset at gaps or degenerate observations."""
    values = np.asarray(values, dtype=float)
    boundaries = np.flatnonzero(~(continuation[1:] & continuation[:-1])) + 1
    cuts = [0, *boundaries, len(values)]
    return np.concatenate([np.unwrap(values[a:b], axis=0) for a, b in zip(cuts, cuts[1:]) if a < b])


def separated_twist(chain, production, residual, wrapped=True):
    widths = np.sqrt(np.diff(chain.stations))
    incidence = np.diff(np.eye(len(production)), axis=0)[:, 1:-1] / widths[:, None]
    usable = regional.wrap(residual) if wrapped else residual
    corrections = np.linalg.lstsq(incidence, usable / widths, rcond=None)[0]
    frames = chain.frames(production)
    orientations = [q if angle == 0 else Quaternion(frame @ Z, angle) @ q
                    for q, frame, angle in zip(production, frames, [0, *corrections, 0], strict=True)]
    return orientations, corrections


def projected_turn(tangents, axis):
    flattened = [t - axis * t.dot(axis) for t in tangents]
    if min(p.length for p in flattened) < .02:
        return None
    return np.array([math.atan2(axis.dot(a.cross(b)), a.dot(b)) for a, b in zip(flattened, flattened[1:])])


def measure_swing(chain, poses, axis_name):
    frames = chain.frames(poses)
    return projected_turn([r @ Z for r in frames], frames[0] @ AXES[axis_name])


def swing_candidate(target, production, source_turn, wanted, neutral, mode):
    """Redistribute one signed projection, then preserve the other plane and total turn."""
    current = {axis: measure_swing(target, production, axis) for axis in AXES}
    if any(v is None for v in current.values()) or any(v is None for v in wanted.values()):
        return production, 0.0, 0.0
    other = "lateral" if mode == "flexion" else "flexion"
    widths = np.diff(target.stations)
    # Angles about the projection axis add differences between stations to
    # the signed interval turns, while preserving tangent dot axis.
    incidence = np.diff(np.eye(len(production)), axis=0)[:, 1:-1]
    desired = regional.wrap(wanted[mode] - regional.wrap(current[mode] - neutral[mode]))
    changes = np.linalg.lstsq(incidence / np.sqrt(widths[:, None]), desired / np.sqrt(widths), rcond=None)[0]
    rotation_axis = target.frames(production)[0] @ AXES[mode]
    raw_before = abs(sum(regional.turns(target.evaluate(production)[1])) - source_turn)
    other_before = np.linalg.norm(regional.wrap(current[other] - neutral[other] - wanted[other]) / np.sqrt(widths))
    saved_twist = target.transported_twist(production)

    def pose(fraction):
        interior = [Quaternion(rotation_axis, float(change * fraction)) @ q
                    for change, q in zip(changes, production[1:-1], strict=True)]
        return [production[0], *interior, production[-1]]

    def allowed(trial):
        raw = abs(sum(regional.turns(target.evaluate(trial)[1])) - source_turn)
        orthogonal = measure_swing(target, trial, other)
        if orthogonal is None or raw > raw_before + TOLERANCE:
            return False
        other_trial = np.linalg.norm(regional.wrap(orthogonal - neutral[other] - wanted[other]) / np.sqrt(widths))
        return other_trial <= other_before + TOLERANCE

    # Use the connected feasible path starting at production. This avoids
    # flipping the middle tangent to a different solution with equal total bend.
    accepted = 0.0
    for i in range(1, 17):
        end = i / 16
        if allowed(pose(end)):
            accepted = end
            continue
        for _ in range(12):
            midpoint = (accepted + end) * .5
            if allowed(pose(midpoint)):
                accepted = midpoint
            else:
                end = midpoint
        break
    constrained = pose(accepted)
    compensated, _ = separated_twist(target, constrained, saved_twist - target.transported_twist(constrained))
    return compensated, accepted, np.degrees(changes).tolist()


def inputs_from_checkpoint(motion, source, description, mask=None):
    rest = {name: Matrix(m) for name, m in source["source_rest"].items()}
    rows = [{name: Matrix(v["world"]) for name, v in row["bones"].items()} for row in source["source_full"]]
    return motion, rest, rows, regional.NATIVE, ("LeftArm", "RightArm"), description, mask


def calibrated_chain(setup):
    semantics = regional.TARGET
    chain = regional.Chain.from_rest([setup.rest[key] for key in semantics],
                                     [setup.rest[key].translation for key in ("left_upper_arm", "right_upper_arm")])
    neutral = [Matrix(setup.joints[s]["rest"]).to_quaternion() @ setup.offsets[s] for s in semantics[:-1]]
    return chain.with_calibrated_reference(neutral), neutral


def donor_data(rest, rows, sequence, shoulders):
    chain = regional.Chain.from_rest([rest[k] for k in sequence], [rest[k].translation for k in shoulders])
    rotations = [[row[k].to_quaternion() for k in sequence[:-1]] for row in rows]
    actual = [regional.spatial_tangents([row[k].translation for k in sequence]) for row in rows]
    turns = np.array([sum(regional.turns(row)) for row in actual])
    neutral = {axis: measure_swing(chain, chain.bones, axis) for axis in AXES}
    swings = {axis: [regional.wrap(p - neutral[axis]) if p is not None else None
                     for p in (measure_swing(chain, q, axis) for q in rotations)] for axis in AXES}
    twist = np.array([chain.transported_twist(pose) for pose in rotations])
    return chain, rotations, actual, turns, swings, twist


def generate(motion, donor, target, neutral, baseline, *, bends=True):
    donor_chain, _, donor_tangents, donor_turn, source_swing, source_twist = donor
    overlap = regional.overlap_matrix(donor_chain.stations, target.stations)
    target_twist = np.array([target.transported_twist(p) for p in baseline])
    target_tangents = [target.evaluate(p)[1] for p in baseline]
    # Adjacent antiparallel tangents destroy the shortest-swing gauge. Do not
    # carry phase through them, and do not edit those ambiguous samples.
    valid = np.array([all(a.dot(b) > -.995 for t in (dt, tt) for a, b in zip(t, t[1:]))
                      for dt, tt in zip(donor_tangents, target_tangents, strict=True)])
    available = np.array([s["available"] for s in motion["samples"]], dtype=bool)
    enabled = valid & available
    continuous_error = unwrap_spans(source_twist, enabled) @ overlap.T - unwrap_spans(target_twist, enabled)
    wrapped_error = source_twist @ overlap.T - target_twist
    variants = {"axial": [], "continuous": []}
    tracks = {"axial": [], "continuous": []}
    if bends:
        variants.update(flexion=[], lateral=[])
        tracks.update(flexion=[], lateral=[])
    target_neutral = {axis: measure_swing(target, neutral, axis) for axis in AXES}
    projected_reference = {axis: [overlap @ p if p is not None else None for p in rows]
                           for axis, rows in source_swing.items()}
    for i, production in enumerate(baseline):
        for mode, errors in (("axial", wrapped_error), ("continuous", continuous_error)):
            posed, correction = (separated_twist(target, production, errors[i], wrapped=mode == "axial")
                                  if enabled[i] else (production, np.zeros(1)))
            variants[mode].append(posed[1])
            tracks[mode].append(math.degrees(correction[0]))
        if bends:
            wanted = {axis: rows[i] for axis, rows in projected_reference.items()}
            for name in AXES:
                pose, fraction, requested = swing_candidate(target, production, donor_turn[i], wanted, target_neutral, name)
                variants[name].append(pose[1])
                tracks[name].append({"fraction": fraction, "unconstrained_deg": requested})
    return variants, tracks, projected_reference, wrapped_error, int(np.count_nonzero(~enabled))


def series_stats(qs, versions, correction):
    rate = [a.inverted() @ b for a, b in zip(qs, qs[1:])]
    changes = [previous.angular_error(a, b) for a, b in zip(rate, rate[1:])]
    temporal = {"step_p95_deg": previous.percentile([previous.angular_error(Quaternion(), a) for a in rate]),
                "accel_p95_deg": previous.percentile(changes),
                "accel_max_deg": max(changes), "accel_per_frame": changes}
    if versions:
        old_steps = [previous.angular_error(a, b) for a, b in zip(versions, versions[1:])]
        temporal["new_over_90_steps"] = sum(new >= 90 > old for new, old in zip(
            [previous.angular_error(Quaternion(), a) for a in rate], old_steps))
    if correction and isinstance(correction[0], float):
        temporal["correction_step_max_deg"] = float(max(abs(np.diff(correction))))
        temporal["correction_accel_p95_deg"] = float(previous.percentile(abs(np.diff(correction, n=2))))
        temporal["correction_accel_per_frame"] = np.diff(correction, n=2).tolist()
    return temporal


def read_rig(scene, rig, mapping, frames):
    return [previous.read_pose(scene, rig, mapping, f) for f in frames]


def variants_summary(records, target, calibrated, donor, projections, tracks, masks):
    overlap = regional.overlap_matrix(donor[0].stations, target.stations)
    expected_twist = donor[-1] @ overlap.T
    bases = [Quaternion(row["axes"]["spine_middle"]) for row in records["baseline"]]
    neutral = {axis: measure_swing(target, calibrated, axis) for axis in AXES}
    spans = np.sqrt(np.diff(target.stations))
    result = {}
    for name, rows in records.items():
        by_frame = []
        for i, row in enumerate(rows):
            orientations = [Quaternion(row["axes"][s]) for s in regional.TARGET[:-1]]
            heads = [Vector(row["heads"][s]) for s in regional.TARGET]
            tangents = regional.spatial_tangents(heads)
            expected = [Vector(records["baseline"][i]["heads"][s]) for s in regional.TARGET]
            anchor_dirs = regional.spatial_tangents(expected)
            measured = {"turn_deg": math.degrees(abs(sum(regional.turns(tangents)) - donor[3][i])),
                        "twist_deg": math.degrees(np.linalg.norm(regional.wrap(
                            target.transported_twist(orientations) - expected_twist[i]) / spans)),
                        "direction_change_deg": math.degrees(max(regional.turns((a, b))[0]
                                                                  for a, b in zip(tangents, anchor_dirs)))}
            for mode in AXES:
                axis = target.frames(orientations)[0] @ AXES[mode]
                proj = projected_turn(tangents, axis)
                want = projections[mode][i]
                measured[mode + "_deg"] = (math.degrees(np.linalg.norm(regional.wrap(proj - neutral[mode] - want) / spans))
                                           if proj is not None and want is not None else None)
            by_frame.append(measured)
        stats = {}
        for mask, indexes in masks.items():
            stats[mask] = {}
            for key in by_frame[0]:
                values = [by_frame[i][key] for i in indexes if by_frame[i][key] is not None]
                stats[mask][key] = {"mean": statistics.mean(values), "p95": previous.percentile(values), "max": max(values)}
        temporal = series_stats([Quaternion(row["axes"]["spine_middle"]) for row in rows],
                                bases, tracks.get(name))
        result[name] = {"frames": by_frame, "stats": stats, "temporal": temporal}
    return result


def invariants(records):
    original = records["baseline"]
    return {name: {
        "pelvis_max_m": max(math.dist(a["heads"]["hips"], b["heads"]["hips"])
                            for a, b in zip(original, rows)),
        "fixed_anchor_max_deg": max(previous.angular_error(Quaternion(a["axes"][s]), Quaternion(b["axes"][s]))
                                    for a, b in zip(original, rows) for s in ("hips", "spine_lower", "chest", "neck")),
    } for name, rows in records.items()}


def run_case(scene, camera, case, input_data, target_name, profile, *, render=()):
    motion, source_rest, source_rows, source_chain, source_shoulders, descriptor, masks = input_data
    cases = donor_data(source_rest, source_rows, source_chain, source_shoulders)
    scene.frame_set(0)
    owner = scene.objects[target_name]
    meshes = [obj for obj in scene.objects if obj.type == "MESH" and obj.find_armature() == owner]
    rig, bound = previous.clone(scene, owner, meshes, case + "_baseline")
    rt = previous.rt
    setup = rt.RetargetJob(scene, rig, motion, profile_id=profile)
    target, neutral = calibrated_chain(setup)
    control = [Matrix(setup.joints[s]["rest"]).to_quaternion() for s in regional.TARGET[:-1]]
    baseline = [[Matrix(row["poses"][s]).to_quaternion() @ setup.offsets[s] for s in regional.TARGET[:-1]]
                for row in motion["samples"]]
    data, tracks, projections, errors, ambiguous = generate(motion, cases, target, neutral, baseline,
                                                            bends=(profile == "MIXAMO"))
    ref_native = max(previous.angular_error(a, b) for q in cases[1] for a, b in
                     zip(q, regional.fit_axial(cases[0], q, cases[0].transported_twist(q))))
    if profile == "RIGIFY":
        neutral_motion = copy.deepcopy(motion)
        neutral_motion["frame_range"] = [1, 3]
        neutral_motion["samples"] = [{"frame": f, "available": True,
                                      "poses": {joint["id"]: joint["rest"] for joint in motion["joints"]}}
                                     for f in (1, 2, 3)]
        regional.set_digest(neutral_motion)
    records = {}
    mesh_eval = {}
    mapping = setup.adapter.observations if setup.adapter else setup.mapping
    keys = {s: mapping[s] for s in (*regional.TARGET, "hips", "head", "left_upper_arm", "right_upper_arm")}
    frames = list(range(1, len(baseline) + 1))

    def bake(name, packet, *, read=None, measure=False):
        scene.frame_set(0)
        obj, skin = (rig, bound) if name == "baseline" else previous.clone(scene, owner, meshes, case + "_" + name)
        bpy.context.view_layer.update()
        job = rt.RetargetJob(scene, obj, packet, profile_id=profile)
        for _ in job.steps():
            pass
        assert job._rest_signature() == job.rest_signature
        result = read_rig(scene, obj, keys, read or frames)
        if measure:
            points = {}
            for f in (0, *(render or (16, 54, 87))):
                scene.frame_set(f)
                points[f] = previous.mesh_positions(skin, bpy.context.evaluated_depsgraph_get())
            mesh_eval[name] = points
            if render:
                previous.render_comparison(scene, camera, case + "_" + name, skin,
                                           records["baseline"] if name != "baseline" else result, render)
        bpy.data.objects.remove(obj, do_unlink=True)
        for item in skin:
            bpy.data.objects.remove(item, do_unlink=True)
        return result

    records["baseline"] = bake("baseline", motion, measure=True)
    adapter_info = None
    if profile == "RIGIFY":
        neutral_row = bake("neutral", neutral_motion, read=[1])[0]
        neutral = [Quaternion(neutral_row["axes"][s]) for s in regional.TARGET[:-1]]
        target = target.with_calibrated_reference(neutral)
        delta = math.radians(.5)

        def shifted(amount):
            return [Quaternion(target.frames(p)[1] @ Z, amount) @ p[1] for p in baseline]

        def observe(pose):
            return np.array([target.transported_twist([Quaternion(row["axes"][s]) for s in regional.TARGET[:-1]])
                             for row in pose])

        positive = bake("response_plus", encoded_motion(motion, shifted(delta), setup.offsets))
        negative = bake("response_minus", encoded_motion(motion, shifted(-delta), setup.offsets))
        observed = observe(records["baseline"])
        response = regional.wrap(observe(positive) - observe(negative)) / (2 * delta)
        desired = cases[-1] @ regional.overlap_matrix(cases[0].stations, target.stations).T
        precision = 1 / np.diff(target.stations)
        coefficients = np.sum(response ** 2 * precision, axis=1)
        residual = regional.wrap(desired - observed)
        update = np.divide(np.sum(response * residual * precision, axis=1), coefficients,
                           out=np.zeros(len(response)), where=coefficients > .01)
        if np.max(abs(update)) > math.radians(45):
            raise ValueError("Rigify twist response outside the bounded probe range")
        data["adapter"] = [Quaternion(target.frames(p)[1] @ Z, angle) @ p[1] for p, angle in zip(baseline, update)]
        tracks["adapter"] = np.degrees(update).tolist()
        adapter_info = {"response_min": np.min(response, axis=0).tolist(),
                        "response_max": np.max(response, axis=0).tolist(),
                        "correction_max_deg": float(np.max(abs(np.degrees(update)))),
                        "predicted_residual_twist_deg": float(np.mean(np.degrees(np.linalg.norm(
                            (residual - response * update[:, None]) * np.sqrt(precision), axis=1)))),
                        "neutral_control_to_def_max_deg": max(previous.angular_error(a @ setup.offsets[s], b)
                            for a, b, s in zip(control, neutral, regional.TARGET[:-1]))}
    for name, orientations in data.items():
        if profile == "RIGIFY" and name == "continuous":
            continue
        packet = encoded_motion(motion, orientations, setup.offsets)
        records[name] = bake(name, packet, measure=True)
    masks = masks or {"all": list(range(len(frames)))}
    metrics = variants_summary(records, target, neutral, cases, projections, tracks, masks)
    deformation = {name: {f: regional.mesh_delta(mesh_eval["baseline"][f], points)
                          for f, points in values.items()} for name, values in mesh_eval.items()}
    pelvis_heights = [float(row["poses"]["hips"][2][3]) for row in motion["samples"]]
    trunk_lean = np.degrees([row[0].angle(Z) for row in cases[2]])
    return {"input": descriptor, "n": len(baseline), "source_station": cases[0].stations,
            "target_station": target.stations, "source_root_height_range_m": [min(pelvis_heights), max(pelvis_heights)],
            "source_lower_trunk_lean_deg": np.percentile(trunk_lean, (5, 50, 95)).tolist(),
            "source_interval_twist_deg": np.degrees(cases[-1]).tolist(),
            "native_control_max_deg": ref_native, "ambiguous_frames": ambiguous, "tracks": tracks,
            "max_shortest_twist_residual_deg": float(np.max(np.abs(np.degrees(regional.wrap(errors))))),
            "metrics": metrics, "invariants": invariants(records), "deformation": deformation,
            "adapter": adapter_info}


def continuity_control():
    """Cross +180°, preserve the input samples, and reset at a known hard gap."""
    real = np.radians(np.array([168., 173., 178., 183., 188., 193., 198., 203.]))
    source = np.column_stack((real, .25 * real))
    observed = regional.wrap(source)
    enabled = np.ones(len(source), dtype=bool)
    continuous = unwrap_spans(observed, enabled)
    enabled[4] = False
    reset = unwrap_spans(observed, enabled)
    # A coarse target contains half of the first source interval. Folding
    # that interval before integrating would turn a 5° step into a 177.5° change.
    weights = np.array((.5, .0))
    test_stations = [0, .25, 1]
    fit_influence = np.array((1., -1.)) / np.diff(test_stations)
    def corrections(values):
        wanted = values @ np.array(((.5, .0), (.5, 1.))).T
        return (wanted @ fit_influence) / (np.sum(1 / np.diff(test_stations)))

    result = {"input_deg": np.degrees(real).tolist(),
              "wrapped_max_step_deg": float(max(abs(np.degrees(np.diff(observed @ weights))))),
              "continuous_max_step_deg": float(max(abs(np.degrees(np.diff(continuous @ weights))))),
              "wrapped_correction_step_deg": float(max(abs(np.degrees(np.diff(corrections(observed)))))),
              "continuous_correction_step_deg": float(max(abs(np.degrees(np.diff(corrections(continuous)))))),
              "continuity_max_equivalence_deg": float(max(abs(np.degrees(regional.wrap(continuous - observed))).ravel())),
              "after_gap_retained_short_branch": bool(abs(reset[5, 0] - observed[5, 0]) < 1e-10)}
    assert result["wrapped_max_step_deg"] > 100
    assert result["continuous_max_step_deg"] < 3 and result["continuity_max_equivalence_deg"] < 1e-8
    assert result["after_gap_retained_short_branch"]
    return result


def planar_controls():
    """Known valid subdivisions of a single-plane arc on novel station geometry."""
    results = {}
    for station_positions in ((0, .38, 1), (0, .16, .56, 1), (0, .17, .38, .70, 1)):
        matrices = [Matrix.Translation((0, 0, z)) for z in (*station_positions, 1.25)]
        chain = regional.Chain.from_rest(matrices, [X, -X])
        neutral = {mode: measure_swing(chain, chain.bones, mode) for mode in AXES}
        for mode, axis in AXES.items():
            errs = []
            for sign in (-1, 1):
                arc = sign * math.radians(38)
                biased = [0, *[t ** 1.8 for t in station_positions[1:-1]], 1]
                production = [Quaternion(axis, arc * phase) for phase in biased]
                widths = np.diff(chain.stations)
                wanted = {name: (arc * widths if name == mode else np.zeros_like(widths)) for name in AXES}
                candidate, fraction, _ = swing_candidate(chain, production, abs(arc), wanted, neutral, mode)
                before = measure_swing(chain, production, mode) - wanted[mode]
                after = measure_swing(chain, candidate, mode) - wanted[mode]
                assert np.max(abs(after)) < 1e-5 and fraction > .999
                errs.append({"initial_partition_deg": math.degrees(np.linalg.norm(before)),
                             "residual_deg": math.degrees(np.linalg.norm(after)),
                             "turn_change_deg": math.degrees(abs(sum(regional.turns(chain.evaluate(candidate)[1])) - abs(arc)))})
            results[f"{len(station_positions)}_{mode}"] = errs
    return results


def main():
    bpy.types.Scene.blendcap_retarget_source_prefix = bpy.props.StringProperty(default="")
    bpy.types.Scene.blendcap_retarget_namespace_strip = bpy.props.StringProperty(default="")
    bpy.ops.wm.open_mainfile(filepath=str(previous.CHECKPOINT / "owner-before/QA.blend"), load_ui=False, use_scripts=False)
    scene = bpy.data.scenes["VTA - Wrestling1_altAngle"]
    bpy.context.window.scene = scene
    old = json.loads((previous.CHECKPOINT / "motions.json").read_text(encoding="utf-8"))
    old_source = json.loads((previous.CHECKPOINT / "prototype_samples.json").read_text(encoding="utf-8"))
    camera = previous.make_camera(scene)
    mode = os.environ.get("SPINE_STUDY", "mixamo")
    if mode not in ("mixamo", "quick", "rigify", "rigify-optical", "controls"):
        raise ValueError(f"Unknown offline study mode {mode}")
    results = {"phase_control": continuity_control(), "joint_count_controls": regional.joint_count_controls(),
               "planar_controls": planar_controls(), "cases": {}}
    if mode == "controls":
        (previous.OUT / "constraint-controls.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        return
    if mode == "rigify":
        inputs = inputs_from_checkpoint(old["white"], old_source["white"], {"source": "archived White wrestling"})
        cases = (("rigify", inputs, "VTA Rigify QA", "RIGIFY", ()),)
    else:
        path = previous.OUT
        motion, rest, poses, sequence_name, shoulders, details = load_cmu(old["white"], path / "15.asf", path / "15_04.amc")
        regional.set_digest(motion)
        optical = (motion, rest, poses, sequence_name, shoulders, details, None)
        if mode == "rigify-optical":
            cases = (("rigify_optical", optical, "VTA Rigify QA", "RIGIFY", ()),)
        old_white = inputs_from_checkpoint(old["white"], old_source["white"], {"source": "archived White wrestling"})
        old_yellow = inputs_from_checkpoint(old["yellow"], old_source["yellow"], {"source": "archived Yellow wrestling"})
        analytic = []
        for color in ("white", "yellow"):
            x, y, ranges = regional.synthetic_motion(old[color], old_source[color])
            analytic.append(inputs_from_checkpoint(x, y, {"source": "analytical isolated motion", "rest": color}, ranges))
        # Render optical motion at the three quarter points, fixed before any
        # candidate is measured. The data selection itself uses donor channels.
        optical_frames = tuple(len(motion["samples"]) * i // 4 for i in (1, 2, 3))
        if mode == "quick":
            cases = (("cmu_white", optical, "Mixamo 2", "MIXAMO", optical_frames),)
        elif mode == "mixamo":
            cases = (("wrestling_white", old_white, "Mixamo 2", "MIXAMO", ()),
                     ("wrestling_yellow", old_yellow, "Mixamo 1", "MIXAMO", ()),
                     ("analytic_white", analytic[0], "Mixamo 2", "MIXAMO", ()),
                     ("analytic_yellow", analytic[1], "Mixamo 1", "MIXAMO", ()),
                     ("cmu_white", optical, "Mixamo 2", "MIXAMO", optical_frames),
                     ("cmu_yellow", optical, "Mixamo 1", "MIXAMO", optical_frames))
    for label, data, owner, profile, render in cases:
        print("START", label, flush=True)
        results["cases"][label] = run_case(scene, camera, label, data, owner, profile, render=render)
        (previous.OUT / f"constraints-{mode}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        print("DONE", label, flush=True)


if __name__ == "__main__":
    main()
