"""Disposable package and maintenance transaction checks; no owner profile use."""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
from subprocess import CompletedProcess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

from tools import studiofree_maintenance as maintenance
from tools import studiofree_release as release
from tools import package_distribution
import blendcap_vta_runtime as runtime


ROOT = Path(__file__).resolve().parents[1]


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def fixture(root, name, *, profile=None):
    payload = root / name
    exe = payload / "engine" / "vta_engine.exe"
    write(exe, name.encode())
    fingerprint = hashlib.sha256(name.encode()).hexdigest()
    identity = dict(schema="vta-compiled-release", version=1, build_id=name,
                    product_version=maintenance.PRODUCT, protocol="vta-engine",
                    fingerprint=fingerprint, executable_sha256=release.sha256(exe))
    write(payload / "engine" / "release.json", json.dumps(identity).encode())
    for component, rel in (("control", "python.exe"), ("body", "Scripts/python.exe"),
                           ("analysis", "Scripts/python.exe"),
                           ("analysis_source", "src/sam_3d_pose_estimation/stream_detector.py"),
                           ("models", "sam3.pt")):
        write(payload / component / rel, b"fixture")
    routes = dict(control_python="python.exe", body_python="Scripts/python.exe",
                  analysis_python="Scripts/python.exe", body_root=".",
                  kinesia_root=".", sam3_checkpoint="sam3.pt")
    write(payload / "runtime-routes.json", json.dumps(routes).encode())
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as package:
        package.writestr("blender_manifest.toml", f'version = "{maintenance.PRODUCT}"\n')
        if profile is not None:
            package.writestr(runtime.PROFILE_FILE, runtime.profile_marker(profile))
            package.writestr("blendcap_vta_runtime.py", b"installed adapter fixture")
    write(payload / "blendcap.zip", archive.getvalue())
    files = [dict(path=p.relative_to(payload).as_posix(), bytes=p.stat().st_size,
                  sha256=release.sha256(p), component=p.relative_to(payload).parts[0])
             for p in sorted(payload.rglob("*")) if p.is_file()]
    manifest = dict(schema="studiofree-package", version=1, product_version=maintenance.PRODUCT,
                    build_id=name, fingerprint=fingerprint, protocol=maintenance.PROTOCOL,
                    public_commit="a" * 40, private_commit="b" * 40, files=files,
                    internal_test=profile == runtime.INTERNAL_TEST)
    write(payload / "package.json", json.dumps(manifest).encode())
    return payload


class FakeBlender:
    def __init__(self, root):
        self.exe = root / "blender.exe"
        write(self.exe, b"fixture")
        self.root = root / "extensions"
        self.fail = False
        self.installed = None

    def check_version(self):
        pass

    def repository(self):
        return self.root

    def install(self, archive):
        if self.fail:
            self.fail = False
            raise RuntimeError("Injected Blender CLI failure")
        target = self.root / "blendcap"
        with zipfile.ZipFile(archive) as zip_file:
            for name in zip_file.namelist():
                write(target / name, zip_file.read(name))
        self.installed = archive.parent.name
        return target

    def remove(self):
        (self.root / "blendcap" / "blender_manifest.toml").unlink(missing_ok=True)
        self.installed = None
        return True


class ReleaseLifecycleTests(unittest.TestCase):
    def setUp(self):
        work = ROOT / ".build" / "test-temp"
        work.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=work)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.a = fixture(self.root, "A")
        self.b = fixture(self.root, "B")
        self.blender = FakeBlender(self.root / "profile")
        self.program = self.root / "program"
        self.data = self.root / "local" / "VTA"
        self.smokes = []
        self.lifecycle = maintenance.Lifecycle(self.program, self.data, self.blender,
                                                smoke=lambda path: self.smokes.append(path.name))

    def test_stage_hash_and_traversal_fail_closed(self):
        self.assertEqual(maintenance.verify_payload(self.a)["build_id"], "A")
        (self.a / "models" / "sam3.pt").write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            maintenance.verify_payload(self.a)
        value = json.loads((self.b / "package.json").read_text())
        value["files"][0]["path"] = "../QA.blend"
        (self.b / "package.json").write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            maintenance.verify_payload(self.b)

    def test_verification_rejects_windows_reparse_metadata_on_file_and_parent(self):
        original_lstat = Path.lstat
        models = self.a.resolve() / "models"
        for candidate, message in ((models / "sam3.pt", "Package file is missing, linked, or outside"),
                                   (models, "Package directory link rejected")):
            def lstat(path):
                info = original_lstat(path)
                if path == candidate:
                    return SimpleNamespace(st_mode=info.st_mode, st_size=info.st_size,
                                           st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                return info

            with self.subTest(candidate=candidate), patch.object(Path, "lstat", lstat):
                with self.assertRaisesRegex(ValueError, message):
                    maintenance.verify_payload(self.a)

    def test_internal_component_stage_cannot_be_installed(self):
        manifest = json.loads((self.a / "package.json").read_text())
        manifest["internal_test"] = True
        (self.a / "package.json").write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "Internal technical-test"):
            maintenance.verify_payload(self.a)
        self.assertEqual(maintenance.verify_payload(self.a, allow_internal=True)["build_id"], "A")
        with self.assertRaisesRegex(ValueError, "Internal technical-test"):
            self.lifecycle.install(self.a)
        internal = maintenance.Lifecycle(self.program, self.data, self.blender,
                                         smoke=lambda path: None, internal_validation=True)
        self.assertEqual(internal.install(self.a), "A")
        self.assertEqual(internal.repair(self.a), [])
        internal.uninstall()

    def test_release_names_cannot_escape_or_alias_windows_paths(self):
        for name in ("..", "A.", "CON", "com1.txt", "A/B"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Invalid release ID"):
                maintenance.release_id(name)

    def test_apply_verifies_incoming_once_for_install_and_repair(self):
        install = maintenance.Lifecycle(self.program, self.data, self.blender,
                                        smoke=lambda path: None, operation="apply")
        for expected in (("Installed", "A"), ("Repaired", 0)):
            with self.subTest(expected=expected), patch.object(
                    maintenance, "verify_payload", wraps=maintenance.verify_payload) as check:
                self.assertEqual(install.apply(self.a), expected)
                self.assertEqual(sum(call.args[0] == self.a for call in check.call_args_list), 1)
                self.assertEqual(check.call_count, 2)
        log = self.data / "logs" / "maintenance.jsonl"
        rows = [json.loads(line) for line in log.read_text().splitlines()]
        for stage in ("verify-incoming", "release-copy", "verify-staged", "blender-integration", "repair-files"):
            with self.subTest(stage=stage):
                end = next(row for row in rows if row["stage"] == stage and row["state"] == "stage-succeeded")
                self.assertGreaterEqual(end["elapsed_ms"], 0)

    def test_apply_rejects_unsupported_blender_before_incoming_scan(self):
        with patch.object(self.blender, "check_version", side_effect=ValueError("Unsupported Blender")), \
                patch.object(maintenance, "verify_payload") as check:
            with self.assertRaisesRegex(ValueError, "Unsupported Blender"):
                self.lifecycle.apply(self.a)
            check.assert_not_called()

    def test_blender_cli_checks_permitted_versions_for_capabilities(self):
        cli = maintenance.BlenderCLI(self.blender.exe)
        for version in ("5.0.0", "5.1.2", "5.2.4", "5.3.12", "5.4.0", "6.0.0"):
            with self.subTest(version=version), patch.object(maintenance.subprocess, "run") as run:
                run.side_effect = (CompletedProcess([], 0, f"Blender {version}\n", ""),
                                   CompletedProcess([], 0, "STUDIOFREE_BLENDER=\n", ""))
                cli.check_version()
                self.assertEqual(run.call_args_list[0].args[0], [str(cli.exe), "--version"])
                self.assertIn("--disable-autoexec", run.call_args_list[1].args[0])
        with patch.object(maintenance.subprocess, "run", return_value=CompletedProcess([], 0, "Blender 4.5.17\n", "")) as run:
            with self.assertRaisesRegex(ValueError, "unsupported"):
                cli.check_version()
            self.assertEqual(run.call_count, 1)
        for code, output, message in ((0, "STUDIOFREE_BLENDER=SequenceEditor.strips\n", "lacks required APIs"),
                                      (19, "", "could not verify"), (0, "", "could not verify")):
            with self.subTest(code=code, output=output), patch.object(maintenance.subprocess, "run") as run:
                run.side_effect = (CompletedProcess([], 0, "Blender 6.0.0\n", ""),
                                   CompletedProcess([], code, output, ""))
                with self.assertRaisesRegex(ValueError, message):
                    cli.check_version()
        for code, output in ((1, "Blender 5.3.0\n"), (0, "unexpected version output\n")):
            with self.subTest(code=code, output=output), patch.object(maintenance.subprocess, "run") as run:
                run.return_value = CompletedProcess([], code, output, "")
                with self.assertRaisesRegex(ValueError, "could not report a Blender version"):
                    cli.check_version()

    def test_runtime_future_notice_and_missing_capabilities(self):
        from types import SimpleNamespace
        from blendcap_vta_compatibility import compatibility_notice, missing_blender_capabilities

        future = SimpleNamespace(types=SimpleNamespace(
            Window=SimpleNamespace(workspace=True, scene=True),
            WorkSpace=SimpleNamespace(sequencer_scene=True),
            Scene=SimpleNamespace(sequence_editor_create=True, frame_set=True),
            SequenceEditor=SimpleNamespace(strips=True),
            StripsTopLevel=SimpleNamespace(new_movie=True),
            MovieStrip=SimpleNamespace(fps=True, elements=True, frame_final_duration=True),
            StripElement=SimpleNamespace(orig_width=True, orig_height=True),
        ))
        self.assertIn("not been officially tested", compatibility_notice((6, 0, 0)))
        self.assertEqual(missing_blender_capabilities(future), [])
        del future.types.StripsTopLevel.new_movie
        self.assertEqual(missing_blender_capabilities(future), ["StripsTopLevel.new_movie"])

    def test_blender_cli_install_uses_the_selected_versions_repository(self):
        cli = maintenance.BlenderCLI(self.blender.exe)
        archive = self.a / "blendcap.zip"
        for series in ("5.0", "5.1", "5.2", "5.3"):
            repo = self.root / "Blender Foundation" / "Blender" / series / "extensions" / "user_default"
            target = repo / "blendcap"
            write(target / "blender_manifest.toml", b"fixture")
            output = f'user_default:\n    name: "User"\n    directory: "{repo}"\n    source: "USER"\n'
            with self.subTest(series=series), patch.object(maintenance.subprocess, "run") as run:
                run.side_effect = (CompletedProcess([], 0, "", ""), CompletedProcess([], 0, output, ""))
                self.assertEqual(cli.install(archive), target)
                args = [call.args[0] for call in run.call_args_list]
                self.assertEqual(args, [[str(cli.exe), "--command", "extension", "install-file", "-r",
                                         "user_default", "-e", str(archive)],
                                        [str(cli.exe), "--command", "extension", "repo-list"]])

    def test_managed_internal_profile_routes_engine_state_and_preserves_production(self):
        local = self.root / "Local AppData"
        data = local / "VTA-InternalTest"
        program = local / "Programs" / data.name
        production_entitlement = local / "VTA" / "license" / "entitlement.dpapi"
        write(production_entitlement, b"production state")
        payload = fixture(self.root, "QA", profile=runtime.INTERNAL_TEST)
        adapter = self.blender.root / "blendcap"
        marker = adapter / runtime.PROFILE_FILE
        with patch.dict(os.environ, {"LOCALAPPDATA": str(local)}):
            lifecycle = maintenance.Lifecycle(program, data, self.blender,
                                              internal_validation=True, managed_profile=True)
            ready = dict(kind="ready", version=maintenance.PROTOCOL)
            response = dict(kind="response", status="ok", operation="license-status")
            output = b"\n".join(json.dumps(row).encode() for row in (ready, response))
            with patch.object(maintenance.subprocess, "run") as process:
                process.return_value.returncode = 0
                process.return_value.stdout = output
                self.assertEqual(lifecycle.install(payload), "QA")
                self.assertEqual(process.call_args.kwargs["env"]["LOCALAPPDATA"], str(data / "engine-state"))
                marker.unlink()
                self.assertEqual(lifecycle.repair(payload), [])
                self.assertEqual(runtime.installed_profile(adapter), runtime.INTERNAL_TEST)
            marker.write_bytes(runtime.profile_marker(runtime.PRODUCTION))
            with self.assertRaisesRegex(ValueError, "Another StudioFree or BlendCap"):
                lifecycle.uninstall()
            self.assertEqual(marker.read_bytes(), runtime.profile_marker(runtime.PRODUCTION))
        self.assertEqual(production_entitlement.read_bytes(), b"production state")

    def test_managed_fresh_install_refuses_existing_blendcap_without_touching_it(self):
        local = self.root / "local"
        data = local / "VTA-InternalTest"
        program = local / "Programs" / data.name
        owner_file = self.blender.root / "blendcap" / "owner.txt"
        write(owner_file, b"owner extension")
        payload = fixture(self.root, "QA", profile=runtime.INTERNAL_TEST)
        with patch.dict(os.environ, {"LOCALAPPDATA": str(local)}):
            lifecycle = maintenance.Lifecycle(program, data, self.blender, smoke=lambda path: None,
                                              internal_validation=True, managed_profile=True)
            with self.assertRaisesRegex(ValueError, "Another StudioFree or BlendCap"):
                lifecycle.install(payload)
        self.assertEqual(owner_file.read_bytes(), b"owner extension")
        self.assertFalse(program.exists())

    def test_missing_extension_removal_is_idempotent(self):
        cli = maintenance.BlenderCLI(self.blender.exe)
        with patch.object(cli, "repository", return_value=self.blender.root), \
                patch.object(cli, "command") as command:
            cli.remove()
            command.assert_not_called()

    def test_uninstall_preserves_data_when_blender_was_removed_first(self):
        entitlement = self.data / "license" / "entitlement.dpapi"
        write(entitlement, b"sealed")
        self.lifecycle.install(self.a)
        self.lifecycle.blender = maintenance.BlenderCLI(
            self.root / "removed-blender.exe", allow_missing=True)
        self.lifecycle.uninstall()
        self.assertFalse(self.lifecycle.release("A").exists())
        self.assertFalse(self.lifecycle.runtime_path.exists())
        self.assertEqual(entitlement.read_bytes(), b"sealed")
        self.assertIn("extension-removal-deferred",
                      (self.data / "logs" / "maintenance.jsonl").read_text())

    def test_uninstall_accepts_full_size_release_manifest(self):
        self.lifecycle.install(self.a)
        package = self.lifecycle.release("A") / "package.json"
        manifest = json.loads(package.read_text())
        manifest["release_notes"] = "x" * 2_000_000
        package.write_text(json.dumps(manifest))
        self.assertGreater(package.stat().st_size, 2_000_000)
        self.lifecycle.uninstall()
        self.assertFalse(self.lifecycle.release("A").exists())
        self.assertFalse(self.lifecycle.current_path.exists())

    def test_large_identical_model_is_reused_by_hash(self):
        probe = self.root / "link-probe"
        probe.write_bytes(b"probe")
        try:
            os.link(probe, self.root / "link-target")
        except OSError:
            self.skipTest("Hardlinks unavailable in this filesystem sandbox")
        with patch.object(maintenance, "REUSE_MIN_BYTES", 1):
            self.lifecycle.install(self.a)
            self.lifecycle.install(self.b)
        first = self.lifecycle.release("A") / "models" / "sam3.pt"
        second = self.lifecycle.release("B") / "models" / "sam3.pt"
        self.assertTrue(os.path.samefile(first, second))
        first.unlink()
        self.assertEqual(second.read_bytes(), b"fixture")

    def test_different_model_hash_is_not_reused(self):
        target = self.b / "models" / "sam3.pt"
        target.write_bytes(b"different")
        manifest_path = self.b / "package.json"
        manifest = json.loads(manifest_path.read_text())
        row = next(item for item in manifest["files"] if item["path"] == "models/sam3.pt")
        row["bytes"] = target.stat().st_size
        row["sha256"] = release.sha256(target)
        manifest_path.write_text(json.dumps(manifest))
        with patch.object(maintenance, "REUSE_MIN_BYTES", 1):
            self.lifecycle.install(self.a)
            self.lifecycle.install(self.b)
        first = self.lifecycle.release("A") / "models" / "sam3.pt"
        second = self.lifecycle.release("B") / "models" / "sam3.pt"
        self.assertFalse(os.path.samefile(first, second))

    def test_damaged_previous_release_does_not_block_verified_update(self):
        self.lifecycle.install(self.a)
        (self.lifecycle.release("A") / "models" / "sam3.pt").write_bytes(b"damaged")
        self.assertEqual(self.lifecycle.install(self.b), "B")
        self.assertEqual(self.lifecycle.current()["active"], "B")
        self.assertEqual((self.lifecycle.release("B") / "models" / "sam3.pt").read_bytes(), b"fixture")

    def test_distribution_contains_exact_verified_payload(self):
        installer = self.root / "installer" / "StudioFreeMoCap.exe"
        write(installer, b"synthetic installer")
        output = self.root / "StudioFreeMoCap.zip"
        incomplete = fixture(self.root, "Core")
        (incomplete / "control" / "python.exe").unlink()
        manifest_path = incomplete / "package.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["files"] = [row for row in manifest["files"] if row["component"] != "control"]
        manifest_path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "Required component missing"):
            package_distribution.package(installer, incomplete, output)
        receipt = package_distribution.package(installer, self.a, output, test_fixture=True)
        self.assertFalse(output.is_relative_to(self.a))
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.read("payload/package.json"), (self.a / "package.json").read_bytes())
            self.assertEqual(archive.read(installer.name), installer.read_bytes())
            self.assertEqual(json.loads(archive.read("distribution.json")), receipt)
            self.assertEqual(len(archive.namelist()), receipt["payload_files"] + 3)
        self.assertTrue(receipt["test_fixture"])

    def test_customer_distribution_rejects_missing_compliance_bundle(self):
        installer = self.root / "installer" / "StudioFreeMoCap.exe"
        write(installer, b"synthetic installer")
        with self.assertRaises((FileNotFoundError, ValueError)):
            package_distribution.package(installer, self.a, self.root / "customer.zip")
        with self.assertRaisesRegex(ValueError, "Internal distribution requires"):
            package_distribution.package(installer, self.a, self.root / "internal.zip",
                                         internal_validation=True)

    def test_customer_documents_require_current_approval_and_exact_staged_bytes(self):
        source = self.root / "document-source"
        with patch.object(release, "ROOT", source):
            with self.assertRaisesRegex(ValueError, "owner-approved"):
                release.verify_customer_documents(self.a, maintenance.PRODUCT)
            pins = {}
            manifest = json.loads((self.a / "package.json").read_bytes())
            for name in release.CUSTOMER_DOCUMENTS:
                content = f"# Approved {name}\n".encode()
                pins[name] = hashlib.sha256(content).hexdigest()
                write(source / "docs" / name, content)
                rel = f"Customer-Documents/{name}"
                write(self.a / rel, content)
                manifest["files"].append(dict(path=rel, bytes=len(content), sha256=pins[name],
                                              component="Customer-Documents"))
            approval = dict(product_version=manifest["product_version"], approved_by="Fixture owner", sha256=pins)
            write(source / release.DOCUMENT_APPROVAL, json.dumps(approval).encode())
            write(self.a / "package.json", json.dumps(manifest).encode())
            self.assertEqual(release.verify_stage(self.a), manifest)
            release.verify_customer_documents(self.a, maintenance.PRODUCT)
            with self.assertRaisesRegex(ValueError, "does not match this release"):
                release.approved_customer_documents("different-version")

            name = release.CUSTOMER_DOCUMENTS[-1]
            write(source / "docs" / name, b"# Revised\n")
            with self.assertRaisesRegex(ValueError, "differs from owner-approved bytes"):
                release.verify_customer_documents(self.a, maintenance.PRODUCT)
            write(source / "docs" / name, b"# Provisional draft\n")
            with self.assertRaisesRegex(ValueError, "still a draft"):
                release.verify_customer_documents(self.a, maintenance.PRODUCT)
            write(source / "docs" / name, f"# Approved {name}\n".encode())
            content = b"# Substituted after approval\n"
            write(self.a / manifest["files"][-1]["path"], content)
            manifest["files"][-1].update(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
            write(self.a / "package.json", json.dumps(manifest).encode())
            with self.assertRaisesRegex(ValueError, "Staged customer document differs"):
                release.verify_customer_documents(self.a, maintenance.PRODUCT)

    def test_native_reference_skeleton_is_copied_hashed_and_verified(self):
        release.copy_character_templates(self.a)
        identity = json.loads((self.a / "engine" / "release.json").read_bytes())
        (self.a / "package.json").unlink()
        manifest = release.package_manifest(self.a, identity, "a" * 40, "b" * 40)
        template = runtime.CHARACTER_TEMPLATE_DIRECTORY / runtime.NATIVE_SKELETON_FILE
        members = {row["path"]: row for row in manifest["files"]}
        member = members[template.as_posix()]
        self.assertEqual(member["sha256"], release.sha256(ROOT / template))
        self.assertEqual(member["component"], "Customer-Documents")
        write(self.a / "package.json", json.dumps(manifest).encode())
        self.assertEqual(release.verify_stage(self.a), maintenance.verify_payload(self.a))
        installer = self.root / "installer" / "StudioFreeMoCap.exe"
        output = self.root / "template-fixture.zip"
        write(installer, b"synthetic installer")
        package_distribution.package(installer, self.a, output, test_fixture=True)
        with zipfile.ZipFile(output) as archive:
            for name in release.CHARACTER_TEMPLATE_FILES:
                rel = runtime.CHARACTER_TEMPLATE_DIRECTORY / name
                self.assertEqual(archive.read(f"payload/{rel.as_posix()}"), (ROOT / rel).read_bytes())

        files = self.a / runtime.CHARACTER_TEMPLATE_DIRECTORY
        write(files / "Owner Project.blend", b"This file cannot enter the package")
        with self.assertRaisesRegex(ValueError, "Forbidden staged file"):
            release.package_manifest(self.a, identity, "a" * 40, "b" * 40)
        (files / "Owner Project.blend").unlink()
        write(self.a / template, b"Substitute asset")
        member.update(bytes=(self.a / template).stat().st_size, sha256=release.sha256(self.a / template))
        write(self.a / "package.json", json.dumps(manifest).encode())
        with self.assertRaisesRegex(ValueError, "differs from the reviewed file"):
            release.verify_stage(self.a)

    def test_marked_customer_stage_rejects_missing_compliance_bundle(self):
        path = self.a / "package.json"
        manifest = json.loads(path.read_text())
        manifest["compliance_required"] = True
        path.write_text(json.dumps(manifest))
        with self.assertRaises((FileNotFoundError, ValueError)):
            release.verify_stage(self.a)

    def test_missing_dependency_and_private_source_fail_closed(self):
        (self.b / "models" / "sam3.pt").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.lifecycle.install(self.b)
        self.assertIsNone(self.lifecycle.current())
        self.assertFalse(self.lifecycle.runtime_path.exists())
        write(self.a / "engine" / "vta_core" / "secret.py", b"private source")
        with self.assertRaisesRegex(ValueError, "Private implementation source"):
            release.copy_engine(self.a / "engine", self.root / "copied-engine")

    def test_machine_local_configuration_cannot_be_staged(self):
        path = self.root / "package-tree" / "body" / "pyvenv.cfg"
        write(path, b"home = C:/developer/python")
        with self.assertRaisesRegex(ValueError, "Machine-local"):
            release.package_manifest(self.root / "package-tree", {"product_version": maintenance.PRODUCT,
                "build_id": "A", "fingerprint": "a" * 64}, "a" * 40, "b" * 40)

    def test_update_rollback_preserve_entitlement_and_project(self):
        license_path = self.data / "license" / "entitlement.dpapi"
        project = self.root / "owner" / "QA.blend"
        unrelated = self.program / "other.txt"
        write(license_path, b"sealed-fixture")
        write(project, b"owner-project")
        write(unrelated, b"other")
        self.assertEqual(self.lifecycle.install(self.a), "A")
        self.assertEqual(self.lifecycle.install(self.b), "B")
        self.assertEqual(self.lifecycle.current()["active"], "B")
        self.assertTrue(self.lifecycle.release("A").exists())
        self.assertEqual(self.lifecycle.rollback(), "A")
        self.assertEqual(self.lifecycle.current()["active"], "A")
        self.assertEqual(self.lifecycle.current()["previous"], "B")
        self.assertEqual(self.smokes, ["A", "B", "A"])
        self.lifecycle.uninstall()
        self.assertFalse(self.lifecycle.release("A").exists())
        self.assertFalse(self.lifecycle.release("B").exists())
        self.assertFalse(self.lifecycle.runtime_path.exists())
        self.assertEqual(license_path.read_bytes(), b"sealed-fixture")
        self.assertEqual(project.read_bytes(), b"owner-project")
        self.assertEqual(unrelated.read_bytes(), b"other")

    def test_failed_update_keeps_active_release(self):
        self.lifecycle.install(self.a)
        for checkpoint in ("stage", "smoke", "extension", "switch"):
            with self.assertRaises(RuntimeError):
                self.lifecycle.install(self.b, fail_after=checkpoint)
            self.assertEqual(self.lifecycle.current()["active"], "A")
            self.assertEqual(json.loads(self.lifecycle.runtime_path.read_text())["roots"]["engine"],
                             str(self.lifecycle.release("A") / "engine"))
            self.assertEqual(self.blender.installed, "A")
        self.blender.fail = True
        with self.assertRaisesRegex(RuntimeError, "Blender CLI"):
            self.lifecycle.install(self.b)
        self.assertEqual(self.lifecycle.current()["active"], "A")
        self.assertEqual(self.lifecycle.install(self.b), "B")

    def test_repair_restores_owned_file_only(self):
        self.lifecycle.install(self.a)
        target = self.lifecycle.release("A") / "models" / "sam3.pt"
        target.write_bytes(b"bad")
        owner = self.lifecycle.release("A") / "owner.blend"
        write(owner, b"preserve")
        license_path = self.data / "license" / "entitlement.dpapi"
        write(license_path, b"sealed-fixture")
        self.assertEqual(self.lifecycle.repair(self.a), ["models/sam3.pt"])
        self.assertEqual(target.read_bytes(), b"fixture")
        self.assertEqual(owner.read_bytes(), b"preserve")
        self.assertEqual(license_path.read_bytes(), b"sealed-fixture")

    def test_repair_rejects_linked_owned_destination(self):
        self.lifecycle.install(self.a)
        target = self.lifecycle.release("A") / "models" / "sam3.pt"
        target.unlink()
        outside = self.root / "outside.txt"
        write(outside, b"owner")
        try:
            target.symlink_to(outside)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        with self.assertRaisesRegex(ValueError, "Linked"):
            self.lifecycle.repair(self.a)
        self.assertEqual(outside.read_bytes(), b"owner")


if __name__ == "__main__":
    unittest.main()
