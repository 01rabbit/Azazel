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
        self.commit = "a" * 40
        self.profile_spec = {"architecture": "amd64", "disposition": "distribution"}
        self.policy = {
            repo: {"classification": "active", "profiles": {"amd64": self.profile_spec}}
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
        name = f"{repo}.spdx.json.gz"
        data = gzip.compress(json.dumps({
            "spdxVersion": "SPDX-2.3",
            "documentDescribes": ["SPDXRef-Source"],
            "packages": [{"SPDXID": "SPDXRef-Source", "name": repo, "versionInfo": commit}],
        }).encode())
        (self.root / name).write_bytes(data)
        return {"path": name, "sha256": hashlib.sha256(data).hexdigest()}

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

    def adopt_candidate(self):
        name = "Sigma"
        artifacts = {
            kind: self.write(f"{name}-{kind}.md", f"Fixture {kind} evidence")
            for kind in ("design", "implementation", "regression")
        }
        review = self.write(f"{name}-review.json", {
            "scope": {"candidate": name, "decision": "adopted"},
            "reviewer": "Fixture reviewer",
            "result": "accepted",
            "open_items": [],
            "artifacts": artifacts,
            "checks": {
                "design": "passed",
                "implementation": {"Azazel-Edge": self.commit},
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

    def test_adopted_candidate_with_stale_implementation_pin_rejected(self):
        self.adopt_candidate()
        self.index["repositories"]["Azazel-Edge"]["commit"] = "b" * 40
        self.profile["evidence"]["source"] = self.source("Azazel-Edge", "b" * 40)
        with self.assertRaisesRegex(verify.InvalidEvidence, "implementation commit does not match"):
            self.verify()

    def accept_profile(self):
        self.profile["status"] = "verified"
        artifacts = {name: self.write(f"{name}.txt", f"{name} test fixture")
                     for name in ("licenses", "obligations", "regression")}
        artifacts["source"] = self.profile["evidence"]["source"]
        artifacts["sbom"] = self.write("sbom.json", {
            "spdxVersion": "SPDX-2.3", "SPDXID": "SPDXRef-DOCUMENT",
            "dataLicense": "CC0-1.0",
            "name": "Test fixture",
            "creationInfo": {"created": "2026-12-04T00:00:00Z", "creators": ["Tool: Test fixture"]},
            "packages": [{"SPDXID": "SPDXRef-fixture", "name": "fixture",
                          "downloadLocation": "NOASSERTION", "licenseConcluded": "MIT"}],
        })
        self.scope = {
            "repository": "Azazel-Edge", "commit": self.commit, "profile": "amd64",
            "architecture": "amd64", "disposition": "distribution", "status": "verified",
        }
        artifacts["artifacts"] = self.write("distribution.json", {
            "scope": self.scope,
            "artifacts": [{"name": "fixture.tar.gz", "sha256": "f" * 64,
                           "size": 42, "architecture": "amd64"}],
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
        self.assertFalse(any(item.startswith("Azazel-Edge/") for item in self.verify()))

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
        self.profile["evidence"]["licenses"] = self.write("licenses.txt", "Replacement")
        with self.assertRaisesRegex(verify.InvalidEvidence, "artifact references"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
