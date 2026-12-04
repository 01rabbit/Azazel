from unittest import TestCase
from unittest.mock import patch

import release_review as release


HEAD = "a" * 40
MERGE = "b" * 40
TREE = "c" * 40
MERGED_AT = "2026-12-04T12:30:00Z"
REVIEWED_AT = "2026-12-04T12:00:00Z"
BASE = release.BASE
REVIEWS = f"{BASE}/pulls/42/reviews?per_page=100"


def account(login, identity, kind="User"):
    return {"login": login, "id": identity, "type": kind}


def review(identity=1, *, state="APPROVED", user=None, commit=HEAD, submitted=REVIEWED_AT):
    return {"id": identity, "state": state, "user": account("reviewer", 2) if user is None else user,
            "commit_id": commit, "submitted_at": submitted}


class ReleaseReviewTests(TestCase):
    def setUp(self):
        self.environment = {
            "GITHUB_SHA": MERGE,
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_REF_PROTECTED": "true",
            "GITHUB_REPOSITORY": release.REPOSITORY,
        }
        self.pr = {
            "number": 42, "merged": True, "merged_at": MERGED_AT, "merge_commit_sha": MERGE,
            "base": {"ref": "main", "repo": {"full_name": release.REPOSITORY}},
            "head": {"sha": HEAD}, "user": account("author", 1),
        }
        self.data = {
            BASE: {"full_name": release.REPOSITORY, "default_branch": "main"},
            f"{BASE}/branches/main": {"name": "main", "protected": True},
            f"{BASE}/pulls/42": self.pr,
            f"{BASE}/git/commits/{HEAD}": {"sha": HEAD, "tree": {"sha": TREE}},
            f"{BASE}/git/commits/{MERGE}": {"sha": MERGE, "tree": {"sha": TREE}},
            REVIEWS: [[review()]],
            f"{BASE}/collaborators/reviewer/permission": {
                "user": account("reviewer", 2), "permission": "write",
            },
        }
        self.calls = []

    def api(self, endpoint, *, pages=False):
        self.calls.append((endpoint, pages))
        return self.data[endpoint]

    def verify(self):
        release.trusted_release("42", MERGE, self.environment, self.api)

    def test_review_accepts_exact_merged_tree(self):
        self.verify()
        self.assertIn((REVIEWS, True), self.calls)

    def test_workflow_identity_is_verified_before_api_calls(self):
        for field, invalid in (
            ("GITHUB_REPOSITORY", "someone/fork"),
            ("GITHUB_REF", "refs/tags/main"),
            ("GITHUB_REF_PROTECTED", "false"),
            ("GITHUB_SHA", HEAD),
        ):
            with self.subTest(field=field), patch.dict(self.environment, {field: invalid}):
                with self.assertRaises(release.ReviewRefused):
                    self.verify()
        self.assertEqual(self.calls, [])

    def test_main_must_be_default_and_protected(self):
        self.data[BASE]["default_branch"] = "development"
        with self.assertRaisesRegex(release.ReviewRefused, "protected default main"):
            self.verify()
        self.data[BASE]["default_branch"] = "main"
        self.data[f"{BASE}/branches/main"]["protected"] = False
        with self.assertRaisesRegex(release.ReviewRefused, "protected default main"):
            self.verify()

    def test_wrong_merge_or_target_is_refused(self):
        for patch_fields in ({"merged": False}, {"merge_commit_sha": HEAD},
                             {"base": {"ref": "next", "repo": {"full_name": release.REPOSITORY}}}):
            with self.subTest(fields=patch_fields), patch.dict(self.pr, patch_fields):
                with self.assertRaisesRegex(release.ReviewRefused, "did not merge"):
                    self.verify()

    def test_merge_tree_must_match_head_tree(self):
        self.data[f"{BASE}/git/commits/{MERGE}"]["tree"]["sha"] = "d" * 40
        with self.assertRaisesRegex(release.ReviewRefused, "differs from"):
            self.verify()

    def test_stale_late_self_and_bot_approvals_do_not_count(self):
        cases = (
            review(commit="d" * 40), review(submitted="2026-12-04T13:00:00Z"),
            review(user=account("author", 1)), review(user=account("bot", 2, "Bot")),
            review(user=account("test[bot]", 2)),
        )
        for invalid in cases:
            with self.subTest(review=invalid):
                self.data[REVIEWS] = [[invalid]]
                with self.assertRaisesRegex(release.ReviewRefused, "no effective"):
                    self.verify()

    def test_read_only_or_different_account_permission_does_not_count(self):
        permission = self.data[f"{BASE}/collaborators/reviewer/permission"]
        for update in ({"permission": "read"}, {"user": account("reviewer", 7)}):
            with self.subTest(update=update), patch.dict(permission, update):
                with self.assertRaisesRegex(release.ReviewRefused, "no effective"):
                    self.verify()

    def test_later_comment_does_not_clear_approval(self):
        self.data[REVIEWS].append([review(2, state="COMMENTED")])
        self.verify()

    def test_latest_dismissal_or_request_for_changes_revokes_approval(self):
        for state in ("DISMISSED", "CHANGES_REQUESTED"):
            with self.subTest(state=state):
                self.data[REVIEWS] = [[review(2, state=state)], [review()]]
                with self.assertRaises(release.ReviewRefused):
                    self.verify()
                self.data[REVIEWS].append([review(3)])
                self.verify()

    def test_authorized_changes_requested_blocks_another_approval(self):
        change = review(2, state="CHANGES_REQUESTED", user=account("maintainer", 3))
        self.data[REVIEWS].append([change])
        self.data[f"{BASE}/collaborators/maintainer/permission"] = {
            "user": account("maintainer", 3), "permission": "maintain",
        }
        with self.assertRaisesRegex(release.ReviewRefused, "still requests changes"):
            self.verify()

    def test_gh_pages_support_multiple_unwrapped_json_values(self):
        with patch.object(release.subprocess, "check_output", return_value='[{"id": 1}][{"id": 2}]\n'):
            self.assertEqual(release.github(REVIEWS, pages=True), [[{"id": 1}], [{"id": 2}]])

    def test_malformed_api_fails_closed_at_cli(self):
        with patch.dict(release.os.environ, self.environment, clear=True), patch.object(
            release.subprocess, "check_output", return_value="not json",
        ):
            self.assertEqual(release.main(["42", MERGE]), 1)
