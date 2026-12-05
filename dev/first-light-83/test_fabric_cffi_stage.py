"""Check notice pairing and malformed CFFI staging directories."""
import hashlib
from pathlib import Path
import runpy
import tempfile
import unittest

STAGE = runpy.run_path(str(Path(__file__).resolve().parents[1] / "stage-fabric-cffi.py"))
NAME = "cffi-test.whl"


class CffiStageTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.source = root / "source"
        self.source.mkdir()
        self.destination = root / "delivery"
        self.wheel = self.source / NAME
        self.wheel.write_bytes(b"reviewed wheel")
        self.wheels = {NAME: hashlib.sha256(self.wheel.read_bytes()).hexdigest()}

    def stage(self):
        STAGE["stage"](self.source, self.destination, self.wheels)
        return self.destination / STAGE["NOTICE_NAME"]

    def test_stages_original_notice_and_exact_wheel(self):
        notice = self.stage()
        self.assertEqual(hashlib.sha256(notice.read_bytes()).hexdigest(), STAGE["NOTICE_SHA256"])
        self.assertEqual((self.destination / NAME).read_bytes(), self.wheel.read_bytes())
        STAGE["verify"](self.destination, self.wheels)
        with self.assertRaises(FileExistsError):
            self.stage()
        STAGE["verify"](self.destination, self.wheels)

    def test_refuses_unpaired_or_changed_notice(self):
        notice = self.stage()
        original = notice.read_bytes()
        notice.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            STAGE["verify"](self.destination, self.wheels)
        notice.write_bytes(b"X" + original[1:])
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            STAGE["verify"](self.destination, self.wheels)

    def test_refuses_changed_wheel_without_publishing_destination(self):
        self.wheel.write_bytes(b"modified wheel")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.stage()
        self.assertFalse(self.destination.exists())

    def test_refuses_extra_path_and_notice_symlink(self):
        notice = self.stage()
        extra = self.destination / "extra"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "extra"):
            STAGE["verify"](self.destination, self.wheels)
        extra.unlink()
        notice.unlink()
        notice.symlink_to(STAGE["EVIDENCE"] / STAGE["NOTICE_NAME"])
        with self.assertRaisesRegex(ValueError, "regular file"):
            STAGE["verify"](self.destination, self.wheels)
