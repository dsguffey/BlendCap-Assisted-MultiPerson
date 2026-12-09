# Visible twist transfer on a broadly skinned character

## Release decision

Keep production retargeting unchanged. Axial redistribution reduced measured twist error without materially changing posture or temporal stability on a broadly weighted character, but its visible effect was small. The strongest result was a local torso change in the archived wrestling clip. Independent golf and salsa turns showed limited skin differences even with continuous torso weighting.

The smallest eventual integration would be an opt-in **axial twist redistribution** mode for validated direct FK targets. It would preserve the driven pelvis, chest, neck and spine directions, and choose a continuous angular representation across valid samples. The research does not justify changing existing motion by default. Rigify calibration can live in its adapter if a use case needs it. Further flexion and lateral-bend work was suspended for this pass.

## Asset and input provenance

- **Character.** Quaternius Superhero Male from Universal Base Characters Standard, CC0. The pinned GLB mirror packages the original geometry, rest joint offsets and skin weights with a single jade material. The disposable Blender import maps the existing `Head` spelling to `head` in the bone and vertex groups for the existing UE4 name check. No retopology, weighting changes, armature rest edits, or motion smoothing were applied. [Original CC0 pack](https://quaternius.com/packs/universalbasecharacters.html) · [Pinned GLB preparation and attribution](https://github.com/programasweights/avatar/blob/a488723e3a93d73d5c562d88f8a85353c37bc721/ASSETS.md)
- **Independent capture.** Carnegie Mellon optical motion capture trials 64_01, a golf swing, and 60_05, salsa dancing. Golf used 112 samples from source frames 1–445 at 30 Hz. Salsa used 360 samples from source frames 781–1,499 at 30 Hz. The bounded window was selected using only donor torso channel variation, before examining the target. The Acclaim reader used exact temporal decimation and the original skeleton. There was no model inference, asset purchase, or synthetic motion exaggeration. The CMU capture database was supported by NSF EIA-0196217. [Golf trial index](https://mocap.cs.cmu.edu/search.php?subjectnumber=64) · [Salsa trial index](https://mocap.cs.cmu.edu/search.php?subjectnumber=60)
- **High-twist reference.** The archived October White wrestling action supplied a 163-frame, 24 Hz third scene on the same public character. This is the original captured-performance reconstruction from the earlier study, with four source spine joints mapped to three driven joints. Its source video and raw project were omitted from the handoff. Its role is a stronger relative twist case separate from the two holdouts.

The body has 7,281 vertices. A torso vertex was included if the four pelvis/spine groups supplied at least 65% of its weight. Of 712 torso vertices, 565 had at least 5% middle-spine influence and 666 had influence from at least two pelvis/spine groups above 5%. The lower, middle and upper rest-height bands contained 148, 146 and 224 middle-influenced vertices. This samples a substantially more continuous transfer surface than the older Mixamo clothes, where almost all effective middle-spine weights were confined to one garment.

## What changed in the animation

Production and experiment were baked through the existing UE4 FK job, with the same capture, timing, binds, weights and calibration. The treatment added only the rotation about the posed middle-spine tangent. The prior phase-aware method was held fixed. The two sides share a camera and playback clock, with a constant display separation applied after baking. Shoulder position, spine centreline and skin displacement were measured in the unseparated coordinates.

| Capture | Regional twist error, production → experiment | Torso surface displacement, p95 / max | Torso vertex acceleration p95, production → experiment |
| --- | ---: | ---: | ---: |
| Golf swing | 1.811° → under 0.001° | 2.01 / 3.19 mm | 8.106 → 8.081 mm/frame² |
| Salsa turning | 0.904° → under 0.001° | 0.93 / 2.05 mm | 5.353 → 5.349 mm/frame² |
| Wrestling high-twist case | 3.866° → 0.665° | 4.07 / 8.09 mm | 392.10 → 392.15 mm/frame² |

The middle-spine correction reached 2.03° in golf, 1.36° in salsa and 5.26° in wrestling. The pelvis, chest and neck anchors held. Across all samples, every evaluated centreline chord stayed within 0.00023° and the shoulders within 0.001 mm of production. Bind-frame meshes matched. A deliberate change in shoulder translation, scapula motion, or overall lean would require separate evidence and a distinct solve. The observed shoulder stability is a preservation result.

The 95th-percentile absolute torso edge strain stayed nearly identical in the A/B. It was 24.37% → 24.27% in golf, 21.02% → 21.02% in salsa, and 38.71% → 38.72% in wrestling. This measure compares posed lengths with the existing bind lengths and does not establish anatomical correctness. Local twist changed the direction of surface motion, with no demonstrated reduction in obvious creases. Paired stills and the playback comparison show little difference at normal scale in the two optical clips. The wrestling comparison shows a more noticeable local surface shift around the waist and mid-back in selected frames while preserving the original body trajectory. The observed effect is smaller than the posture changes that the previously rejected joint-direction approach introduced.

The phase-aware method stayed within 0.00001° of the original axial solver on all three real captures. No new 90° angular jumps appeared. Middle-bone angular acceleration p95 moved from 1.891 to 1.850°/frame² in golf, 1.116 to 1.120 in salsa, and 18.907 to 18.304 in wrestling. The large absolute wrestling surface acceleration was already present in the production action. That clip includes abrupt source pose events and is unsuitable for interpreting absolute acceleration as newly introduced jitter. Phase continuity retains its synthetic wrap protection from the earlier experiment. It provided no additional visible effect on these tracks.

## Rigify adapter calibration

The [neutral-response probe](retarget_rigify_response_probe.py) uses five neutral samples per rig. These capture a reference pose and symmetric perturbations of ±0.25° and ±0.5° around the proposed middle control axis. It gets the transported twist from evaluated DEF joints, checks finite-difference consistency, solves the one control correction against measured interval response, then compares with fresh finite differences in nine or ten held-out poses per clip. Each donor still gets its own calibrated neutral anatomy. The measured control response is reused across the three motions without a fitted gain per character or motion.

The historical standard Rigify rig passed. Its measured interval response was about +0.501/−0.501 degrees per control degree. Held-out motion changed the gain by at most 0.0026. The largest difference in the predicted control correction versus per-pose probing was 0.084°. The full evaluated wrestling error improved from 15.960° to 7.345°. Golf improved from 6.503° to 6.327° and salsa from 3.178° to 3.064°. The control's one available mode cannot remove the part of the interval error incompatible with the anchored total twist. On this rig, expensive per-frame response measurements brought essentially no extra benefit.

An independently generated stock-topology rig with a 20% longer, curved torso measured a +0.500/−0.500 neutral response. The held-out change in gain stayed below 0.0034 across the three clips and the maximum correction difference from per-pose probing was 0.031°. Its wrestling error fell from 16.055° to 7.441°, golf from 6.056° to 5.948°, and salsa from 3.049° to 3.014°. Actual spine chords stayed within 0.00056° on both rigs. Neither result proves stability on a customized constraint graph or independently weighted commercial Rigify character. The authored broad-weight surface validation used the separate public direct-FK character.

## Integration boundary and remaining work

The reusable core takes anatomical frames, an ordered chain, driveable interior stations and fixed anchors, and emits axial corrections. The existing bake still owns Action publication. Phase tracking remains a representation guard and should reset at unavailable spans. A target adapter supplies bind landmarks, rig-specific drive-to-deformation observations and its calibration receipt. The Rigify response can be measured per supported rig; a hard-coded half-gain would obscure actual graph variation. Avoid extrapolating neutral response to unsupported rigs, extra driven stations, or extreme orientations without validation.

The numerical gains support retaining a small research option. The sampled skin effects do not yet warrant putting it in the general 1.0 workflow. The owner can make the next visual decision on the playable comparisons. Continuing would be worthwhile if play-through finds a recurring regional twist defect on a real character where this change visibly addresses it. A production candidate would still need near-antiparallel and interrupted-motion checks in the actual playback path, representative torso garments and independent engine tests. The study made no new claims about Manny/Quinn or engine runtime.

## Handoff and reproduction

The local diagnostic is `.build/ybot-yellow/visual-twist-study/Twist_Visual_Comparison.blend`. Play with Space and choose Golf swing, Salsa turning, or Wrestling twist stress comparison from the scene selector. The left side is production. The right side applies axial twist with phase continuity. Every scene has independent duplicated rig and Action instances over shared source mesh data. A fresh Blender process reopened all three scenes, verified synchronized evaluated pelvis placement and skin visibility at the marked and boundary samples, and rendered the six-second `Twist_Playback_Preview.mp4` from the saved comparison. It opens without the add-on or external media. Use the diagnostic for this A/B comparison. The stable desktop QA and Demo files remain the owner projects.

Run Blender background with `--factory-startup --disable-autoexec --python-exit-code 1 --python docs/research/retarget_visual_twist_probe.py --` followed by the October checkpoint directory and a writable study directory. The public-only visual run can use any directory for the first argument and `VISUAL_TWIST_PUBLIC_ONLY=1`. Place the pinned character file under `quaternius-character.glb` and the two ASF/AMC pairs below in the study directory. The optional wrestling scene and the Rigify replay also use the saved local October motion packets. Run `retarget_rigify_response_probe.py` with the same two path arguments for the separate Rigify study. It uses Blender's bundled Rigify to generate the disposable altered-proportion fixture. Production code does not import these scripts.

| Source file | SHA-256 prefix |
| --- | --- |
| [Pinned Quaternius GLB](https://raw.githubusercontent.com/programasweights/avatar/a488723e3a93d73d5c562d88f8a85353c37bc721/public/assets/character.glb) | `D6F3B64CAB62` |
| [64.asf](https://mocap.cs.cmu.edu/subjects/64/64.asf) | `931AA1DEFB08` |
| [64_01.amc](https://mocap.cs.cmu.edu/subjects/64/64_01.amc) | `EF1380E6BA40` |
| [60.asf](https://mocap.cs.cmu.edu/subjects/60/60.asf) | `BF20990EC1B9` |
| [60_05.amc](https://mocap.cs.cmu.edu/subjects/60/60_05.amc) | `8C72308E50E2` |

The experimental code and documentation belong in source control. The local comparison, public asset binaries, optical captures, and archived QA data stay outside the checkpoint. Per-frame results, rendered stills, and reopen evidence remain in the study directory. Earlier work is recorded in the [cross-profile study](vta_cross_skeleton_retargeting_20261209.md), [regional solver study](vta_regional_spine_transfer_20261209.md), and [optical holdout study](vta_spine_constraints_and_optical_holdout_20261209.md).
