# Spine constraints and optical motion holdout

## Decision

The shared axial twist solver remains the strongest candidate for further offline work. It transferred to an independent optical capture, preserved the actual spine centreline on two skinned Mixamo targets, and produced negligible visible change on that particular take. A phase-continuity guard eliminates a numerical failure at an angle wrap without filtering animation. It produced the same output as the retained solver on the measured real and analytical tracks.

The independently constrained flexion and lateral-bend methods improved some wrestling poses. The analytical and optical holds gave small gains, while the gate increased angular acceleration on parts of the wrestling animation. Keep these methods experimental. The Rigify results support an adapter that measures the deformed response, with the same analytical twist model used for FK rigs. The improvement was substantial on wrestling and small on the new optical holdout.

## Inputs and controls

- The development replay used the two 163-frame wrestling tracks and the original skinned Mixamo imports from the archived October QA fixture. The analytical holds used the same two skinned targets and the 121-frame isolated flexion/extension, side bend, twist and combined-motion signals from the previous study.
- The independent real-motion holdout used CMU subject 15, trial 04, an optical capture containing everyday gestures, dance and boxing. The test used the 12-second window with the strongest balanced variation across donor torso rotation channels. Selection used only donor data and did not inspect retarget outputs. The 360 samples came from original frames 12,241–13,677 by taking every fourth sample at 30 Hz. The median lower-trunk inclination was 15.5° from vertical, with the 5th–95th percentile spanning 6.0–34.1°. This is substantially more upright than the wrestling takes. The archived sample IDs are study indices and do not refer to the live Demo. [Official CMU trial](https://mocap.cs.cmu.edu/search.php?subjectnumber=15&trinum=4)
- The [offline Acclaim reader](retarget_acclaim_input.py) reconstructed the captured ASF hierarchy and AMC channels with rigid forward kinematics, converted the stated units and axes, and mapped lower back, upper back, thorax and neck landmarks into the existing motion packet. It retained three spine stations on this donor and used no model inference. It uses the recorded shoulder and leg landmarks as orientation and scale references. The fixed-bind production and variant runs use exactly the same semantic input. No capture data is added to release files. [CMU unit conventions](https://mocap.cs.cmu.edu/faqs.php) · [Acclaim reference](https://graphics.cs.cmu.edu/nsp/course/cs229/info/Acclaim_Skeleton_Format.html)
- Both real sources baked through the current retarget job on disposable rig copies. The unchanged-donor identity checks ran on all tracks. On curved static fixtures with differing rest roll and 3, 4 and 5 stations, the earlier twist solver retained chords and matched compatible interval twist to numerical precision. New independent planar controls deliberately gave the target the wrong distribution of a 38° bend and different joint spacing. With matching anchors, the flexion, extension and lateral cases all recovered the intended partition to below 0.00001°, with less than 0.000005° change in total bend. Such planar controls demonstrate feasibility. The engine-profile evidence remains structural and the Rigify comparison uses a skinned QA mannequin.

## Twist on real skinned rigs

All values compare current production to the retained axial-only solver. Twist is mean interval-weighted error in transported rotation around the evaluated spine tangents. Maximum mesh displacement is across sampled poses on original weights. Angular acceleration is the 95th percentile of the rotation difference between successive local angular steps within that clip.

| Target and motion | Twist error | Angular acceleration, °/frame² | Maximum sampled surface displacement |
| --- | ---: | ---: | ---: |
| Mixamo White, wrestling | 4.210° → 0.665° | 18.91 → 18.29 | 9.63 mm |
| Mixamo Yellow, wrestling | 7.753° → 1.021° | 11.91 → 12.00 | 8.34 mm |
| Mixamo White, optical holdout | 0.379° → under 0.001° | 1.474 → 1.478 | 0.93 mm |
| Mixamo Yellow, optical holdout | 0.339° → under 0.001° | 1.474 → 1.474 | 0.65 mm |
| Mixamo White, analytical holdout | 2.861° → 0.456° | 1.171 → 1.227 | 1.07 mm |
| Mixamo Yellow, analytical holdout | 2.917° → 0.456° | 1.171 → 1.227 | 0.86 mm |

Production was already close on the optical track, where the donor and target both have three primary spine stations. Its projected bend was also near the expected shape. The numerical twist improvement is repeatable and the optical renders look essentially the same at playback scale. The largest sampled optical skin difference was under 1 mm. This corroborates preservation on a different motion and anatomical spacing. It does not establish a large visible benefit for normally weighted characters.

Across the Mixamo runs the axial candidate held pelvis position, the fixed pelvis/chest/neck world orientations, and the actual head-to-head spine chords. Maximum sampled spine direction change against production was under 0.0002°. Geometric flexion and lateral-bend measurements were unchanged to numerical precision. Target rest signatures and frame-zero evaluated skin were identical.

### Temporal diagnosis

The previous small increases did not come from angle wrapping. The phase-aware variant gave identical evaluated measurements on the available tracks, with no new angular steps above 90°. A constant correction around the same calibrated local tangent conjugates successive rotation increments and leaves their angular acceleration magnitude unchanged. The applied correction varies with source interval motion and the anchor residual. Its own second-difference p95 was about 0.46–0.47°/frame² in the analytical hold, 1.20° in Yellow wrestling, and 0.075–0.084° in the optical takes. Adding that time-varying correction can raise or lower the resultant acceleration. The analytical hold has smooth authored input, and its 0.056°/frame² increase persisted with identical phase choices. The result is consistent with a changed twist signal. There is no evidence here of a wrap-related playback jitter in the tested clips.

Phase selection is worth retaining as a numerical guard. On an explicit 168–203° sweep, independently taking the short representation before spatial integration manufactured an 89.06° correction step. Selecting equivalent angles continuously reduced it to 0.94°, while leaving each observed rotation unchanged. The phase resets across a gap or ambiguous near-antiparallel chord observation. This guard uses no blend over time and preserves the temporal samples. An actual baked discontinuous capture and motion fast enough to make a between-frame phase ambiguous still need validation. There is no basis to smooth the captured animation or its correction on the clips tested.

## Individually constrained bending

The general signed-region method failed because it could lower its rotational objective by adding or redistributing actual centreline bend. A static alignment offset inflated the first formulation's apparent motion error. Correcting that bias did not resolve the core geometry issue. Once the endpoints and target offsets are fixed, a three-station chain has one interior orientation to approximate two independent interior orientations from a four-station donor. Matching flexion, side bend, twist and absolute posture is generally overconstrained. A scalar penalty on total turning was too permissive on upright and mixed poses.

The follow-up solves one projected plane at a time. It rotates the interior direction about the calibrated lateral axis for flexion/extension, or about the fore-aft axis for lateral bend. An orthogonal component of the direction is invariant to this rotation. The solve matches signed regional turns in that plane, limits the change along the connected path from production so that total world-space turning and off-plane error do not materially increase, and restores the original transported twist as far as the fixed anchors permit. It does not move the pelvis, re-key the chest or neck orientations, change bone lengths, or optimize limb reach. The same signed-angle incidence matrix works for several interior stations. The live Blender job experiments changed only the available middle channel.

| Target and motion | Flexion/extension error | Lateral-bend error | Production / flexion / lateral turn error, p95 |
| --- | ---: | ---: | ---: |
| White, wrestling | 6.72° → 5.60° | 4.52° → 3.24° | 2.12° / 2.12° / 1.04° |
| Yellow, wrestling | 9.81° → 7.87° | 5.29° → 3.56° | 0.86° / 0.86° / 0.81° |
| White, optical holdout | 0.309° → 0.307° | 0.611° → 0.569° | under 0.001° / 0.002° / 0.002° |
| Yellow, optical holdout | 0.276° → 0.274° | 0.546° → 0.504° | under 0.001° / 0.002° / 0.002° |

The one-axis candidates improved the intended motion metric on wrestling and sometimes improved total bend. They also moved the middle direction by up to about 9°. A total-turn check cannot by itself certify the resulting silhouette or local curvature. Temporal stability was the practical limiter. Yellow's acceleration p95 increased from 11.91 to 13.97°/frame² with flexion and to 12.74°/frame² with lateral bend. The feasible correction can change abruptly as the source passes from planar to mixed-axis motion. On the analytical holds, the flexion change was nearly zero and lateral error improved by about 0.06° on either rig. The optical changes were also submillimetre on the sampled surfaces. This supports the geometry of a feasible planar solve and a measured benefit on some wrestling poses, without evidence for a general visible improvement.

## Rigify adapter

The evaluated deformation chain has a different response from the commanded FK control. For each continuous track, the adapter probe made paired disposable bakes with +0.5° and −0.5° changes at the same control and measured the resulting transported twist in the evaluated DEF joints. The achieved interval changes were about +0.50° and −0.50° per degree of control on both real motions. A calibrated neutral bake separated the static basis from the animated response. The prototype solved against the measured influence instead of treating the FK control's angle as the deformation angle. No B-bone behavior, control constraints, bind geometry or weights changed.

| Rigify mannequin | Production twist error | Direct shared solve | Measured-response adapter |
| --- | ---: | ---: | ---: |
| White wrestling | 15.96° | 14.57° | 7.35° |
| Optical holdout | 1.91° | 1.91° | 1.88° |

The stronger wrestling reduction was achieved while preserving actual chords and fixed orientations within 0.001°. The optical result remained close to its anchored residual. The influence moves twist from one interval to the other and cannot add a common-mode offset while both anchors are pinned. The adapter's acceleration p95 changed from 18.97 to 19.10°/frame² on wrestling and 1.682 to 1.695°/frame² on the optical hold. The diagnostic uses multiple whole bakes to estimate response. A production adapter would need a cheaper way to evaluate or calibrate the actual graph. The measured gain on this mannequin should not become a profile-wide constant.

## Eventual integration scope

The reusable pieces are the calibrated anatomical frames, normalized chain stations, signed interval transport, axial incidence solve and phase guard. Profiles should describe landmarks, topology, driveable channels and which evaluated bones represent the anatomical result. Direct FK profiles can submit the solved world orientations to the existing bake. Rigify needs to measure the response of the supported control graph. UE5 still needs separate real Manny and Quinn tests before exercising extra stations or making engine compatibility claims.

The strongest next visual test is an independently captured turning or walking performance on a real character with substantial lower- and middle-spine weights, followed by direct playback and deformation comparison. The current axial result justifies that small extension. General bending is more likely to show a meaningful visual gain when the target has additional driven spine stations or when a newly fitted rig can place attachment landmarks appropriately. A three-station fixed-bind solver should stay experimental until a constrained method holds both curvature and temporal behavior on real mixed-axis takes.

## Reproduction

The [new offline probe](retarget_spine_constraints_probe.py) imports the [preserved regional solver](retarget_regional_spine_probe.py) and its existing October checkpoint reader. Run Blender in background with `--factory-startup --disable-autoexec --python-exit-code 1 --python docs/research/retarget_spine_constraints_probe.py --` followed by `checkpoints/dev-preview/vta_mixamo_spine_20261026` and the output directory. Place the original [15.asf](https://mocap.cs.cmu.edu/subjects/15/15.asf) and [15_04.amc](https://mocap.cs.cmu.edu/subjects/15/15_04.amc) in that output directory for the captured holdout. Their SHA-256 prefixes are `70693BAC5F31` and `B32FA0654DCE`, respectively. Default execution tests both Mixamo targets. `SPINE_STUDY=rigify` and `SPINE_STUDY=rigify-optical` exercise the adapter. `SPINE_STUDY=controls` runs the independent mathematical cases.

The local results are in `.build/ybot-yellow/spine-method-study`, including detailed JSON per frame, the original rendered optical comparisons, and `optical-holdout-comparison.jpg`. No production code or live owner project was changed. Protected owner file and prior solver hashes were checked before and after the experiment.
