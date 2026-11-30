# StudioFree MoCap 1.0 release notes

**Provisional.** These notes describe the production-intended implementation.
The signed candidate, final customer requirements and interactive acceptance
remain pending. Verify this wording against the exact candidate before release.

## What is included

- Local single-camera body motion capture inside Blender. Analyze a selected
  frame range or a whole clip, review detected people, assign Characters,
  correct tracking, and generate editable Blender animation.
- Save and reopen projects with their `_vta` companions. Edit native Blender
  keys, use manual Depth placement, and export evaluated Character animation
  to BVH. Retargeting is available for supported skeleton profiles, with
  different validation coverage by profile.
- A complete offline Windows x64 installer with bundled runtimes and models,
  Blender discovery, named installation and uninstall stages, and repair using
  the matching installer. Activate online. Motion-capture processing stays on
  the computer and can continue during the applicable offline licensing grace.
- The reduced decoder was checked with H.264 and HEVC in MP4 or MOV, H.264
  in MKV, Motion JPEG and MPEG-4 Part 2 in AVI, and VP8 in WebM. Supported
  videos can include audio tracks. StudioFree uses the video frames.

## Customer prerequisites and version support

- Windows x64, an eligible Blender installation, and a compatible NVIDIA GPU
  and Windows driver. See the customer guide for the tested hardware example
  and space planning. The minimum GPU, VRAM and driver combination awaits
  clean-machine verification.
- Internet access for first activation and later license verification.

- Blender **5.2.x and 5.3.x** are the officially tested series. **5.0.x and
  5.1.x** are experimental. Newer versions are permitted with a notice when
  required APIs are present. Blender 4.5 LTS and older versions are unsupported.

## Known limits
- Variable-frame-rate footage can seek to unintended frames. For accurate
  review, convert a copy to constant-frame-rate H.264 MP4 with the intended
  orientation. AV1, VP9, VVC, ProRes and MPEG-2 video are outside the supplied
  decoder's coverage. Real rotated phone footage and HEVC Main10 repeatability
  remain final owner checks.
- Occlusions, crossings and difficult movements can require manual identity
  and animation corrections. Arbitrary rig retargeting and automatic depth
  recovery for moving cameras are outside the validated release scope.

See the [customer guide](studiofree_customer_guide.md) and
[support guide](studiofree_support.md). Contact
[studiofreesoftware@gmail.com](mailto:studiofreesoftware@gmail.com).
