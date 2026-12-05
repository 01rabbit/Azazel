from contextlib import redirect_stdout
import gzip
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify


LOAD_CF20_OWNER_APPROVAL = verify.load_cf20_owner_approval


class VerifierTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.policy_path = self.root / "policy.json"
        self.index_path = self.root / "index.json"
        self.evidence_dir = self.root / "evidence"
        self.evidence_dir.mkdir()
        self.checksum_path = self.evidence_dir / "evidence.sha256"
        self.write("evidence/license-sidecar.txt", "Auxiliary fixture evidence")
        sidecar = self.evidence_dir / "license-sidecar.txt"
        self.checksum_line = f"{verify.sha256(sidecar)}  {sidecar.name}\n"
        self.checksum_path.write_text(self.checksum_line, encoding="utf-8")
        policy_patch = patch.object(verify, "POLICY", self.policy_path)
        policy_patch.start()
        self.addCleanup(policy_patch.stop)
        approval_patch = patch.object(verify, "load_cf20_owner_approval", return_value=None)
        approval_patch.start()
        self.addCleanup(approval_patch.stop)
        self.commit = "a" * 40
        self.source_bytes = b"source fixture"
        header = f"blob {len(self.source_bytes)}\0".encode()
        self.source_blob = hashlib.sha1(header + self.source_bytes).hexdigest()
        tree = b"100644 source.txt\0" + bytes.fromhex(self.source_blob)
        self.source_tree = hashlib.sha1(f"tree {len(tree)}\0".encode() + tree).hexdigest()
        self.profile_spec = {"architecture": "amd64", "disposition": "distribution"}
        self.policy = {
            repo: {"classification": "active", "tree": self.source_tree, "profiles": {"amd64": self.profile_spec}}
            for repo in verify.REPOSITORIES
        }
        self.review = self.write("open.md", "Fixture only. Audit incomplete.")
        self.index = {
            "schema_version": 1,
            "repositories": {
                repo: {
                    "classification": "active",
                    "commit": self.commit,
                    "profiles": {"amd64": {
                        **self.profile_spec, "status": "blocked", "reason": "Audit incomplete",
                        "evidence": {"review": self.review.copy(),
                                     "source": self.source(repo, self.commit)},
                    }},
                }
                for repo in verify.REPOSITORIES
            },
            "candidates": {
                name: {"decision": "pending", "reason": "Owner review pending",
                       "evidence": {"review": self.review.copy()}}
                for name in verify.CANDIDATES
            },
        }
        self.profile = self.index["repositories"]["Azazel-Edge"]["profiles"]["amd64"]

    def write(self, name, content):
        if not isinstance(content, str):
            content = json.dumps(content)
        data = content.encode()
        (self.root / name).write_bytes(data)
        return {"path": name, "sha256": hashlib.sha256(data).hexdigest()}

    def source(self, repo, commit):
        name = f"evidence/source/{repo}.spdx.json.gz"
        data = gzip.compress(json.dumps({
            "spdxVersion": "SPDX-2.3",
            "documentDescribes": ["SPDXRef-Source"],
            "packages": [{
                "SPDXID": "SPDXRef-Source", "name": repo, "versionInfo": commit,
                "filesAnalyzed": True,
                "packageVerificationCode": {"packageVerificationCodeValue":
                    hashlib.sha1(hashlib.sha1(self.source_bytes).hexdigest().encode()).hexdigest()},
            }],
            "files": [{
                "SPDXID": "SPDXRef-File", "fileName": "./source.txt",
                "checksums": [
                    {"algorithm": "SHA1", "checksumValue": hashlib.sha1(self.source_bytes).hexdigest()},
                    {"algorithm": "SHA256", "checksumValue": hashlib.sha256(self.source_bytes).hexdigest()},
                ],
                "comment": f"git mode 100644, blob {self.source_blob}",
            }],
            "relationships": [{"spdxElementId": "SPDXRef-Source", "relationshipType": "CONTAINS",
                               "relatedSpdxElement": "SPDXRef-File"}],
        }).encode())
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
        self.refresh_source_manifest()
        return {"path": name, "sha256": hashlib.sha256(data).hexdigest()}

    def refresh_source_manifest(self):
        lines = [
            f"{verify.sha256(path)}  {path.relative_to(self.evidence_dir).as_posix()}\n"
            for path in sorted((self.evidence_dir / "source").glob("*.spdx.json.gz"))
        ]
        self.checksum_path.write_text(self.checksum_line + "".join(lines), encoding="utf-8")

    def save(self):
        self.write("policy.json", self.policy)
        self.write("index.json", self.index)

    def verify(self):
        self.save()
        return verify.verify(self.index_path)

    def test_blocked_index_is_integrity_valid_but_readiness_fails(self):
        self.save()
        for mode, exit_code in (("integrity", 0), ("readiness", 1)):
            argv = ["verify.py", mode, "--index", str(self.index_path)]
            with patch("sys.argv", argv), redirect_stdout(io.StringIO()) as output:
                self.assertEqual(verify.main(), exit_code)
            self.assertIn("Evidence integrity passed.", output.getvalue())
            self.assertEqual("software audit gate blocked" in output.getvalue(), mode == "readiness")

    def test_absent_repository_rejected(self):
        del self.index["repositories"]["Azazel-Zero"]
        with self.assertRaisesRegex(verify.InvalidEvidence, "Azazel-Zero"):
            self.verify()

    def test_absent_policy_repository_rejected(self):
        del self.policy["Azazel-Zero"]
        del self.index["repositories"]["Azazel-Zero"]
        with self.assertRaisesRegex(verify.InvalidEvidence, "policy repositories"):
            self.verify()

    def test_absent_architecture_rejected(self):
        self.policy["Azazel-Edge"]["profiles"]["arm64"] = {
            "architecture": "arm64", "disposition": "distribution",
        }
        with self.assertRaisesRegex(verify.InvalidEvidence, "arm64"):
            self.verify()

    def test_absent_candidate_rejected(self):
        del self.index["candidates"]["YARA-X"]
        with self.assertRaisesRegex(verify.InvalidEvidence, "YARA-X"):
            self.verify()

    def test_changed_artifact_rejected(self):
        self.write("open.md", "Evidence changed after indexing")
        with self.assertRaisesRegex(verify.InvalidEvidence, "SHA-256 mismatch"):
            self.verify()

    def test_missing_artifact_rejected(self):
        (self.root / "open.md").unlink()
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing, unsafe"):
            self.verify()

    def test_unindexed_sidecar_change_rejected(self):
        self.write("evidence/license-sidecar.txt", "Changed after checksum generation")
        with self.assertRaisesRegex(verify.InvalidEvidence, "SHA-256 mismatch for license-sidecar"):
            self.verify()

    def test_unlisted_evidence_rejected(self):
        self.write("evidence/unlisted.txt", "Missing from manifest")
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing paths.*unlisted.txt"):
            self.verify()

    def test_absent_manifest_entry_target_rejected(self):
        (self.evidence_dir / "license-sidecar.txt").unlink()
        self.write("evidence/new.txt", "Replacement")
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected paths.*license-sidecar"):
            self.verify()

    def test_duplicate_manifest_path_rejected(self):
        self.checksum_path.write_text(self.checksum_line * 2, encoding="utf-8")
        with self.assertRaisesRegex(verify.InvalidEvidence, "duplicate evidence manifest path"):
            self.verify()

    def test_manifest_cannot_list_itself(self):
        self.checksum_path.write_text(
            self.checksum_line + ("0" * 64) + "  evidence.sha256\n", encoding="utf-8",
        )
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected paths.*evidence.sha256"):
            self.verify()

    def test_missing_evidence_manifest_rejected(self):
        self.checksum_path.unlink()
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing or unsafe evidence manifest"):
            self.verify()

    def test_manifest_rejects_directory_symlinks(self):
        (self.evidence_dir / "alias").symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(verify.InvalidEvidence, "symlink in evidence directory: alias"):
            self.verify()

    def test_manifest_rejects_path_traversal(self):
        broken = self.checksum_line.replace("license-sidecar.txt", "../license-sidecar.txt")
        self.checksum_path.write_text(broken, encoding="utf-8")
        with self.assertRaisesRegex(verify.InvalidEvidence, "normalized relative path"):
            self.verify()

    def test_symlink_rejected(self):
        (self.root / "alias.md").symlink_to(self.root / "open.md")
        self.profile["evidence"]["review"]["path"] = "alias.md"
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing, unsafe"):
            self.verify()

    def test_path_traversal_rejected(self):
        self.profile["evidence"]["review"]["path"] = "../open.md"
        with self.assertRaisesRegex(verify.InvalidEvidence, "normalized relative path"):
            self.verify()

    def test_duplicate_index_key_rejected(self):
        self.save()
        data = self.index_path.read_text()
        self.index_path.write_text(data.replace('"schema_version": 1', '"schema_version": 1, "schema_version": 1'))
        with self.assertRaisesRegex(verify.InvalidEvidence, "duplicate JSON key"):
            verify.verify(self.index_path)

    def test_profile_cannot_be_promoted_by_status_change(self):
        self.profile["status"] = "verified"
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing keys"):
            self.verify()

    def test_distribution_cannot_be_excluded(self):
        self.profile["status"] = "excluded"
        with self.assertRaisesRegex(verify.InvalidEvidence, "profile requires an audit"):
            self.verify()

    def test_candidate_cannot_be_adopted_without_proof(self):
        self.index["candidates"]["Zeek"]["decision"] = "adopted"
        with self.assertRaisesRegex(verify.InvalidEvidence, "implementation.*regression"):
            self.verify()

    def adopt_candidate(self, repo="Azazel-Edge", *, change_regression=None):
        name = "Sigma"
        scope = {"candidate": name, "decision": "adopted"}
        implementation = {repo: self.commit}
        regression = {
            "scope": scope,
            "commits": implementation.copy(),
            "suites": [{
                "repository": repo, "suite": "candidate unit tests",
                "command": "python3 -m unittest discover", "passed": 10,
                "failed": 0, "skipped": 1, "skip_reason": "Optional device fixture unavailable",
            }],
        }
        if change_regression is not None:
            regression = change_regression(regression)
        artifacts = {
            kind: self.write(f"{name}-{kind}.md", f"Fixture {kind} evidence")
            for kind in ("design", "implementation")
        }
        artifacts["regression"] = self.write(f"{name}-regression.json", regression)
        review = self.write(f"{name}-review.json", {
            "scope": scope,
            "reviewer": "Fixture reviewer",
            "result": "accepted",
            "open_items": [],
            "artifacts": artifacts,
            "checks": {
                "design": "passed",
                "implementation": implementation,
                "regression": "passed",
            },
        })
        self.index["candidates"][name] = {
            "decision": "adopted",
            "reason": "Fixture-only adoption decision",
            "evidence": {**artifacts, "review": review},
        }

    def test_adopted_candidate_with_regression_evidence_can_close(self):
        self.adopt_candidate()
        self.assertFalse(any(item.startswith("Sigma:") for item in self.verify()))

    def test_adopted_candidate_rejects_archived_implementation(self):
        repo = "Azazel-Zero"
        self.index["repositories"][repo]["classification"] = "archived"
        self.policy[repo]["classification"] = "archived"
        self.adopt_candidate(repo)
        with self.assertRaisesRegex(verify.InvalidEvidence, "implementation repository must be active"):
            self.verify()

    def test_adopted_candidate_rejects_opaque_regression(self):
        self.adopt_candidate(change_regression=lambda _: "passed")
        with self.assertRaisesRegex(verify.InvalidEvidence, "Sigma-regression.json"):
            self.verify()

    def test_adopted_candidate_rejects_empty_regression(self):
        self.adopt_candidate(change_regression=lambda record: dict(record, suites=[]))
        with self.assertRaisesRegex(verify.InvalidEvidence, "no test suites"):
            self.verify()

    def test_adopted_candidate_rejects_failed_and_all_skipped_suites(self):
        for counts in ({"passed": 10, "failed": 1}, {"passed": 0, "failed": 0}):
            with self.subTest(counts=counts):
                def change(record):
                    record["suites"][0].update(counts)
                    return record
                self.adopt_candidate(change_regression=change)
                with self.assertRaisesRegex(verify.InvalidEvidence, "unsuccessful or empty suite"):
                    self.verify()

    def test_adopted_candidate_rejects_unexplained_skips(self):
        def change(record):
            record["suites"][0]["skip_reason"] = ""
            return record
        self.adopt_candidate(change_regression=change)
        with self.assertRaisesRegex(verify.InvalidEvidence, "skip reason.*expected text"):
            self.verify()

    def test_adopted_candidate_rejects_regression_from_another_commit(self):
        self.adopt_candidate(change_regression=lambda record: dict(record, commits={"Azazel-Edge": "b" * 40}))
        with self.assertRaisesRegex(verify.InvalidEvidence, "regression: implementation pin mismatch"):
            self.verify()

    def test_adopted_candidate_with_stale_implementation_pin_rejected(self):
        self.adopt_candidate()
        self.index["repositories"]["Azazel-Edge"]["commit"] = "b" * 40
        self.profile["evidence"]["source"] = self.source("Azazel-Edge", "b" * 40)
        with self.assertRaisesRegex(verify.InvalidEvidence, "implementation commit does not match"):
            self.verify()

    def nominated_candidate(self, name="Suricata", *, change_pins=None, nomination_path=None,
                            change_nomination=None):
        nomination_ref = verify.SURICATA_NOMINATION
        filename = nomination_path or nomination_ref["path"]
        audit_root = Path(verify.__file__).resolve().parents[2] / verify.DEFAULT_INDEX.parent
        nomination = (audit_root / nomination_ref["path"]).read_text(encoding="utf-8")
        pins = {
            "Azazel-Edge": json.loads(nomination)["edge_revision"],
            "Azazel-Nexus": json.loads(nomination)["nexus_revision"],
        }
        if change_pins:
            change_pins(pins)
        if change_nomination:
            nomination = change_nomination(nomination)
        (self.root / filename).parent.mkdir(parents=True, exist_ok=True)
        scope = {"candidate": name, "decision": "adopted"}
        if name == "Suricata":
            scope["nomination_sha256"] = nomination_ref["sha256"]
        artifacts = {
            "nomination": self.write(filename, nomination),
            "design": self.write("nomination-design.md", "Fixture design"),
            "implementation": self.write("nomination-implementation.md", "Fixture implementation"),
            "regression": self.write("nomination-regression.json", {
                "scope": scope,
                "commits": pins,
                "suites": [{
                    "repository": repo, "suite": "Gateway regression suite",
                    "command": "pytest", "passed": 1, "failed": 0, "skipped": 0,
                    "skip_reason": None,
                } for repo in pins],
            }),
        }
        review = self.write("nomination-review.json", {
            "scope": scope, "reviewer": "Fixture reviewer", "result": "accepted", "open_items": [],
            "artifacts": artifacts,
            "checks": {"design": "passed", "implementation": pins, "regression": "passed"},
        })
        return {"decision": "adopted", "reason": "Fixture adoption", "evidence": {**artifacts, "review": review}}

    def test_suricata_accepts_both_exact_nominated_pins(self):
        entry = self.nominated_candidate()
        self.assertIsNone(verify.verify_candidate(self.root, "Suricata", entry, self.index["repositories"]))

    def test_suricata_rejects_an_inactive_implementing_repository(self):
        entry = self.nominated_candidate()
        self.index["repositories"]["Azazel-Nexus"]["classification"] = "archived"
        with self.assertRaisesRegex(verify.InvalidEvidence, "implementation repository must be active"):
            verify.verify_candidate(self.root, "Suricata", entry, self.index["repositories"])

    def test_suricata_rejects_other_nomination_bytes_or_path(self):
        for options in ({"change_nomination": lambda text: text + "\n"},
                        {"nomination_path": "alternate-nomination.json"}):
            with self.subTest(options=options):
                entry = self.nominated_candidate(**options)
                with self.assertRaisesRegex(verify.InvalidEvidence, "exact owner-nominated"):
                    verify.verify_candidate(self.root, "Suricata", entry, self.index["repositories"])

    def test_suricata_rejects_partial_swapped_or_audit_implementation_pins(self):
        for change in (lambda pins: pins.pop("Azazel-Nexus"),
                       lambda pins: pins.update({"Azazel-Nexus": pins["Azazel-Edge"]}),
                       lambda pins: pins.update({"Azazel-Nexus": self.commit})):
            with self.subTest(change=change):
                entry = self.nominated_candidate(change_pins=change)
                with self.assertRaisesRegex(verify.InvalidEvidence, "both nominated Edge and Nexus"):
                    verify.verify_candidate(self.root, "Suricata", entry, self.index["repositories"])

    def test_other_candidate_cannot_reuse_nomination_instead_of_audit_pins(self):
        entry = self.nominated_candidate("Zeek")
        with self.assertRaisesRegex(verify.InvalidEvidence, "does not match the audit pin"):
            verify.verify_candidate(self.root, "Zeek", entry, self.index["repositories"])

    def cf20_owner_decision_fixture(self):
        audit_root = Path(verify.__file__).resolve().parents[2] / verify.DEFAULT_INDEX.parent
        index = verify.read_json(audit_root / "index.json")
        entry = index["candidates"]["Zeek"]
        for ref in entry["evidence"].values():
            destination = self.root / ref["path"]
            destination.parent.mkdir(exist_ok=True, parents=True)
            destination.write_bytes((audit_root / ref["path"]).read_bytes())
        # Exercise the production entry point with Zeek first so the generic
        # pending entries for these fixtures never mask its failure.
        self.index["candidates"] = {"Zeek": entry, **{
            name: other for name, other in self.index["candidates"].items() if name != "Zeek"
        }}
        return entry

    def test_cf20_rejects_missing_or_replaced_owner_receipt(self):
        self.cf20_owner_decision_fixture()
        receipt = self.root / verify.CF20_OWNER_APPROVAL["path"]
        receipt.unlink()
        with patch.object(verify, "load_cf20_owner_approval", LOAD_CF20_OWNER_APPROVAL):
            with self.assertRaisesRegex(verify.InvalidEvidence, "CF-20 owner approval.*missing"):
                self.verify()
            receipt.write_text('{"approval": "replacement"}', encoding="utf-8")
            with self.assertRaisesRegex(verify.InvalidEvidence, "CF-20 owner approval.*SHA-256 mismatch"):
                self.verify()

    def test_cf20_rejects_removing_or_replacing_approval_reference(self):
        entry = self.cf20_owner_decision_fixture()
        with patch.object(verify, "load_cf20_owner_approval", LOAD_CF20_OWNER_APPROVAL):
            del entry["evidence"]["owner_approval"]
            with self.assertRaisesRegex(verify.InvalidEvidence, "Zeek:.*exact CF-20 owner approval"):
                self.verify()
            entry["evidence"]["owner_approval"] = self.review
            with self.assertRaisesRegex(verify.InvalidEvidence, "Zeek:.*exact CF-20 owner approval"):
                self.verify()

    def test_cf20_rejects_replacing_decision_packet(self):
        entry = self.cf20_owner_decision_fixture()
        entry["evidence"]["design"] = self.review
        with patch.object(verify, "load_cf20_owner_approval", LOAD_CF20_OWNER_APPROVAL):
            with self.assertRaisesRegex(verify.InvalidEvidence, "Zeek:.*approved CF-20 decision packet"):
                self.verify()

    def test_cf20_rejects_downgrading_or_changing_an_approved_decision(self):
        entry = self.cf20_owner_decision_fixture()
        with patch.object(verify, "load_cf20_owner_approval", LOAD_CF20_OWNER_APPROVAL):
            for decision in ("pending", "adopted", "rejected"):
                with self.subTest(decision=decision):
                    entry["decision"] = decision
                    with self.assertRaisesRegex(verify.InvalidEvidence, "Zeek:.*approved CF-20 disposition"):
                        self.verify()

    def accept_profile(self, disposition="distribution"):
        self.profile.update(status="verified", disposition=disposition)
        self.policy["Azazel-Edge"]["profiles"]["amd64"] = dict(self.profile_spec, disposition=disposition)
        self.scope = {
            "repository": "Azazel-Edge", "commit": self.commit, "profile": "amd64",
            "architecture": "amd64", "disposition": disposition, "status": "verified",
        }
        self.shipped = "Fixture-only delivered bytes"
        artifacts = {
            "source": self.profile["evidence"]["source"],
            "shipped_fixture": self.write("fixture.tar.gz", self.shipped),
            "grant_fixture": self.write("original-grant.txt", "Original fixture grant"),
            "proof_notice": self.write("notice.txt", "Fixture notice"),
            "licenses": self.write("licenses.json", {
                "scope": self.scope,
                "components": {"SPDXRef-fixture": {"conclusion": "MIT", "grants": ["grant_fixture"]}},
            }),
            "obligations": self.write("obligations.json", {
                "scope": self.scope, "components": {"SPDXRef-fixture": {
                    "status": "satisfied", "reason": "Included notice", "evidence": ["proof_notice"],
                }},
            }),
        }
        digest = artifacts["shipped_fixture"]["sha256"]
        artifacts["sbom"] = self.write("sbom.json", {
            "spdxVersion": "SPDX-2.3", "SPDXID": "SPDXRef-DOCUMENT",
            "dataLicense": "CC0-1.0",
            "name": "Test fixture",
            "creationInfo": {"created": "2026-12-04T00:00:00Z", "creators": ["Tool: Test fixture"]},
            "documentDescribes": ["SPDXRef-fixture"],
            "packages": [{"SPDXID": "SPDXRef-fixture", "name": "fixture.tar.gz",
                          "downloadLocation": "NOASSERTION", "licenseConcluded": "MIT",
                          "checksums": [{"algorithm": "SHA256", "checksumValue": digest}]}],
        })
        if disposition == "source-only":
            del artifacts["shipped_fixture"]
        else:
            artifacts["artifacts"] = self.write("distribution.json", {
                "scope": self.scope,
                "artifacts": [{"name": "fixture.tar.gz", "sha256": digest, "size": len(self.shipped),
                               "architecture": "amd64", "spdx_id": "SPDXRef-fixture",
                               "delivery": {"kind": "indexed", "path": "fixture.tar.gz"}}],
            })
        self.accepted = {
            "scope": self.scope, "reviewer": "Fixture reviewer", "result": "accepted",
            "open_items": [], "artifacts": artifacts,
            "checks": {
                "coverage": {name: {"status": "audited", "reason": "Test fixture"}
                             for name in verify.DISTRIBUTION_KINDS},
                "license_review": "passed", "obligations": "passed",
            },
        }
        self.profile["evidence"] = {
            **artifacts, "review": self.write("review.json", self.accepted),
        }

    def replace_verified_artifact(self, kind, filename, document):
        ref = self.write(filename, document)
        self.accepted["artifacts"][kind] = ref
        self.profile["evidence"][kind] = ref
        self.profile["evidence"]["review"] = self.write("review.json", self.accepted)

    def nominate_artifact_source(self):
        self.accept_profile()
        producer = {"repository": "Azazel-Edge", "commit": "b" * 40, "tree": "c" * 40}
        self.policy["Azazel-Edge"]["profiles"]["amd64"]["artifact_source"] = producer
        return producer

    def test_distribution_accepts_distinct_nominated_producer_pin(self):
        producer = self.nominate_artifact_source()
        document = json.loads((self.root / "distribution.json").read_text())
        document["artifact_source"] = producer
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        self.assertFalse(any(item.startswith("Azazel-Edge/") for item in self.verify()))

    def test_distribution_rejects_missing_nominated_producer_pin(self):
        self.nominate_artifact_source()
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing keys.*artifact_source"):
            self.verify()

    def test_distribution_rejects_wrong_nominated_producer_pin(self):
        producer = self.nominate_artifact_source()
        document = json.loads((self.root / "distribution.json").read_text())
        for field, wrong in (("repository", "Azazel-MIO"), ("commit", self.commit), ("tree", self.source_tree)):
            with self.subTest(field=field):
                document["artifact_source"] = dict(producer, **{field: wrong})
                self.replace_verified_artifact("artifacts", "distribution.json", document)
                with self.assertRaisesRegex(verify.InvalidEvidence, "artifact source pin mismatch"):
                    self.verify()

    def test_distribution_rejects_manifest_producer_dropped_from_policy(self):
        producer = self.nominate_artifact_source()
        document = json.loads((self.root / "distribution.json").read_text())
        document["artifact_source"] = producer
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        del self.policy["Azazel-Edge"]["profiles"]["amd64"]["artifact_source"]
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected keys.*artifact_source"):
            self.verify()

    def test_blocked_profile_checks_required_artifact_producer_source(self):
        profile_policy = self.policy["Azazel-Edge"]["profiles"]["amd64"] = dict(self.profile_spec)
        producer = {"repository": "Azazel-MIO", "commit": self.commit, "tree": self.source_tree}
        profile_policy.update({"artifact_source": producer, "artifact_source_inventory": True})
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing artifact producer source SBOM"):
            self.verify()

        canonical = self.index["repositories"]["Azazel-MIO"]["profiles"]["amd64"]["evidence"]["source"]
        self.profile["evidence"]["artifact_source_inventory"] = canonical
        with self.assertRaisesRegex(verify.InvalidEvidence, "artifact producer source SBOM must use canonical path"):
            self.verify()

        producer_path = f"evidence/source/Azazel-MIO-{self.commit}.spdx.json.gz"
        (self.root / producer_path).write_bytes((self.root / canonical["path"]).read_bytes())
        self.refresh_source_manifest()
        self.profile["evidence"]["artifact_source_inventory"] = dict(canonical, path=producer_path)
        self.assertTrue(any(item.startswith("Azazel-Edge/") for item in self.verify()))

        producer["tree"] = "d" * 40
        with self.assertRaisesRegex(verify.InvalidEvidence, "artifact producer.*tree"):
            self.verify()

    def test_distribution_manifest_must_list_artifacts(self):
        self.accept_profile()
        self.replace_verified_artifact("artifacts", "distribution.json",
                                       {"scope": self.scope, "artifacts": []})
        with self.assertRaisesRegex(verify.InvalidEvidence, "no shipped artifacts"):
            self.verify()

    def test_distribution_manifest_rejects_wrong_architecture(self):
        self.accept_profile()
        path = self.root / "distribution.json"
        document = json.loads(path.read_text())
        document["artifacts"][0]["architecture"] = "arm64"
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "architecture mismatch"):
            self.verify()

    def test_distribution_manifest_rejects_missing_digest(self):
        self.accept_profile()
        path = self.root / "distribution.json"
        document = json.loads(path.read_text())
        del document["artifacts"][0]["sha256"]
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing keys.*sha256"):
            self.verify()

    def test_indexed_shipped_manifest_requires_separate_file(self):
        self.accept_profile()
        document = json.loads((self.root / "distribution.json").read_text())
        document["artifacts"][0]["delivery"]["path"] = "absent.tar.gz"
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "indexed shipped bytes missing"):
            self.verify()

    def test_indexed_shipped_size_must_match(self):
        self.accept_profile()
        document = json.loads((self.root / "distribution.json").read_text())
        document["artifacts"][0]["size"] += 1
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "shipped size mismatch"):
            self.verify()

    def stage_fixture(self, origin="https://example.org/releases/fixture.tar.gz"):
        self.accept_profile()
        document = json.loads((self.root / "distribution.json").read_text())
        artifact = document["artifacts"][0]
        artifact["delivery"] = {"kind": "staged", "path": "fixture.tar.gz", "origin": origin}
        self.replace_verified_artifact("artifacts", "distribution.json", document)
        record = {key: artifact[key] for key in ("name", "size", "sha256")}
        record["origin"] = origin
        self.plan = {"fixture.tar.gz": record}
        self.replace_verified_artifact("retrieval", "retrieval.json", {
            "scope": self.scope, "verification": "Fixture proof", "artifacts": self.plan,
        })

    def stage_bundle_member(self, *, member="wheels/fixture.tar.gz", with_receipt=True):
        origin = {"bundle_sha256": "a" * 64, "member": member}
        self.stage_fixture(origin)
        artifact = self.plan["fixture.tar.gz"]
        receipt = {
            "scope": self.scope,
            "bundles": {"a" * 64: {
                "provenance": "Fixture audit of a private immutable handoff bundle",
                "members": {member: {"size": artifact["size"], "sha256": artifact["sha256"]}},
            }},
        }
        if with_receipt:
            self.replace_verified_artifact("bundle_receipt", "bundle.json", receipt)
        return receipt

    def test_private_bundle_member_requires_matching_locally_staged_bytes(self):
        self.stage_bundle_member()
        self.save()
        plan = {}
        blockers = verify.verify(self.index_path, staging_plan=plan)
        self.assertEqual(plan, self.plan)
        self.assertTrue(any("stage and verify" in blocker for blocker in blockers))
        stage = self.root / "staged"
        stage.mkdir()
        target = stage / "fixture.tar.gz"
        target.write_text(self.shipped, encoding="utf-8")
        blockers = verify.verify(self.index_path, artifact_dir=stage)
        self.assertFalse(any(blocker.startswith("Azazel-Edge/") for blocker in blockers))
        target.write_text("x" * len(self.shipped), encoding="utf-8")
        with self.assertRaisesRegex(verify.InvalidEvidence, "staged shipped digest mismatch"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_private_bundle_origin_rejects_unsafe_member_paths(self):
        for member in ("../wheel.whl", "/wheel.whl", "some//wheel.whl", "C:/wheel.whl", "demo\nwheel.whl"):
            with self.subTest(member=member):
                self.stage_bundle_member(member=member)
                with self.assertRaisesRegex(verify.InvalidEvidence, "bundle member.*relative path"):
                    self.verify()

    def test_private_bundle_origin_requires_receipt(self):
        self.stage_bundle_member(with_receipt=False)
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing keys.*bundle_receipt"):
            self.verify()

    def test_private_bundle_receipt_rejects_outer_digest_mismatch(self):
        receipt = self.stage_bundle_member()
        receipt["bundles"]["b" * 64] = receipt["bundles"].pop("a" * 64)
        self.replace_verified_artifact("bundle_receipt", "bundle.json", receipt)
        with self.assertRaisesRegex(verify.InvalidEvidence, "bundle receipt outer digests"):
            self.verify()

    def test_private_bundle_receipt_rejects_member_digest_or_size_mismatch(self):
        for change in ({"sha256": "b" * 64}, {"size": 1}):
            with self.subTest(change=change):
                receipt = self.stage_bundle_member()
                receipt["bundles"]["a" * 64]["members"]["wheels/fixture.tar.gz"].update(change)
                self.replace_verified_artifact("bundle_receipt", "bundle.json", receipt)
                with self.assertRaisesRegex(verify.InvalidEvidence, "size or digest mismatch"):
                    self.verify()

    def test_staged_artifact_requires_local_release_bytes(self):
        self.stage_fixture()
        self.save()
        plan = {}
        missing = verify.verify(self.index_path, staging_plan=plan)
        self.assertEqual(self.plan, plan)
        self.assertTrue(any("stage and verify" in blocker for blocker in missing))
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "fixture.tar.gz").write_text(self.shipped, encoding="utf-8")
        blockers = verify.verify(self.index_path, artifact_dir=stage)
        self.assertFalse(any(blocker.startswith("Azazel-Edge/") for blocker in blockers))

    def test_stage_plan_cli_emits_json_without_staged_bytes(self):
        self.stage_fixture()
        self.save()
        argv = ["verify.py", "stage-plan", "--index", str(self.index_path)]
        with patch("sys.argv", argv), redirect_stdout(io.StringIO()) as output:
            self.assertEqual(verify.main(), 0)
        self.assertEqual(json.loads(output.getvalue()), self.plan)

    def test_staged_artifact_rejects_extra_file(self):
        self.stage_fixture()
        self.save()
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "fixture.tar.gz").write_text(self.shipped, encoding="utf-8")
        (stage / "unreviewed.bin").write_bytes(b"Not part of the approved staging plan")
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected paths.*unreviewed.bin"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_staging_rejects_unplanned_symlink(self):
        self.save()
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "alias").symlink_to(self.root / "missing")
        with self.assertRaisesRegex(verify.InvalidEvidence, "symlink in staging directory"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_empty_plan_accepts_absent_or_empty_staging_directory(self):
        self.save()
        stage = self.root / "stage"
        expected = verify.verify(self.index_path)
        self.assertEqual(verify.verify(self.index_path, artifact_dir=stage), expected)
        stage.mkdir()
        self.assertEqual(verify.verify(self.index_path, artifact_dir=stage), expected)
        (stage / "unplanned").mkdir()
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected staged directory"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_empty_plan_rejects_existing_staged_files(self):
        self.save()
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "unreviewed.bin").write_bytes(b"Not part of the empty plan")
        with self.assertRaisesRegex(verify.InvalidEvidence, "unexpected paths.*unreviewed.bin"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_staged_artifact_rejects_changed_bytes(self):
        self.stage_fixture()
        self.save()
        stage = self.root / "stage"
        stage.mkdir()
        (stage / "fixture.tar.gz").write_text("x" * len(self.shipped), encoding="utf-8")
        with self.assertRaisesRegex(verify.InvalidEvidence, "staged shipped digest mismatch"):
            verify.verify(self.index_path, artifact_dir=stage)

    def test_staged_artifact_rejects_mismatched_retrieval_evidence(self):
        self.stage_fixture()
        document = json.loads((self.root / "retrieval.json").read_text())
        document["artifacts"]["fixture.tar.gz"]["origin"] = "https://example.com/other"
        self.replace_verified_artifact("retrieval", "retrieval.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "retrieval evidence does not bind"):
            self.verify()

    def test_spdx_rejects_unrelated_artifact_digest(self):
        self.accept_profile()
        document = json.loads((self.root / "sbom.json").read_text())
        document["packages"][0]["checksums"][0]["checksumValue"] = "a" * 64
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "shipped package SHA256 mismatch"):
            self.verify()

    def test_spdx_rejects_unrelated_artifact_root(self):
        self.accept_profile()
        document = json.loads((self.root / "sbom.json").read_text())
        document["documentDescribes"] = ["SPDXRef-Other"]
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "documentDescribes"):
            self.verify()

    def test_spdx_rejects_orphan_package(self):
        self.accept_profile()
        document = json.loads((self.root / "sbom.json").read_text())
        document["packages"].append({
            "SPDXID": "SPDXRef-Orphan", "name": "unrelated package",
            "downloadLocation": "NOASSERTION", "licenseConcluded": "MIT",
        })
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "outside the shipped closure"):
            self.verify()

    def test_distribution_rejects_missing_original_grant(self):
        self.accept_profile()
        document = json.loads((self.root / "licenses.json").read_text())
        document["components"]["SPDXRef-fixture"]["grants"] = ["proof_notice"]
        self.replace_verified_artifact("licenses", "licenses.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing indexed evidence"):
            self.verify()

    def test_distribution_rejects_missing_obligation_proof(self):
        self.accept_profile()
        document = json.loads((self.root / "obligations.json").read_text())
        document["components"]["SPDXRef-fixture"]["evidence"] = []
        self.replace_verified_artifact("obligations", "obligations.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "fulfillment evidence missing"):
            self.verify()

    def edit_source(self, changes):
        ref = self.profile["evidence"]["source"]
        path = self.root / ref["path"]
        records = json.loads(gzip.decompress(path.read_bytes()))
        changes(records)
        data = gzip.compress(json.dumps(records).encode())
        path.write_bytes(data)
        ref["sha256"] = hashlib.sha256(data).hexdigest()
        self.refresh_source_manifest()

    def test_source_rejects_alternate_reference_even_with_matching_bytes(self):
        ref = self.profile["evidence"]["source"]
        alternate = self.root / "alternate.spdx.json.gz"
        alternate.write_bytes((self.root / ref["path"]).read_bytes())
        ref["path"] = alternate.name
        with self.assertRaisesRegex(verify.InvalidEvidence, "source SBOM must use canonical path"):
            self.verify()

    def test_source_requires_git_tree_identity(self):
        self.edit_source(lambda data: data["files"][0].update(
            {"comment": "git mode 100755, blob " + self.source_blob}))
        with self.assertRaisesRegex(verify.InvalidEvidence, "audited Git tree mismatch"):
            self.verify()

    def test_source_checks_package_verification_code(self):
        self.edit_source(lambda data: data["packages"][0]["packageVerificationCode"].update(
            {"packageVerificationCodeValue": "a" * 40}))
        with self.assertRaisesRegex(verify.InvalidEvidence, "package verification code mismatch"):
            self.verify()

    def test_source_requires_inventory_files(self):
        self.edit_source(lambda data: data["files"].clear())
        with self.assertRaisesRegex(verify.InvalidEvidence, "expected nonempty files"):
            self.verify()

    def test_source_rejects_duplicate_inventory_paths(self):
        def duplicate(data):
            repeated = dict(data["files"][0], SPDXID="SPDXRef-Repeated")
            data["files"].append(repeated)
        self.edit_source(duplicate)
        with self.assertRaisesRegex(verify.InvalidEvidence, "duplicate or conflicting file path"):
            self.verify()

    def test_spdx_rejects_unnamed_package(self):
        self.accept_profile()
        path = self.root / "sbom.json"
        document = json.loads(path.read_text())
        del document["packages"][0]["name"]
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "missing keys.*name"):
            self.verify()

    def test_spdx_rejects_unchecksummed_file(self):
        self.accept_profile()
        path = self.root / "sbom.json"
        document = json.loads(path.read_text())
        document["files"] = [{"SPDXID": "SPDXRef-File", "fileName": "fixture.txt",
                              "licenseConcluded": "MIT", "checksums": []}]
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "expected checksums"):
            self.verify()

    def test_spdx_rejects_sentinels_unknown_ids_and_unresolved_references(self):
        self.accept_profile()
        path = self.root / "sbom.json"
        document = json.loads(path.read_text())
        for license_id in ("unknown", "noassertion", "None", "Bob-License-1.0",
                           "MIT OR", "LicenseRef-Missing", "MIT WITH Unknown-exception"):
            with self.subTest(license_id=license_id):
                document["packages"][0]["licenseConcluded"] = license_id
                self.replace_verified_artifact("sbom", "sbom.json", document)
                with self.assertRaisesRegex(verify.InvalidEvidence, "invalid or unresolved license"):
                    self.verify()

    def test_spdx_rejects_unresolved_extracted_license_text(self):
        self.accept_profile()
        path = self.root / "sbom.json"
        document = json.loads(path.read_text())
        document["packages"][0]["licenseConcluded"] = "LicenseRef-Unresolved"
        document["hasExtractedLicensingInfos"] = [
            {"licenseId": "LicenseRef-Unresolved", "extractedText": "unknown"},
        ]
        self.replace_verified_artifact("sbom", "sbom.json", document)
        with self.assertRaisesRegex(verify.InvalidEvidence, "unresolved extracted license text"):
            self.verify()

    def test_spdx_accepts_extracted_grant_and_unassessed_declaration(self):
        self.accept_profile()
        path = self.root / "sbom.json"
        document = json.loads(path.read_text())
        document["packages"][0].update({
            "licenseConcluded": "mit OR (LicenseRef-Fixture AND Apache-2.0)",
            "licenseDeclared": "NOASSERTION",
        })
        document["hasExtractedLicensingInfos"] = [
            {"licenseId": "LicenseRef-Fixture", "extractedText": "Fixture grant"},
        ]
        self.replace_verified_artifact("sbom", "sbom.json", document)
        grants = json.loads((self.root / "licenses.json").read_text())
        grants["components"]["SPDXRef-fixture"]["conclusion"] = document["packages"][0]["licenseConcluded"]
        self.replace_verified_artifact("licenses", "licenses.json", grants)
        self.assertFalse(any(item.startswith("Azazel-Edge/") for item in self.verify()))

    def test_source_only_closure_binds_license_and_obligation_records(self):
        self.accept_profile("source-only")
        self.assertNotIn("artifacts", self.profile["evidence"])
        self.assertFalse(any(item.startswith("Azazel-Edge/") for item in self.verify()))
        for role in ("licenses", "obligations"):
            with self.subTest(role=role):
                path = self.root / f"{role}.json"
                original = json.loads(path.read_text())
                self.replace_verified_artifact(role, path.name, dict(original, components={}))
                with self.assertRaisesRegex(verify.InvalidEvidence, f"{role}/components.*SPDXRef-fixture"):
                    self.verify()
                self.replace_verified_artifact(role, path.name, original)

    def test_scope_bound_profile_can_close(self):
        self.accept_profile()
        self.assertFalse(any(item.startswith("Azazel-Edge/") for item in self.verify()))

    def test_stale_scope_rejected_after_commit_changes(self):
        self.accept_profile()
        commit = "b" * 40
        self.index["repositories"]["Azazel-Edge"]["commit"] = commit
        source = self.source("Azazel-Edge", commit)
        self.profile["evidence"]["source"] = source
        with self.assertRaisesRegex(verify.InvalidEvidence, "scope mismatch"):
            self.verify()

    def test_inconsistent_source_pin_rejected_while_blocked(self):
        self.profile["evidence"]["source"] = self.source("Azazel-Edge", "b" * 40)
        with self.assertRaisesRegex(verify.InvalidEvidence, "commit binding mismatch"):
            self.verify()

    def test_open_license_review_rejected_even_with_updated_hash(self):
        self.accept_profile()
        self.accepted["checks"]["license_review"] = "pending"
        self.profile["evidence"]["review"] = self.write("review.json", self.accepted)
        with self.assertRaisesRegex(verify.InvalidEvidence, "license_review has not passed"):
            self.verify()

    def test_attestation_binds_artifact_hashes(self):
        self.accept_profile()
        self.profile["evidence"]["licenses"] = self.write("licenses.json", "Replacement")
        with self.assertRaisesRegex(verify.InvalidEvidence, "artifact references"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
