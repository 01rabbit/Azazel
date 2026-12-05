"""An artifact ID is accepted only for the corresponding reviewed staging dispatch."""

import unittest

from check_staging_run import validate
from release_review import BASE, REPOSITORY, ReviewRefused


class StagingRunTest(unittest.TestCase):
    sha = "a" * 40
    stage_run = dict(id=23, repository={"full_name": REPOSITORY}, head_repository={"full_name": REPOSITORY},
               head_branch="main", head_sha=sha, path=".github/workflows/first-light-stage.yml",
               event="workflow_dispatch", status="completed", conclusion="success")
    artifact = dict(id=42, expired=False, workflow_run={"id": 23}, name=f"first-light-delivery-{sha}")

    def check(self, run=None, artifact=None):
        responses = {f"{BASE}/actions/runs/23": run or self.stage_run,
                     f"{BASE}/actions/artifacts/42": artifact or self.artifact}
        validate("23", "42", self.sha, responses.__getitem__)

    def test_matching_immutable_delivery(self):
        self.check()

    def test_rejects_workflow_run_mismatch(self):
        for field, value in dict(id=24, repository={"full_name": "other/Azazel"},
                                 head_repository={"full_name": "other/Azazel"}, head_branch="preview",
                                 head_sha="b" * 40, path=".github/workflows/pages.yml",
                                 event="pull_request", status="in_progress", conclusion="failure").items():
            with self.subTest(field=field), self.assertRaises(ReviewRefused):
                self.check(run={**self.stage_run, field: value})

    def test_rejects_artifact_mismatch(self):
        for field, value in dict(id=43, expired=True, workflow_run={"id": 25},
                                 name="github-pages").items():
            with self.subTest(field=field), self.assertRaises(ReviewRefused):
                self.check(artifact={**self.artifact, field: value})

    def test_rejects_malformed_ids_before_network(self):
        for run, artifact, sha in (("", "42", self.sha), ("23", "0", self.sha),
                                   ("../runs", "42", self.sha), ("23", "42", "main")):
            with self.subTest(run=run, artifact=artifact, sha=sha), self.assertRaises(ReviewRefused):
                validate(run, artifact, sha, lambda _: self.fail("unexpected GitHub request"))
