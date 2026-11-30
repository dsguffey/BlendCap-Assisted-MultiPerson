# StudioFree MoCap 1.0 redistribution closeout

Updated **2026-11-29**. This record covers the exact inventories matched to the November 27 [signed QA ZIP](research/studiofree_owner_laptop_qa_final_20261127.md). The owner conditionally authorized all five groups on November 29. The technical evidence and accepted residual uncertainty are recorded below. Final licensing conditions and candidate verification still apply.

## Confirmed redistribution basis

### Intel OpenMP

Both DLLs in each `torch/lib` directory are byte-identical to members of Intel-published **Windows x64 NuGet redistributables** and also to members of the Intel PyPI wheels. The NuGet packages carry the **Intel Simplified Software License, October 2022**. It expressly permits redistribution of the unmodified binary software under its conditions. Use that documented route for these four identities and keep the matching per-package materials. The Intel PyPI wheels carry the separate Developer Tools EULA, which defines redistribution by reference to a designation file. The exact-match NuGet route supplies its own express grant. [Intel body NuGet package](https://www.nuget.org/packages/intelopenmp.redist.win/2025.1.1.9) · [Intel analysis NuGet package](https://www.nuget.org/packages/intelopenmp.redist.win/2025.3.2.833)

| QA group and version resource | Intel NuGet / PyPI version | `libiomp5md.dll` SHA-256 | `libiompstubs5md.dll` SHA-256 |
| --- | --- | --- | --- |
| `body`, `20250108` | `2025.1.1.9` / `2025.1.1` | `15e6f874a53cb54a8e266099c8da92484c6f50301d117f9a5443846e9ece90b5` | `92be85f03b359588d69d68b090880551c222e4a3837b1d2dedede767c3b6be2f` |
| `analysis`, `20250910` | `2025.3.2.833` / `2025.3.2` | `eb14cf741b10a6ca176acded284bff7b069e421f49927e28fef9685c6f62abf3` | `3707fae5baa5c77da4a355d9977cf132251310db89923bf944b1da6dec702922` |

The NuGet `license.txt` hash is `6c00ae54b2a610ea009e0f5c5d3aa79023eb694c7fb72857654c53c6e99d7c97` in both packages. Archive that text and each package's `share/doc/compiler/licensing/openmp/third-party-programs.txt` in the final legal bundle. Preserve copyright and terms, ship the DLLs unmodified, avoid implying endorsement, and keep Intel's binary-specific restrictions scoped to these binaries.

### Models and adapter

| Shipped material | Pin, existing acquisition evidence and license |
| --- | --- |
| SAM 3 `models/sam3.pt` | [Meta `facebook/sam3` at `3c879f39826c281e95690f02c7821c4de09afae7`](https://huggingface.co/facebook/sam3/tree/3c879f39826c281e95690f02c7821c4de09afae7). Evaluated local Kinesia model is byte-pinned at `9999e2341ceef5e136daa386eecb55cb414446a00ac2b55eb2dfd2f7c3cf8c9e`. The November 19, 2025 SAM agreement applicable to this source/weight route is carried at `analysis_source/vendor/sam3-main/LICENSE`. |
| SAM 3D Body `model.ckpt` and `model_config.yaml` | [Meta `facebook/sam-3d-body-dinov3` at `11aaa346c7204874a1cbafe3d39a979080b2c55a`](https://huggingface.co/facebook/sam-3d-body-dinov3/tree/11aaa346c7204874a1cbafe3d39a979080b2c55a). Evaluated Blender asset and installer checkpoint are pinned at `b5a2f9d305dd02626b967aa2e86021fba07065df66ce7a7e00ffb9664f150abf`. The separate, longer November 19, 2025 agreement with the patent paragraph is carried as `Third-Party-Notices/blendcap-zip/licenses/SAM_LICENSE.txt`. Preserve the Fast-SAM-3D-Body MIT notice for its wrapper changes. |
| DINOv3 | The checkpoint above contains the backbone. The body payload also contains the byte-pinned architecture files under `body/models/dinov3_hub/facebookresearch_dinov3_main/`, with the August 19, 2025 DINOv3 agreement. Prior provenance distinguishes evaluated upstream source from the exact vendored snapshot. The release tree contains no separate DINOv3 weight download. [DINOv3 license](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md) · [Exact asset pins](../tools/portable_assets_lock.json) |
| MHR `assets/mhr_model.pt` | `352e271a6c42729c68554ceaea0c955e866970160c31e35506d782dc0f7377bc` matches the independent official [Meta MHR v1.0.1 `assets.zip` member](https://github.com/facebookresearch/MHR/releases/tag/v1.0.1) in the previous byte audit. Record that Apache-2.0 route for MHR, retain its full notice and preserve the separate Body and DINO terms for their materials. |
| MoGe normal model | [Ruicheng `moge-2-vits-normal` at `26b477f41595707c5db6770294c0d1721e8ed4ed`](https://huggingface.co/Ruicheng/moge-2-vits-normal/tree/26b477f41595707c5db6770294c0d1721e8ed4ed). `79a16621928c2bf0ed04659218c55c01075e950507f40bb3332fb4c873d3e1dc`. The ungated model card declares MIT. Preserve that declaration and the MoGe MIT and bundled DINOv2 Apache notices. |

The SAM and DINO agreements expressly permit distribution under their respective terms, including for covered weights and derivatives. Include the exact agreements and notices, and preserve privacy, trade-control, end-use and applicable research attribution conditions.

The September 13 Kinesia Evaluation installation manifest, recorded at 21:18:22 UTC (SHA-256 `cc1f127643cc4fe9240874e863c3b4b385d72c9abe15a2a464a261858c8ad52e`), records authenticated checkpoint access and verifies both shipped weight hashes. Local Hugging Face download metadata ties SAM 3 to its pin and records **2026-09-13 19:09:14 UTC**. It ties SAM 3D Body to its pin and records **2026-09-13 18:59:59 UTC** for the checkpoint and **18:57:11 UTC** for its config. The October 29 private packaging provenance corroborates the pinned revisions. These timestamps document local acquisition. No separate gate-acceptance receipt or exact acceptance time was recovered from the inspected records. On **2026-11-29** the owner attested that he personally completed all registrations and accepted the applicable terms for the gated models. MHR uses its independent Apache route and no separate DINOv3 checkpoint ships. [Hugging Face gated-model documentation](https://huggingface.co/docs/hub/models-gated)

The 12,440-byte `analysis_source/src/sam_3d_pose_estimation/stream_detector.py` is a September 13 local evaluation addition to Kinesia commit `4cbc2b611480e5fb7faae7a1ab6f7725965ec3f7`. Its `217b24598208a9afd6442a93412e72d4e30f32173e0faf38f30e0c831d59ab56` hash matches the patch output, private vendor snapshot and QA payload. The reused Kinesia logic is CC0 and the PyTorch branch calls the separately licensed SAM 3 interface. The local patch and development action record support StudioFree provenance for the local contribution. On **2026-11-29** the owner approved readable distribution of that exact adapter subject to the applicable rights and notices. No additional third-party restriction specific to the adapter was found in the existing evidence. Preserve the CC0 text and separate Meta terms. The compiled private engine and engine-level licensing remain in place. Private evidence is in `vendor/kinesia_stream_detector/PROVENANCE.md`.

### Native notice mapping

| Exact family and origin | Final legal materials |
| --- | --- |
| CPython 3.12.10 in `control`, `body`, `analysis` and compiled `engine` | Keep the PSF and historical licenses. The engine report maps copied runtime DLLs and modules to the CPython installation. Map `_bz2.pyd` to bzip2 1.0.8, `_lzma.pyd` to XZ 5.2.5, `_ctypes.pyd` to libffi 3.4.4, `_ssl.pyd`/`_hashlib.pyd` to OpenSSL 3.0.16, and `_sqlite3.pyd`/`sqlite3.dll` in the standalone Python trees to SQLite 3.49.1. Preserve the bundled CPython notices and add the full version-specific missing notices to the final index, in particular OpenSSL Apache-2.0/NOTICE and XZ applicable notices. [CPython Windows dependency pins](https://github.com/python/cpython/blob/v3.12.10/PCbuild/get_externals.bat) · [Python license](https://docs.python.org/3.12/license.html) · [OpenSSL license](https://openssl-library.org/source/license/) · [libffi license](https://github.com/libffi/libffi/blob/v3.4.4/LICENSE) |
| `engine/vta_engine.exe` compiled with Nuitka **4.3.5** | The QA build record and the completed standalone build report identify the ordinary compiler and MinGW route. The shipped engine contains compiled independent modules and does not carry the compiler package. The tagged Runtime Library Exception v1.0 grants redistribution of qualifying combined target output under terms of choice. Record the exact AGPLv3/exception and applicable runtime notices with the final engine materials. Preserve independent licenses for copied DLLs. Confirm the same compiler provenance and file-level coverage for the production build. [Pinned runtime exception](https://raw.githubusercontent.com/Nuitka/Nuitka/4.3.5/LICENSE-RUNTIME.txt) · [Exact compiler release](https://pypi.org/project/Nuitka/4.3.5/) |
| Four OpenBLAS-family DLLs | `analysis/Lib/site-packages/numpy.libs` maps to NumPy **1.26.4** (OpenBLAS `0.3.23-293-gc2f4bdbb`, GCC `10.3.0` with the R-project toolchain, confirmed in the DLL). Body NumPy `numpy.libs` maps to **2.4.3**, body SciPy `scipy.libs` to **1.17.1**, and `engine/numpy.libs` to engine NumPy **2.3.4** per the build report. The SciPy release's Windows recipe pins `scipy-openblas32==0.3.30.0.8`. Preserve exact BSD/OpenBLAS/LAPACK and GCC runtime notices from each wheel. Index the engine's NumPy 2.3.4 notice from its build tooling. The 1.26.4 wheel notice expressly maps statically linked LGPL `libquadmath` to the Windows DLL pattern, and the DLL contains `quadmath_snprintf` and other quadmath symbols. The three newer binaries have no such strings, and NumPy 2.4.3 documents Windows exclusion. [SciPy build dependency](https://raw.githubusercontent.com/scipy/scipy/v1.17.1/requirements/openblas.txt) · [NumPy 2.4.3 wheel license notes](https://raw.githubusercontent.com/numpy/numpy/v2.4.3/pyproject.toml) |
| Torch, torchvision and wheel-local native libraries | `body` Torch **2.7.1+cu128** / torchvision **0.22.1+cu128**, `analysis` Torch **2.11.0+cu130** / torchvision **0.26.0+cu130**. PyTorch and its compiled helpers map to the exact wheel LICENSE/NOTICE. This includes body FBGEMM and its AsmJit dependency notices. `uv.dll` maps to libuv MIT and its bundled attributions, and `zlibwapi.dll` to the zlib license. Preserve the libuv wheel attributions and add an explicit zlib entry for both copies. Intel and NVIDIA DLLs have their own terms. [PyTorch source licenses](https://github.com/pytorch/pytorch/blob/v2.7.1/LICENSE) · [libuv license](https://github.com/libuv/libuv/blob/v1.x/LICENSE) · [zlib license](https://zlib.net/zlib_license.html) |
| OpenCV cv2.pyd and reduced FFmpeg DLLs | Keep wheel notices, exact FFmpeg and OpenCV source, local build scripts and the replacement route. No audio codecs or VVC are linked. The container parsers still recognize audio tracks. Retained H.264 and HEVC need a scoped patent determination. [Rebuild and replacement](../tools/reduced_ffmpeg/REBUILD.md) |
| Pillow 12.2.0 and 12.3.0 | The upstream wheels enable AVIF through an optional native module linked with AV1 code. Both modules are excluded from release preparation and removed from the wheel RECORDs. The original wheel notices are preserved. Both OpenCV bindings report AVIF disabled. |

## Outstanding mandatory requirements

**Microsoft VC++**. All three shipped identities match Microsoft's x64 REDIST media byte for byte. This covers all ten copies in the payload. [2022 REDIST list](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution) · [2026 REDIST list](https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution)

| Shipped versions | Microsoft media comparison | Exact DLL SHA-256 |
| --- | --- | --- |
| `vcruntime140.dll` and `vcruntime140_1.dll` **14.42.34438.0** | Downloaded the `Microsoft.VC.14.42.17.12.CRT.Redist.X64.base.vsix` identified by the Visual Studio 2022 17.12 LTSC catalog and matched its catalog hash. Both files match under `Contents/VC/Redist/MSVC/14.42.34433/x64/Microsoft.VC143.CRT/`. [Microsoft VSIX](https://download.visualstudio.microsoft.com/download/pr/53b2bf3d-716a-455a-bcc0-39cfb7447fe0/49d70db282f1c74d456206501120134f021c2bc3aaabb41577fe18dea35d1454/Microsoft.VC.14.42.17.12.CRT.Redist.X64.base.vsix) | `052ad6a20d375957e82aa6a3c441ea548d89be0981516ca7eb306e063d5027f4` and `6a99bc0128e0c7d6cbbf615fcc26909565e17d4ca3451b97f8987f9c6acbc6c8` |
| Wheel-renamed `msvcp140` **14.40.33810.0** | Extracted the x64 REDIST bundle without running its installer. The AMD64 minimum-runtime MSI File table names member `msvcp140.dll_amd64`, version `14.40.33810.0`. The extracted member matches both Body and engine NumPy copies and passes Windows Authenticode validation. [Microsoft REDIST media](https://download.visualstudio.microsoft.com/download/pr/1754ea58-11a6-44ab-a262-696e194ce543/3642E3F95D50CC193E4B5A0B0FFBF7FE2C08801517758B4C8AEB7105A091208A/VC_redist.x64.exe) | `a4c2229bdc2a2a630acdc095b4d86008e5c3e3bc7773174354f3da4f5beb9cde` |

The wheel basename is an alias for the same unmodified signed object code. The exact-match evidence supports retaining all ten app-local copies under the Community REDIST route. Preserve the byte-identical files and the wheel filename.

`vswhere` confirmed a complete **Visual Studio Community 2026 18.11.3** installation on November 29, with product ID `Microsoft.VisualStudio.Product.Community` and installation version `18.11.12328.437`. The owner confirmed he is an individual developer preparing his own paid application. The Community 2026 individual-license and Distributable Code provisions supply a documented no-additional-purchase route for the unmodified release object code covered by Microsoft REDIST. StudioFree adds significant application functionality. End users and distributors must agree to terms that protect Microsoft Distributable Code at least as much as the Community license. The trademark and indemnity provisions also apply. Scope those terms to preserve GPL/LGPL rights. Customer terms remain pending. The separate Microsoft download is a fallback if this route becomes unavailable. [Community 2026 EULA](https://visualstudio.microsoft.com/license-terms/vs2026-ga-community/) · [Microsoft app-local redistribution](https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files)

Preserve the Intel notices and verify the build-specific legal bundle. Keep the CUDA/cuDNN binaries app-local and as object code within an application with material additional functionality. Preserve provider terms, applicable IP/privacy restrictions, and compliance reporting and enforcement terms. CUDA separately lists cuBLAS, cuFFT/cuFFTW, cuRAND, cuSOLVER, cuSPARSE, NVRTC and builtins, CUPTI, nvToolsExt and nvJPEG in Attachment A, including applicable versioned variants. Both cuDNN DLL families map to the packaged agreements for **9.7.1.26** and **9.19.0.56** respectively. [CUDA 12.8](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [cuDNN 9.7.1](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.7.1/reference/eula.html) · [cuDNN 9.19.0](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.19.0/reference/eula.html)

The legal builder requires the exact OpenBLAS DLL and four source archives. The legal-only probe verified those archives and notices alongside the existing FFmpeg and GPL materials. The modified-library relink and disposable-runtime checks passed. Preserve the four archives, updated rebuild guide, notices and LGPL modification and replacement rights in the final package and customer terms. [Rebuild and replacement procedure](studiofree_openblas_relink.md) · [LGPL 2.1](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html)

### Modified libquadmath verification

On November 28, 2026, the four source archives from the prepared legal tree
matched the source lock. The portable Rtools 4.0.0.20220206 archive supplied
UCRT64 GCC and GFortran 10.3.0, GNU Make 4.3, Bash 5.1.8, and the GNU linker
and archiver. The build used the pinned Windows x64 ILP64 OpenBLAS recipe with
`DYNAMIC_ARCH=1` and the `64_` symbol suffix. The guide records the explicit
linker setting and shortened source path needed by the older Windows tools.
[Rtools release](https://github.com/r-windows/rtools-installer/releases/tag/2022-02-06)

- The only probe source modification added a diagnostic marker and a volatile
  read in `quadmath_snprintf`. The rebuilt static archive SHA-256 is
  `69dd566f9be850da5c1c41b2ae019430a30a2c53cce23fa2d3b80114d44dd689`.
  A standalone linked test printed `1.25000` for `1.25Q` with `%.5Qf`.
  The marker was present in both the archive and the rebuilt OpenBLAS DLL.
- The rebuilt DLL is 38,169,308 bytes with SHA-256
  `9bb19b9baf86b6ab88daa28fa10d6ab4266495e05206ff0d9c165ca853c6d1a7`.
  Its 9,360 named exports and 14 imported DLL names match the original.
  All OpenBLAS imports of NumPy's three affected extensions were available.
  The upstream dynamic Fortran `test64_.f90` returned `OK`.
- A 2.698 GiB disposable copy of the analysis runtime loaded the rebuilt DLL
  under the NumPy wheel filename, confirmed through the Windows module handle
  and resolved DLL path. NumPy 1.26.4 produced the same measured errors and
  residuals before and after replacement.

  | Check | Peak error or residual in both runs |
  | --- | ---: |
  | BLAS 96×64 by 64×80 matrix multiply against an independent contraction | `1.0658141036401503e-14` |
  | LAPACK 64×64 solve with three right-hand sides | `1.9984014443252818e-15` |
  | LAPACK reconstruction from SVD of a 96×64 matrix | `8.43769498715119e-15` |

- The StudioFree source candidate worker decoded two frames with OpenCV 4.11.0
  and ran the staged SAM3 checkpoint offline on an RTX 5070 Ti. Each frame
  returned one candidate. The complete frame results, including boxes and
  scores, were exactly equal before and after replacement. Clip SHA-256
  `b9e0ed20aaecaf09db097b589c2caa45b17866659de92d227632ed5d2397179c`.
  The clip used a public sample image and a shifted copy.
  [Sample image](https://github.com/scikit-image/scikit-image/blob/v0.22.0/skimage/data/astronaut.png)

The vendor DLL in the production-intended stage still hashes to
`57b87772bf676b5c2d718c79dddc9f039d79ec3319fee1398cc305adff7b69e5`.
This verifies the Windows x64 replacement route with the supplied source and
recipes plus the separately obtained portable toolchain. The diagnostic DLL
stays in the disposable probe. The test covered the actual analysis runtime
and source worker on one machine. Licensed compiled-engine operation, Blender
interaction and the eventual production package are separate release checks.

## Genuine legal uncertainties

| Required runtime DLL | Immediate origin and exact vendor match | SHA-256 |
| --- | --- | --- |
| `body/.../torch/lib/nvJitLink_120_0.dll` | Torch 2.7.1+cu128, vendor product **12.8.61**. Exact member `bin/nvJitLink_120_0.dll` of the Windows x64 archive in [NVIDIA CUDA 12.8.0's redistribution manifest](https://developer.download.nvidia.com/compute/cuda/redist/redistrib_12.8.0.json). | `4bc81414f0c91119061aa1207d329ceb7f94959a647f865a3c44e23fb27c7907` |
| `analysis/.../torch/lib/nvJitLink_130_0.dll` | Torch 2.11.0+cu130, vendor product **13.0.39**. Exact member `bin/x64/nvJitLink_130_0.dll` of the Windows x64 archive in [NVIDIA CUDA 13.0.0's redistribution manifest](https://developer.download.nvidia.com/compute/cuda/redist/redistrib_13.0.0.json). | `b6c247de22ee23ef60d0148bd3a3343164891cd9f2e9946bf23fc459d12c5222` |

The corresponding `cusparse64_12.dll` imports each DLL. SDK EULA §§1.1.1–1.1.2 and Supplement §§2.2 and 2.6 allow listed object code with application conditions. Attachment A identifies the Windows NVIDIA JIT Linking Library and version-name variants, but spells its DLL `libnvJitLink.dll`. The exact official Windows archive members, NVIDIA Windows guide and CUDA Python loader use the spelling without `lib`. On **2026-11-29**, the owner accepted the good-faith interpretation that these are the listed library variants, accepted the residual filename uncertainty, and authorized retaining both exact unmodified DLLs subject to the other license conditions. This is the owner’s interpretation. No NVIDIA confirmation or definitive legal determination is on record. [CUDA 12.8 EULA](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0 EULA](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [NVIDIA Windows guide](https://docs.nvidia.com/cuda/nvjitlink/index.html) · [NVIDIA CUDA Python loader names](https://nvidia.github.io/cuda-python/coverage/z_b173e2ae1fca2bc7_descriptor_catalog_py.html)

Finalize scoped customer terms and lawful sales territories. Address any material codec obligations in the selected markets. The earlier GPL architecture decision and FFmpeg corresponding-source work still apply.

## Commercial approval checklist

On **2026-11-29** the owner conditionally approved the following exact five
inventories. Every path, byte size, and SHA-256 in the local
`.build/internal-validation/internal-components-spec.json` matched the
November 27 QA ZIP's `payload/package.json` for these groups, with no extra or
missing paths. The local spec SHA-256 is
`6612cd3a8455f11d1be2d4e34b55f41ffd9e15dff91dba13c2fae0f4541d2256`.
Each digest below hashes the file rows sorted by relative path and serialized
as UTF-8 JSON with sorted keys and compact separators (`(',', ':')`). These
identities exclude machine-local roots and the disposition field.

| Pinned group | Exact file-set SHA-256, count and bytes | Satisfied basis and open mandatory conditions | Owner disposition |
| --- | --- | --- | --- |
| `control` | `555d9941def2e786a1f2462185750b73fddc2b69c16b9ce671b428372683bc19` · 841 · 37,248,766 | Pinned CPython and native notices, tested runtime and exact Microsoft REDIST matches. Final protective terms and notice verification remain. | Conditionally approved |
| `body` | `b9f965ba4e9397a652568c172d0930cea7790775427d8717c2538bf78860aa33` · 18,393 · 8,921,071,573 | Torch and Intel basis, exact model provenance, Microsoft matches and FFmpeg source. Final terms must preserve CUDA/cuDNN and model conditions, notices and source rights. The owner accepts the nvJitLink naming uncertainty. Apply applicable codec requirements for the selected markets. | Superseded for production preparation. Reduced inventory approval pending |
| `analysis` | `c80d2ee1ab3832e1bc683c85808517cf233a273119cc8e84e5347635b593fa55` · 16,155 · 2,897,098,624 | Torch, Intel and Microsoft bases, matched FFmpeg source and verified OpenBLAS/libquadmath relink. Final terms and bundle must preserve vendor conditions and LGPL rights and materials. The same nvJitLink uncertainty is accepted. Apply applicable codec requirements for the selected markets. | Superseded for production preparation. Reduced inventory approval pending |
| `analysis_source` | `999cfdef97d6d2eb530fd9722d7b15c14926b20d7aa7159be51cd28311aa8b46` · 97 · 3,487,454 | Kinesia CC0 provenance, local adaptation approval, pinned Meta source and separate SAM terms. Preserve the applicable texts, attribution and downstream conditions. | Conditionally approved, including readable adapter |
| `models` | `2b4af161021a4945d501a611d8c1fc4c65f8c0778751ce3f2ee2c42400aea8d4` · 1 · 3,450,062,241 | Exact SAM 3 weight, acquisition evidence and attestation. Verify same-agreement distribution, required notices, use restrictions and lawful territories. | Conditionally approved |

The two production-intended replacements below were compared with the November
27 file sets. In each role, the FFmpeg DLL and OpenCV RECORD changed and the
optional Pillow AVIF module and its RECORD entry were removed. The other three
group inventories match the previously reviewed file sets.

| Revised group | Exact file-set SHA-256 | Files | Bytes | Owner disposition |
| --- | --- | ---: | ---: | --- |
| `analysis` | `76f8f3d67cc957e8a10a41a748e615fde936f05f2a7f5af2cef2c146c0fc101a` | 16,154 | 2,873,990,255 | Conditionally approved |
| `body` | `4fbee29d8cc28c1f93ff2f385e83cfb4fa2cfa9a88d07e3e8d21c7a1eb4d9a56` | 18,392 | 8,897,745,338 | Conditionally approved |

The separate compiled engine uses the same Microsoft route and its exact
Nuitka and NumPy notices. The production inventory gate remains blocked while
final commercial authorization, customer terms, territories and applicable codec
obligations are pending.
Once those obligations are satisfied, use an exact-hash commercial inventory
with `redistribution: approved` for each group. The internal manifest stays
`internal-test-only`. Verify the actual signed candidate separately, including
all current notices, matching sources and the unchanged vendor OpenBLAS DLL.

### Revised inventory approval record

The owner conditionally approved the two revised file-set digests above. On
2026-11-29 the local `reduced-components-internal.json` spec had SHA-256
`536b1838688d81ae080fe071d81a574ac1454d4fe4d4a20b254ed05638d3acdc`.
The changed files were checked against their actual bytes and the removed
AVIF modules were confirmed absent. Each role has three changed files
(the FFmpeg DLL and the two wheel RECORDs), one removed module and zero
new paths. The other three file sets match the reviewed reference. Record
the two digests, approving owner, date and conditions in the final approval
record. Commercial dispositions stay pending until the obligations below are closed.

## Reduced codec patent closeout

The shipped Windows OpenCV plugins use FFmpeg n4.4.5 and n7.1. Both register
H.264, HEVC, H.263, MJPEG, MJPEGB, MPEG-4 Part 2, VP8 and raw video decoders.
They keep local MP4/MOV, Matroska/WebM and AVI container parsing and selected
elementary inputs. They have no audio decoder or encoder, no FFmpeg video
encoder, and no AV1, VP9, VVC, MPEG-2, VC-1 or ProRes decoder. The Pillow AVIF
modules are omitted. Container parsing and reading an audio stream's metadata
do not implement AAC decoding. No AAC codec agreement is identified for the
reduced build. StudioFree sells an offline desktop analyzer and does not
supply a video streaming service. The published software product schedules
are the relevant starting point. LGPL and other copyright permissions do not
supply third-party patent rights. No applicable upstream patent grant was
established for these H.264 or HEVC implementations. [FFmpeg legal guidance](https://ffmpeg.org/legal.html)

| Program | Before first commercial distribution | After launch under the agreement |
| --- | --- | --- |
| Via LA AVC/H.264 Patent Portfolio License | Obtain the current PC software agreement or document another valid basis for the applicable claims. Confirm the selling entity, whether the paired runtime DLLs and reinstall/update deliveries count as one unit per copy, any fixed fees and the below-threshold report or election. Confirm whether use in paid client work fits the downstream grant, which expressly refers to personal and internal business use. | Published PC software schedule gives one entity per affiliated group the first 100,000 units per year at $0, then $0.20 per unit through five million and $0.10 beyond. No fixed entry or minimum annual charge is listed for this category. Reporting cadence and any zero-report election need the current agreement. [Via AVC agreement request, fees and patent list](https://www.via-la.com/licensing-programs/avc-h-264/) |
| VCL Advance HEVC portfolio, formerly Via LA HEVC/VVC | Request the HEVC-only agreement and confirm the scope of its portfolio, relevant unit count, any fixed charges and reporting below the allowance. Record applicable separate or overlapping rights. | Current published schedule gives one entity per affiliated group the first 100,000 units per year at $0, then $0.30 in Region 1 and $0.20 in Region 2. No fixed entry or minimum annual charge is listed in the public schedule. Use the agreement for submissions, due dates and any zero-unit reporting. [VCL Advance](https://accessadvance.com/licensing-programs/vcl-advance/) · [Current VCL schedule](https://www.via-la.com/licensing-programs/hevc-vvc/) |
| Access Advance HEVC Advance Platform Patent Portfolio License | Request the exemplar, confirm separately sold desktop software, one-copy counting, digital country of manufacture, quarterly credit eligibility, reports, marking and payment dates. Confirm professional customer use and any past reportable distributions. The FAQ states there is no initial payment to join. Trademark agreement and logo use are optional for the lower rate. Patent marking is required under the program. | From July 1, 2026, published R1/R2 software rates are $1.111/$0.555 per paid copy in compliance without the logo, $1.00/$0.50 with it, and $1.333/$0.667 standard. The published in-compliance credit is $6,250 per quarter with no carryover. Confirm its application to this SKU. The credit may cover a quarter's bill, while reporting, marking and recordkeeping still apply. Submit quarterly reports and pay amounts due. [Agreement request and marking](https://accessadvance.com/licensing-programs/hevc-advance/) · [Current rate and credit schedules](https://accessadvance.com/wp-content/uploads/2025/07/HEVC-Advance-Program-Overview-July-2026.pdf) · [FAQ](https://accessadvance.com/faq/) |

At 100, 1,000 or 10,000 cumulative sales, the advertised Via AVC and VCL
unit royalties would be $0 if the units qualify and the annual allowance
is available. At those same volumes, Access Advance alone would accrue gross
Region 1 royalties of $111.10, $1,111 or $11,110 at the compliant no-logo
rate. A confirmed unused quarterly credit would cover 100 or 1,000 copies
even in one quarter. At 10,000 Region 1 copies, one quarter would leave
$4,860 due while four equal quarters would leave $0, assuming full credit
eligibility and no other credit use. These are scenarios, not a fee quote.
Allowances and credits affect payment. Obtain or document rights before
the first sale or commercial distribution, including any offer covered by
applicable law or terms. Keep sales and other potentially reportable delivery
records by copy, date and destination from launch. Confirm refunds, trials,
updates and reinstalls in the agreement. Access has a duplicate-royalty
adjustment process that requires an election/amendment and supporting data.
Common administration does not establish common portfolio coverage. Velos
still asserts its own HEVC patent rights. No public small-publisher rate or
separate fee was established for its claims or other residual licensors.
[Duplicate royalty policy](https://accessadvance.com/duplicate-royalty-policy/) ·
[Velos filing at the USPTO](https://ptacts.uspto.gov/ptacts/public-informations/petitions/1524981/download-documents?artifactId=uDvvz09rOrBXdyEq4bMHtI8O0QPUjYnA5EIHIcAiB1f9ygbWjt5PXpA)

- **VP8.** Both builds use FFmpeg's native VP8 decoder, so do not rely on
  Google's implementation-specific WebM patent grant. Google publishes an
  implementation-independent, worldwide royalty-free reciprocal VP8
  cross-license covering VP8 decoding and software sales for the covered
  claims. Review reciprocity and covered entities before electing to join.
  Record either the registration or the documented alternative basis. No
  volume-based royalty was identified under that cross-license. [WebM grant](https://www.webmproject.org/license/additional/) · [VP8 agreement and enrollment](https://www.webmproject.org/cross-license/vp8/agreement/)
- **MPEG-4 Part 2 and H.263.** MPEG-4 Visual is separate from AVC. Via's 2025
  Visual list showed two remaining Brazilian entries. Via's November 2026
  attachment marks those exact patents expired on January 26 and July 19,
  2026, respectively. Those listed rights give no basis for a prospective
  Visual royalty or excluding Brazil. Separate unlisted claims remain outside
  that finding. The ITU records H.263 declarations without verifying
  enforceability. No current small-publisher pool
  schedule was established for H.263, MJPEG/MJPEGB, raw video or the retained
  container parsers. Include these in the scoped review without budgeting a
  speculative fee. [Via MPEG-4 Visual patent list](https://www.via-la.com/wp-content/uploads/Final-April-1-2025-MPEG-4-Visual-Attachment-1.pdf) · [Via November 2026 dates for the two matching patent numbers](https://www.via-la.com/wp-content/uploads/2026/11/Final-November-1-2026-AVC-Attachment-1.pdf) · [ITU H.263 declarations](https://www.itu.int/ITU-T/recommendations/related_ps.aspx?id_prod=4242)
- **Image codecs outside FFmpeg.** Both OpenCV bindings retain JPEG, WebP
  and JPEG 2000 image functionality. The pinned notices already include IJG
  attribution and libwebp/OpenJPEG terms. Preserve these notices and the NVIDIA
  nvJPEG terms. Google publishes an implementation-specific grant for the
  libwebp code and the JPEG committee documents royalty-free commitments for
  JPEG 2000 Part 1. No additional product fee was identified for those image
  libraries in this review. [libwebp grant](https://chromium.googlesource.com/webm/libwebp/+/refs/heads/main/PATENTS) · [JPEG committee](https://jpeg.org/downloads/htj2k/HTJ2K_draft_cfp.pdf)

For territories, use current pool patent lists and the actual country of sale
and digital manufacture. Access assesses coverage when a listed patent is in
force in either country. The US is Region 1, so a US-only launch would not
avoid the documented codec issue. The rate regions alone provide no reason to
exclude a country. Trade controls give a separate basis for exclusions. Hold
sales to Cuba, Iran, North Korea and Crimea or other covered regions of
Ukraine pending documented authorization, and screen restricted parties and
end uses globally. Review Russia, Belarus and Syria specifically under the
current rules and actual software classification before enabling sales there.
Document the applicable controls across checkout, delivery and support.
[HEVC territory rules](https://accessadvance.com/topic-where-and-when-is-a-royalty-due/) ·
[OFAC programs](https://ofac.treasury.gov/sanctions-programs-and-country-information) ·
[BIS EAR Part 746](https://www.bis.gov/regulations/ear/746) ·
[Consolidated Screening List](https://www.trade.gov/consolidated-screening-list)

## Customer EULA and downstream delivery checklist

| Scope | Required treatment |
| --- | --- |
| StudioFree proprietary engine | Scope seat, activation, transfer and reverse-engineering provisions to the proprietary material, subject to mandatory law and the component exceptions below. Provide a third-party schedule that identifies covered files and makes the component licenses control those materials. |
| Microsoft VC++ REDIST | Obtain agreement from distributors and external end users to protections at least as strong as the applicable Visual Studio license for the Microsoft object code. Keep the binaries unmodified and embedded with substantial StudioFree functionality. Preserve notices and trademark limits, and keep the developer's Microsoft indemnity obligation in the release record. [Community 2026 distributable-code terms](https://visualstudio.microsoft.com/license-terms/vs2026-ga-community/) |
| GPL public integration and LGPL libraries | Preserve GPL grants to use, modify and redistribute the public integration and supply its exact corresponding source. Supply exact FFmpeg/OpenCV and OpenBLAS/libquadmath materials, recipes and verified replacement/relink instructions. Permit modification for customer use and reverse engineering to debug those modifications under LGPL 2.1 §6. Keep source access and lawful independent replacement free of StudioFree EULA restrictions. Assess GPLv3 installation-information duties if the delivery arrangement triggers them. Review any patent agreement's downstream field, territorial terms or restrictions for conflicts with GPL/LGPL before signing. [GPLv3](https://www.gnu.org/licenses/gpl-3.0.html) · [LGPL 2.1](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html) · [OpenBLAS relink](studiofree_openblas_relink.md) |
| SAM 3, SAM 3D Body and DINOv3 | Ship all three exact agreements and distribute covered materials and derivatives under their own terms. Preserve research attribution, component-specific reverse-engineering restrictions, privacy and data-protection compliance, trade controls and the stated prohibited end uses. Preserve each license's warranty, liability, IP, termination and indemnity terms as written. Keep MHR under its separate Apache terms. [Model and adapter provenance](#models-and-adapter) |
| NVIDIA CUDA and cuDNN | Pass through compatible rights, restrictions and NVIDIA IP protections scoped to the supplied NVIDIA components. Keep them app-local in object code with the substantial application, preserve notices, and apply the agreements' critical-use and trade-control restrictions. Maintain user privacy, security and legal rights. Keep a publisher process to report known or suspected noncompliance in writing and enforce the agreed terms. The exact nvJitLink filename interpretation remains the recorded owner decision. [CUDA 12.8](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [cuDNN 9.7.1](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.7.1/reference/eula.html) · [cuDNN 9.19](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.19.0/reference/eula.html) |
| Intel and remaining third-party notices | Keep Intel OpenMP unmodified with its binary-specific use and modification limits, no endorsement and the exact copyright and license material. Preserve PyTorch, OpenCV, CPython, numerical wheels, MoGe, MHR and other notices with their applicable MIT/BSD/Apache/PSF and similar terms. Retain Kinesia CC0 provenance, required copyright and attribution, notices of changes where required, and the Nuitka and GCC runtime exceptions with the associated texts and source obligations. [Native notice mapping](#native-notice-mapping) |
| Patent agreements and local law | Add only marking, downstream permitted-use language and other conditions actually required by approved agreements. Preserve applicable consumer rights and separately check the privacy and trade-control treatment of checkout, activation, support and footage. Avoid suggesting that the purchase includes broad rights to distribute encoded video. |

Before sale, the owner must approve the two digests and final customer terms,
record the applicable patent basis and allowed territories, and authorize any
required agreements. Then apply the existing all-five-component approval gate
and production licensing and signing checks. Final signed-package verification,
interactive owner QA including Main10 repeatability and rotated phone footage,
and the completed owner-approved demonstration video remain release gates.

## Optional precautions

Keep vendor package URLs and exact archives or extracted original license texts alongside the signed release evidence. Archive a private copy of gated access receipts with the approval record and keep tokens out of it. An Inno license purchase remains an owner preference under [Inno's published FAQ](https://jrsoftware.org/inno-setup/purchase).
