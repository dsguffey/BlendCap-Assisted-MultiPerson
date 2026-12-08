"""Create one offline customer download from a verified release payload.

The ZIP contains a small Inno installer and its sidecar payload. It is a build
artifact, never a source of redistribution approval or publisher authenticity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import zipfile

try:
    from .studiofree_release import sha256, verify_character_templates, verify_customer_documents, verify_stage
    from .studiofree_maintenance import verify_payload
except ImportError:
    from studiofree_release import sha256, verify_character_templates, verify_customer_documents, verify_stage
    from studiofree_maintenance import verify_payload


def verify_publisher(installer: Path, thumbprint: str = "", *, publisher_subject: str = "",
                     profile_eku: str = "", require_commercial_installer: bool = False) -> None:
    if publisher_subject or profile_eku:
        if thumbprint or not publisher_subject.strip() or not profile_eku:
            raise ValueError("Artifact Signing requires the expected publisher subject and profile EKU")
    elif not re.fullmatch(r"[0-9a-fA-F]{40}", thumbprint):
        raise ValueError("A customer distribution requires an expected publisher certificate thumbprint")
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    verifier = Path(__file__).with_name("verify_studiofree_publisher.ps1").resolve(strict=True)
    script = ("& $env:STUDIOFREE_PUBLISHER_VERIFIER -Target $env:STUDIOFREE_VERIFY_TARGET "
              "-ExpectedThumbprint $env:STUDIOFREE_EXPECTED_PUBLISHER "
              "-ExpectedSubject $env:STUDIOFREE_EXPECTED_SUBJECT -ExpectedProfileEku $env:STUDIOFREE_EXPECTED_PROFILE_EKU")
    if require_commercial_installer:
        script += " -RequireCommercialInstaller"
    # An inherited PowerShell 7 module path can break Windows PowerShell's
    # Security-module autoload. Let the child construct its own system path.
    environment = {key: value for key, value in os.environ.items()
                   if key.upper() != "PSMODULEPATH"}
    environment.update({"STUDIOFREE_PUBLISHER_VERIFIER": str(verifier),
                        "STUDIOFREE_VERIFY_TARGET": str(installer),
                        "STUDIOFREE_EXPECTED_PUBLISHER": thumbprint.upper(),
                        "STUDIOFREE_EXPECTED_SUBJECT": publisher_subject,
                        "STUDIOFREE_EXPECTED_PROFILE_EKU": profile_eku})
    result = subprocess.run([str(powershell), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script],
                            env=environment, capture_output=True, timeout=30, check=False)
    if result.returncode:
        raise ValueError("Installer signature is missing, untrusted, improperly timestamped, or from a different publisher")


def package(installer: Path, payload: Path, output: Path, *, test_fixture: bool = False,
            internal_validation: bool = False, expected_publisher_thumbprint: str = "",
            artifact_signing_config: Path | None = None) -> dict:
    installer = installer.resolve(strict=True)
    payload = payload.resolve(strict=True)
    manifest = verify_stage(payload)
    if test_fixture and internal_validation:
        raise ValueError("Fixture and internal-validation modes cannot be combined")
    if artifact_signing_config and (test_fixture or internal_validation or expected_publisher_thumbprint):
        raise ValueError("Artifact Signing configuration is exclusive to the Public Trust production gate")
    if internal_validation and (not manifest.get("internal_test") or
                                not manifest.get("compliance_required")):
        raise ValueError("Internal distribution requires a marked, compliance-checked payload")
    if not test_fixture:
        verify_payload(payload, complete=True, allow_internal=internal_validation)
        if not internal_validation and not manifest.get("compliance_required"):
            verify_customer_documents(payload, manifest["product_version"])
            verify_character_templates(payload)
        try:
            from .studiofree_compliance import verify as verify_compliance
        except ImportError:
            from studiofree_compliance import verify as verify_compliance
        verify_compliance(payload)
    if not installer.is_file() or installer.suffix.lower() != ".exe":
        raise ValueError("An Inno installer EXE is required")
    if not test_fixture and not internal_validation:
        if artifact_signing_config:
            settings = json.loads(artifact_signing_config.read_text(encoding="utf-8-sig"))
            verify_publisher(installer, publisher_subject=settings["publisher_subject"],
                             profile_eku=settings["profile_eku"], require_commercial_installer=True)
        else:
            verify_publisher(installer, expected_publisher_thumbprint, require_commercial_installer=True)
    if output.exists():
        raise FileExistsError("Distribution output already exists")
    if output.is_relative_to(payload) or output.is_relative_to(installer.parent):
        raise ValueError("Distribution output must be outside its input trees")
    output.parent.mkdir(parents=True, exist_ok=True)
    entries = [(installer, installer.name), (payload / "package.json", "payload/package.json")]
    entries.extend((payload / row["path"], "payload/" + row["path"])
                   for row in manifest["files"])
    try:
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=3, allowZip64=True) as archive:
            for source, name in entries:
                archive.write(source, arcname=name)
            receipt = dict(schema="studiofree-offline-distribution", version=1,
                           test_fixture=test_fixture,
                           internal_test=bool(manifest.get("internal_test")),
                           product_version=manifest["product_version"],
                           build_id=manifest["build_id"],
                           installer=installer.name, installer_sha256=sha256(installer),
                           package_sha256=sha256(payload / "package.json"),
                           payload_files=len(manifest["files"]),
                           payload_bytes=sum(row["bytes"] for row in manifest["files"]))
            archive.writestr("distribution.json", json.dumps(receipt, sort_keys=True) + "\n")
        with zipfile.ZipFile(output) as archive:
            expected = {name for _, name in entries} | {"distribution.json"}
            if set(archive.namelist()) != expected or archive.testzip() is not None:
                raise ValueError("Distribution ZIP failed integrity check")
        return receipt
    except Exception:
        output.unlink(missing_ok=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installer", type=Path, required=True)
    parser.add_argument("--payload", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--test-fixture", action="store_true",
                        help="Allow a disposable core-only fixture; never distribute it")
    parser.add_argument("--internal-validation", action="store_true",
                        help="Package only a marked full internal-test stage")
    parser.add_argument("--expected-publisher-thumbprint", default="",
                        help="Expected SHA-1 signer thumbprint for the legacy Authenticode signing path")
    parser.add_argument("--artifact-signing-config", type=Path,
                        help="Local configuration carrying the exact Public Trust publisher and profile EKU")
    args = parser.parse_args()
    receipt = package(args.installer, args.payload, args.output,
                      test_fixture=args.test_fixture,
                      internal_validation=args.internal_validation,
                      expected_publisher_thumbprint=args.expected_publisher_thumbprint,
                      artifact_signing_config=args.artifact_signing_config)
    print(f"Offline distribution: {args.output} ({receipt['payload_files']} payload files)")


if __name__ == "__main__":
    main()
