# Regional spine transfer across target rigs

## Disposition

Continue offline development of **axial twist redistribution with fixed spine directions**. On two real skinned Mixamo imports, the method reduced the regional twist error by 84–87% while preserving the evaluated spine curve, pelvis position, and chest and neck orientation. The two analytical motion holds also improved. The actual clothing meshes changed locally, with little visible difference at the scale of the paired renders.

Keep the current production retargeter. Neither unrestricted regional transfer nor the curvature penalty preserved the distribution of bending and absolute torso posture consistently. The separate axial solve has stronger evidence and a smaller scope. It still needs another real motion type, a more torso-weighted skinned target, and temporal edge-case validation. Rigify requires its own control-to-deformation check before this can be a shared production option.

## Method

The [preceding study](vta_cross_skeleton_retargeting_20261209.md) and October Mixamo results motivate separate measurements for joint direction, regional rotation, and attachment geometry. This study kept the actual target bind offsets, weights, scales, and body proportions. All candidates used the existing production Action writer on private clones. It held the production pelvis, lower spine, chest, and neck world orientations and used only interior rotational degrees of freedom. No candidate was scored on limb reach or given a shoulder or wrist target. The general approach follows the constraint-based retargeting principle of deciding which motion properties must survive a change of morphology. This experiment solves each frame independently. [Gleicher, *Retargetting Motion to New Characters*](https://graphics.cs.wisc.edu/Papers/1998/Gle98/)

1. **Anatomical reference.** Determine an ordered spine chain from correspondence data. The rest tangent follows each joint-head chord to the next head. A transverse axis comes from the shoulder landmarks projected perpendicular to that tangent. Rest roll is accounted for by mapping through the measured rest bone orientation. Use normalized cumulative rest chord length for station boundaries. The source has four stations and the production-mapped Mixamo target has three.
2. **Regional motion.** Measure the signed rotation between adjacent anatomical frames, after removing their neutral relationship. Express its rotation-vector components in the proximal anatomical axes. The lateral axis represents flexion and extension, the fore-aft axis represents lateral bending, and the tangent axis represents twist. The source vector is treated as a piecewise-constant angular density along each rest interval. Integrating its overlap with each target interval supplies the target measurement. Large-angle rotations do not commute, so this is a local approximation.
3. **Calibration reference.** The first pass subtracted the target's raw bind-frame relationship. Production's directional offsets alone introduced a static 40° upper-interval flexion term on White under that metric. The second pass measured target motion from the **target posture produced by retargeting the source rest orientations**. This removed a static reference mismatch. The independent world-space chord and posture measurements remained in place and continued to expose large changes in the full solver.
4. **Twist with a fixed centreline.** Parallel-transport the proximal tangent to the distal tangent via the shortest swing and measure the residual roll about the tangent. A rotation of station \(i\) around its own posed tangent leaves its head chord direction fixed. The resulting change to transported twist in interval \(i,i+1\) is \(\theta_{i+1}-\theta_i\). Solve these differences by weighted least squares, with interval errors weighted by inverse span and zero correction at both anchors. This preserves endpoint rotation and the actual spine curve. If the requested accumulated twist conflicts with the anchored total, the solver retains a residual. This comparison used the currently driven intermediate station on each Blender rig.

The two broad candidates used the same regional measurements with a per-frame rotation solve. One optimized the signed components alone and one also penalized total angular travel along the spine. A third variant limited the solution along the shortest path from production to the regional solution, with a 0.002° numerical allowance on measured curvature error. These alternatives are preserved in the probe as trade-off evidence.

## Mixamo and held-out motion

Both Mixamo characters use different imported geometry and rest station spacing. Each real track spans source frames 1–163 from the same wrestling clip. The 121-frame analytical holdouts add sequential signed flexion/extension, lateral bend, axial twist, and combined motion with pelvis travel and rotation. They were generated from the source rest hierarchy with prescribed motions and tested on both imported rigs. No correction choices depend on the character, clip, or frame index. Preserved real-clip actions in the checked archives consisted of the same wrestling take. Generalization to another real movement remains open.

Each entry is production → rejected spatial sampling → axial twist only. Twist error is the mean interval-weighted angular norm of residual transported twist. Turn error is the 95th-percentile absolute difference in total unsigned turning, calculated independently from the actual world-space joint heads.

| Mixamo validation | Regional twist error | Evaluated spine turn error |
| --- | ---: | ---: |
| White wrestling | 4.21° → 0.64° → **0.67°** | 2.12° → 7.98° → **2.12°** |
| Yellow wrestling | 7.75° → 1.15° → **1.02°** | 0.86° → 3.75° → **0.86°** |
| White analytical holdout | 2.86° → 0.64° → **0.46°** | 2.84° → 17.77° → **2.84°** |
| Yellow analytical holdout | 2.92° → 0.64° → **0.46°** | 2.84° → 18.11° → **2.84°** |

On White's upright frame 87, actual turn error was 1.07° in production, 14.10° in the rejected spatial test, and 1.07° with twist only. At sampled real poses, axial skin displacement reached 9.63 mm locally on White and 7.32 mm on Yellow. The most affected parts were concentrated around the weighted shirt and sweater. About 1,200 vertices per character had a weight greater than 0.01 on the adjusted spine station, out of roughly 28,000–31,000 vertices per character. Whole-mesh displacement at the 95th percentile stayed under 0.05 mm on the real poses checked. Bind-frame meshes were identical. The analytical holds reached local changes up to 22.1 mm. The render pairs show the strong posture change from the rejected method and the subtler localized changes from the axial one. Those pairs do not establish that a different skin distribution will deform well.

The 95th percentile of the change in frame-to-frame middle-bone rotation fell from 18.91 to 18.29°/frame² on White and rose from 11.91 to 12.00°/frame² on Yellow. The clean synthetic sequence rose from 1.17 to 1.23°/frame² on both rigs. There were no new angular steps of 90° or more. Existing abrupt events survive, and the small increases mean the evidence supports stability comparable to production on this set. It does not establish a guarantee on unseen data. The solve has no cross-frame state, animation smoothing, or per-frame hand-authored correction.

### Swing and posture trade-off

On the calibrated metric, unrestricted regional transfer reduced the mean combined angular error from 10.55° to 1.32° on White. Its actual turn error rose to 8.17° p95. Penalizing curvature reduced that to 4.79°, above production's 2.12°. On the analytical holdouts, the curvature penalty still left 10.50° and 10.70° p95 turn error. A stricter posture guard preserved turn error to its numerical allowance, then retained only around 19–23% of the proposed geodesic change on average. It produced little improvement on the clean analytical holds.

With two fixed spine end orientations and a three-station target, one interior rotation must cover motion that has two independent interior rotations on the source. A curvature target and a signed regional partition can therefore compete even before adding shoulder reach. Different fixed attachment vectors introduce positional residuals even at perfect directional agreement. The axial solve uses an independent degree of freedom and leaves swing as produced. It cannot correct a wrong flexion or lateral-bend distribution, and a change in anatomical roll can alter the signed component measurements even when the geometric centreline remains fixed.

## Transfer to other profiles

The axial result on Mixamo justified the following additional 163-frame checks using the same White source track and math. Target bind geometry and weights were unchanged. All values are production → rejected sampling → axial-only.

| Target fixture | Regional twist error | Evaluated spine turn error, p95 | Evidence |
| --- | ---: | ---: | --- |
| Rigify | 15.96° → 14.52° → 14.57° | 2.12° → 6.87° → 2.12° | Standard generated controls and evaluated DEF bones on a skinned QA mannequin |
| Unreal Engine 4 | 5.83° → 0.78° → 0.67° | 2.12° → 13.67° → 2.12° | Blender structural fixture with proxy skin |
| Unreal Engine 5 Manny/Quinn | 5.83° → 0.78° → 0.67° | 2.12° → 13.67° → 2.12° | Five-spine structural fixture, using three existing driven stations |
| Godot Humanoid | 5.83° → 0.78° → 0.67° | 2.12° → 13.67° → 2.12° | Blender structural fixture with proxy skin |

The three engine fixtures share the main torso dimensions. Their similar scores show pathway compatibility on matching proportions. They provide limited evidence about different anatomies. Neither Manny nor Quinn retail meshes, existing engine twist nodes, runtime/export behavior, or UE5's currently neutral intermediates were exercised. Rigify's evaluated middle DEF orientation diverged from the simple control prediction by up to 5.13°. It improved less than the direct FK targets. A credible Rigify extension needs to calibrate and validate the result in the actual evaluated control-to-DEF graph.

The unchanged native control used the same source chain as donor and target, with no rest or Action edits. Across the evaluated real and synthetic tracks the solver changed it by less than 0.00001°. A separate mathematical control exercised curved three-, four-, and five-station geometries with different rest spacings and rolls. With compatible anchored twist totals, it reduced the maximum interval error below 0.000014° and changed chord directions by less than 0.000004°. Those static geometry controls demonstrate the angular identity and variable station counts. They do not validate a five-station engine adapter.

Across the actual evaluated profile actions, the axial variant held pelvis position exactly, changed measured fixed anchor orientations by less than 0.001°, and preserved each sampled spine chord within 0.0005°. The profile mesh data were reused by the clones, and the rig rest signatures and frame-zero evaluated meshes stayed fixed.

## Follow-up scope

- Keep correspondence, landmarks, calibration references, evaluation, and baking separate. Profiles should supply ordered source/target roles, rest landmark and axis references, which stations may be driven, and which evaluated bones to measure. The shared numerical code can integrate interval observations and solve twist with fixed anchors. The existing FK writer can consume the solved rotations.
- Before a production decision, validate twist on independent captured walk and turning sequences, on an independently skinned torso with broad spine weights, and through interrupted/held motion. Test near-antiparallel tangents and roll crossings where the shortest-swing decomposition can be ambiguous. Verify smooth motion, evaluated body orientations, local garment and skin deformation, and actual output after save/reopen.
- Expand to additional UE5 stations only on verified real Manny and Quinn assets. Reuse the same station model for their separate profiles and validate corrective/twist/engine behavior through the actual output pipeline. Treat Rigify control evaluation as an adapter concern. Keep the existing general bend solve until revised evidence supports a posture-preserving improvement.

## Reproduction and evidence

Run [the offline research probe](retarget_regional_spine_probe.py) in Blender background mode with `--factory-startup --disable-autoexec --python-exit-code 1 --python docs/research/retarget_regional_spine_probe.py --` followed by `checkpoints/dev-preview/vta_mixamo_spine_20261026` and a writable output directory. A second run with `REGIONAL_STRUCTURAL=1` runs the other profiles and the variable geometry controls. It reuses the earlier probe's archived Blender fixtures and motion snapshots. Both runs open only the checkpoint blend and use disposable in-memory target clones.

Raw measurements and paired renders are in `.build/ybot-yellow/regional-spine-study`. The main files are `comparison.json`, `structural.json`, `joint-count-controls.json`, `mixamo-twist-and-turn.png`, and `mixamo-regional-comparison.jpg`. The original bind-reference experiment remains in `comparison-bind-reference.json`. The desktop Demo and QA files and both companion project-state files matched their pre-research SHA-256 hashes. No production code or owner data was written.
