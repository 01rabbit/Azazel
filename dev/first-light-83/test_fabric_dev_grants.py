import io
from pathlib import Path
import runpy
import tarfile
from tempfile import TemporaryDirectory
import unittest
import warnings
import zipfile

REPLAY = runpy.run_path(str(Path(__file__).resolve().parents[1] / "replay-fabric-dev-grants.py"))


class SourceNoticesTests(unittest.TestCase):
    def test_rejects_duplicate_tar_members(self):
        for name in ("project/LICENSE", "project/README"):
            with self.subTest(name=name):
                blob = io.BytesIO()
                with tarfile.open(fileobj=blob, mode="w:gz") as archive:
                    for data in (b"first", b"second"):
                        member = tarfile.TarInfo(name)
                        member.size = len(data)
                        archive.addfile(member, io.BytesIO(data))
                self.assert_duplicate("project.tar.gz", blob.getvalue(), name)

    def test_rejects_duplicate_zip_members(self):
        for name in ("project/LICENSE", "project/README"):
            with self.subTest(name=name):
                blob = io.BytesIO()
                with zipfile.ZipFile(blob, "w") as archive:
                    archive.writestr(name, b"first")
                    with warnings.catch_warnings():
                        warnings.filterwarnings("ignore", message="Duplicate name:", category=UserWarning)
                        archive.writestr(name, b"second")
                self.assert_duplicate("project.zip", blob.getvalue(), name)

    def assert_duplicate(self, filename, data, name):
        row = {"filename": filename, "bytes": len(data), "sha256": REPLAY["sha"](data)}
        with TemporaryDirectory() as directory:
            cache = Path(directory)
            (cache / filename).write_bytes(data)
            with self.assertRaises(ValueError) as error:
                REPLAY["source_notices"](row, cache)
            self.assertEqual(str(error.exception), f"duplicate archive member: {filename}/{name}")
