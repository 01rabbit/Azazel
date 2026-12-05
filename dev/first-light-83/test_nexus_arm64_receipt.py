from io import BytesIO
import unittest
from unittest.mock import patch
import warnings
from zipfile import ZipFile

import nexus_arm64_receipt as receipt


def artifact():
    return {
        "id": receipt.ARTIFACT_ID,
        "name": f"arm64-cp313-lab-evidence-{receipt.SOURCE_COMMIT}",
        "digest": f"sha256:{receipt.ZIP_SHA256}",
        "workflow_run": {
            "id": receipt.RUN_ID,
            "repository_id": receipt.REPOSITORY_ID,
            "head_repository_id": receipt.REPOSITORY_ID,
            "head_branch": "main",
            "head_sha": receipt.SOURCE_COMMIT,
        },
    }


def wheel(entries):
    payload = BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with ZipFile(payload, mode="w") as archive:
            for name, content in entries:
                archive.writestr(name, content)
    payload.seek(0)
    return payload


class ReceiptTests(unittest.TestCase):
    def test_rejects_ambiguous_wheel_zip(self):
        payload = wheel([("LICENSE", "first"), ("LICENSE", "second")])
        with self.assertRaisesRegex(ValueError, "duplicate wheel ZIP member"):
            receipt.wheel_record(payload, "example.whl")

    def test_rejects_duplicate_manifest_paths_and_requirements(self):
        row = {"path": "wheels/example.whl", "kind": "wheel", "requirement": "example==1"}
        with self.assertRaisesRegex(ValueError, "duplicate manifest path"):
            receipt.wheel_members([row, row])
        with self.assertRaisesRegex(ValueError, "duplicate manifest requirement"):
            receipt.wheel_members([row, {**row, "path": "wheels/other.whl"}])

    def test_rejects_duplicate_json_keys(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            receipt.read_json(b'{"commit":"first","commit":"second"}')

    def test_rejects_duplicate_normalized_lock_packages(self):
        checksum = "a" * 64
        data = (f"Test_Wheel==1 --hash=sha256:{checksum}\n"
                f"test-wheel==2 --hash=sha256:{checksum}\n").encode()
        with self.assertRaisesRegex(ValueError, "duplicate lock package"):
            receipt.lock_entries(data)

    def test_rejects_wrong_run_source_or_artifact_identity(self):
        for field in ("id", "repository_id", "head_repository_id", "head_branch", "head_sha"):
            with self.subTest(field=field):
                meta = artifact()
                meta["workflow_run"][field] = "other"
                with self.assertRaisesRegex(ValueError, "unexpected Actions run source"):
                    receipt.check_artifact(meta, b"")
        meta = artifact()
        meta["id"] += 1
        with self.assertRaisesRegex(ValueError, "unexpected Actions artifact identity"):
            receipt.check_artifact(meta, b"")

    def test_rejects_forged_digest_even_when_bytes_match_metadata(self):
        raw = b"not the reviewed artifact"
        meta = artifact()
        meta["digest"] = f"sha256:{receipt.digest(raw)}"
        with self.assertRaisesRegex(ValueError, "Actions artifact digest mismatch"):
            receipt.check_artifact(meta, raw)

    def test_rejects_wrong_zip_bytes_even_with_reviewed_metadata(self):
        with self.assertRaisesRegex(ValueError, "Actions artifact digest mismatch"):
            receipt.check_artifact(artifact(), b"wrong archive bytes")

    def test_readelf_runs_in_the_c_locale(self):
        payload = wheel([("LICENSE", "license"), ("example.so", b"native")])
        with patch.dict(receipt.os.environ, {"LC_ALL": "ja_JP.UTF-8"}), patch.object(
            receipt.subprocess, "check_output", return_value="  Machine: AArch64\n"
        ) as command:
            receipt.wheel_record(payload, "example.whl")
        self.assertEqual(command.call_args.kwargs["env"]["LC_ALL"], "C")
