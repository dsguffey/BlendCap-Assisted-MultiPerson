# StudioFree MoCap double-click installer QA

> The [Azure-signed internal QA handoff](studiofree_owner_laptop_qa_azure_20261125.md) is the current owner package.

**INTERNAL TEST ONLY** for a clean Windows x64 account and Blender 5.2.x. This
handoff supersedes the November 21 package and its shell-based instructions.

## Package identity

| Item | Value |
| --- | --- |
| ZIP | `.build/internal-validation/owner-qa-double-click/StudioFreeMoCap-1.0.0-dev.m5-OWNER-QA-DOUBLE-CLICK-INTERNAL-TEST.zip` |
| ZIP size | 10,579,539,579 bytes |
| ZIP SHA-256 | `2739f92cbfccf467f2a20cfe53f7b775df82c0955a2dfc3d1e6ad2a4dc17b845` |
| EXE inside ZIP | `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-TEST.exe` |
| EXE SHA-256 | `08818a7e13ffeebe4648a3c9607372b947f861d354edd4bcf9a749e1253b64b0` |
| Manifest SHA-256 embedded in EXE | `6796a0bdc234fb6af5f6ad571c1a094853b9e60e38389751fa2343bd50ade2c0` |
| Disposable signer SHA-1 | `60D33C518F7953D0B8D1FAA39477DF006C7CDD0E` |
| Signer expiry | December 1, 2026 at 3:59 p.m. Eastern. Self-signed and untimestamped. |

The package reuses the [November 21 verified owner-QA archive](studiofree_owner_laptop_qa_20261121.md),
including its E compiled engine, offline interpreters, AI runtimes and models.
The shared Inno EXE, public adapter, maintenance code, corresponding source and
their manifests were refreshed. The private build ID remains
`1.0.0-dev.m5-offline-internal-20261115-e`. The embedded package manifest and
public corresponding-source ZIP identify public base commit
`99b15dec60ab87de9b6a8f9160c63556c5e241db` and record SHA-256 hashes of the exact
source overlay. The overlay is also included in the source bundle.

## GUI install and first launch

Use a Windows account and Blender user profile without a previous StudioFree
or BlendCap installation. This is a clean install of the refreshed E package.
Allow about 50 GB of free space beyond the ZIP if extracting and installing on
the same drive. Close Blender before starting.

1. In File Explorer, right-click the ZIP and choose **Extract All**. Keep the
   entire `payload` folder beside the EXE in the extracted folder.
2. Double-click `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-TEST.exe`. The wizard title
   should include **INTERNAL TEST ONLY**. If Windows blocks it, stop and record
   the exact message. Leave the Windows trust store and protections as they are.
3. Confirm or browse to the Blender 5.2 `blender.exe` you normally open. Complete
   the installation under your standard Windows account.
4. Open that Blender installation normally. Open **StudioFree MoCap → Resources
   → Licensing** and check that the engine reports **Activation required** on a
   fresh test install. An initial status check needs no key.

If setup fails, capture the wizard message. In File Explorer, the maintenance
log is at `%LOCALAPPDATA%\VTA-InternalTest\logs\maintenance.jsonl` if setup
reached maintenance. Inno also writes its setup log under `%TEMP%`. Share the
logs without license keys, entitlement files or projects.

## Shared installer and production follow-through

Both channels run the same Inno wizard, use Blender's normal profile for the
selected executable, install and enable the extension in `user_default`, and
write the matching runtime configuration. An install-profile file inside the
authenticated extension routes first launch to the channel's data directory.
The test banner also appears in Blender's extension listing. Setup refuses a
conflicting extension in the selected repository. The channels share the
Blender extension ID, so use separate Blender profiles for their QA installs.

| Setting | Internal QA | Production |
| --- | --- | --- |
| Installer and releases | `%LOCALAPPDATA%\Programs\VTA-InternalTest` | `%LOCALAPPDATA%\Programs\VTA` |
| Runtime and maintenance logs | `%LOCALAPPDATA%\VTA-InternalTest` | `%LOCALAPPDATA%\VTA` |
| Engine entitlement | `%LOCALAPPDATA%\VTA-InternalTest\engine-state\VTA\license\entitlement.dpapi` | `%LOCALAPPDATA%\VTA\license\entitlement.dpapi` |
| Build identity, display and licensing | Internal AppId and label, E build and disposable Gumroad product | Commercial AppId and label, production version/build ID and production Gumroad product |
| Publisher | Disposable signer verified against a file-only root | Trusted Authenticode publisher and approved exact leaf thumbprint |

Maintenance retains the embedded manifest digest, file authentication before
execution, and linked-path and ownership checks. Setup and uninstall launch
the authenticated control Python in isolated, no-bytecode mode. Uninstall
uses the authenticated path directly. It preserves entitlement and project
files.

When Azure Artifact Signing is available, integrate it through the existing
`build_release.ps1` SignTool hook with timestamping and the approved publisher
thumbprint. Build the production version and engine with the production
licensing configuration and approved component inventory. Use a commercially
licensed Inno compiler and verify the signed installer, uninstaller and real
customer activation on clean Windows. These are release-specific configuration,
approval and verification steps. The same installer and runtime discovery code
serve both builds. The production compiler and packager signing gates remain
in force.

## What was verified

- The ZIP entry set and refreshed hashes match its receipts. The unchanged
  compressed archive bytes match the verified prior ZIP byte for byte.
- Inno compiled both configurations. The internal EXE's Authenticode signature
  passed verification against the exact disposable certificate using file-only
  trust. The unsigned production compile was refused, and the production
  publisher verifier rejected the test-signed output.
- The focused lifecycle, packaging, compliance and security suite passed 47
  tests with four link-related sandbox skips. The packaged control interpreter
  ran maintenance without writing bytecode into the authenticated sidecar.
- The packaged adapter located the real compiled engine in a fresh process
  with no StudioFree or Blender environment overrides. Its license status
  used the isolated test path. Install, repair and uninstall passed with a
  disposable Blender repository stand-in and synthetic model placeholders.

The Windows wizard, Explorer extraction, real Blender enablement and normal
first launch, live activation, and full GPU inference were untested for this
refreshed ZIP. No Blender process, VM, production profile or owner project was
used for this pass.
