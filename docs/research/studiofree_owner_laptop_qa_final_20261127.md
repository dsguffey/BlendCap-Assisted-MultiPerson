# StudioFree MoCap final owner QA package

**INTERNAL QA ONLY.** This package is for the owner's Windows x64 installation
test. It contains the installer progress and Scenes changes and the tested
experimental Blender version policy.

| Artifact | Value |
| --- | --- |
| ZIP | `.build/internal-validation/owner-qa-final/StudioFreeMoCap-1.0.0-dev.m5-FINAL-OWNER-AZURE-INTERNAL-QA-ONLY.zip` |
| ZIP size | 10,579,568,353 bytes |
| ZIP SHA-256 | `5e8cad257417e111ea740a706a26195e1e9296788bf3a2265a8f8b7f97558363` |
| Setup EXE | `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-QA-ONLY.exe` |
| Setup SHA-256 | `43187c506a45c669644feb499608853670abeb04ae324400258b8fc4e4c54da0` |
| Bound payload manifest SHA-256 | `2a6634c4eb83ac53d20ebbaeaddc88f6684cb73871d765c8775c6c88c3fdb814` |

## Owner QA

1. Close Blender. Use a clean Windows account or uninstall the previous
   **StudioFree MoCap INTERNAL QA ONLY** build through **Settings → Apps →
   Installed apps**. The refreshed package reuses the private build ID, so the
   installer treats a same-ID reinstall as repair and requires its original
   manifest. The normal uninstaller preserves projects and licensing data.
2. In File Explorer, right-click the ZIP and choose **Extract All** to a folder
   on a local drive. Allow about 60 GB free for extraction and installation, and
   keep the entire `payload` folder beside setup.
3. Double-click setup, confirm or browse to the desired Blender executable, and
   finish installation. Use 5.3 for the main pass. Selecting 5.0 or 5.1 should
   show an experimental notice and allow installation to continue. Watch for
   copy progress, verified-file counts during authentication, and named stages
   through Blender integration.
4. Open Blender normally. In a disposable project, create the MoCap workspace
   and open **MoCap Setup → Scenes**. Before creating or loading a MoCap scene,
   confirm that the filename control and **Browse** are visible and disabled.
   Hover over Browse for **“Create or load a scene before adding a video clip.”**
5. Choose **New Scene** and save a disposable `.blend` in its own folder. Use
   **Video Source → Browse** to choose a test clip. Confirm the filename appears,
   save again, then reopen the disposable project and use **Load Scene** to check
   that the expected clip is still associated. The canonical owner QA files are outside
   this test. No PowerShell, environment variables, or license key are needed.
6. Save the latest **Setup Log** from `%TEMP%` and
   `%LOCALAPPDATA%\VTA-InternalTest\logs\maintenance.jsonl` for the timed run.

## Compatibility evidence

| Series | Status and checks |
| --- | --- |
| 5.2.x and 5.3.x | Officially supported. The final extension passed the checks below on 5.2.0 and 5.3.0. The owner confirmed Windows installation with Blender 5.3 selected. Operation inside StudioFree on the laptop is pending. |
| 5.0.x and 5.1.x | Experimental. Blender 5.0.1 and 5.1.2 passed the same checks. The bundled workspace logs a warning about a newer Sequencer region on these versions. |
| 4.5 LTS and other series | Unsupported. With 4.5.17, New Scene failed because `WorkSpace.sequencer_scene` is absent. The final package refuses 4.5.17 before installation. |

Official Windows Blender Python modules ran the install and enable command on
the final extension in disposable profiles. The tests verified saved
preferences, add-on registration, the Setup panel callback, managed runtime
resolution and compiled-engine status, blank MoCap scene creation, and a
save/reopen of synthetic pose-bone keys written by the StudioFree adapter.
The panel test used a layout recorder and an explicit workspace context.
Tooltip rendering, wizard behavior, interactive source selection, and real
animation generation on the laptop remain owner QA.

## Delete Scene disposition

The command was deferred. Existing safeguards reject dead Scene pointers,
list only surviving scenes, clear missing remembered targets, and reset review
presentation on file open. Native removal in a disposable two-scene project
preserved the shared object, mesh, action, clip, export, and sidecar canaries.
It selected a surviving scene and refused to delete the last scene. Save and
reopen preserved the shared data and cleared StudioFree's stale presentation.
The surviving scene's Sequencer strip lost its reference to the removed scene.
StudioFree's existing reconciliation on file open or explicit Load can also
prune a missing owner's orphaned Character and receipt. Preserving those records
for a deliberate deletion would require separate retention behavior across reopen.

## Signing and provenance

The previous [5.2–5.3 Azure-signed QA build](studiofree_owner_laptop_qa_blender53_20261127.md)
provided the verified base and the same compiled engine, runtimes, and models.
The archive verification matched the carried-forward component entries and
compressed data. Two Azure operations signed setup and the uninstaller as
David Guffey using the Microsoft Public Trust profile. SignTool verified both
chains and timestamps. The commercial publisher gate rejected the internal QA
executable. This package was prepared locally for owner QA.
