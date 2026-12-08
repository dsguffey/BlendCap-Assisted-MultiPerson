# StudioFree native reference skeleton

## 1.0 release evidence

The standalone asset was generated independently of owner project data. The
installed MHR model's SHA-256 matched the independently audited member of the
[official MHR v1.0.1 assets](https://github.com/facebookresearch/MHR/releases/tag/v1.0.1).
The model digest is
`352e271a6c42729c68554ceaea0c955e866970160c31e35506d782dc0f7377bc`.
The exact upstream Apache text is reproduced in `MHR-LICENSE.txt` with SHA-256
`cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.
StudioFree distributes the resulting armature under Apache 2.0 and describes the
source modifications and commercial use terms in the accompanying `NOTICE.txt`.
The stand-alone armature contains no model weights or footage. See the
[redistribution review](../studiofree_redistribution_closeout.md) for the exact
asset's independent Meta distribution route.

### Reproduction

The asset was built with the public export path at `c8eb09b` and Blender 5.2.0
LTS build `fbe6228777e7`. Use `load_skeleton()` and the neutral rest arrays from
`pipeline.modes._load_body_inputs(..., 'template', ...)` to write a one-frame
temporary NPZ with `global_rots`, `joint_coords` and `fps`. The legacy template
CLI currently attempts to read optional NPZ floor metadata on `None`. Using the
neutral arrays with the production `--export body --rest-pose tpose --root-motion
--no-center --no-foot-lock --smooth 0 --smooth-root 0 --smooth-vertical 0`
options exercises the production skeleton path without inference. The resulting
temporary BVH hash was
`9917a010329a83705d153faa9b8c9c4c0e227ba7efce6f55132e4b80aeea5dd5`.
Import it using `blendcap.helpers._import_bvh` in an empty Blender file, remove
the temporary Action and reset the pose matrices, then save only the armature in
a metre-scale Blender scene. The importer retains the native `Root` stub and all
54 bone axes. Final customer files are pinned in
[the template file inventory](../studiofree_native_skeleton_files.json).

### Blender binding and replay

The December 7 disposable `Demo.blend` copy contains two completed actions,
`character-0.002` and `character-1.004`. Their native rigs match all 54 released
bone rest matrices, heads, tails, hierarchy, inheritance and connection flags,
and rotation modes exactly. The standalone file contains one armature object
with identity placement, metric metre units, and no animation, custom
properties, libraries, scripts, media, or camera.

Two independent proxy meshes were parented with Blender's Armature Deform
empty groups and weighted using Blender's Weight Paint `weight_set` operator.
Each armature was temporarily translated, rotated, and uniformly scaled in
Object Mode. Restoring placement preserved each mesh's bind relationship. The
painted proxy weights included the hips, `Spine2`, a leg, a forearm, and a finger.
Each target independently reused the matching slot of a completed Action. The
checked source channels included corrected Root motion, keyed Object Location
used by the Depth tool, fingers, and viewport and render visibility. The source
camera-cleanup recovery Action confirmed that the evaluated Root corrections
were present in the active Action.

The Blender dependency graph was sampled at 165 frames per character. World
matrices for the armatures and all evaluated bones matched in every visible
sample. Evaluated painted proxy vertices agreed with the expected deformation
within 0.8 micrometres at the five sampled action frames per character. The
bound meshes used their own visibility keys. The saved disposable replay kept
the four hidden boundary character-frames and a deliberate three-frame gap on
one character, and reproduced the pose and visibility results after reopening.

The optional Blender FBX round trip retained names and parents but changed all
54 pose rotation modes and moved at least one bone tail by 0.784 m. The 1.0
template therefore ships in `.blend` format.

`tests/vta_native_reference_asset.py` repeats the disposable Blender validation.
Run it in background Blender with auto-execution disabled. Pass the template,
a disposable Demo copy with the two completed actions, a new disposable output
`.blend`, and the destination JSON report after `--`. Keep all QA inputs and
outputs outside the customer package.

## Prior 1.1 feasibility measurements

A Python forward-kinematics replay used both camera-cleaned wrestling actions
over frames 1–163. Saved joint positions at frame 133 checked within one
micrometre. This earlier experiment tested target rest edits in memory and did
not validate a production retargeter or skinned mesh.

| Target edit | Result relative to the native motion |
| --- | --- |
| Unchanged | Numerically exact replay |
| Arm links +15%, leg links −10% | 95th-percentile shifts of 7.0–7.6 cm at the wrists and 8.2–8.5 cm at the ankles |
| Taller torso and wider shoulders and hips | 95th-percentile shifts of 8.2–8.3 cm at the shoulders and 7.7 cm at the head |
| 30° roll changes on selected bones | Direct Action reuse shifted wrists 46–48 cm and ankles 51–55 cm at the 95th percentile. The rest-aware calculation removed these positional errors. |
| Existing T-pose preset applied to rest geometry | The simple rest-offset prototype still shifted wrists 35–36 cm at the 95th percentile. |

The proportion tests preserved source pelvis trajectories by construction. The
relative wrist vector between the characters shifted 10.2 cm for the limb edit
and 18.8 cm for the torso and width edit at the 95th percentile. This limits what
can be promised about close contact, foot sliding, and ground contact with new
proportions. Assess the skinned result and temporal stability before proposing
contact correction. The October 26 Mixamo investigation is retained in the
private repository as `docs/research/vta_mixamo_spine_retarget_investigation_20261026.md`.
It found preserved net torso rotation and attributed much of the joint-position
error to rest anatomy and distributing four spine joints across three.
