"""Exercise replay failures independently of outer archive authentication."""
import gzip
import io
import json
from pathlib import Path
import runpy
import shutil
import struct
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

REPLAY = runpy.run_path(str(Path(__file__).resolve().parents[1] / "replay-fabric-native.py"))
MEMBER = "extension.so"
LOCK = "pydantic_core-2.50.5/Cargo.lock"
CRATE = "example-1.0.0"


class FabricNativeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def wheel(self, entries):
        path = self.root / "test.whl"
        with warnings.catch_warnings(), zipfile.ZipFile(path, "w") as archive:
            warnings.filterwarnings("ignore", message="Duplicate name:", category=UserWarning)
            for name, data in entries:
                archive.writestr(name, data)
        return REPLAY["verified"](path, REPLAY["sha256"](path.read_bytes()))

    def tar(self, name, entries):
        path = self.root / name
        with tarfile.open(path, "w:gz") as archive:
            for member, data in entries:
                info = tarfile.TarInfo(member)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        return path

    def review_crates(self, sdist):
        development = [{"project": "pydantic-core", "source": {
            "filename": sdist.name, "sha256": REPLAY["sha256"](sdist.read_bytes()),
        }}]
        (self.root / "python-distributions.json.gz").write_bytes(
            gzip.compress(json.dumps(development).encode())
        )
        with patch.dict(REPLAY["crate_receipts"].__globals__, {"DEV": self.root}):
            return list(REPLAY["crate_receipts"](self.root, self.root, set()))

    def test_rejects_duplicate_zip_with_matching_digest(self):
        path = self.wheel([(MEMBER, b"unused"), ("untargeted", b"a"), ("untargeted", b"b")])
        for selected in ([MEMBER], None):
            with self.subTest(selected=selected), self.assertRaisesRegex(ValueError, "duplicate archive"):
                list(REPLAY["native_receipt"](path, selected, "x86_64"))

    def test_rejects_duplicate_sdist_lock_with_matching_digest(self):
        sdist = self.tar("source.tar.gz", [(LOCK, b"first"), (LOCK, b"second")])
        with self.assertRaisesRegex(ValueError, "duplicate archive member: source.tar.gz"):
            self.review_crates(sdist)

    def test_rejects_duplicate_crate_members_with_matching_digest(self):
        for duplicate in ("Cargo.toml", "LICENSE"):
            with self.subTest(duplicate=duplicate):
                crate = self.tar(f"{CRATE}.crate", [
                    (f"{CRATE}/Cargo.toml", b'[package]\nlicense = "MIT"\n'),
                    (f"{CRATE}/LICENSE", b"original"),
                    (f"{CRATE}/{duplicate}", b"replacement"),
                ])
                digest = REPLAY["sha256"](crate.read_bytes())
                lock = f'[[package]]\nname = "example"\nversion = "1.0.0"\nchecksum = "{digest}"\n'
                sdist = self.tar("source.tar.gz", [(LOCK, lock.encode())])
                with self.assertRaisesRegex(ValueError, "duplicate archive member: example-1.0.0.crate"):
                    self.review_crates(sdist)

    @unittest.skipUnless(shutil.which("readelf"), "GNU binutils readelf is required for ELF inspection")
    def test_rejects_real_wrong_elf_architecture_with_matching_digest(self):
        identity = b"\x7fELF\x02\x01\x01" + bytes(9)
        elf = identity + struct.pack("<HHIQQQIHHHHHH", 3, 62, 1, 0, 0, 0, 0, 64, 56, 0, 64, 0, 0)
        path = self.wheel([(MEMBER, elf)])
        with self.assertRaisesRegex(ValueError, "wrong ELF machine"):
            list(REPLAY["native_receipt"](path, [MEMBER], "aarch64"))
