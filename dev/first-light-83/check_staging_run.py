"""Verify the requested Actions artifact belongs to the reviewed staging run."""

import re
import sys

from release_review import BASE, REPOSITORY, SHA, github, require


def validate(run_id, artifact_id, commit, api=github):
    require(all(re.fullmatch(r"[1-9][0-9]*", value) for value in (run_id, artifact_id)),
            "positive staging run and artifact IDs required")
    require(SHA.fullmatch(commit), "full reviewed commit required")
    run = api(f"{BASE}/actions/runs/{run_id}")
    require(
        run["id"] == int(run_id)
        and run["repository"]["full_name"] == run["head_repository"]["full_name"] == REPOSITORY
        and run["head_branch"] == "main" and run["head_sha"] == commit
        and run["path"] == ".github/workflows/first-light-stage.yml"
        and run["event"] == "workflow_dispatch"
        and run["status"] == "completed" and run["conclusion"] == "success",
        "a successful staging dispatch on the reviewed main commit is required",
    )
    artifact = api(f"{BASE}/actions/artifacts/{artifact_id}")
    require(
        artifact["id"] == int(artifact_id) and artifact["expired"] is False
        and artifact["workflow_run"]["id"] == int(run_id)
        and artifact["name"] == f"first-light-delivery-{commit}",
        "staged artifact is expired, unrelated or incorrectly named",
    )


if __name__ == "__main__":
    validate(*sys.argv[1:])
