"""Small fail-closed checks for the customer compliance sidecar."""
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from tools import studiofree_compliance as compliance

ROOT = Path(__file__).resolve().parents[1]


class ComplianceTests(unittest.TestCase):
    def test_paths_cannot_escape_source_bundle(self):
        for name in ("../secret", "C:/secret", "/secret", "a//b", "a\\b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                compliance.safe(name)

    def test_empty_upstream_source_archive_is_rejected(self):
        work = ROOT / ".build/test-temp"
        work.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=work) as directory:
            archive = Path(directory) / "empty.tar.xz"
            with tarfile.open(archive, "w:xz"):
                pass
            with self.assertRaisesRegex(ValueError, "Empty corresponding-source"):
                compliance._source_archive(archive)

    def test_codec_inventory_requires_both_reduced_pins_and_rejects_extras(self):
        pins = json.loads(compliance.LOCK.read_text(encoding="utf-8"))["opencv_ffmpeg"]
        files = [{"path": row["dll_path"], "sha256": row["dll_sha256"]} for row in pins.values()]
        compliance.verify_codec_inventory(files)
        restricted = {**files[0], "sha256": pins["analysis"]["upstream_dll_sha256"]}
        extra = {"path": "engine/libavcodec-61.dll", "sha256": files[0]["sha256"]}
        avif = {"path": "body/Lib/site-packages/PIL/_avif.cp312-win_amd64.pyd", "sha256": files[0]["sha256"]}
        for inventory in (files[1:], [restricted, files[1]], [*files, extra], [*files, avif]):
            with self.assertRaisesRegex(ValueError, "pinned reduced-codec"):
                compliance.verify_codec_inventory(inventory)

    def test_all_reviewed_native_exclusions_are_named(self):
        self.assertEqual(len(compliance.EXCLUDED_NATIVE), 5)
        self.assertEqual({Path(name).name for name in compliance.EXCLUDED_NATIVE},
                         {"nvperf_host.dll", "nvrtc64_130_0.alt.dll",
                          "nvrtc64_120_0.alt.dll", "cusolverMg64_11.dll",
                          "cusolverMg64_12.dll"})


if __name__ == "__main__":
    unittest.main()
