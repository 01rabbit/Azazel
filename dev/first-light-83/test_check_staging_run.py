"""An artifact ID is accepted only for the corresponding reviewed staging dispatch."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_staging_run import validate
from release_review import BASE, REPOSITORY, ReviewRefused


class StagingRunTest(unittest.TestCase):
    sha = "a" * 40
    stage_run = dict(id=23, repository={"full_name": REPOSITORY}, head_repository={"full_name": REPOSITORY},
               head_branch="main", head_sha=sha, path=".github/workflows/first-light-stage.yml",
               event="workflow_dispatch", status="completed", conclusion="success", run_attempt=1)
    artifact = dict(id=42, expired=False, workflow_run={"id": 23}, name=f"first-light-delivery-{sha}")

    jobs = {"jobs": [{"name": "stage", "conclusion": "success", "steps": [
        {"name": "Publish the verified delivery", "conclusion": "success"},
    ]}]}

    def check(self, run=None, artifact=None):
        responses = {f"{BASE}/actions/runs/23": run or self.stage_run,
                     f"{BASE}/actions/artifacts/42": artifact or self.artifact,
                     f"{BASE}/actions/runs/23/attempts/1/jobs": self.jobs}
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

    def test_cli_refuses_dry_run_and_unrelated_artifact(self):
        dry_run_jobs = {"jobs": [{"name": "stage", "conclusion": "success", "steps": [
            {"name": "Publish the verified delivery", "conclusion": "skipped"},
        ]}]}
        unrelated = {**self.artifact, "workflow_run": {"id": 25}}
        cases = (
            (self.stage_run, dry_run_jobs, unrelated, self.sha, "did not publish"),
            (self.stage_run, self.jobs, unrelated, self.sha, "unrelated"),
            ({**self.stage_run, "run_attempt": 2}, self.jobs, self.artifact, self.sha, "fresh staging dispatch"),
            (self.stage_run, self.jobs, self.artifact, "b" * 40, "reviewed main commit"),
            (self.stage_run, self.jobs, self.artifact, self.sha, None),
        )
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            gh = root / "gh"
            gh.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "print(json.dumps(json.loads(os.environ['STAGING_FIXTURE'])[sys.argv[-1]]))\n"
            )
            gh.chmod(0o700)
            for run, jobs, artifact, merge_commit, refusal in cases:
                with self.subTest(run=run, jobs=jobs, artifact=artifact, refusal=refusal):
                    responses = {f"{BASE}/actions/runs/23": run,
                                 f"{BASE}/actions/runs/23/attempts/1/jobs": jobs,
                                 f"{BASE}/actions/artifacts/42": artifact}
                    result = subprocess.run(
                        [sys.executable, "-B", str(Path(__file__).with_name("check_staging_run.py")),
                         "23", "42", merge_commit],
                        env={**os.environ, "PATH": f"{root}{os.pathsep}{os.environ['PATH']}",
                             "STAGING_FIXTURE": json.dumps(responses)},
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, int(refusal is not None), result.stderr)
                    if refusal is not None:
                        self.assertIn(refusal, result.stderr)
