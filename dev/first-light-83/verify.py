"""Verify the First Light audit evidence and evaluate its completion gate."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys


DEFAULT_INDEX = Path("docs/first-light-audit/index.json")
POLICY = Path(__file__).with_name("required_profiles.json")
SPDX_IDENTIFIERS = Path(__file__).with_name("spdx-identifiers.json")
REPOSITORIES = {
    "Azazel", "Azazel-Boot", "Azazel-Deception", "Azazel-Edge", "Azazel-Fabric",
    "Azazel-Gadget", "Azazel-Knowledge", "Azazel-MIO", "Azazel-Nexus",
    "Azazel-Pi", "Azazel-Zero",
}
CANDIDATES = {
    "Zeek", "Suricata", "Sigma", "OpenCTI", "Wazuh", "DFIR-IRIS",
    "Velociraptor", "Falco", "Oxylabs", "YARA-X",
}
DISTRIBUTION_KINDS = {
    "runtime", "development", "build", "optional", "os", "oci", "native",
    "rules", "data",
}


class InvalidEvidence(ValueError):
    """The index or the evidence referenced by it is inconsistent."""


def require(condition, message):
    if not condition:
        raise InvalidEvidence(message)


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def reject_constant(value):
    raise InvalidEvidence(f"invalid JSON value {value}")


def read_json(path):
    try:
        opener = gzip.open if path.suffix == ".gz" else Path.open
        with opener(path, "rt", encoding="utf-8") as stream:
            return json.load(
                stream, object_pairs_hook=unique_keys, parse_constant=reject_constant,
            )
    except (OSError, EOFError, UnicodeError, ValueError) as exc:
        raise InvalidEvidence(f"{path}: {exc}") from exc


def object_keys(value, expected, label, *, exact=True):
    require(isinstance(value, dict), f"{label}: expected an object")
    missing = expected - value.keys()
    unknown = value.keys() - expected if exact else set()
    require(
        not (missing or unknown),
        f"{label}: missing keys {sorted(missing)}, unexpected keys {sorted(unknown)}",
    )


def nonempty(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label}: expected text")


def match(value, pattern, label):
    require(
        isinstance(value, str) and re.fullmatch(pattern, value) is not None,
        f"{label}: expected {pattern}",
    )


def sha256(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def verify_evidence_manifest(root):
    directory = root / "evidence"
    manifest = directory / "evidence.sha256"
    require(not directory.is_symlink() and directory.is_dir(), "missing or unsafe evidence directory")
    require(not manifest.is_symlink() and manifest.is_file(), "missing or unsafe evidence manifest")

    entries = {}
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except UnicodeError as exc:
        raise InvalidEvidence("evidence manifest must be UTF-8") from exc
    for line_number, line in enumerate(lines, 1):
        result = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(result is not None, f"evidence manifest line {line_number}: invalid checksum entry")
        digest, name = result.groups()
        path = PurePosixPath(name)
        require(
            not path.is_absolute() and path.parts and ".." not in path.parts
            and path.as_posix() == name and "\\" not in name and "\x00" not in name,
            f"evidence manifest line {line_number}: expected a normalized relative path",
        )
        require(name not in entries, f"duplicate evidence manifest path {name}")
        entries[name] = digest

    actual = set()
    for base, dirs, files in os.walk(directory, onerror=raise_walk_error):
        parent = Path(base)
        for name in dirs + files:
            path = parent / name
            relative = path.relative_to(directory).as_posix()
            require(not path.is_symlink(), f"symlink in evidence directory: {relative}")
        for name in files:
            path = parent / name
            if path == manifest:
                continue
            relative = path.relative_to(directory).as_posix()
            require(path.is_file(), f"non-regular evidence file: {relative}")
            actual.add(relative)

    require(bool(actual), "evidence manifest covers no evidence files")
    missing = sorted(actual - entries.keys())
    extra = sorted(entries.keys() - actual)
    require(
        not (missing or extra),
        f"evidence manifest: missing paths ({len(missing)}) {missing[:10]}, "
        f"unexpected paths ({len(extra)}) {extra[:10]}",
    )
    for name, digest in entries.items():
        require(sha256(directory / name) == digest, f"evidence manifest: SHA-256 mismatch for {name}")


def raise_walk_error(error):
    raise error


def evidence_paths(root, evidence, label):
    object_keys(evidence, {"review"}, f"{label}/evidence", exact=False)
    paths = {}
    for kind, ref in evidence.items():
        match(kind, r"[a-z][a-z0-9_-]*", f"{label}/evidence kind")
        object_keys(ref, {"path", "sha256"}, f"{label}/{kind}")
        name = ref["path"]
        nonempty(name, f"{label}/{kind}/path")
        path = PurePosixPath(name)
        require(
            not path.is_absolute()
            and path.parts
            and ".." not in path.parts
            and path.as_posix() == name
            and "\\" not in name
            and "\x00" not in name,
            f"{label}/{kind}: expected a normalized relative path",
        )
        file = root.joinpath(*path.parts)
        require(
            file.resolve().is_relative_to(root)
            and not any(root.joinpath(*path.parts[:i]).is_symlink()
                        for i in range(1, len(path.parts) + 1))
            and file.is_file()
            and file != root / "index.json",
            f"{label}/{kind}: missing, unsafe, or circular evidence path {name}",
        )
        match(ref["sha256"], r"[0-9a-f]{64}", f"{label}/{kind}/sha256")
        digest = sha256(file)
        require(file.stat().st_size > 0, f"{label}/{kind}: empty evidence {name}")
        require(digest == ref["sha256"], f"{label}/{kind}: SHA-256 mismatch for {name}")
        paths[kind] = file
    return paths


def verify_review(paths, evidence, scope, label, required):
    object_keys(paths, required | {"review"}, f"{label}/evidence", exact=False)
    require(
        len(set(paths.values())) == len(paths),
        f"{label}: evidence roles must refer to distinct files",
    )
    review = read_json(paths["review"])
    object_keys(
        review, {"scope", "reviewer", "result", "open_items", "artifacts", "checks"},
        f"{label}/review",
    )
    require(review["scope"] == scope, f"{label}/review: scope mismatch")
    nonempty(review["reviewer"], f"{label}/review/reviewer")
    require(review["result"] == "accepted", f"{label}/review: review must be accepted")
    require(review["open_items"] == [], f"{label}/review: unresolved review items")
    require(
        review["artifacts"] == {kind: ref for kind, ref in evidence.items() if kind != "review"},
        f"{label}/review: artifact references must match the index",
    )
    return review["checks"]


def verify_source(path, repo, commit, label):
    source = read_json(path)
    object_keys(source, {"spdxVersion", "documentDescribes", "packages"},
                f"{label}/source", exact=False)
    require(source["spdxVersion"] == "SPDX-2.3", f"{label}/source: expected SPDX 2.3")
    require(source["documentDescribes"] == ["SPDXRef-Source"], f"{label}/source: wrong scope")
    packages = source["packages"]
    require(isinstance(packages, list) and bool(packages), f"{label}/source: missing package")
    package = packages[0]
    object_keys(package, {"SPDXID", "name", "versionInfo"}, f"{label}/source", exact=False)
    require(
        (package["SPDXID"], package["name"], package["versionInfo"])
        == ("SPDXRef-Source", repo, commit),
        f"{label}/source: repository or commit binding mismatch",
    )


def verify_artifact_manifest(path, scope, label):
    manifest = read_json(path)
    object_keys(manifest, {"scope", "artifacts"}, f"{label}/artifact manifest")
    require(manifest["scope"] == scope, f"{label}/artifact manifest: scope mismatch")
    artifacts = manifest["artifacts"]
    require(isinstance(artifacts, list) and bool(artifacts),
            f"{label}/artifact manifest: no shipped artifacts")
    names = set()
    for artifact in artifacts:
        object_keys(artifact, {"name", "sha256", "size", "architecture"},
                    f"{label}/shipped artifact")
        name = artifact["name"]
        nonempty(name, f"{label}/shipped artifact name")
        require(name not in names, f"{label}/artifact manifest: duplicate artifact name")
        names.add(name)
        match(artifact["sha256"], r"[0-9a-f]{64}", f"{label}/shipped artifact SHA-256")
        require(artifact["sha256"] != "0" * 64, f"{label}/shipped artifact: zero digest")
        require(type(artifact["size"]) is int and artifact["size"] > 0,
                f"{label}/shipped artifact: expected positive byte size")
        require(artifact["architecture"] == scope["architecture"],
                f"{label}/shipped artifact: architecture mismatch")


def valid_expression(value, licenses, exceptions, local_refs):
    tokens = re.findall(r"[a-z0-9.+-]+|[()]", value.lower())
    if not tokens or "".join(tokens) != "".join(value.lower().split()):
        return False
    depth = 0
    needs_operand = True
    allows_exception = False
    needs_exception = False
    for token in tokens:
        if needs_exception:
            if token not in exceptions:
                return False
            needs_exception = False
            allows_exception = False
        elif needs_operand:
            if token == "(":
                depth += 1
                continue
            if token not in local_refs and token.rstrip("+") not in licenses:
                return False
            if token.endswith("++"):
                return False
            needs_operand = False
            allows_exception = token not in local_refs
        elif token in ("and", "or"):
            needs_operand = True
        elif token == ")" and depth:
            depth -= 1
            allows_exception = False
        elif token == "with" and allows_exception:
            needs_exception = True
        else:
            return False
    return not (needs_operand or needs_exception or depth)


def validate_file_checksums(checksums, label):
    require(isinstance(checksums, list) and bool(checksums), f"{label}: expected checksums")
    has_sha1 = False
    for checksum in checksums:
        object_keys(checksum, {"algorithm", "checksumValue"}, label)
        if checksum["algorithm"] == "SHA1":
            match(checksum["checksumValue"], r"[0-9a-fA-F]{40}", label)
            has_sha1 = True
        else:
            nonempty(checksum["algorithm"], f"{label}/algorithm")
            match(checksum["checksumValue"], r"[0-9a-fA-F]+", label)
    require(has_sha1, f"{label}: expected SHA1")


def verify_sbom(path, label):
    sbom = read_json(path)
    object_keys(
        sbom, {"spdxVersion", "SPDXID", "dataLicense", "name", "creationInfo"},
        f"{label}/sbom", exact=False,
    )
    nonempty(sbom["name"], f"{label}/sbom name")
    creation = sbom["creationInfo"]
    object_keys(creation, {"created", "creators"}, f"{label}/sbom creationInfo", exact=False)
    match(creation["created"], r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
          f"{label}/sbom created")
    require(isinstance(creation["creators"], list) and bool(creation["creators"]),
            f"{label}/sbom: expected creators")
    for creator in creation["creators"]:
        match(creator, r"(Person|Organization|Tool): .+", f"{label}/sbom creator")
    match(sbom["spdxVersion"], r"SPDX-2\.[23]", f"{label}/sbom/spdxVersion")
    require(sbom["SPDXID"] == "SPDXRef-DOCUMENT", f"{label}/sbom: invalid document ID")
    require(sbom["dataLicense"] == "CC0-1.0", f"{label}/sbom: invalid document license")
    components = sbom.get("packages", [])
    files = sbom.get("files", [])
    require(isinstance(components, list) and isinstance(files, list) and (components or files),
            f"{label}/sbom: expected packages or files")
    identifiers = read_json(SPDX_IDENTIFIERS)
    licenses = {value.lower() for value in identifiers["licenses"]}
    exceptions = {value.lower() for value in identifiers["exceptions"]}
    extracted = sbom.get("hasExtractedLicensingInfos", [])
    require(isinstance(extracted, list), f"{label}/sbom: expected extracted licensing list")
    local_refs = set()
    for item in extracted:
        object_keys(item, {"licenseId", "extractedText"}, f"{label}/sbom license", exact=False)
        match(item["licenseId"], r"LicenseRef-[A-Za-z0-9.-]+", f"{label}/sbom license reference")
        nonempty(item["extractedText"], f"{label}/sbom license text")
        require(
            item["extractedText"].strip().upper()
            not in {"NONE", "NOASSERTION", "UNKNOWN", "UNDETERMINED", "UNLICENSED"},
            f"{label}/sbom: unresolved extracted license text",
        )
        reference = item["licenseId"].lower()
        require(reference not in local_refs, f"{label}/sbom: duplicate license reference")
        local_refs.add(reference)
    spdx_ids = {"SPDXRef-DOCUMENT"}
    for group, name_field, extra_field in (
        (components, "name", "downloadLocation"),
        (files, "fileName", "checksums"),
    ):
        for item in group:
            object_keys(item, {"SPDXID", name_field, "licenseConcluded", extra_field},
                        f"{label}/sbom item", exact=False)
            match(item["SPDXID"], r"SPDXRef-[A-Za-z0-9.-]+", f"{label}/sbom item ID")
            require(item["SPDXID"] not in spdx_ids, f"{label}/sbom: duplicate item ID")
            spdx_ids.add(item["SPDXID"])
            nonempty(item[name_field], f"{label}/sbom item {name_field}")
            if extra_field == "downloadLocation":
                nonempty(item[extra_field], f"{label}/sbom item downloadLocation")
            else:
                validate_file_checksums(item[extra_field], f"{label}/sbom item checksums")
            if "licenseDeclared" in item:
                declared = item["licenseDeclared"]
                nonempty(declared, f"{label}/sbom item licenseDeclared")
                require(
                    declared.upper() in {"NONE", "NOASSERTION"}
                    or valid_expression(declared, licenses, exceptions, local_refs),
                    f"{label}/sbom: invalid license declaration for {item['SPDXID']}",
                )
            nonempty(item["licenseConcluded"], f"{label}/sbom item license")
            require(
                valid_expression(item["licenseConcluded"], licenses, exceptions, local_refs),
                f"{label}/sbom: invalid or unresolved license for {item['SPDXID']}",
            )


def verify_profile(root, repo, commit, profile, entry, policy):
    label = f"{repo}/{profile}"
    object_keys(entry, {"architecture", "disposition", "status", "reason", "evidence"}, label)
    for field in ("architecture", "disposition"):
        require(entry[field] == policy[field], f"{label}: unexpected {field}")
    nonempty(entry["reason"], f"{label}/reason")
    status = entry["status"]
    require(status in ("blocked", "verified", "excluded"), f"{label}: invalid status")
    paths = evidence_paths(root, entry["evidence"], label)
    require("source" in paths, f"{label}: missing source SBOM")
    verify_source(paths["source"], repo, commit, label)
    if status == "blocked":
        return f"{label}: {entry['reason']}"
    scope = {
        "repository": repo, "commit": commit, "profile": profile,
        "architecture": entry["architecture"], "disposition": entry["disposition"],
        "status": status,
    }
    if status == "excluded":
        require(entry["disposition"] == "out-of-scope", f"{label}: profile requires an audit")
        checks = verify_review(paths, entry["evidence"], scope, label, {"exclusion"})
        require(checks == {"distribution_excluded": True}, f"{label}: exclusion review required")
        return None
    require(entry["disposition"] != "out-of-scope", f"{label}: expected exclusion review")
    required = {"sbom", "licenses", "obligations"}
    if entry["disposition"] == "distribution":
        required.add("artifacts")
    checks = verify_review(paths, entry["evidence"], scope, label, required)
    if "artifacts" in required:
        verify_artifact_manifest(paths["artifacts"], scope, label)
    object_keys(checks, {"coverage", "license_review", "obligations"}, label)
    coverage = checks["coverage"]
    object_keys(coverage, DISTRIBUTION_KINDS, f"{label}/coverage")
    for kind, finding in coverage.items():
        object_keys(finding, {"status", "reason"}, f"{label}/coverage/{kind}")
        require(
            finding["status"] in ("audited", "not-applicable"),
            f"{label}/coverage/{kind}: audit incomplete",
        )
        nonempty(finding["reason"], f"{label}/coverage/{kind}/reason")
    for key in ("license_review", "obligations"):
        require(checks[key] == "passed", f"{label}: {key} has not passed")
    verify_sbom(paths["sbom"], label)
    return None


def verify_candidate(root, name, entry, repositories):
    object_keys(entry, {"decision", "reason", "evidence"}, name)
    nonempty(entry["reason"], f"{name}/reason")
    decision = entry["decision"]
    require(decision in ("pending", "adopted", "rejected", "unnecessary"), f"{name}: invalid decision")
    paths = evidence_paths(root, entry["evidence"], name)
    if decision == "pending":
        return f"{name}: {entry['reason']}"
    required = {"design"}
    if decision == "adopted":
        required.update({"implementation", "regression"})
    scope = {"candidate": name, "decision": decision}
    checks = verify_review(paths, entry["evidence"], scope, name, required)
    expected = {"design"}
    if decision == "adopted":
        expected |= {"implementation", "regression"}
    object_keys(checks, expected, f"{name}/checks")
    require(checks["design"] == "passed", f"{name}: design review has not passed")
    if decision == "adopted":
        implementation = checks["implementation"]
        require(isinstance(implementation, dict) and bool(implementation),
                f"{name}: expected implementation repositories and commits")
        for repo, commit in implementation.items():
            require(repo in repositories and repositories[repo]["commit"] == commit,
                    f"{name}: implementation commit does not match the audit pin for {repo}")
        require(checks["regression"] == "passed", f"{name}: regression has not passed")
    return None


def verify(index_path):
    policy = read_json(POLICY)
    object_keys(policy, REPOSITORIES, "profile policy repositories")
    index = read_json(index_path)
    object_keys(index, {"schema_version", "repositories", "candidates"}, "index")
    require(type(index["schema_version"]) is int and index["schema_version"] == 1,
            "unsupported index schema version")
    repositories = index["repositories"]
    candidates = index["candidates"]
    object_keys(repositories, set(policy), "repositories")
    object_keys(candidates, CANDIDATES, "candidates")
    root = index_path.resolve().parent
    verify_evidence_manifest(root)
    blockers = []
    for repo, requirement in policy.items():
        entry = repositories[repo]
        object_keys(entry, {"commit", "classification", "profiles"}, repo)
        match(entry["commit"], r"[0-9a-f]{40}", f"{repo}/commit")
        require(entry["commit"] != "0" * 40, f"{repo}: zero commit is not a pin")
        require(entry["classification"] == requirement["classification"],
                f"{repo}: unexpected classification")
        profiles = requirement["profiles"]
        require(isinstance(profiles, dict) and bool(profiles), f"{repo}: profile policy is empty")
        object_keys(entry["profiles"], set(profiles), f"{repo}/profiles")
        for profile, spec in profiles.items():
            object_keys(spec, {"architecture", "disposition"}, f"{repo}/{profile} policy")
            nonempty(spec["architecture"], f"{repo}/{profile} policy architecture")
            require(spec["disposition"] in ("distribution", "source-only", "out-of-scope"),
                    f"{repo}/{profile}: unexpected policy disposition")
            blocker = verify_profile(root, repo, entry["commit"], profile,
                                     entry["profiles"][profile], spec)
            if blocker:
                blockers.append(blocker)
    for name, entry in candidates.items():
        blocker = verify_candidate(root, name, entry, repositories)
        if blocker:
            blockers.append(blocker)
    return blockers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("integrity", "readiness"))
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    args = parser.parse_args()
    try:
        blockers = verify(args.index)
    except (OSError, InvalidEvidence) as exc:
        message = " ".join(str(exc).splitlines())
        print(f"Evidence integrity failed: {message}", file=sys.stderr)
        return 2
    print("Evidence integrity passed.")
    if args.mode == "readiness":
        for blocker in blockers:
            print("First Light blocked: " + " ".join(blocker.splitlines()))
        if blockers:
            print(f"First Light software audit gate blocked ({len(blockers)} open entries).")
            return 1
        print("First Light software audit gate passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
