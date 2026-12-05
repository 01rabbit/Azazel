"""Regression checks for the offline Debian recipient verification path."""

import hashlib
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


GATEWAY = Path(__file__).resolve().parents[2] / "docs/first-light-audit/evidence/gateway"
SCRIPT = GATEWAY / "fetch-debian-prereqs-source.py"
spec = importlib.util.spec_from_file_location("fetch_sources", SCRIPT)
fetch_sources = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch_sources)


class OfflineDelivery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.binary = self.root / "receipt-bin"
        self.binary.write_bytes(b"volume")
        self.delivery = self.root / "source"
        self.folder = self.delivery / "src@1"
        self.folder.mkdir(parents=True)
        self.file = self.folder / "src.dsc"
        self.file.write_bytes(b"source")
        self.tasks = [("src@1", {"name": "src.dsc", "size": 6,
                                 "sha256": hashlib.sha256(b"source").hexdigest()})]
        digest = hashlib.sha256(b"volume").hexdigest()
        (self.root / "reviewed-artifacts.sha256").write_text(
            f"{digest}  pilot-prereqs-uefi-amd64-v2.tar\n"
        )
        pin = patch.object(fetch_sources, "MANIFEST", self.root / "manifest.json")
        pin.start()
        self.addCleanup(pin.stop)

    def verify(self):
        fetch_sources.verify_delivery("debian-uefi-amd64", self.binary, self.delivery, self.tasks)

    def test_valid_volume_and_source(self):
        self.verify()

    def test_other_binary_refused(self):
        self.binary.write_bytes(b"change")
        with self.assertRaisesRegex(ValueError, "Binary volume digest"):
            self.verify()

    def test_same_size_modification_and_missing_file_refused(self):
        self.file.write_bytes(b"change")
        with self.assertRaisesRegex(ValueError, "Delivered source"):
            self.verify()
        self.file.unlink()
        with self.assertRaisesRegex(ValueError, "Delivered source"):
            self.verify()

    def test_symlinked_package_directory_and_member_refused(self):
        moved = self.root / "moved"
        self.folder.rename(moved)
        self.folder.symlink_to(moved, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Delivered source"):
            self.verify()
        self.folder.unlink()
        self.folder.mkdir()
        self.file.symlink_to(moved / self.file.name)
        with self.assertRaisesRegex(ValueError, "Delivered source"):
            self.verify()

    def test_cli_rejects_missing_binary_without_creating_destination(self):
        absent = self.root / "absent"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "debian-wifi-amd64", str(absent),
             "--verify-delivery", str(self.root / "missing-volume")],
            capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("regular binary volume", result.stderr)
        self.assertFalse(absent.exists())
