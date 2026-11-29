# StudioFree MoCap 1.0 commercial release readiness

Updated **2026-11-28**. The owner accepted the libquadmath relink verification
and accepted the uninstaller usability and legal-bundle changes subject to
final owner QA. Customer distribution awaits owner approvals, production
licensing, a verified signed candidate, final owner QA, and completion and
owner approval of the demonstration video.

## Evidence already in hand

- The November 27 [Azure-signed QA ZIP](research/studiofree_owner_laptop_qa_final_20261127.md)
  contains 35,751 manifest-listed files. The ZIP inventory, manifest and setup
  receipt agree. All 205 legal entries matched their recorded hashes. The
  399 extension entries match their packaged public corresponding source.
  Both OpenCV FFmpeg source sets match the pinned binary/source identities,
  including build material and the corrected OpenH264 headers. Preserve the
  source/relink route and all license, attribution and warranty notices in
  the final package. [Source lock](../tools/distribution_source_lock.json)
  [Distribution remediation](research/studiofree_distribution_remediation_20261115.md)
- The current payload contains 450 EXE, DLL and PYD files. Against the prior
  455-file audit, only the engine executable hash changed among retained
  paths. The five removed NVIDIA files remain absent, including `nvperf_host`,
  both alternate NVRTC files and both cuSOLVER Mg files. Existing focused GPU
  probes cover their removal. [Native inventory and rights audit](research/studiofree_distribution_compliance_20261115.md)
- No private core implementation was found in the release inventory or the
  nested public source archives. The `engine/` Python files are the neutral
  CC0 protocol. The compiled engine, public GPL Blender integration and body
  helpers, public maintenance scripts, and the required third-party source
  bundles retain their established roles. The shipped body helpers match the
  public extension copy. See the separately identified detector adapter below.

## Redistribution closeout

The [artifact-specific closeout](studiofree_redistribution_closeout.md) records
the newer vendor binary matches, license mapping, and approval checklist for
the five component groups.

The Windows x64 libquadmath relink and disposable analysis-runtime verification
passed on November 28, 2026. A rebuilt OpenBLAS DLL retained all 9,360 named
exports, matched the vendor DLL in the BLAS and LAPACK checks, and returned
identical two-frame results through the StudioFree SAM3 source worker. The
production-intended runtime retains the verified vendor DLL. Preserve the
pinned sources, rebuild instructions, and LGPL permissions in the final release.
[Exact relink results](studiofree_redistribution_closeout.md#modified-libquadmath-verification)

| Component or obligation | Release action |
| --- | --- |
| **NVIDIA CUDA 12.8/13.0 and cuDNN 9.7.1/9.19.0** | Record the exact retained DLL-to-version/grant mapping and apply the app-local distribution and customer pass-through conditions. The QA bundle includes the four agreements. The required `nvJitLink_120_0.dll` and `nvJitLink_130_0.dll` still need a written basis from NVIDIA or qualified counsel. Attachment A says `libnvJitLink.dll` while NVIDIA's Windows docs use `nvJitLink.dll`. [CUDA 12.8](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [Windows nvJitLink](https://docs.nvidia.com/cuda/archive/12.8.0/nvjitlink/index.html) · [cuDNN terms](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.19.0/reference/eula.html) |
| **Microsoft app-local VC runtimes** | The eight `vcruntime140*` 14.42.34438.0 copies and two wheel-renamed `msvcp140` 14.40.33810.0 copies match official Microsoft x64 REDIST media byte for byte. Owner records eligibility under the applicable Visual Studio terms and approves the app-local delivery and customer terms. [Exact media evidence](studiofree_redistribution_closeout.md#outstanding-mandatory-requirements) · [Microsoft distribution rules](https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files) |
| **Meta and model assets** | Keep the separate SAM3, SAM 3D Body and DINOv3 agreements from the bundle. Record the distributing entity's acquisition and acceptance evidence for the exact gated materials. Apply their redistribution, trade-control and use terms to the intended sales territories. Preserve MHR Apache-2.0, MoGe MIT and vendor wheel, wrapper and tokenizer notices. The audit found an express conditional grant for SAM and DINO materials. [SAM3](https://raw.githubusercontent.com/facebookresearch/sam3/main/LICENSE) · [SAM 3D Body](https://huggingface.co/facebook/sam-3d-body-dinov3/blob/main/LICENSE) · [DINOv3](https://raw.githubusercontent.com/facebookresearch/dinov3/main/LICENSE.md) |
| **Readable project-local detector adapter** | `analysis_source/src/sam_3d_pose_estimation/stream_detector.py` is intentionally staged as a pinned source input from the private vendor snapshot. It was a local, untracked adaptation in a Kinesia CC0 checkout and uses separately licensed Meta vendor code. Owner confirms authorship or permission to distribute the local adaptation and that its source-visible delivery is acceptable. Retain the applicable CC0 text and Meta notices. If confidentiality is required, settle that policy before selecting a release configuration. Provenance is recorded in the private repository's `vendor/kinesia_stream_detector/PROVENANCE.md`. |
| **Engine and remaining native dependency notices** | Preserve the exact CPython and numerical wheel notices, pinned OpenBLAS and libquadmath sources and verified replacement instructions, and the Intel license and notices from the byte-identical vendor NuGet redistributables. Verify the complete bundle and applicable GCC/LGPL terms for the candidate. [Artifact-specific native mapping](studiofree_redistribution_closeout.md#native-notice-mapping) |
| **Nuitka 4.3.5 embedded runtime** | The compiled build records 4.3.5. Its distribution carries AGPLv3 with a Runtime Library Exception that permits proprietary target output for eligible independent modules. Record the exact exception, compiler/runtime notices and build provenance in the final native-license review. The QA notice index has no dedicated Nuitka entry. Confirm the conditions for the actual candidate rather than relying on older Apache-era documentation. [Pinned release](https://pypi.org/project/Nuitka/4.3.5/) · [Runtime exception](https://github.com/Nuitka/Nuitka/blob/develop/LICENSE-RUNTIME.txt) |
| **Customer terms, territories and source delivery** | Owner approves the terms and supported markets. Preserve GPL rights for the public integration and LGPL rights and accessible matching source for both FFmpeg DLLs. Scope proprietary terms to the proprietary component and apply third-party conditions to their components. Resolve any material codec/patent question in the chosen markets with qualified advice. Keep exact license texts and component attribution. [FFmpeg compliance guidance](https://ffmpeg.org/legal.html) |
| **Commercial inventory approval** | After closing rights and notices, record explicit `redistribution: approved` dispositions for the five pinned components (`control`, `body`, `analysis`, `analysis_source`, `models`). Regenerate and verify the legal bundle against the production payload. Reconcile legacy references to optional or removed dependencies in the release-specific notice index while preserving applicable attribution. Keep the existing commercial release gates and the separation from the internal-only ZIP. |

Inno requests that commercial users purchase a license and describes purchase
as optional in its FAQ. The compiler is a build tool. Buying a license is an
owner preference under that FAQ. [Inno commercial licensing FAQ](https://jrsoftware.org/inno-setup/purchase)

The owner can close the acquisition, entitlement, authorship, terms and
component approval items with their records. Seek a scoped vendor answer or
qualified review for the retained binaries whose grant remains ambiguous and
for any material patent issue in the chosen sales markets. The earlier GPL
architecture review remains the basis for the public/private split.

## Production Gumroad handoff

1. Owner prepares the intended paid StudioFree product and adds a **License key**
   block on the content page. Check each paid version with separate content so
   that it delivers a key. Enable **Allow customers to choose number of seats
   per license purchased** if offering team seats. Copy the production product
   **ID** from the block and provide it as `-GumroadProductId` for the build.
   The verification API uses the product ID and customer key. It needs no
   seller API token. [Gumroad license-key configuration](https://gumroad.com/help/article/76-license-keys)
2. Finalize paid product terms, support contact, and the manual seat-recovery
   process. For a replaced workstation, support verifies the purchase and
   adjusts its **Uses** counter when warranted. Quantity one uses a person
   license. Team activations are capped by purchased quantity. The counter
   records activation events and does not track current devices. Routine
   validation and same-install activation do not consume another use.
   [Gumroad Sales dashboard](https://gumroad.com/help/article/268-customer-dashboard)
3. Use a non-development product version synchronized across both repos and
   the extension manifest, a non-test build ID, clean committed source, the
   approved component inventories, and the established Azure configuration.
   Build the engine with the production ID bound to its release identity.
   A disposable product ID and internal-only component inventories cannot
   satisfy the commercial release path. [Production build entry point](../build_release.ps1)
4. Validate the production product's key delivery and real activation on the
   signed candidate with the owner's authorized test purchase flow. Test key
   errors, retry, same-user persistence, and team-seat scenarios if offered.
   Confirm checkout, license delivery and download before broad release.
   [Gumroad creator test purchase](https://gumroad.com/help/article/62-testing-a-purchase)

The private licensing and release-identity suites passed **22 tests**. Earlier
creator test purchases proved the disposable product's response, and compiled
fixture tests covered gated operations, DPAPI storage, expiry and product
binding. Live production-product activation and final Blender UI acceptance
remain open. Revalidation is due after seven days, with up to 30 days of offline
grace from the last successful check and daily retry after transport failure.
Current-user DPAPI state is shared across compatible releases of the same
product. The customer UI reports missing runtime, invalid/revoked keys,
service unavailability, exhausted seats and revalidation states through
bounded messages. The license key entry is transient in Blender.

## Remaining release gates

1. Record Visual Studio redistribution entitlement, the two Meta gated-model
   acquisition records or dated attestations, approval and authority for
   readable detector adapter distribution, and the documented NVIDIA nvJitLink
   determination. Approve customer terms and intended territories, the support
   route, production Gumroad configuration and product ID, and the `control`,
   `body`, `analysis`, `analysis_source`, and `models` dispositions.
2. When owner QA resumes, verify the signed internal build's StudioFree runtime,
   licensing UI and a fresh real-clip workflow in Blender 5.3. Confirm the
   updated install and uninstall UX on a disposable project or test profile.
   [Previous owner QA handoff](research/studiofree_owner_laptop_qa_final_20261127.md)
3. Build one production candidate from matching non-development versions,
   clean public and private commits and approved inputs. Verify the final ZIP's
   hash, exact manifest and inventory, production identity, licensing and
   commercial gates, and absence of proprietary engine source. Verify the
   bundled notices, matching public and third-party source, pinned OpenBLAS and
   libquadmath archives and updated instructions, and the original vendor DLL.
   Verify both Azure signatures, expected publisher and profile, trust chain,
   and timestamps. The Azure route takes two signing operations per fresh build.
   [Signing runbook](studiofree_artifact_signing.md)
4. Verify production license delivery and activation, offline behavior, and
   final interactive customer-package QA on the signed candidate. Obtain owner
   acceptance of that candidate.
5. **Complete the StudioFree MoCap demonstration video and obtain explicit
   owner approval of the final cut before commercial publication.** Publication
   remains a separate owner decision.

Delete Scene, further installer optimization, automatic seat recovery,
additional engine signing, and an auto-updater can wait until after 1.0.
