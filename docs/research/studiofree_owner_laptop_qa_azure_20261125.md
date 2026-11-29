# StudioFree MoCap Azure-signed owner laptop QA

**INTERNAL QA ONLY**. This is the current handoff for a clean Windows x64
laptop running Blender 5.2.x.

| Item | Value |
| --- | --- |
| ZIP | `.build/internal-validation/owner-qa-azure/StudioFreeMoCap-1.0.0-dev.m5-OWNER-QA-AZURE-INTERNAL-QA-ONLY.zip` |
| ZIP size | 10,579,559,321 bytes |
| ZIP SHA-256 | `f5caff6e0c960a8402bda3f1635bcdbe2cfe004b5174a185bf539f9618f94462` |
| Setup EXE | `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-QA-ONLY.exe` |
| Setup SHA-256 | `464e7efa891cd754705f6b8fb3cccc4f8f71a7702988441a44375aa6650faebb` |
| SHA-256 of manifest bound to setup | `6a190057a97d07448b78ee5a207416239fc28440d246c641462b6b20ef83c179` |
| Windows publisher | David Guffey, via Microsoft Azure Artifact Signing Public Trust |
| Leaf SHA-1 | `2FA2A4BCF91FD0510191F982879F4BA84AD8880D` |

## Install and first launch

Use a standard Windows account with a clean Blender 5.2 user profile. Close
Blender. Allow about 50 GB of free space beyond the ZIP if extraction and
installation share a drive.

1. In File Explorer, right-click the ZIP and choose **Extract All**. Keep the
   entire `payload` folder beside setup.
2. Double-click `StudioFreeMoCap-1.0.0-dev.m5-INTERNAL-QA-ONLY.exe`. The setup
   title reads **StudioFree MoCap INTERNAL QA ONLY**. Windows publisher
   details show **David Guffey**. If Windows blocks launch, capture its exact
   message.
3. Confirm or browse to the `blender.exe` for Blender 5.2, then finish setup.
4. Open Blender normally. In **StudioFree MoCap → Resources → Licensing**,
   look for **Activation required**. The status check needs no license key.
   Blender's Extensions list names the bundled add-on **StudioFree MoCap
   INTERNAL TEST ONLY**.

If setup fails, save the on-screen error. The maintenance log, if present,
is at `%LOCALAPPDATA%\VTA-InternalTest\logs\maintenance.jsonl`. File Explorer
can open that path. Inno puts its setup log under `%TEMP%`.

## Provenance and results

The base is the November 24 verified double-click ZIP with SHA-256
`2739f92cbfccf467f2a20cfe53f7b775df82c0955a2dfc3d1e6ad2a4dc17b845`.
This build uses the same E engine, models, offline interpreters, Blender
adapter, and maintenance code. The refreshed files are the setup EXE,
its archive receipt, the public corresponding source and related manifests.
The package retains private build ID
`1.0.0-dev.m5-offline-internal-20261115-e` and is intended for a fresh
installation. [November 24 base handoff](studiofree_owner_laptop_qa_20261124.md)

The shared Inno source used `InternalValidation` and the trusted QA label.
The installer retains the internal AppId and `VTA-InternalTest` program,
runtime and entitlement paths. The embedded verifier authenticates the
internal-only manifest and sidecar files. The commercial publisher gate
rejects this signed internal executable, and the commercial payload gate
rejects its internal-only manifest.

The two Azure signing operations signed the uninstaller and setup. SignTool
verified their Microsoft trust chain, expected profile and publisher, and
timestamp countersignatures at 3:37:56 p.m. and 3:38:00 p.m. Eastern on
November 25, respectively. The archive checks confirmed the large carried
forward contents byte for byte. The focused suite passed 48 tests with four
sandbox skips. The final ZIP passed a disposable maintenance probe with the
packaged control interpreter and compiled E engine. It exercised runtime
discovery, test entitlement isolation, install, repair and uninstall with a
Blender repository stand-in.

Owner QA still needs to exercise the Windows wizard, actual Blender enablement
and first launch, and installed-app uninstall on the separate laptop.
