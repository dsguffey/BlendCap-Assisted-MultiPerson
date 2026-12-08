# StudioFree native skeleton

## Append and fit

1. In StudioFree MoCap, open **Resources → Open Character Templates**. In your Blender project, choose **File → Append**, open `StudioFree_Native_Skeleton.blend`, and append **Object → StudioFree Native Skeleton**. Append a separate armature for each character.
2. In Object Mode, turn off Auto Key and use **Armature Data Properties → Rest Position** while fitting. Keep the armature's bone geometry intact. Move, rotate, or uniformly scale the armature to line it up with the mesh. If needed, adjust the mesh to fit.
3. Select the mesh, then Shift-select the armature. Use **Ctrl-P → Armature Deform** and choose **With Automatic Weights** or **With Empty Groups**. Check the Armature modifier and paint the vertex groups in Weight Paint mode.
4. Restore the armature's original Object Mode placement with the mesh still parented to it. The bound mesh follows as a pair. Check the fit in Rest Position, then switch back to **Pose Position**. Save this bound character in your own `.blend` for reuse.

## Reuse completed animation

1. Finish Generate Animation and any camera cleanup or Depth edits on the original StudioFree character. Select its generated armature and note the active **Action** and **Action Slot** in the **Action Editor**. Work at the same scene frame rate and use the original frame numbers.
2. On your bound reference armature, choose that Action and the same slot in the Action Editor. Use a single-user copy of the Action if you plan to edit it independently. Keep the original armature's parent coordinate space, rotation mode, and any static Object transforms or offsets that the Action does not key. Keep the Action's Object transform channels, which can carry manual Depth corrections.
3. Scrub the timeline to check poses, placement, and visibility. When the animation hides the armature, key **Disable in Viewports** and **Disable in Renders** on the bound mesh at the same hide and show frames. Use the mesh's own visibility keys so the armature's motion plays only once.

Frame 0 is a timeline frame. The armature's bind geometry comes from **Rest Position**, and Object transform keys can affect surrounding frames. Use Rest Position and an unanimated armature for fitting.

Direct Action reuse requires the original bone names, hierarchy, rest positions, proportions, orientations, and roll. Changes to those properties require retargeting. StudioFree 1.0 ships this exact native armature and its existing retarget profiles. Automatic retargeting to a customized native skeleton is planned for a later release.
