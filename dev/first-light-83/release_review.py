"""Require GitHub review of the exact candidate before release readiness."""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from urllib.parse import quote

from verify import DEFAULT_INDEX, POLICY, REPOSITORIES, read_json


REPOSITORY = "01rabbit/Azazel"
BASE = f"repos/{REPOSITORY}"
MAIN = "main"
SHA = re.compile(r"[0-9a-f]{40}")
EFFECTIVE_STATES = {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}
AUTHORIZED_PERMISSIONS = {"admin", "maintain", "write"}


class ReviewRefused(ValueError):
    """The nominated candidate could not be tied to a trusted review."""


def require(condition, reason):
    if not condition:
        raise ReviewRefused(reason)


def github(endpoint, *, pages=False):
    command = ["gh", "api", "--hostname", "github.com"]
    if pages:
        command.append("--paginate")
    response = subprocess.check_output([*command, endpoint], stderr=subprocess.DEVNULL, text=True)
    if not pages:
        return json.loads(response)
    # Older gh releases emit one JSON value per page without an outer array.
    decoder = json.JSONDecoder()
    offset = 0
    result = []
    while offset < len(response):
        while offset < len(response) and response[offset].isspace():
            offset += 1
        if offset < len(response):
            page, offset = decoder.raw_decode(response, offset)
            require(isinstance(page, list), "GitHub review page is not a list")
            result.append(page)
    return result


def timestamp(value):
    require(isinstance(value, str) and value.endswith("Z"), "GitHub timestamp missing")
    return datetime.fromisoformat(value)


def latest_reviews(pages):
    latest = {}
    for page in pages:
        for review in page:
            if review["state"] not in EFFECTIVE_STATES:
                require(review["state"] in {"COMMENTED", "PENDING"}, "unknown review state")
                continue
            user = review.get("user")
            if user is None:
                continue  # A deleted user cannot authorize readiness.
            key = (timestamp(review["submitted_at"]), review["id"])
            if user["id"] not in latest or key > latest[user["id"]][0]:
                latest[user["id"]] = (key, review)
    return latest.values()


def trusted_release(pr_number, expected_sha, environment, api=github):
    require(re.fullmatch(r"[1-9][0-9]*", pr_number) is not None, "positive PR number required")
    require(SHA.fullmatch(expected_sha) is not None, "full lowercase commit SHA required")
    require(environment.get("GITHUB_SHA") == expected_sha, "candidate differs from workflow commit")
    require(
        environment.get("GITHUB_REPOSITORY") == REPOSITORY
        and environment.get("GITHUB_REF") == f"refs/heads/{MAIN}"
        and environment.get("GITHUB_REF_PROTECTED") == "true",
        "workflow must run on the protected Azazel main ref",
    )

    repository = api(BASE)
    branch = api(f"{BASE}/branches/{MAIN}")
    require(
        repository["full_name"] == REPOSITORY
        and repository["default_branch"] == MAIN
        and branch["name"] == MAIN
        and branch["protected"] is True,
        "GitHub did not confirm protected default main",
    )

    pull = api(f"{BASE}/pulls/{pr_number}")
    require(
        pull["number"] == int(pr_number)
        and pull["merged"] is True
        and pull["base"]["ref"] == MAIN
        and pull["base"]["repo"]["full_name"] == REPOSITORY
        and pull["merge_commit_sha"] == expected_sha,
        "PR did not merge the nominated commit into Azazel main",
    )
    head_sha = pull["head"]["sha"]
    require(SHA.fullmatch(head_sha) is not None, "PR head commit missing")
    head = api(f"{BASE}/git/commits/{head_sha}")
    merge = api(f"{BASE}/git/commits/{expected_sha}")
    require(
        head["sha"] == head_sha
        and merge["sha"] == expected_sha
        and SHA.fullmatch(head["tree"]["sha"]) is not None
        and head["tree"]["sha"] == merge["tree"]["sha"],
        "reviewed PR head tree differs from the nominated merge tree",
    )

    merge_time = timestamp(pull["merged_at"])
    approved = False
    reviews = api(f"{BASE}/pulls/{pr_number}/reviews?per_page=100", pages=True)
    for (submitted, _), review in latest_reviews(reviews):
        user = review["user"]
        if (
            review["state"] == "DISMISSED"
            or user["type"] != "User"
            or user["id"] == pull["user"]["id"]
            or user["login"].lower().endswith("[bot]")
        ):
            continue
        if review["state"] == "APPROVED" and (
            review["commit_id"] != head_sha or submitted > merge_time
        ):
            continue
        login = quote(user["login"], safe="")
        permission = api(f"{BASE}/collaborators/{login}/permission")
        if permission["user"]["id"] != user["id"] or permission["permission"] not in AUTHORIZED_PERMISSIONS:
            continue
        require(review["state"] != "CHANGES_REQUESTED", "an authorized reviewer still requests changes")
        approved = True
    require(approved, "no effective approval on the exact PR head from an authorized independent human")


def verify_upstream_pins(index, policy, api=github):
    pins = index["repositories"]
    require(
        isinstance(pins, dict) and isinstance(policy, dict)
        and pins.keys() == policy.keys() == REPOSITORIES,
        "source pins must cover the canonical Azazel repositories",
    )
    upstream_pins = {}

    def add_pin(repo, commit, tree, label):
        require(
            isinstance(repo, str) and repo in REPOSITORIES
            and isinstance(commit, str) and SHA.fullmatch(commit) is not None
            and isinstance(tree, str) and SHA.fullmatch(tree) is not None,
            f"{label}: invalid source repository, commit or Git tree pin",
        )
        require(
            upstream_pins.setdefault((repo, commit), tree) == tree,
            f"{label}: conflicting Git tree pins for the same source commit",
        )

    for repo in sorted(REPOSITORIES):
        add_pin(repo, pins[repo]["commit"], policy[repo]["tree"], repo)
        for profile, settings in policy[repo]["profiles"].items():
            if "artifact_source" not in settings:
                continue
            source = settings["artifact_source"]
            label = f"{repo}/{profile}"
            require(
                isinstance(source, dict) and source.keys() == {"repository", "commit", "tree"},
                f"{label}: invalid artifact source pin",
            )
            add_pin(source["repository"], source["commit"], source["tree"], label)

    for (repo, commit), tree in sorted(upstream_pins.items()):
        endpoint = f"repos/01rabbit/{repo}/git/commits/{commit}"
        upstream = api(endpoint)
        require(
            upstream["url"] == f"https://api.github.com/{endpoint}"
            and upstream["sha"] == commit
            and upstream["tree"]["sha"] == tree,
            f"{repo}: canonical upstream commit or Git tree differs from audit pin",
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr_number")
    parser.add_argument("expected_sha")
    args = parser.parse_args(argv)
    try:
        trusted_release(args.pr_number, args.expected_sha, os.environ)
        verify_upstream_pins(read_json(DEFAULT_INDEX), read_json(POLICY))
    except ReviewRefused as error:
        print(f"Release review refused: {error}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        print("Release review refused: GitHub review evidence unavailable or malformed", file=sys.stderr)
        return 1
    print("Verified exact merged candidate, authorized PR review, and upstream source pins.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
