# StudioFree MoCap 1.0 commercial release readiness

Updated **2026-11-29**. The owner accepted the libquadmath relink verification
and accepted the uninstaller usability and legal-bundle changes subject to
final owner QA. The November 27 inventory received conditional owner
authorization. The owner conditionally approved the revised analysis and body
inventories. Final commercial authorization remains pending.
Customer distribution awaits satisfaction of the remaining
licensing conditions, production licensing, a verified signed candidate,
final owner QA, and completion and
owner approval of the demonstration video.

## Evidence already in hand

- The November 27 [Azure-signed QA ZIP](research/studiofree_owner_laptop_qa_final_20261127.md)
  contains 35,751 manifest-listed files. The ZIP inventory, manifest and setup
  receipt agree. All 205 legal entries matched their recorded hashes. The
  399 extension entries match their packaged public corresponding source.
  Its FFmpeg legal bundle covered the original upstream DLLs. The reduced
  DLLs now have their own source lock, build and replacement materials.
  Preserve the source/relink route and all license, attribution and warranty
  notices in the final package. [Source lock](../tools/distribution_source_lock.json)
  [Distribution remediation](research/studiofree_distribution_remediation_20261115.md)
- The November 27 payload contains 450 EXE, DLL and PYD files. Against the prior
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
| **NVIDIA CUDA and cuDNN** | Exact official archive matches and CUDA terms support the owner’s good-faith interpretation for both nvJitLink DLLs. The owner accepts the filename uncertainty and authorizes retaining the exact unmodified files. Keep the existing agreements and app-local and customer pass-through conditions. [Exact evidence and decision](studiofree_redistribution_closeout.md#genuine-legal-uncertainties) |
| **Microsoft app-local VC runtimes** | Community 2026 individual-developer eligibility and exact REDIST matches establish a no-additional-purchase route for all ten copies. Preserve the unmodified binaries and require the applicable protective customer terms. [Exact media and eligibility evidence](studiofree_redistribution_closeout.md#outstanding-mandatory-requirements) |
| **Meta and model assets** | September 13 authenticated acquisition evidence and November 29 owner attestation are recorded for the pinned gated weights. Keep the separate SAM 3, SAM 3D Body and DINOv3 agreements and apply their redistribution, trade-control and use conditions. Preserve MHR, MoGe, wheel, wrapper and tokenizer notices. [Pinned model evidence](studiofree_redistribution_closeout.md#models-and-adapter) |
| **Readable project-local detector adapter** | The owner approved the pinned adapter in readable form on November 29, subject to applicable redistribution rights. Preserve Kinesia CC0 and separate Meta terms. The private engine stays compiled with engine-level licensing. [Provenance and decision](studiofree_redistribution_closeout.md#models-and-adapter) |
| **Engine and remaining native dependency notices** | Preserve the exact CPython and numerical wheel notices, pinned OpenBLAS and libquadmath sources and verified replacement instructions, and the Intel license and notices from the byte-identical vendor NuGet redistributables. Verify the complete bundle and applicable GCC/LGPL terms for the candidate. [Artifact-specific native mapping](studiofree_redistribution_closeout.md#native-notice-mapping) |
| **Nuitka 4.3.5 embedded runtime** | The updated legal builder pins the exact compiler/runtime notices and Runtime Library Exception. Verify the eligible compiled output and notices on the production candidate. [Pinned release](https://pypi.org/project/Nuitka/4.3.5/) · [Pinned runtime exception](https://github.com/Nuitka/Nuitka/blob/4.3.5/LICENSE-RUNTIME.txt) |
| **Customer terms, territories and source delivery** | Owner approves the terms and supported markets. Preserve GPL rights for the public integration and LGPL rights and accessible matching source for both FFmpeg DLLs. Scope proprietary terms to the proprietary component and apply third-party conditions to their components. Resolve any material codec/patent question in the chosen markets with qualified advice. Keep exact license texts and component attribution. [FFmpeg compliance guidance](https://ffmpeg.org/legal.html) |
| **Commercial inventory approval** | All five groups have conditional authorization, including the revised analysis and body groups. Production packaging is blocked until mandatory conditions are met and the commercial spec records `redistribution: approved` for each. Independently verify the signed candidate and legal bundle. [Five-group disposition](studiofree_redistribution_closeout.md#commercial-approval-checklist) |

Inno requests that commercial users purchase a license and describes purchase
as optional in its FAQ. The compiler is a build tool. Buying a license is an
owner preference under that FAQ. [Inno commercial licensing FAQ](https://jrsoftware.org/inno-setup/purchase)

The owner accepted the residual NVIDIA filename uncertainty on the documented
basis. The earlier GPL architecture review remains the basis for the
public/private split. Customer terms, territories, Gumroad configuration and
support settings are being coordinated separately and remain pending here.

## Codec licensing closeout

The [revised inventory approval record and patent closeout](studiofree_redistribution_closeout.md#revised-inventory-approval-record)
detail the exact inputs for owner approval, current codec agreements, sales
territories, and the customer EULA and downstream delivery checklist.

The production-intended preparation pins the two video-only OpenCV FFmpeg
plugins and rejects the unrestricted wheel DLLs. Both alternative decoding
investigations are complete and deferred. The [roadmap](current_status.md#video-decoding-feasibility)
records the VFR frame-index findings.

The reduced builds omit all audio decoders and encoders and the VVC,
VC-1, MPEG-2, ProRes, VP9 and AV1 video decoders. The runtime builder omits
Pillow's optional AVIF native extension to keep its AV1 implementation out
of both runtimes. Local container parsing and audio-track metadata remain.
The registered video decoders are H.263, H.264, HEVC, MJPEG, MJPEGB,
MPEG-4 Part 2, raw video and VP8. The demuxers retain local MP4/MOV,
Matroska/WebM and AVI handling, plus the enabled elementary video inputs.
Removing the AAC implementation removes
the principal identified basis for the AAC software charge. Patent questions
for H.264 and HEVC remain, including software classification, zero-royalty
tiers or credits, overlapping portfolios, and territory. Check applicable
claims for the other retained decoders and container functionality.
[Via AVC](https://www.via-la.com/licensing-programs/avc-h-264/)
· [Access Advance HEVC](https://accessadvance.com/topic-what-do-we-license/)

The analysis and body inventories have conditional owner authorization.
Record the final commercial disposition before packaging. Keep the corresponding-source archives, exact
[build and replacement instructions](../tools/reduced_ffmpeg/REBUILD.md),
and LGPL terms with the final package. Verify rotated phone footage and
Main10 repeatability on the owner laptop.

Focused checks on the two Windows runtimes confirmed FFmpeg loading,
decoding of both owner H.264 clips and supported footage with audio tracks,
an actionable unsupported-video error, and the absence of FFmpeg video
encoding and Pillow AVIF. The 597-frame H.264 clip took 1.27 s with the
upstream analysis DLL and 1.26 s with the reduced DLL. Body took 1.06 s and
1.07 s, respectively, in three-run median sequential timings. The legal-only
probe verified 222 entries using a ZIP fixture of the current extension source
and unchanged engine inputs. Verify the final built extension and exact legal
materials on the production candidate.

A targeted signature scan of the 448 native files in the revised inventories
and reference engine found no other copies of the scanned external codecs.
This check complements the exact file inventory and FFmpeg decoder registry
review. Repeat it if any native dependency changes.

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

Use the [production candidate runbook](studiofree_production_candidate.md)
and [automated candidate verification](studiofree_production_qa.md). Verify the
[provisional release notes](studiofree_release_notes_1_0.md) against the signed
candidate before approval.

| Responsibility | Remaining gate |
| --- | --- |
| External dependencies | North Carolina assumed business name confirmation, AVC and VCL responses, HEVC Advance agreement terms, and VP8 enrollment confirmation. Establish applicable patent coverage and paid professional use. Azure browser authentication may need renewal at build time. |
| Owner | Confirm the legal publisher, required business and privacy obligations, lawful sales territories and final downstream terms. Approve all five exact commercial component dispositions. Approve the final EULA, Privacy Notice, customer guide, and support guide for the product version. Configure production Gumroad and supply the product ID, paid key delivery and activation and seat terms. Accept the exact signed candidate and explicitly approve the completed demonstration video. |
| Codex | After approvals and build authorization, reconcile installer `AppPublisher` and customer disclosures, synchronize non-development versions, record the approved document hashes, and prepare the final component spec. Generate one signed production candidate through the complete stage, verify both signatures and the exact artifacts, and deliver the automated evidence. |
| Project manager | Plan interactive owner QA and coordinate the demonstration video. Keep the canonical owner project and companion data out of test runs. |

Commercial publication requires all gates and a separate owner decision.

Delete Scene, further installer optimization, automatic seat recovery,
additional engine signing, and an auto-updater can wait until after 1.0.

## Customer documents and release approval

The customer terms and data disclosures live in the provisional [EULA](studiofree_eula.md)
and [Privacy Notice](studiofree_privacy_notice.md). Maintain these Markdown
files alongside the [customer guide](studiofree_customer_guide.md) and
[support guide](studiofree_support.md). The official business contact is
[studiofreesoftware@gmail.com](mailto:studiofreesoftware@gmail.com). The owner
approved the commercial policy and retention periods. Final wording and
commercial publication still require approval.

### Owner policy decisions recorded

- Worldwide sales wherever legally permitted, subject to confirmed rights and
  applicable trade controls.
- Perpetual use of the purchased major version for personal and commercial use,
  with individual and business multi-seat licenses. Released minor updates and
  fixes for that major version are included. Future major versions may require
  a separate purchase. No mandatory subscription.
- An unconditional 14-day money-back guarantee, subject to statutory and
  purchase-platform requirements. Reasonable support without guaranteed
  response times at the official support address.
- The provisional Privacy Notice's publisher-side retention periods are
  approved. Final privacy wording and implementation still require review.
- Conditional approval of the revised analysis and body inventories is tied to
  the exact verified file-set SHA-256 values. Commercial packaging awaits final
  authorization. [Inventory approval record](studiofree_redistribution_closeout.md#revised-inventory-approval-record)

### Submitted external requests

- The North Carolina assumed business name filing was submitted. Record its
  confirmation and final legal publisher name and required contact details.
  Reconcile the approved identity with the installer publisher metadata,
  signing identity disclosures, checkout, EULA, and Privacy Notice.
- H.264 and VCL Advance inquiries were submitted, the HEVC Advance agreement
  was requested, and VP8 enrollment was submitted. Record replies and VP8
  confirmation. Establish patent coverage and permitted paid professional use
  before relying on either in sale or support materials.

### Final customer and seller requirements

- Finalize component-specific Microsoft, Meta, NVIDIA, Intel and other
  downstream conditions and customer/distributor acceptance. Preserve GPL and
  LGPL permissions. Confirm sales territories in light of patent and trade
  controls. [Downstream checklist](studiofree_redistribution_closeout.md#customer-eula-and-downstream-delivery-checklist)
- Confirm exact individual and business activation rules, seat recovery, and
  checkout disclosures. Test Gumroad production purchase and key delivery,
  refund behavior, revalidation and offline operation on the signed candidate.
- Confirm the privacy controller identity, applicable legal bases, providers'
  roles and international-transfer safeguards, and the requests process.
  Implement and verify the approved retention periods for support email,
  attachments, billing records and backups where applicable. Document how to
  communicate material notice changes. These are publisher practices distinct
  from local application storage and Gumroad's independent records.

**Mandatory for each commercial distribution.** Include the current
owner-approved EULA, Privacy Notice, customer installation and usage guide,
and support guide in `payload/Customer-Documents`. Include the complete
third-party notices and licenses, exact corresponding source and applicable
library replacement and relinking instructions in `payload/legal`. The
commercial installer provides Start menu links to both installed folders.
Verify the extracted ZIP and the installed links in final interactive QA.
If an HTML, PDF or storefront edition is needed, generate it from the approved
Markdown in the same release and verify its content and links. Maintain the
Markdown as the editable source.

After explicit owner approval, commit `docs/studiofree_customer_documents_approval.json`
with `product_version`, `approved_by`, and a `sha256` object mapping the four
Markdown basenames to SHA-256 of their exact UTF-8 bytes. Keep approval evidence
in the release record. The commercial stage rejects a missing approval,
a draft, a different version or a hash mismatch. It copies the verified
source bytes into the authenticated payload. Commercial ZIP verification
compares the staged documents with the approved source again. Any edit or
release version change requires renewed approval and pins. Internal QA can
proceed under its existing isolated rules. No commercial approval record
exists for the provisional drafts.
