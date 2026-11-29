# StudioFree production code signing

The production build uses the shared `build_release.ps1` entry point and
`installer/studiofree_mocap.iss`. `-ArtifactSigningConfig` selects Microsoft
Artifact Signing and invokes Inno's SignTool hook for the setup executable
and embedded uninstaller. Each target is signed with SHA-256 and an RFC 3161
timestamp, then verified by SignTool under Windows Authenticode policy. The
build and ZIP packager each check the final EXE against the expected publisher
and certificate profile. [Microsoft SignTool setup](https://learn.microsoft.com/azure/artifact-signing/how-to-signing-integrations) · [Inno SignTool](https://jrsoftware.org/inno-setup/documentation/topic_setup_signtool.htm)

## Local setup

The owner provided the following target for the initial probe.

| Setting | Value |
| --- | --- |
| Azure subscription | `StudioFree Software` |
| Resource group | `StudioFree-Signing-RG` |
| Regional endpoint | `https://eus.codesigning.azure.net` |
| Artifact Signing account | `StudioFree-Signing` |
| Certificate profile | `studiofree-public` |
| Certificate type | Public Trust |

The local Windows tools are SDK SignTool x64 `10.0.28000.2957`, Microsoft
Artifact Signing Client `1.0.151`, the installed x64 .NET 8 runtime, and Azure
CLI `2.92.0`. The client package was checked with `dotnet nuget verify`.
The downloaded tools and local probe are under ignored `.build/` directories.

For interactive local signing, `.build/tools/azure-cli-login.ps1` opens the
Microsoft browser sign-in and selects `StudioFree Software` using the private
Azure CLI installation. The CLI's local authentication cache stays in
`.build/tools/azure-cli-session`. The signing hook reuses this session.
Run the login helper when the session needs renewal. Azure retains the signing
key. [Azure CLI interactive authentication](https://learn.microsoft.com/cli/azure/authenticate-azure-cli-interactively)

Place the Microsoft metadata JSON and a build configuration outside committed
source and release output. The metadata identifies the endpoint, account and
profile. For local signing, use `ExcludeCredentials` to select the Azure CLI
credential. The build configuration contains only the tool locations and public
publisher identity. Paths can be absolute or relative to the configuration.

```json
{
  "sign_tool": "../tools/sdk-signing/bin/10.0.28000.0/x64/signtool.exe",
  "dlib": "../tools/artifact-signing-1.0.151/bin/x64/Azure.CodeSigning.Dlib.dll",
  "metadata": "production-metadata.json",
  "azure_cli_bin": "../tools/azure-cli-2.92.0/bin",
  "azure_config_dir": "../tools/azure-cli-session",
  "publisher_subject": "<exact Windows Authenticode certificate subject>",
  "profile_eku": "<exact Azure Public Trust certificate-profile EKU>"
}
```

The optional `azure_cli_bin` and `azure_config_dir` paths work as a pair.
When omitted, the hook uses the Azure CLI and session supplied by the calling
process. The verified local configuration is
`.build/artifact-signing/production-signing.json`.

Run the initial signing and timestamp check on a disposable unsigned EXE.
Compare its leaf against the configured Azure certificate profile and verify
its Windows trust chain and timestamp with `signtool verify /pa /all /tw /v`.
Pin the exact subject and the Azure profile's unique extended key usage (EKU)
in the configuration. Microsoft renews leaves daily, so the leaf thumbprint
is useful as evidence for one signature. The profile EKU remains stable across
renewals. [Artifact Signing certificate management](https://learn.microsoft.com/azure/artifact-signing/concept-certificate-management)

## Live verification on November 25, 2026

The disposable probe signed with the active `studiofree-public` profile and
displayed **David Guffey** as the Windows publisher. Windows reported a valid
embedded Authenticode signature. SignTool verified the chain to the Microsoft
Identity Verification Root Certificate Authority 2020 and the Microsoft
Public RSA timestamp from 3:30 p.m. Eastern. The full certificate subject,
leaf thumbprint, and durable EKU matched the Azure profile record. The signed
probe SHA-256 is
`793a26caa8ad3cbb677b32f5fda62d4e9d309f2bfac32c80ecf4a74bf19ede1d`.

The disposable Inno compile used the shared installer source, production
signing hook, and private Azure CLI session. It signed and timestamped both
the uninstaller input and setup EXE. The independent packaging gate accepted
setup under the expected policy and rejected five negative fixtures covering
tampering, wrong subject, wrong EKU, absent signature, and a disposable test
signer. The live checks used three successful Azure operations, including the
initial probe. The Inno fixture carries no release payload. Its compiler log is
`.build/artifact-signing/disposable-inno-fixture/compile.log`.

## Build and verification

Pass `-ArtifactSigningConfig <local-config.json>` with the normal production
inputs to `build_release.ps1`. Inno calls `tools/studiofree_artifact_signing.ps1`
to sign and verify each executable. `tools/verify_studiofree_publisher.ps1`
requires Windows trust, an embedded signature and timestamp, the exact
publisher subject and profile EKU, and the Public Trust and code-signing EKUs.
It rejects self-signed, lifetime-only and mismatched signatures. The ZIP
packager invokes the same publisher check independently. The installer still
authenticates its sidecar manifest and files before running maintenance.

Expect **two successful Azure signing operations per fresh production build**.
One signs setup. One signs the uninstaller and Inno's setup self-copy. Manual
rebuilds or compiler retries can produce additional operations. Verification
and ZIP assembly require no signing calls. The current build signs those two
Inno executables. An independent Authenticode signature on the separately
compiled private engine would require its own signing operation and would
have to precede release identity hashing. [Inno signed uninstaller](https://jrsoftware.org/inno-setup/documentation/topic_setup_signeduninstaller.htm)

Internal QA keeps the existing `-TestProduct -InternalValidation` path and
can use its disposable signer and file-only trust. The build rejects combining
that mode with `-ArtifactSigningConfig`. The legacy production SignTool path
continues to require the exact expected thumbprint for a trusted non-Azure
certificate. Artifact Signing certificates always require the profile-based
verification path.

The current laptop handoff uses the same Inno signing hook with an explicitly
internal build and its verified offline sidecar. The commercial packager requires
the commercial product identity in the signed executable and a commercially
eligible payload. [Azure-signed internal QA handoff](research/studiofree_owner_laptop_qa_final_20261127.md)

## Release-candidate inputs

The production candidate still needs the matching non-development version and
committed public and private sources, the production Gumroad product
configuration, a production engine build, and a component inventory with
approved redistribution dispositions. The verified E payload is marked for
internal testing and the commercial stage rejects it. The signed candidate is
for owner QA before any distribution decision. [Commercial readiness checklist](studiofree_commercial_readiness.md)
