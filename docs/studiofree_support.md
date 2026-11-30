# StudioFree MoCap support and troubleshooting — release candidate draft

Start with the [customer guide](studiofree_customer_guide.md). For support,
email [studiofreesoftware@gmail.com](mailto:studiofreesoftware@gmail.com).
The download channel still awaits commercial approval.

| Symptom | First check |
| --- | --- |
| Installer cannot find Blender or rejects its version | Use Blender 5.2.x or 5.3.x for official support. Blender 5.0.x and 5.1.x show an experimental warning. Newer versions are permitted after a required-feature check and show a compatibility notice. Blender 4.5 LTS and older releases are unsupported. Close Blender and choose a discovered installation, or use **Browse** to select the portable copy's `blender.exe`. |
| Blender reports a Vulkan startup error | Check whether Blender offers an OpenGL fallback and whether Blender itself opens before trying StudioFree. Include the Blender version, graphics backend, NVIDIA GPU and driver in the report. Graphics compatibility and CUDA inference are separate checks. |
| A video opens in Blender but StudioFree cannot analyze it | Check its video codec as well as the file extension. Convert a copy to constant-frame-rate H.264 MP4 with the intended orientation, then import it as a new source. An audio track does not prevent import when the video codec and container are supported. |
| Seeking lands on unexpected frames | Variable-frame-rate footage can behave differently when seeking than when played sequentially. Convert a copy to constant-frame-rate H.264 MP4 and import it as a separate source before reviewing. |
| Windows shows an unexpected publisher or signature error | Check **Properties → Digital Signatures → Details** on the installer EXE. Obtain a fresh official package if Windows reports an invalid signature or the publisher fails to match the official download page. |
| Installer reports missing or changed package files | Extract the entire official ZIP again. Keep the EXE and `payload` together. Do not bypass verification or combine versions. |
| Installation appears slow | Check the named setup stage. If it fails or appears stalled, record the stage and approximate time spent there. Include the relevant setup and maintenance log entries. |
| Install was interrupted or files are damaged | Keep Blender closed; rerun the matching complete installer to repair the active version. Check free disk space first. |
| Activation required or key rejected | Confirm the purchase and copy the key from the matching receipt. Use **Resources → Licensing → Enter License Key** while online. Contact support if the service reports a refund, dispute or ended entitlement. |
| Licensing service unavailable | Use **Resources → Licensing → Check Status**. When the connection is back, use **Retry Validation**. The [offline grace policy](studiofree_customer_guide.md#licensing-and-offline-use) applies to previously validated entitlements. |
| Team seat limit reached | Contact seller support and identify the purchase without sharing the key. Support can verify the purchase and help recover a seat for a replaced workstation. |
| Video or review is unavailable | Confirm the movie still exists and the `.blend` has its matching `_vta` folder. Use **MoCap Setup → Scenes → Load Scene** to load the intended scene. |
| Analysis fails or is slow | Check the selected footage range, available disk space, NVIDIA driver/GPU compatibility and the error shown in StudioFree. Large clips and several people can take longer. Avoid running another analysis over an active job. |
| A Character follows the wrong person | Review the crossing frames, apply explicit Candidate assignments or suppression, then **Update Tracking** for the selected Character. Tracking is derived and may remain unchanged until updated. |
| Generated motion has an unwanted transition | Inspect native Blender keys, remove unsuitable intermediate keys, adjust interpolation and preserve useful anchors. Regenerate a limited range only when needed. Occlusion can require manual edits. |
| Export or retarget is disabled/refused | Use Object Mode, select an eligible generated Character for **Export BVH**, or choose a supported target profile for **Retarget Animation**. Check the selected frame range and the profile's required skeleton. |
| Update or rollback fails | Keep the complete matching package and previous release available. Do not edit installed files. Use the verified installer to repair, or contact support for rollback procedure. |
| Uninstall seems stalled or reports failure | Use Windows Installed Apps with Blender closed. Allow verification and cleanup to finish. If it fails, include the named stage and the relevant setup or maintenance log excerpt. Keep your `.blend` and `_vta` files together. |

In **Resources → Logs and Support**, choose **Open Logs Folder**. A failed
operation may also show **Go to Log** beside its details. For installation or
repair failures, look for the newest `Setup Log *.txt` in `%TEMP%` and for
`%LOCALAPPDATA%\VTA\logs\maintenance.jsonl` if maintenance started. Other
operation logs are in the project companion's analysis and reconstruction
areas. Share only the relevant error excerpt or a sanitized log, after
checking it for personal paths and other sensitive information. Do not
routinely upload source videos, entire `_vta` directories, license keys or
customer projects.

## Issue-report template

- StudioFree version and displayed deployment/build ID:
- Blender version:
- Windows version:
- NVIDIA GPU and driver version:
- Operation and steps to reproduce:
- Expected result:
- Actual result and exact visible error:
- Does it recur with the same project or a disposable new project?
- Optional relevant, sanitized log excerpt:

Email [studiofreesoftware@gmail.com](mailto:studiofreesoftware@gmail.com).
Check screenshots for private footage, paths and license information before
sharing. The [Privacy Notice](studiofree_privacy_notice.md) describes support
data and retention.
