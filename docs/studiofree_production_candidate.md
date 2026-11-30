# StudioFree MoCap 1.0 production candidate runbook

This procedure is for one unpublished Windows x64 production candidate. The
[release gates](studiofree_commercial_readiness.md#remaining-release-gates) apply.
This review checked paths, tool metadata and pinned input identities. It did
not build or sign a candidate, renew Azure authentication or contact Gumroad.

## Inputs and decisions

| Input | Status |
| --- | --- |
| Source and version | Public and private development branches contain the accepted implementation. Both protocol version files and the Blender manifest still use `1.0.0-dev.m5`. Prepare, approve and commit the same final product version in all three places, keep the shared protocol files byte-identical, and choose a fresh build ID such as `1.0.0-rc1`. |
| Release components | The local internal spec at `.build/codec-reduction-20261129/reduced-components-internal.json` identifies the five exact prepared component roots. It remains internal-only. Obtain final owner authorization and create a separate commercial spec from the reviewed file sets with `redistribution: approved` for each group. Confirm that the two reduced FFmpeg DLLs match the source lock. Use the existing component roots when their file sets still match. |
| Legal source | Verified the two FFmpeg checkout commits, their archive SHA-256 values, both OpenCV source archive SHA-256 values, and all four OpenBLAS source pins against the tracked lock. Build recipes and replacement instructions are in `tools/reduced_ffmpeg` and the OpenBLAS relinking guide. The prior fixture verified the legal bundle. The exact new candidate must pass again. |
| Windows build tools | The local CPython 3.12.10, Nuitka 4.3.5 environment, Blender 5.2 executable and Inno Setup compiler are available. Retain the established MinGW/Nuitka cache and compilation report. The build requires PowerShell 7 for the private build's hashing APIs. Use an explicit build Python and a separate probe Python with OpenCV and NumPy capable of writing the test MJPEG fixtures. The prior internal analysis Python has the original writer-capable DLL. It is a build/test input only. |
| Signing | The private `.build/artifact-signing/production-signing.json` and its referenced SignTool, client DLL, metadata, CLI and session directory are present. The Public Trust profile was verified previously. Renew the private Azure CLI session through browser sign-in if needed. Confirm expected certificate subject and profile EKU against the final seller and publisher disclosures. Keep credentials and configuration out of Git and the package. |
| Commercial decisions | Owner supplies confirmed legal publisher and required contact details, lawful territories and codec decisions including paid client work, VP8 confirmation or an alternative basis, final five-group authorization, approved downstream terms and privacy operations, and the production Gumroad product ID with key delivery and seat policy confirmed. Record explicit approval of all four customer Markdown documents for this product version and commit the exact hashes. |

The installer currently declares `AppPublisher=Arcomade`. Reconcile that
metadata with the confirmed seller and legal publisher before constructing the
commercial candidate. The historical signing subject is **David Guffey**.
Confirm what the customer should see in each place before locking the guide.
The minimum NVIDIA GPU, VRAM and Windows driver combination is unverified.
Set customer requirements from the clean-machine acceptance results.
[Signing runbook](studiofree_artifact_signing.md) ·
[Customer document approval](studiofree_commercial_readiness.md#customer-documents-and-release-approval)

The supported production entry point stages with `--complete`. The runtime
builder requires the reduced DLL pins and omits the native Pillow AVIF module.
The approved component manifest, full stage, and final stage verification
check the codec inventory again. An original unrestricted FFmpeg DLL or an
added Pillow `_avif` module fails these checks. Supply the complete stage to
the ZIP packager. The standalone packager's legacy path for a manifest without
`compliance_required` still checks both FFmpeg hashes through the legal bundle,
but skips the extra-codec inventory check. Treat such a stage as ineligible
for release. A direct packaging route for that case needs an explicit codec
inventory check before it can be considered a supported production path.

## Build once the inputs are approved

1. Start in the public checkout with the matching private sibling checkout.
   Check both working trees and commit SHAs. Verify the synchronized final
   version, exact component spec, document approval and source pins before
   starting compilation. Reserve sufficient local disk for tool caches, the
   stage and the ZIP. Record tool versions and the selected Blender executable.
2. Start PowerShell 7. If prompted to renew Azure access, use the existing
   `.build/tools/azure-cli-login.ps1` browser flow. Use an approved product ID
   and spec path in place of the placeholders below.

   ```powershell
   $candidate = @{
       BuildId = '1.0.0-rc1'
       GumroadProductId = '<approved production product ID>'
       Components = '<path to approved commercial component spec>'
       FFmpeg4Source = '.build/ffmpeg4-source'
       FFmpeg5Source = '.build/ffmpeg5-source'
       OpenCV4Archive = '.build/opencv-4.11-source.tar.gz'
       OpenCV5Archive = '.build/opencv-5.0-source.tar.gz'
       OpenBLASSource = '.build/openblas-lgpl-source'
       Blender = 'C:/Design/Programs/Blender5.2/blender.exe'
       Python = '.build/control-python-probe-a/python.exe'
       NuitkaPython = '../Video-to-Animation/.build/nuitka-tooling/Scripts/python.exe'
       ProbePython = '.build/internal-validation/stage-e/payload/analysis/Scripts/python.exe'
       Iscc = '.build/tools/inno-portable/ISCC.exe'
       ArtifactSigningConfig = '.build/artifact-signing/production-signing.json'
   }
   .\build_release.ps1 @candidate
   ```

   The build runs source tests, compiles and probes the private engine, stages
   the pinned components and legal materials, verifies the payload, and signs
   the setup and embedded uninstaller through the shared installer. Expect two
   Azure signing operations on a fresh build. Preserve the signer logs and the
   verified output rather than recompiling just to check signatures.
3. Expect the ZIP in `.build/release-<build-id>/`. Retain the build report,
   compiled engine provenance, installer build info, distribution receipt and
   ZIP SHA-256. Complete the [automated candidate verification](studiofree_production_qa.md)
   on those exact bytes. Owner acceptance and explicit approval of the completed
   demonstration video are required before commercial publication.
