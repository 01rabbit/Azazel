import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def script(name):
    path = Path(__file__).resolve().parents[1] / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SourceInventoryTest(unittest.TestCase):
    def test_stable_archive_and_drift_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args]).decode().strip()
            git("init", "-q")
            (repo / "LICENSE").write_bytes(b"example\n")
            (repo / "copy").symlink_to("LICENSE")
            git("add", "LICENSE", "copy")
            git("-c", "user.name=fixture", "-c", "user.email=fixture@example.org",
                "commit", "-qm", "initial")
            pin = git("rev-parse", "HEAD")
            out = repo / "source.gz"
            command = [sys.executable, str(Path(__file__).resolve().parents[1] / "source-sbom.py"),
                       tmp, "example", pin, str(out)]
            subprocess.run(command, check=True)
            original = out.read_bytes()
            subprocess.run(command, check=True)
            self.assertEqual(original, out.read_bytes())
            spdx = json.loads(gzip.decompress(original))
            self.assertEqual(spdx["packages"][0]["versionInfo"], pin)
            self.assertEqual(spdx["files"][1]["checksums"][1]["checksumValue"],
                             hashlib.sha256(b"LICENSE").hexdigest())
            rows = []
            for line in git("ls-tree", "-r", pin).splitlines():
                mode, kind, oid, name = line.split()
                rows.append(dict(path=name, type=kind, mode=mode, sha=oid))
            tree = dict(truncated=False, tree=rows)
            def query(endpoint):
                if "/git/trees/" in endpoint:
                    return tree
                if "/commits/" in endpoint:
                    return {"sha": "changed", "commit": {"tree": {"sha": "new-tree"}}}
                return {"default_branch": "main"}
            compare = script("audit-source-drift").compare
            self.assertEqual(compare("example", pin, spdx, query), [])
            rows[0]["mode"] = "100755"
            rows.pop()
            self.assertEqual(compare("example", pin, spdx, query), ["LICENSE", "copy"])
            tree["truncated"] = True
            with self.assertRaisesRegex(ValueError, "truncated"):
                compare("example", pin, spdx, query)
