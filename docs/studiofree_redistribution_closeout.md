# StudioFree MoCap 1.0 redistribution closeout

Updated **2026-11-28**. Evidence applies to the November 27 [signed QA ZIP](research/studiofree_owner_laptop_qa_final_20261127.md). This supplements the [commercial readiness report](studiofree_commercial_readiness.md) and the [existing remediation](research/studiofree_distribution_remediation_20261115.md). I matched 32 targeted native file hashes from the extracted stage to the QA manifest, compared the NVIDIA DLLs and Intel DLLs to vendor archive members, and consulted the matching build and model provenance records. Commercial approval remains with the owner.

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

The SAM and DINO agreements expressly permit distribution under their respective terms, including for covered weights and derivatives. Include each correct agreement with the material, keep notices, and preserve privacy, trade-control and end-use restrictions and applicable research attribution. Approval to download directly from Hugging Face is account-specific. The existing technical records identify the inputs and local use. I found no account-level approval receipt or acceptance date in the project evidence. Anonymous reads of the gated license files returned HTTP 401. The project retains both applicable texts. The license text ties acceptance to access/use/distribution and the gate documents access, so retain any available approval email or a dated acquisition attestation for the two SAM repos. Include the acquiring account, authority to act for the distributing entity, source/revision and terms. MHR's public Apache route and the DINO architecture vendoring do not require a separate gated-weight receipt for this payload. [Hugging Face gated-model documentation](https://huggingface.co/docs/hub/models-gated)

The 12,440-byte `analysis_source/src/sam_3d_pose_estimation/stream_detector.py` is a September 13 local evaluation addition to Kinesia commit `4cbc2b611480e5fb7faae7a1ab6f7725965ec3f7`. Its `217b24598208a9afd6442a93412e72d4e30f32173e0faf38f30e0c831d59ab56` hash matches the patch output, private vendor snapshot and QA payload. The tracked Kinesia `detect_stream.py` logic reused by the adapter is CC0, and its PyTorch branch calls the separately licensed SAM 3 interface. The local patch and development action record support StudioFree creation of the adapter contribution. The surrounding checkout's CC0 dedication does not supply rights to that untracked contribution. Keep `analysis_source/LICENSE` and the separate Meta license, and obtain the owner's disposition for the local contribution. The worker imports the adapter as a pinned Python input for its evaluated inference path. Its readable code reveals input preparation, model invocation and output extraction. The audited private engine implementation remains compiled. No approved confidentiality record specifically covering the adapter was found. The owner's remaining decision is whether the small local contribution can ship in its current readable form. Private evidence is in `vendor/kinesia_stream_detector/PROVENANCE.md`.

### Native notice mapping

| Exact family and origin | Final legal materials |
| --- | --- |
| CPython 3.12.10 in `control`, `body`, `analysis` and compiled `engine` | Keep the PSF and historical licenses. The engine report maps copied runtime DLLs and modules to the CPython installation. Map `_bz2.pyd` to bzip2 1.0.8, `_lzma.pyd` to XZ 5.2.5, `_ctypes.pyd` to libffi 3.4.4, `_ssl.pyd`/`_hashlib.pyd` to OpenSSL 3.0.16, and `_sqlite3.pyd`/`sqlite3.dll` in the standalone Python trees to SQLite 3.49.1. Preserve the bundled CPython notices and add the full version-specific missing notices to the final index, in particular OpenSSL Apache-2.0/NOTICE and XZ applicable notices. [CPython Windows dependency pins](https://github.com/python/cpython/blob/v3.12.10/PCbuild/get_externals.bat) · [Python license](https://docs.python.org/3.12/license.html) · [OpenSSL license](https://openssl-library.org/source/license/) · [libffi license](https://github.com/libffi/libffi/blob/v3.4.4/LICENSE) |
| `engine/vta_engine.exe` compiled with Nuitka **4.3.5** | The QA build record and the completed standalone build report identify the ordinary compiler and MinGW route. The shipped engine contains compiled independent modules and does not carry the compiler package. The tagged Runtime Library Exception v1.0 grants redistribution of qualifying combined target output under terms of choice. Record the exact AGPLv3/exception and applicable runtime notices with the final engine materials. Preserve independent licenses for copied DLLs. Confirm the same compiler provenance and file-level coverage for the production build. [Pinned runtime exception](https://raw.githubusercontent.com/Nuitka/Nuitka/4.3.5/LICENSE-RUNTIME.txt) · [Exact compiler release](https://pypi.org/project/Nuitka/4.3.5/) |
| Four OpenBLAS-family DLLs | `analysis/Lib/site-packages/numpy.libs` maps to NumPy **1.26.4** (OpenBLAS `0.3.23-293-gc2f4bdbb`, GCC `10.3.0` with the R-project toolchain, confirmed in the DLL). Body NumPy `numpy.libs` maps to **2.4.3**, body SciPy `scipy.libs` to **1.17.1**, and `engine/numpy.libs` to engine NumPy **2.3.4** per the build report. The SciPy release's Windows recipe pins `scipy-openblas32==0.3.30.0.8`. Preserve exact BSD/OpenBLAS/LAPACK and GCC runtime notices from each wheel. Index the engine's NumPy 2.3.4 notice from its build tooling. The 1.26.4 wheel notice expressly maps statically linked LGPL `libquadmath` to the Windows DLL pattern, and the DLL contains `quadmath_snprintf` and other quadmath symbols. The three newer binaries have no such strings, and NumPy 2.4.3 documents Windows exclusion. [SciPy build dependency](https://raw.githubusercontent.com/scipy/scipy/v1.17.1/requirements/openblas.txt) · [NumPy 2.4.3 wheel license notes](https://raw.githubusercontent.com/numpy/numpy/v2.4.3/pyproject.toml) |
| Torch, torchvision and wheel-local native libraries | `body` Torch **2.7.1+cu128** / torchvision **0.22.1+cu128**, `analysis` Torch **2.11.0+cu130** / torchvision **0.26.0+cu130**. PyTorch and its compiled helpers map to the exact wheel LICENSE/NOTICE. This includes body FBGEMM and its AsmJit dependency notices. `uv.dll` maps to libuv MIT and its bundled attributions, and `zlibwapi.dll` to the zlib license. Preserve the libuv wheel attributions and add an explicit zlib entry for both copies. Intel and NVIDIA DLLs have their own terms. [PyTorch source licenses](https://github.com/pytorch/pytorch/blob/v2.7.1/LICENSE) · [libuv license](https://github.com/libuv/libuv/blob/v1.x/LICENSE) · [zlib license](https://zlib.net/zlib_license.html) |
| OpenCV `cv2.pyd` and its FFmpeg DLL in each AI runtime | Keep the wheel's OpenCV/wrapper notices and the existing matched LGPL source, configs and relink route. The prior exact-source checks cover both DLLs, including the corrected OpenH264 header archive. [Existing matched source evidence](research/studiofree_distribution_remediation_20261115.md) |

## Outstanding mandatory requirements

**Microsoft VC++**. All three shipped identities match Microsoft's x64 REDIST media byte for byte. This covers all ten copies in the payload. [2022 REDIST list](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution) · [2026 REDIST list](https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution)

| Shipped versions | Microsoft media comparison | Exact DLL SHA-256 |
| --- | --- | --- |
| `vcruntime140.dll` and `vcruntime140_1.dll` **14.42.34438.0** | Downloaded the `Microsoft.VC.14.42.17.12.CRT.Redist.X64.base.vsix` identified by the Visual Studio 2022 17.12 LTSC catalog and matched its catalog hash. Both files match under `Contents/VC/Redist/MSVC/14.42.34433/x64/Microsoft.VC143.CRT/`. [Microsoft VSIX](https://download.visualstudio.microsoft.com/download/pr/53b2bf3d-716a-455a-bcc0-39cfb7447fe0/49d70db282f1c74d456206501120134f021c2bc3aaabb41577fe18dea35d1454/Microsoft.VC.14.42.17.12.CRT.Redist.X64.base.vsix) | `052ad6a20d375957e82aa6a3c441ea548d89be0981516ca7eb306e063d5027f4` and `6a99bc0128e0c7d6cbbf615fcc26909565e17d4ca3451b97f8987f9c6acbc6c8` |
| Wheel-renamed `msvcp140` **14.40.33810.0** | Extracted the x64 REDIST bundle without running its installer. The AMD64 minimum-runtime MSI File table names member `msvcp140.dll_amd64`, version `14.40.33810.0`. The extracted member matches both Body and engine NumPy copies and passes Windows Authenticode validation. [Microsoft REDIST media](https://download.visualstudio.microsoft.com/download/pr/1754ea58-11a6-44ab-a262-696e194ce543/3642E3F95D50CC193E4B5A0B0FFBF7FE2C08801517758B4C8AEB7105A091208A/VC_redist.x64.exe) | `a4c2229bdc2a2a630acdc095b4d86008e5c3e3bc7773174354f3da4f5beb9cde` |

The wheel basename is an alias for the same unmodified signed object code. Record that interpretation with the entitlement decision. A newer officially listed v14 DLL is a possible serviced alternative under Microsoft's backward-compatibility guidance. NumPy's wheel expects its hashed basename, so copying a stock `msvcp140.dll` alongside it would leave the original dependency in place. Changing the wheel's effective dependency would require a new pinned artifact and focused imports plus compiled-engine and inference checks. Keep the verified files for the current release while the owner confirms the applicable entitlement and customer terms. [Microsoft compatibility and lifecycle](https://learn.microsoft.com/en-us/lifecycle/faq/visual-c-faq)

Owner records who develops/distributes the application, applicable edition/terms and eligibility. For Community 2026, the EULA permits qualifying individuals to develop paid apps. An eligible non-enterprise organization can use up to five concurrent users for this work, subject to the affiliate thresholds and other terms. A commercial entitlement can instead be documented by the applicable assigned subscription or agreement. A standalone Build Tools installation, the runtime's install-only availability, and the Azure signing account do not demonstrate redistribution eligibility. Under the Community terms, ship the unmodified listed release object code with significant application functionality, require distributors and external users to agree to protective terms at least as strong for the Microsoft code, and observe Microsoft trademark and indemnity terms. Keep the exact REDIST path, version and hash for each shipped identity and scope protective terms so they preserve third-party GPL/LGPL rights. [Community 2026 EULA](https://visualstudio.microsoft.com/license-terms/vs2026-ga-community/) · [Microsoft licensing guidance](https://www.microsoft.com/licensing/guidance/Visual-Studio) · [Microsoft app-local redistribution](https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files)

Apply the Intel notices described above, record the model acquisition and adapter decision, and finish the build-specific legal bundle. Keep the CUDA/cuDNN binaries app-local and as object code within an application with material additional functionality. Preserve provider terms, applicable IP/privacy restrictions, and compliance reporting and enforcement terms. CUDA separately lists cuBLAS, cuFFT/cuFFTW, cuRAND, cuSOLVER, cuSPARSE, NVRTC and builtins, CUPTI, nvToolsExt and nvJPEG in Attachment A, including applicable versioned variants. Both cuDNN DLL families map to the packaged cuDNN agreements for **9.7.1.26** and **9.19.0.56** respectively. [CUDA 12.8](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [cuDNN 9.7.1](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.7.1/reference/eula.html) · [cuDNN 9.19.0](https://docs.nvidia.com/deeplearning/cudnn/backend/v9.19.0/reference/eula.html)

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

The corresponding `cusparse64_12.dll` imports each DLL. SDK EULA sections 1.1.1–1.1.2, Supplement §2.2 and §2.6 allow listed object code with application conditions. Attachment A expressly lists the Windows NVIDIA JIT Linking Library and version-name variants, but spells its DLL `libnvJitLink.dll`. NVIDIA's actual redistribution manifests and shipped binary archives identify precisely the `nvJitLink_*` filenames. NVIDIA's Windows guide and CUDA Python loader use the no-`lib` spelling as well. This is strong official evidence of the intended identity. Treating the different prefix as a documentation error is an interpretation. Neither published EULA expressly names the shipped files or says that dropping `lib` is an allowed variation. For closeout, have the owner obtain NVIDIA's written confirmation or record qualified counsel's documented basis for relying on the matched archives and Attachment A. One question covers both hashes: does the Windows JIT Linking Library row cover these exact unmodified app-local DLLs as bundled with cuSPARSE in a paid Windows app? §2.5 gives `nvidia-compute-license-questions@nvidia.com`. No vendor outreach was sent. [CUDA 12.8 EULA](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) · [CUDA 13.0 EULA](https://docs.nvidia.com/cuda/archive/13.0.0/eula/index.html) · [NVIDIA Windows guide](https://docs.nvidia.com/cuda/nvjitlink/index.html) · [NVIDIA CUDA Python loader names](https://nvidia.github.io/cuda-python/coverage/z_b173e2ae1fca2bc7_descriptor_catalog_py.html)

Keep any qualified review scoped to the NVIDIA filename issue, any Microsoft entitlement or renamed-file qualification, the precise LGPL delivery and replacement terms, and codec patent exposure material to the selected markets. The earlier GPL architecture decision and FFmpeg corresponding-source work still apply.

## Commercial approval checklist

| Pinned group | Satisfied evidence | Remaining owner action or decision |
| --- | --- | --- |
| `control` | Pinned CPython distribution, tested portable runtime, exact VC++ matches and indexed native notices. | Confirm Microsoft entitlement and approve the VC++ route and customer terms. |
| `body` | Pinned Torch, Intel exact-files grant and archived notices, body checkpoint/asset pins, and exact OpenCV/FFmpeg source. | Supply Body acquisition record and approve component terms. Close shared VC++ entitlement, NVIDIA and applicable codec questions. Preserve the numerical runtime notices and document the eligible-compilation basis. |
| `analysis` | Pinned Torch, Intel grant and archived notices, matched FFmpeg source, NVIDIA binary origin, and verified OpenBLAS source delivery and replacement route. | Resolve shared Microsoft/NVIDIA issues and approve component terms and any material codec decision. Preserve the LGPL materials and permissions in the candidate. |
| `analysis_source` | Pinned Kinesia adapter/source subset and applicable Kinesia and SAM 3 texts. | Confirm right to distribute the local adapter and approve readable delivery. Apply the same SAM 3 acquisition record and downstream terms as `models`. |
| `models` | Hash-pinned SAM 3 weight and conditional redistribution terms. Body checkpoint, DINO, MHR and MoGe reside in `body`. | Supply SAM 3 gated acquisition evidence, approve intended sales territories and keep model terms with the exact weight. |

The separate compiled engine uses the same Microsoft route. Its pinned Nuitka and NumPy notices are included by the legal builder. The owner supplies or confirms the Visual Studio entitlement, two gated-download records or dated attestations, detector adapter authority and source-visible delivery, the NVIDIA interpretation or written clearance, and the customer terms and sales territories. The owner then approves each of the five inventories after the outstanding technical checks. The release gate stays in place.

## Optional precautions

Keep vendor package URLs and exact archives or extracted original license texts alongside the signed release evidence. Archive a private copy of gated access receipts with the approval record and keep tokens out of it. An Inno license purchase remains an owner preference under [Inno's published FAQ](https://jrsoftware.org/inno-setup/purchase).
