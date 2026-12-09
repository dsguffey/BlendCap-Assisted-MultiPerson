# Historical retargeting experiment sources

The archived scripts are snapshots of the original offline probes. Their object names and file conventions identify the fixtures used for the recorded studies. The [closeout](../vta_retargeting_research_closeout_20261209.md) links the findings and the current offline implementations.

## Native fitting and rest-aware transfer

The original scripts ran from the local `.build/ybot-yellow` kit. Keep the files in [native-attachment](native-attachment/) together in a disposable research kit and supply the archived fixture and output folders. Use the same pinned Blender and NumPy/SciPy environments as the original studies. The owner’s live Demo and QA projects are outside this workflow.

| Study step | Archived scripts and dependencies |
| --- | --- |
| Initial direct-Action fitting control | [Fit and bind probe](native-attachment/build_playback.py) and [playback verifier](native-attachment/validate_playback.py) expect the archived unpacked Y-Bot comparison source and write or read its working-copy output. |
| Rest-aware transfer | [Rest-aware baker](native-attachment/rest_aware_bake.py) takes separate input, output, and evidence paths. It uses the staged VTA demo scene in a disposable input. [Reopen verifier](native-attachment/reopen_rest_bake.py) and [full-skeleton verifier](native-attachment/verify_full_rest_bake.py) check the recorded native source, fallback Action and fitted mesh. |
| Joint directions and negative controls | [Spine measurement](native-attachment/measure_spine.py) extracts the disposable rig's motion arrays. [Spine alternatives](native-attachment/spine_experiments.py) reads `spine-study/motion.npz` and evaluates literal-tail alignment, the transverse anatomical axis and the unchanged native control. |
| Landmark fitting and skin verification | [Donor landmark extraction](native-attachment/extract_attachment_reference.py) records the original donor pivots and skin references. [Fit solver](native-attachment/fit_spine_attachment.py) uses those references and `spine-study/motion.npz` to produce the candidates and geometric controls. [Refit and bake](native-attachment/refit_and_bake.py) consumes the chosen candidate and reuses the sibling rest-aware and guide scripts. [Attachment verification](native-attachment/validate_attachment_qa.py) compares the separately saved variants, including skin behavior. |
| Synchronized comparison | [Guide and preview preparation](native-attachment/prepare_spine_qa.py) makes a disposable comparison copy using the archived media path. [Spine comparison reopen check](native-attachment/verify_spine_qa.py) checks the comparison against its saved baseline. |

These fixture scripts capture the original research. The summary here preserves the measured comparisons. Blender files, motion arrays, original Y-Bot assets and footage remain in the local archive.

## October Mixamo chord alternatives

The [October scripts](october-mixamo/) use the original directory layout under `checkpoints/dev-preview/vta_mixamo_spine_20261026`. In a disposable reproduction, place the scripts beside the preserved local `owner-before/QA.blend` snapshot and its archived inputs. The prototype resolves the adjacent engine source using the original checkout layout. The [inventory](october-mixamo/inventory.py) captures the saved baseline, the [prototype](october-mixamo/prototype.py) bakes baseline, middle-chord and torso-chord variants, and the [analysis](october-mixamo/measure.py) and [native verification](october-mixamo/native_verify.py) consume those recorded samples. This preserves the earlier negative control independently of the later spatial-sampling and regional studies.

## Validation summary

[validation-summary.json](validation-summary.json) contains aggregate recorded measurements, control outputs, source frame ranges, deformation and timing metrics, and the saved reopen receipts. It omits per-frame pose matrices, owner paths, credentials, project data, and external assets. The evidence sections retain the nomenclature and units from the corresponding reports.
