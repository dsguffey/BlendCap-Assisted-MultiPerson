# Native four-joint spine fidelity

The December 9 saved `Demo_Rigging.blend` contains the source Yellow armature
and the fitted Y-Bot with the rest-aware Action. The owner’s frame 1 and frame 54
screenshots highlighted the pelvis-to-spine junction and the upper chest. The
offline investigation sampled all 163 integer frames from the saved file in
Blender 5.2. The comparison file and supporting data are in the local
`.build/ybot-yellow/spine-study` directory.

## Evaluated bone tails and joint directions

The previous sub-0.001° validation compared anatomical frames constructed
during the bake. It established that Blender evaluated the intended rotation
map. It did not establish that every displayed bone axis, child-attachment
vector, or local Euler rotation would match. Independently compare world-space
evaluated head-to-tail vectors, joint-head-to-child-head vectors, and angles
between consecutive segments. In particular, compare joint-head vectors even
when the adjacent bones are disconnected.

| Measure | Frame 1 | Frame 54 | All-frame maximum |
| --- | ---: | ---: | ---: |
| `Spine3` evaluated head-to-tail direction error | 24.554° | 24.554° | 24.554° |
| `Spine2` → `Spine3` angle difference using displayed axes | 24.553° | 24.519° | 24.554° |
| `Spine3` → `Neck` angle difference using displayed axes | 22.377° | 23.013° | 24.553° |
| Any actual joint-chord direction error from `Spine` through `Neck` | <0.001° | <0.001° | 0.0004° |
| Any actual adjacent joint bend error above the pelvis connector | <0.001° | <0.001° | 0.0004° |
| `Hips` head → `Spine` head direction error | 51.090° | 51.090° | 51.091° |

Every other measured pelvis, spine, neck and head display axis matched within
0.0003°. The native `Spine3` tail lies 4.30 cm off the head-to-`Neck` line in
its bone-local transverse direction. The fitted `Spine3` tail ends at the
`Neck` head. The offset explains the upper chest's visible axis discrepancy,
including the two adjacent apparent bends. For example, the actual
`Spine2`/`Spine3` bend changed from 14.83° at frame 1 to 19.02° at frame 54
on both rigs. Local pose rotations differ because the parent and rest axes
differ. The world-space chord evaluation confirms the intended bend distribution
among the four matching spinal joints.

## Fitted joint geometry and downstream placement

| Joint span | Native rest | Fitted rest |
| --- | ---: | ---: |
| `Hips` → `Spine` | 3.83 cm | 10.00 cm |
| `Spine` → `Spine1` | 11.10 cm | 11.73 cm |
| `Spine1` → `Spine2` | 11.24 cm | 13.46 cm |
| `Spine2` → `Spine3` | 18.46 cm | 8.73 cm |
| `Spine3` → `Neck` | 10.34 cm | 6.32 cm |
| `Neck` → `Head` | 9.93 cm | 10.79 cm |

The first position difference occurs at `Spine`, 8.16 cm from its native
counterpart in every frame. The pelvis pose is identical. The original fit kept
the pelvis basis and relocated `Spine` to the imported Y-Bot joint. As a result,
the pelvis-to-spine attachment points in different directions. Its bend with
the next link is 83.03° versus 31.95° at frame 1 and 82.67° versus 31.61° at
frame 54. Preserving the pelvis while treating this attachment as an ordinary
rotatable spine bone would change the rig’s deformation and the leg branch.
The `Spine2` head displacement is roughly 11 cm at both frames. Variations in
link lengths move where each angular turn occurs along the torso even when the
turn angles agree. The pelvis-to-`Spine3` direction differs by 4.46° and 9.42°
at frames 1 and 54 respectively.

Both clavicles attach to `Spine3`. Their centre lies 9.46 cm along the native
chest-to-neck axis from that joint, compared with 0.40 cm on Y-Bot. Rotating
about the chest axis cannot correct a displacement along that axis. The
shoulder line already agrees within 0.003° across all frames. Clavicle-head
position error reaches 19.34 cm at the 95th percentile across both sides,
with corresponding wrist error of 17.45 cm. The evaluated bone measurements
are independent of skin weights. The comparison copy also reproduces the
baseline deformed mesh vertex coordinates at frames 1, 54, 91, 145 and 163.

## Rotation alternatives and 1.1 implications

- Aligning the literal `Spine3` tail gives a zero display-axis error in the
  Y-Bot experiment and introduces a 24.55° 95th-percentile true chord error
  at the corrected link. Adjacent real bend error reaches 24.54° at the 95th
  percentile. This is a useful negative control for the display metric.
- A transverse clavicle reference can resolve axial twist while preserving
  the longitudinal chest direction. Y-Bot needed only 0.0025° of twist at the
  95th percentile and its shoulder and wrist placement stayed effectively the
  same. An in-memory rig with different torso link lengths also gained nothing
  from twist. A second disposable rig combined those proportions with a 22°
  rotation of the shoulder attachment frame. The transverse reference removed
  that 22° mismatch without appreciably changing the actual spine directions.
  Wrist error in this control fell from 7.04 to 5.41 cm at the 95th percentile.
  The unchanged native control stayed numerically exact. The controls used
  rigid FK and static rest geometry. Measured chest rotation step magnitudes
  agreed with the source to numerical precision and no temporal filter ran.
- For 1.1, define corresponding longitudinal directions from actual joint
  heads and use a reliable transverse anatomical landmark when a bind pose
  changes the attachment frame. Validate actual world-space joint directions
  and bends independently of the calibration objective. Inspect drawing axes,
  rest-relative anatomical frames, attachment geometry, and physical distance
  along the fitted spine as separate measurements. Preserve fitted lengths and
  validate the fitting around the pelvis and shoulder sockets before weighting.
  Keep branch points and section lengths explicit. A geometry change warrants
  a skinned test. These controls establish useful rotation behavior and do not
  establish contact fidelity for altered meshes.

The [native rig feasibility study](vta_native_reference_skeleton_20261207.md)
found the same separation between axis and proportion effects. The October 26
private Mixamo study `docs/research/vta_mixamo_spine_retarget_investigation_20261026.md`
attributed its position errors to bind geometry and the four-to-three mapping
even though net torso bend matched. Its chord prototype helped some crouches
and worsened upright controls. The native-to-native case removes the missing
spine link but still has substantial fitted link and attachment differences.

## Playback comparison and preview timing

The separate `Demo_Rigging_Spine_QA.blend` keeps the verified animation and
adds cyan native and gold fitted joint-to-joint guides in `VTA - Demo`. The
guides are viewport diagnostics in their own toggleable Outliner collection.
The baseline, fallback Action, fitted geometry, skin weights, and material
slots were verified after reopen. All sampled pose matrices and visibility
values match the saved working copy across 163 frames.

The saved StudioFree workspace showed `VTA` as its sequencer scene at frame 1
while the animation editor followed `VTA - Demo`. The comparison copy points
the video preview and animation timeline to the same scene, at the movie's
24 fps instead of the previously saved 30. Blender's offline sequencer renders
at frames 1 and 54 independently matched the corresponding source video frames.
This verifies the saved scene routing and frame mapping in background Blender.
