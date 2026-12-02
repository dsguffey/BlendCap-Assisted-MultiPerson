# StudioFree MoCap 1.0 customer guide — release candidate draft

**Status:** Prepared for final release QA. StudioFree MoCap 1.0 is not yet a
commercially released or clean-machine validated product. The installer steps
below describe the intended signed customer package; use only a package from
the official seller channel when it becomes available.

## Before you install

- Windows x64 with **Blender 5.2.x or 5.3.x** is officially supported. Newer releases are
  allowed if required Blender features are available. Setup shows a notice
  for versions outside official testing.
  **Blender 5.0.x and 5.1.x** have experimental compatibility. Setup shows a
  warning for these versions and lets you continue. Basic setup, registration,
  runtime discovery, and blank scene creation passed with 5.0.1 and 5.1.2.
  Blender 4.5 LTS and older versions are unsupported.
- AI inference requires a CUDA-capable NVIDIA GPU and a compatible Windows
  driver. An RTX 5070 Ti with driver 616.92 ran the development checks. The
  minimum supported GPU, VRAM and driver combination is pending clean-machine
  release QA.
- The last full internal package was about **10.58 GB to download** and
  **15.60 GB extracted**. Plan for **60 GB free** for extraction, versioned
  releases and staging. Confirm the final download and disk requirements on
  the release's download page.
- Internet access is needed for initial license activation and later license
  revalidation. An already activated installation has a limited offline grace
  period; see [Licensing](#licensing-and-offline-use).

StudioFree's complete offline package includes its Python runtimes, AI models
and other application dependencies. Blender and the NVIDIA driver are separate
prerequisites; no additional Python or model download is intended.

## Video import

Use **H.264 or HEVC in MP4 or MOV** for typical camera and phone clips.
The shipped decoder was also tested with H.264 in MKV, Motion JPEG and
MPEG-4 Part 2 in AVI, and VP8 in WebM. A filename extension alone does not
identify the video codec. Videos with audio tracks can be imported when their
video codec and container are supported. StudioFree processes the video frames.

If a clip is unsupported, use a converter you already have to make an MP4
copy with **H.264 video, constant frame rate, and the intended orientation**.
Keep the original and import the converted copy as a new source. Variable
frame rate can cause seeks to land on different frames than sequential
decoding. Use constant frame rate for frame-sensitive review and tracking.
ProRes, VP9, AV1, VVC and legacy MPEG-2 video are outside the supplied decoder's
coverage. Real rotated phone footage and HEVC Main10 repeatability are pending
final owner verification.

## Install and first launch

1. Download the **complete ZIP** from the official seller channel and extract
   it fully. Keep the installer EXE beside its `payload` directory. Do not run
   it from inside the ZIP or move the EXE away from the payload.
2. Right-click the installer EXE and open **Properties → Digital Signatures**.
   Select the signature and click **Details**. Windows should report a valid
   signature and show the publisher named on the official download page. The
   previously verified Public Trust profile displayed **David Guffey**. Obtain a
   fresh official package if the signature is missing or invalid, or the
   publisher differs. Windows SmartScreen may still show a warning.
3. Close Blender and double-click the installer. Choose a detected Blender
   installation if prompted, or click **Browse** and select its `blender.exe`
   for a portable copy. Setup reports copying, authentication and maintenance
   progress. It authenticates the package before running its application code.
4. Launch Blender and open the **StudioFree MoCap** workspace/sidebar. Under
   **Resources → Licensing**, choose **Enter License Key** and enter the key
   from your purchase. A popup reports the result. **Check Status** displays
   the current state; **Retry Validation** requests an online check.

If installation stops, keep the ZIP and extracted payload together and use
the matching installer again after resolving the error. Do not disable package
verification or substitute files from another build. See
[Support and troubleshooting](studiofree_support.md).

## First project: footage to animation

1. In **MoCap Setup**, choose **Create MoCap Workspace**. Open **Scenes** and
   use **New Scene** or **Load Scene**. Save the `.blend` file, then choose a
   clip with **Video Source → Browse**. Create or load a scene first to enable
   Browse. A Blender `.blend` file and its adjacent
   `_vta` project companion belong together; keep both when moving a project.
2. In **Analyze**, choose **Whole Source** or **Frame Range** and analyze the
   footage. Analysis produces detected **Candidates**: observations of people
   at particular frames, not persistent person identities.
3. In **Character Management**, create or select **Characters**. A Character
   is the persistent identity you want to animate. Its management selection
   does not itself assign a Candidate or choose a generation target.
4. In **Character Assignment**, choose a target Character and Candidate, use
   **Mark for Assignment** across the desired frames, then **Assign Marked**.
   **Mark for Suppression** and **Suppress Marked** exclude mistaken detected
   observations from automatic continuation. Pending marks are temporary;
   applying them saves the review decision. For unclear footage, use the
   available Occluded / Not Visible / No Valid Candidate decisions as
   appropriate.
5. Use **Update Tracking** on selected Character rows when you want the system
   to reconsider the frames between explicit decisions. An assignment edit is
   authoritative immediately, while derived tracking does not necessarily
   change until you explicitly update it. Inspect ambiguous crossings rather
   than assuming continuity is correct.
6. In **Animation**, choose **Whole Source** or **Frame Range**. Select the
   Character rows to generate; coverage selects **frames**, row selection
   selects **Characters**. Choose **Generate Animation**, watch progress, and
   review the resulting editable Blender animation.
7. Save the Blender project and its `_vta` companion. Use **Export / Retarget**
   when the animation is ready for another tool or supported target rig.

People crossing, obscuring one another or leaving the frame may need manual
identity and animation corrections. Review decisions and native animation
edits remain separate: assigning a person does not automatically edit a
generated Blender Action.

## Refine animation and Depth

Inspect the generated motion in Blender. Remove inappropriate intermediate
keys when useful, use Blender interpolation to smooth transitions, and retain
intentional sparse edits. Regenerate a selected **Frame Range** only when the
source decisions or motion genuinely need recomputation. Difficult occlusions
may need direct manual correction.

**Generate Animation** fills a gap when the same Character has a trustworthy
reconstructed pose on both sides within the generated range. Leading and
trailing gaps and explicit visibility decisions stay in effect. **Freeze** and
**Interpolate** repairs take precedence in their assigned ranges. The Dope
Sheet still shows the original tracking and review evidence.

**Fixed Depth** is the default. Optional **Automatic Depth** is available in
advanced camera controls, but accurate moving-camera depth recovery is not a
1.0 promise. For manual camera-axis placement, select a generated Character
in **Object Mode**, choose the **VTA Depth** viewport tool and drag its handle.
With Auto Key on, the tool adds native Blender Object Location keys; with Auto
Key off, it changes location without adding a key. The Character's **Depth**
child row shows these native keys. Blender Undo/Redo, Graph Editor editing and
ordinary interpolation apply.

## Export and retarget

For **Export BVH**, select one generated Character armature in Object Mode and
use **Export / Retarget → Export BVH**. It exports the current evaluated
animation over the Blender Scene frame range, including current Depth and
cleanup edits. It does not export meshes, materials or an arbitrary control
rig. Keep a saved copy of your `.blend` before major edits.

For **Retarget Animation**, choose a source Character and a target armature in
Object Mode, select a compatible target profile and frame range, then run the
command. The bake creates a new Action and retains prior animation. The current
profile set includes Mixamo FK, stock generated Rigify FK, Unreal/Epic UE4 FK,
UE5 Manny/Quinn and Godot Humanoid skeleton profiles. Validation depth varies
by profile. Use a target whose skeleton matches the selected profile.

## Licensing and offline use

Open **Resources → Licensing**. **Enter License Key** activates online and
reports success or failure in a popup; the panel also shows status. **Check
Status** reads the current entitlement, while **Retry Validation** asks the
licensing service to check it again. If activation fails, verify the key,
network connection and purchase status, then retry. Do not include the key in
support messages or screenshots.

After successful activation, protected operations check for revalidation when
seven days have elapsed. If the service is temporarily unreachable, use can
continue for up to 30 days from the last successful check. A confirmed refund,
revocation, chargeback, unresolved dispute or ended entitlement can stop
protected work immediately. Reinstallation, compatible updates and repair
preserve the protected local entitlement for the same Windows user. A
different user or a lost entitlement may require activation again. A personal
license is for one person. For a multi-seat entitlement, a new activation
consumes a use against the purchased seat allowance. Checking status, routine
revalidation and retrying validation do not consume another use. Email
[studiofreesoftware@gmail.com](mailto:studiofreesoftware@gmail.com) about
recovering a seat for a replaced workstation. Check the purchase terms for
the final activation and seat conditions.

## Update, repair, rollback and uninstall

Version 1.0 uses **complete offline ZIP downloads** for updates. Close Blender,
extract the new package and run its signed installer. It installs a versioned
release beside the previous one, verifies it and switches the active version.
Compatible unchanged large files may be reused locally; the download is still
complete. There is no background auto-updater or binary-delta patch.

To **repair** missing or corrupted application files, rerun the installer for
the **currently active version** from its complete, verified package. Do not
mix an EXE and payload from different versions. A previously retained version
can be restored through the maintenance rollback operation after verification;
there is no documented in-Blender rollback button. If a customer needs
rollback, contact support for the correct package and procedure.

Uninstall through Windows Installed Apps and confirm when prompted. The
uninstaller shows verification and removal progress and reports the result.
It removes StudioFree-owned application files and attempts to remove the Blender
extension if Blender is still available. It **preserves** your `.blend` files, adjacent `_vta`
companions, exports, protected entitlement, logs and other user-owned content.
Keep backups of important projects before any major upgrade or uninstall.

## Limits and legal information

This release targets editable skeletal motion from single-camera footage.
Identity ambiguity and difficult occlusions can require human decisions and
manual animation cleanup. Facial motion capture, moving-camera automatic depth
recovery, arbitrary third-party rig retargeting, non-NVIDIA inference and
non-Windows configurations are outside the 1.0 validation scope. Use one of the
officially supported Blender versions for production projects.

Read the [EULA](studiofree_eula.md) and [Privacy Notice](studiofree_privacy_notice.md)
for license terms and what Gumroad receives during verification. The commercial
ZIP includes the customer documents under `payload/Customer-Documents`.
Third-party notices, matching source and replacement instructions are under
`payload/legal`. After installation, use the **StudioFree MoCap** Start menu
links to both folders. **Resources → Credits** provides acknowledgments.
