# StudioFree MoCap Blender 5.2 and 5.3 owner QA

**INTERNAL QA ONLY.** Use a Windows x64 laptop and a clean Windows user profile
for this first pass. Blender 5.3 is the priority. Close Blender before setup.

| Item | Value |
| --- | --- |
| ZIP | `.build/internal-validation/owner-qa-blender53/StudioFreeMoCap-1.0.0-dev.m5-BLENDER-5.2-5.3-AZURE-INTERNAL-QA-ONLY.zip` |
| ZIP size | 10,579,566,100 bytes |
| ZIP SHA-256 | `ad83b57831ddf77b81f0ffd0dcba052dad30065043cd070fcf577723c84abdb7` |
| Setup EXE | `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-QA-ONLY.exe` |
| Setup SHA-256 | `cf1df03a89be10c641a1f7d1daa32e9a7d32fd066c32d90a7434497768a44e18` |
| Manifest SHA-256 bound to setup | `993c7fb612f7a857bd67716c553a6a55a009296c591a38d1ce107497dd83ab6e` |
| Verified publisher | David Guffey, Microsoft Azure Artifact Signing Public Trust |

## Install and open Blender

1. In File Explorer, right-click the ZIP and choose **Extract All** to a folder
   on the laptop's local drive. Allow about 50 GB of free space beyond the ZIP
   if extraction and installation use the same drive. Keep `payload` next to setup.
2. Double-click `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-QA-ONLY.exe`. The wizard
   reads **StudioFree MoCap INTERNAL QA ONLY**. On **Select Blender**, confirm
   the 5.3 install, choose it from the detected list, or use **Browse** to
   select its `blender.exe`. Finish setup.
3. Open that Blender normally. Confirm StudioFree opens and that **StudioFree
   MoCap → Resources → Licensing** shows **Activation required** on a clean
   profile. Open the MoCap workspace, save a disposable scene, and reopen it.
   The bundled extension is named **StudioFree MoCap INTERNAL TEST ONLY**.
4. Keep the logs from the installation. If setup stops, also keep the exact
   error text. For the graphics check, record the initial backend and whether
   workspace drawing and preview work. To try the other backend, use **Edit →
   Preferences → System → Display Graphics**, select it, and restart Blender.
   Repeat the workspace and preview check.

No shell, environment variable, or license key is needed for these checks.

## Performance evidence

In File Explorer, open `%TEMP%` and save the latest `Setup Log` for this run.
The `StudioFree timing` entries measure `blender-preflight`, `payload-copy`,
`authentication`, and `maintenance` separately. The `StudioFree sidecar copy`
entry identifies both paths. Save
`%LOCALAPPDATA%\VTA-InternalTest\logs\maintenance.jsonl` too if it exists.
It measures the incoming verification, release copy or repair, staged
verification, engine check, Blender repository and extension integration, and
runtime configuration. If a stage started and the wizard was closed or
interrupted, the last available entry still identifies where it stopped.
Record ZIP extraction time separately if it was slow.

| Stage | Development-machine result |
| --- | ---: |
| Payload copy, filesystem proxy | 46.4 s |
| Signed sidecar authentication | 70.4 s |
| Maintenance, fresh disposable install with a Blender repository stand-in | 374.2 s |
| Of maintenance, staged file verification | 206.3 s |
| Of maintenance, release copy | 116.0 s |
| Of maintenance, incoming verification | 51.4 s |

The original laptop spent approximately 117 minutes before Python maintenance.
Its maintenance log then covers about 6 minutes 39 seconds and ends at the
Blender 5.3 version rejection. That run has no setup-side timing breakdown.
The development copy and authentication measurements total 1 minute 57 seconds.
Staged verification was the largest measured development stage. The obsolete
second incoming scan was removed. An equivalent development run would be
estimated at 9 minutes 2 seconds with the extra scan, versus 8 minutes 11
seconds across the measured copy proxy, authentication and maintenance stages.
Staged verification and the manifest equality check still run. Use ten minutes
from **Install** to **Finish** after extraction on a local SSD as the initial
1.0 target. The laptop cause and an actual before-and-after comparison remain
open until the next timed run.

## Compatibility and verification

| Blender | Evidence and status |
| --- | --- |
| 5.3.x | Shared picker and maintenance accept the series. The official 5.3.0 Windows executable has matching version metadata. Its standalone extension tool installed and removed the existing package. The application CLI retains the expected repository selection and enable commands. Real enablement, normal launch, and a scene round trip are pending. |
| 5.2.x | Existing support remains in the shared installer and maintenance. The current extension passed the same standalone checks on 5.2.0. Real 5.2 application and workspace checks passed in prior QA. The new picker and signed build still need owner regression coverage. |
| 5.1, 5.0, 4.5 | Their standalone tools reject the existing manifest minimum of 5.2. The shipped MoCap workspace uses the 5.2 file format. Widening support calls for checks of workspace append, animation and save/reopen on each older version. |

The 5.3 API review covered extension registration, runtime configuration and
engine discovery, Action slots and channel bags, the overlay drawing calls,
and the bundled workspace and sidecar reads and writes. The selected extension
repository and installed runtime are resolved through the existing APIs and
managed paths. The checks found no 5.3-specific adapter change to make before
testing registration, workspace load, and animation in the application.
[Blender 5.3 Python API changes](https://developer.blender.org/docs/release_notes/5.3/python_api/)
[Blender 5.3 Action API](https://docs.blender.org/api/5.3/bpy.types.Action.html)

On x64 Windows, Blender 5.3 defaults to Vulkan. The owner reported a Vulkan
initialization warning followed by OpenGL fallback. The failed installer
recorded a version rejection. The StudioFree overlay uses Blender's public
`gpu` and `blf` interfaces, so OpenGL is a practical owner QA path. Vulkan
requires a GPU and driver that expose Blender's required Vulkan features.
The Blender viewport backend is separate from StudioFree's packaged NVIDIA/CUDA
inference requirements. Actual viewport behavior on both backends is pending.
[Blender 5.3 graphics release notes](https://developer.blender.org/docs/release_notes/5.3/eevee/)
[Blender system preferences](https://docs.blender.org/manual/en/5.3/editors/preferences/system.html)
[Blender Vulkan device requirements](https://developer.blender.org/docs/features/gpu/vulkan/device_management/)

The [November 25 internal QA ZIP](studiofree_owner_laptop_qa_azure_20261125.md)
provided the verified base. The new setup, maintenance helper, corresponding
source and affected metadata are the only replacements. The model, runtime,
and Blender extension bytes were reused. Archive verification matched the
carried-forward compressed contents and unchanged component manifest entries.
The final uninstaller and setup took two Azure signing operations. SignTool
verified the publisher and Microsoft trust chain on both, including timestamps
at 6:00:20 p.m. and 6:00:24 p.m. Eastern on November 27, respectively. Two
earlier signatures were superseded after correcting the machine-wide search
path in per-user setup mode. The commercial publisher gate rejected the final
QA setup. It keeps the internal manifest, test licensing, and `VTA-InternalTest`
paths. The installer and maintenance changes are shared with production.

The focused source suite ran 56 tests with 4 environment-related skips. The
final archive passed a disposable install, repair, and uninstall probe with the
bundled control runtime, compiled engine, and a Blender repository stand-in.
The probe verified automatic runtime discovery and test entitlement isolation.
The Blender app itself was left for owner QA. The separate laptop run is ready.
The compatibility and performance milestone remains open.
