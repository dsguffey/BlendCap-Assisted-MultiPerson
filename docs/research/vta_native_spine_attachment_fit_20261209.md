# Anatomical fitting of native spine attachments

This study extends the [spine fidelity investigation](vta_native_spine_fidelity_20261209.md). It used the synchronized spine QA file as its read-only baseline. The two experimental fits are in `.build/ybot-yellow/attachment-study`. The `anchored` subfolder contains the shoulder-landmark fit intended for owner playback. All bakes are demo-only.

## What came from the donor rig

The saved `Y-Bot Yellow` Mixamo armature supplies an independent rest reference. After unit conversion and the existing rigid shift aligning Hips, its landmarks agree with the old fitted `Hips`, `Spine`, `Spine1`, `Spine2`, `Neck`, `Head`, both clavicle heads, shoulder pivots and hip joints to numerical precision. The 10.00 cm `Hips` → `Spine` segment is real on Mixamo. The decision to use that point as StudioFree's short first spinal joint created a 51.09° and 6.17 cm discrepancy relative to the native attachment. Y-Bot's exterior and its neck, head and limb joints can be preserved while moving this interior native joint.

The old fit added the fourth native spine joint by splitting the donor's `Spine2` → `Neck` span at 58%. The donor shoulder heads were already valid mesh landmarks. Their projection only 0.40 cm above that new branch point, versus 9.46 cm in the native geometry, came from the split. The target's absolute shoulder and neck spacing still matters. Matching the source attachment ratio exactly could put the branch point outside a reasonable chest region.

## Separable method

| Concern | Experimental contract |
| --- | --- |
| Correspondence and hierarchy | Supply semantic roles and topology from a separate map. This test uses four corresponding native spine bones. The donor's fewer labelled spine joints provide a geometric reference curve. |
| Anatomical rest calibration | Use the line between the hip joints and the pelvis-to-neck direction to construct a pelvis basis. Transport the source's lower attachment in that basis. Retain rest roll with minimal swing when the local axis changes. |
| Joint attachments | Keep externally meaningful neck, head, shoulder, arm and hip pivots. Use the clavicle centre projected onto the upper torso as a branch-placement cue. No mesh vertices move during fitting. |
| Proportions | Scale the lower connector by the pelvis-to-neck length ratio. Place the remaining interior bones on the target's donor rest curve using normalized source arc length. Bound the shoulder adjustment so the adjacent links retain positive length and order. |
| Spinal curvature and motion distribution | Track each source joint's motion independently. Check evaluated linked-joint directions and intersegment turns. Comparing only the pelvis-to-chest endpoints misses where the bends occur. |
| Bake | Reuse the rest-aware, parent-relative FK bake. Carry the evaluated Root, Hips, depth, camera correction and visibility curves. Geometry is static and each frame is solved independently. |

## Results

| Metric | Prior bake | Arc fit | Shoulder-landmark fit |
| --- | ---: | ---: | ---: |
| Lower attachment direction discrepancy | 51.09° | 4.74° | 4.74° |
| Lower attachment length | 10.00 cm | 3.70 cm | 3.70 cm |
| Clavicle centre above the upper spine joint, projected along the upper-spine axis | 0.40 cm | 3.94 cm | 9.02 cm |
| Spine joint position error, 95th percentile | 11.01 cm | 2.79 cm | 7.36 cm |
| Shoulder/elbow position error, 95th percentile | 18.04 cm | 9.37 cm | 8.67 cm |
| Wrist position error, 95th percentile | 17.45 cm | 8.84 cm | 8.34 cm |
| Head position error, 95th percentile, FK estimate | 10.35 cm | 2.13 cm | 3.41 cm |

Both experimental Actions were baked and reopened in Blender over 163 frames. Actual spine directions and adjacent turns above the pelvis connector still agree to numerical precision. Root and pelvis match exactly. Lower-leg and foot motion is unchanged. The geometry edit is confined to `Spine` through `Spine3`. All limb bone lengths and rotational conventions are preserved. Testing just the lower attachment left a 19.89 cm next span and improved wrist error only to 15.51 cm, which makes a case for fitting the chain as a unit.

Front and side comparisons at frames 1 and 54 show the changed chest and shoulder silhouette on the evaluated, skinned mesh. The existing vertex groups, rest mesh, UVs and material slots are identical. Across nine sampled frames, the surface torso-edge 95th-percentile stretch/compression factor moved from 1.27× to 1.29× with the shoulder fit. Mechanical joint geometry moved from 1.57× to 1.61×, with edges beyond 2× moving from 1.75% to 2.08%. These are deformation checks, and the mechanical seams still warrant visual QA. The 95th-percentile change between consecutive selected joint steps was 9.87 cm/frame² in the baseline and 9.88 for the shoulder fit. That is an all-motion measure rather than a standalone jitter score.

The unchanged native control reproduced its original landmarks. In disposable FK models, the same method reduced wrist error from 17.12 to 11.91 cm for a wider, longer torso and from 24.86 to 19.38 cm for a shorter, deeper one. These are geometric controls built from the same motion and reference landmarks. They do not establish deformation results for other characters. The arc fit is a sensible baseline for a character with weaker or ambiguous shoulder landmarks. It gave better spine and head positions on Y-Bot and slightly less mechanical seam strain. The shoulder fit is the playback candidate because it better preserves the upper-spine attachment relationship while keeping the authored shoulder pivots and improving arm placement.

## Transfer to current profiles

- **Mixamo and Unreal UE4.** Reuse landmark calibration and independent checks of pelvis, chest and shoulder placement with three spine segments. The October Mixamo study found that aggregate torso bend survived while joint positions diverged from rest geometry and the four-to-three mapping. Mapping four independent turns to three rotations requires loss or redistribution. A future offline test can sample the source spatial orientation field at the target's normalized chain stations, preserving pelvis, chest and neck frames and testing signed cumulative bend, regional turns and wrist drift. Compare both wrestlers and include the October upright control. Keep the old failed chord redistribution as a negative control.
- **Unreal UE5 Manny/Quinn.** Its five-spine, two-neck hierarchy has extra stations and the current adapter keeps some intermediate bones neutral. Test resampling at those intermediate stations only after measuring the baseline. Keep twist and corrective bones on their existing rig paths and verify end-to-end twist, chest attachment and deformation.
- **Rigify.** Measure the actual deform-chain landmarks and final evaluated positions. Use the existing FK controls for application. Different control and deform parent frames make raw control-tail positions and direct deform-bone baking unsuitable as validation of the control solve. Start with a generated stock rig before custom feature sets.
- **Godot Humanoid.** Use the same landmark and three-station comparisons on `Spine`/`Chest`/`UpperChest` within the existing supported naming and hierarchy. Verify with a Blender export/import and runtime playback before making compatibility claims.

These profiles can reuse a lightweight anatomical description, calibration math and evaluated validation before adding any spatial resampling. The experiment does not establish that an existing target rig should have its bind geometry altered. Preserve existing profile behavior until a staged comparison demonstrates a benefit on their deformation outputs.
