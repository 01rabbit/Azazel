import hashlib
import io
from pathlib import Path
import runpy
import tarfile
from tempfile import TemporaryDirectory
import unittest


REPLAY = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "replay-deception-sealed-source.py")
)


class SealedReplayTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_duplicate_json_keys_rejected_at_any_level(self):
        receipt = self.root / "receipt.json"
        for value in ('{"sources": [], "sources": []}', '{"sources": [{"project": 1, "project": 2}]}'):
            with self.subTest(value=value):
                receipt.write_text(value)
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    REPLAY["load_receipt"](receipt)

    def test_repeated_input_filename_rejected_across_source_and_wheel(self):
        receipt = {
            "sources": [{"project": "reference", "filename": "input.tar.gz"}],
            "wheels": [{"project": "dependency", "filename": "input.tar.gz"}],
        }
        with self.assertRaisesRegex(ValueError, "duplicate input filename"):
            REPLAY["replay"](self.root, self.root / "output.json", receipt)

    def test_repeated_input_project_rejected_after_normalization(self):
        receipt = {
            "sources": [{"project": "Package.Name", "filename": "src.tar.gz"}],
            "wheels": [{"project": "package_name", "filename": "wheel.whl"}],
        }
        with self.assertRaisesRegex(ValueError, "duplicate input project"):
            REPLAY["replay"](self.root, self.root / "output.json", receipt)

    def test_duplicate_normalized_archive_member_rejected(self):
        archive = self.make_archive("reference/LICENSE", "reference/./LICENSE")
        destination = self.root / "unpacked"
        with self.assertRaisesRegex(ValueError, "duplicate normalized source archive path"):
            REPLAY["unpack_source"](archive, destination)
        self.assertFalse(destination.exists())

    def test_unsafe_archive_paths_rejected_before_extraction(self):
        destination = self.root / "unpacked"
        for member in (
            "/reference/LICENSE", "reference/../LICENSE", "reference//LICENSE",
            "reference/./LICENSE", r"reference\LICENSE", "reference/line\nbreak",
        ):
            with self.subTest(member=member):
                archive = self.make_archive(member)
                with self.assertRaisesRegex(ValueError, "unsafe or non-normalized"):
                    REPLAY["unpack_source"](archive, destination)
                self.assertFalse(destination.exists())

    def test_archive_digest_rejected_for_same_size_input(self):
        archive = self.make_archive("reference/LICENSE")
        staged = self.root / "staged"
        staged.mkdir()
        data = archive.read_bytes()
        row = {
            "filename": archive.name,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        archive.write_bytes(bytes([data[0] ^ 1]) + data[1:])
        with self.assertRaisesRegex(ValueError, "input differs from receipt"):
            REPLAY["stage_input"](row, self.root, staged)

    def test_incorrect_canonical_payload_does_not_create_destination(self):
        candidate = self.root / "candidate.json"
        destination = self.root / "output.json"
        expected = b'{"value":1}'
        receipt = {
            "canonical_payload_bytes": len(expected),
            "canonical_payload_sha256": hashlib.sha256(expected).hexdigest(),
        }
        for actual in (b'{"value":2}', b"{}"):
            with self.subTest(actual=actual):
                candidate.write_bytes(actual)
                with self.assertRaisesRegex(ValueError, "canonical payload differs"):
                    REPLAY["publish_payload"](candidate, destination, receipt)
                self.assertFalse(destination.exists())

    def make_archive(self, *names):
        archive = self.root / "source.tar"
        with tarfile.open(archive, mode="w") as handle:
            for name in names:
                entry = tarfile.TarInfo(name)
                entry.size = 1
                handle.addfile(entry, io.BytesIO(b"x"))
        return archive
