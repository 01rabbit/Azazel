"""Verify the First Light audit evidence and evaluate its completion gate."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import urlsplit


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
SURICATA_NOMINATION = {
    "path": "evidence/gateway/cf20-wifi-nomination.json",
    "sha256": "b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48",
}
CF20_OWNER_APPROVAL = {
    "path": "attestations/cf20-first-light-owner-decision.json",
    "sha256": "23a00041806501331755a41dbc1967f98523b03b5bf6faae605a483ba10db847",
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


def verify_source(path, repo, commit, expected_tree, label):
    source = read_json(path)
    object_keys(source, {"spdxVersion", "documentDescribes", "packages", "files", "relationships"},
                f"{label}/source", exact=False)
    require(source["spdxVersion"] == "SPDX-2.3", f"{label}/source: expected SPDX 2.3")
    require(source["documentDescribes"] == ["SPDXRef-Source"], f"{label}/source: wrong scope")
    packages = source["packages"]
    require(isinstance(packages, list) and len(packages) == 1, f"{label}/source: expected one source package")
    package = packages[0]
    object_keys(package, {"SPDXID", "name", "versionInfo"}, f"{label}/source", exact=False)
    require(
        (package["SPDXID"], package["name"], package["versionInfo"])
        == ("SPDXRef-Source", repo, commit),
        f"{label}/source: repository or commit binding mismatch",
    )

    files = source["files"]
    require(isinstance(files, list) and bool(files), f"{label}/source: expected nonempty files")
    tree = {}
    digests = []
    spdx_ids = set()
    for item in files:
        object_keys(item, {"SPDXID", "fileName", "checksums", "comment"},
                    f"{label}/source file", exact=False)
        match(item["SPDXID"], r"SPDXRef-[A-Za-z0-9.-]+", f"{label}/source file SPDX ID")
        require(item["SPDXID"] not in spdx_ids and
                item["SPDXID"] not in {"SPDXRef-DOCUMENT", "SPDXRef-Source"},
                f"{label}/source: duplicate SPDX file ID")
        spdx_ids.add(item["SPDXID"])
        name = item["fileName"]
        require(isinstance(name, str) and name.startswith("./"), f"{label}/source: invalid file path")
        relative = normalized_path(name[2:], f"{label}/source file")
        comment = item["comment"]
        match(comment, r"git mode (100644|100755|120000), blob [0-9a-f]{40}",
              f"{label}/source file Git identity")
        mode, blob = comment.removeprefix("git mode ").split(", blob ")
        checksums = item["checksums"]
        validate_file_checksums(checksums, f"{label}/source file checksums")
        by_algorithm = {checksum["algorithm"]: checksum["checksumValue"] for checksum in checksums}
        require(len(checksums) == 2 and by_algorithm.keys() == {"SHA1", "SHA256"},
                f"{label}/source file: expected SHA1 and SHA256")
        match(by_algorithm["SHA256"], r"[0-9a-f]{64}", f"{label}/source file SHA256")
        digests.append(by_algorithm["SHA1"].lower())
        directory = tree
        for segment in relative.parts[:-1]:
            directory = directory.setdefault(segment.encode("utf-8"), {})
            require(isinstance(directory, dict), f"{label}/source: conflicting file and directory")
        filename = relative.name.encode("utf-8")
        require(filename not in directory, f"{label}/source: duplicate or conflicting file path")
        directory[filename] = (mode.encode("ascii"), bytes.fromhex(blob))
    require(git_tree_id(tree).hex() == expected_tree, f"{label}/source: audited Git tree mismatch")
    object_keys(package, {"filesAnalyzed", "packageVerificationCode"}, f"{label}/source", exact=False)
    require(package["filesAnalyzed"] is True, f"{label}/source: filesAnalyzed is required")
    verification = package["packageVerificationCode"]
    object_keys(verification, {"packageVerificationCodeValue"}, f"{label}/source verification")
    digest = hashlib.sha1("".join(sorted(digests)).encode("ascii")).hexdigest()
    require(verification["packageVerificationCodeValue"] == digest,
            f"{label}/source: package verification code mismatch")
    relationships = source["relationships"]
    require(isinstance(relationships, list), f"{label}/source: expected file relationships")
    contained = set()
    for relationship in relationships:
        object_keys(relationship, {"spdxElementId", "relationshipType", "relatedSpdxElement"},
                    f"{label}/source relationship")
        target = relationship["relatedSpdxElement"]
        require(isinstance(target, str) and target in spdx_ids and target not in contained
                and relationship["spdxElementId"] == "SPDXRef-Source"
                and relationship["relationshipType"] == "CONTAINS",
                f"{label}/source: invalid or duplicate file containment")
        contained.add(target)
    require(contained == spdx_ids, f"{label}/source: incomplete file containment")


def git_tree_id(tree):
    def order(name):
        return name + b"/" if isinstance(tree[name], dict) else name

    entries = []
    for name in sorted(tree, key=order):
        entry = tree[name]
        mode, oid = (b"40000", git_tree_id(entry)) if isinstance(entry, dict) else entry
        entries.append(mode + b" " + name + b"\x00" + oid)
    data = b"".join(entries)
    return hashlib.sha1(b"tree " + str(len(data)).encode("ascii") + b"\x00" + data).digest()


def normalized_path(name, label):
    nonempty(name, label)
    path = PurePosixPath(name)
    require(not path.is_absolute() and bool(path.parts) and ".." not in path.parts
            and path.as_posix() == name and "\\" not in name and "\x00" not in name,
            f"{label}: expected a normalized relative path")
    return path


def staged_file(root, relative, label):
    require(root.is_dir() and not root.is_symlink(), f"{label}: invalid staging directory")
    path = root
    for segment in relative.parts:
        path /= segment
        require(not path.is_symlink(), f"{label}: symlink in staged artifact path")
    require(path.is_file(), f"{label}: missing staged artifact {relative}")
    return path


def verify_staging_directory(root, plan):
    require(not root.is_symlink(), "staging directory cannot be a symlink")
    if not root.exists():
        require(not plan, "staging directory missing for the approved delivery plan")
        return
    require(root.is_dir(), "staging path is not a directory")
    expected_dirs = {
        parent.as_posix()
        for name in plan
        for parent in PurePosixPath(name).parents
        if parent.parts
    }
    actual = set()
    for base, dirs, files in os.walk(root, onerror=raise_walk_error):
        parent = Path(base)
        for name in dirs + files:
            path = parent / name
            relative = path.relative_to(root).as_posix()
            require(not path.is_symlink(), f"symlink in staging directory: {relative}")
            if name in dirs:
                require(relative in expected_dirs, f"unexpected staged directory: {relative}")
            else:
                require(path.is_file(), f"non-regular staged file: {relative}")
                actual.add(relative)
    missing = sorted(plan.keys() - actual)
    extra = sorted(actual - plan.keys())
    require(
        not (missing or extra),
        f"staging directory: missing paths ({len(missing)}) {missing[:10]}, "
        f"unexpected paths ({len(extra)}) {extra[:10]}",
    )


def record_staged_origin(origin, artifact, bundle_members, label):
    if isinstance(origin, dict):
        object_keys(origin, {"bundle_sha256", "member"}, f"{label}/bundle origin")
        digest = origin["bundle_sha256"]
        match(digest, r"[0-9a-f]{64}", f"{label}/bundle SHA-256")
        require(digest != "0" * 64, f"{label}/bundle origin: zero digest")
        member = origin["member"]
        normalized_path(member, f"{label}/bundle member")
        require(not re.search(r"[\x00-\x1f\x7f]|^[A-Za-z]:", member),
                f"{label}/bundle member: unsafe relative path")
        members = bundle_members.setdefault(digest, {})
        require(member not in members, f"{label}/bundle origin: duplicate member path")
        members[member] = {key: artifact[key] for key in ("sha256", "size")}
        return

    nonempty(origin, f"{label}/delivery origin")
    url = urlsplit(origin)
    require(url.scheme == "https" and url.hostname and url.username is None
            and url.password is None and not url.fragment and not url.query
            and not any(character.isspace() for character in origin),
            f"{label}: staged artifact origin must be an HTTPS URL or bundle member")


def verify_bundle_receipt(path, scope, bundle_members, label):
    receipt = read_json(path)
    object_keys(receipt, {"scope", "bundles"}, f"{label}/bundle receipt")
    require(receipt["scope"] == scope, f"{label}/bundle receipt: scope mismatch")
    bundles = receipt["bundles"]
    object_keys(bundles, set(bundle_members), f"{label}/bundle receipt outer digests")
    for digest, bundle in bundles.items():
        object_keys(bundle, {"provenance", "members"}, f"{label}/bundle receipt entry")
        nonempty(bundle["provenance"], f"{label}/bundle receipt provenance")
        expected = bundle_members[digest]
        object_keys(bundle["members"], set(expected), f"{label}/bundle receipt members")
        for name, member in bundle["members"].items():
            object_keys(member, {"size", "sha256"}, f"{label}/bundle receipt member")
            require(type(member["size"]) is int and member == expected[name],
                    f"{label}/bundle receipt: size or digest mismatch for {name}")


def verify_artifact_manifest(paths, evidence, scope, label, artifact_dir, staging_plan, artifact_source):
    manifest = read_json(paths["artifacts"])
    expected = {"scope", "artifacts"}
    if artifact_source is not None:
        expected.add("artifact_source")
    object_keys(manifest, expected, f"{label}/artifact manifest")
    require(manifest["scope"] == scope, f"{label}/artifact manifest: scope mismatch")
    require(manifest.get("artifact_source") == artifact_source,
            f"{label}/artifact manifest: artifact source pin mismatch")
    artifacts = manifest["artifacts"]
    require(isinstance(artifacts, list) and bool(artifacts),
            f"{label}/artifact manifest: no shipped artifacts")
    names = set()
    roots = {}
    staged = {}
    bundle_members = {}
    for artifact in artifacts:
        object_keys(artifact, {"name", "sha256", "size", "architecture", "spdx_id", "delivery"},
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
        spdx_id = artifact["spdx_id"]
        match(spdx_id, r"SPDXRef-[A-Za-z0-9.-]+", f"{label}/artifact SPDX ID")
        require(spdx_id not in roots, f"{label}: multiple artifacts share SPDX root {spdx_id}")
        roots[spdx_id] = artifact
        delivery = artifact["delivery"]
        object_keys(delivery, {"kind", "path"}, f"{label}/delivery", exact=False)
        relative = normalized_path(delivery["path"], f"{label}/delivery path")
        if delivery["kind"] == "indexed":
            object_keys(delivery, {"kind", "path"}, f"{label}/delivery")
            roles = [role for role, ref in evidence.items()
                     if ref["path"] == delivery["path"] and role.startswith("shipped_")]
            require(len(roles) == 1, f"{label}: indexed shipped bytes missing for {name}")
            role = roles[0]
            require(evidence[role]["sha256"] == artifact["sha256"],
                    f"{label}: indexed shipped digest mismatch for {name}")
            file = paths[role]
        else:
            require(delivery["kind"] == "staged", f"{label}: invalid delivery kind")
            object_keys(delivery, {"kind", "path", "origin"}, f"{label}/delivery")
            record_staged_origin(delivery["origin"], artifact, bundle_members, label)
            require(str(relative) not in staged, f"{label}: duplicate staged artifact path")
            staged[str(relative)] = {key: artifact[key] for key in ("name", "sha256", "size")}
            staged[str(relative)]["origin"] = delivery["origin"]
            if artifact_dir is None:
                continue
            file = staged_file(artifact_dir, relative, label)
        require(file.stat().st_size == artifact["size"],
                f"{label}: shipped size mismatch for {name}")
        if delivery["kind"] == "staged":
            require(sha256(file) == artifact["sha256"],
                    f"{label}: staged shipped digest mismatch for {name}")
    if bundle_members:
        object_keys(paths, {"bundle_receipt"}, f"{label}/evidence", exact=False)
        verify_bundle_receipt(paths["bundle_receipt"], scope, bundle_members, label)
    if staged:
        object_keys(paths, {"retrieval"}, f"{label}/evidence", exact=False)
        retrieval = read_json(paths["retrieval"])
        object_keys(retrieval, {"scope", "artifacts", "verification"}, f"{label}/retrieval")
        require(retrieval["scope"] == scope and retrieval["artifacts"] == staged,
                f"{label}: retrieval evidence does not bind the staged artifacts")
        nonempty(retrieval["verification"], f"{label}/retrieval verification")
        for relative, record in staged.items():
            require(staging_plan.setdefault(relative, record) == record,
                    f"{label}: conflicting cross-profile staged path {relative}")
    return roots, bool(staged and artifact_dir is None)


def verify_spdx_artifacts(sbom, roots, label):
    described = sbom.get("documentDescribes")
    require(isinstance(described, list) and all(isinstance(value, str) for value in described)
            and len(described) == len(roots) and set(described) == roots.keys(),
            f"{label}/sbom: documentDescribes must match the shipped artifact roots")
    packages = {item["SPDXID"]: item for item in sbom.get("packages", [])}
    for spdx_id, artifact in roots.items():
        require(spdx_id in packages, f"{label}/sbom: missing shipped package {spdx_id}")
        package = packages[spdx_id]
        require(package["name"] == artifact["name"],
                f"{label}/sbom: shipped package name mismatch for {spdx_id}")
        checksums = package.get("checksums", [])
        require(isinstance(checksums, list), f"{label}/sbom: invalid root checksums")
        sha256_values = [checksum.get("checksumValue") for checksum in checksums
                         if isinstance(checksum, dict) and checksum.get("algorithm") == "SHA256"]
        require(len(sha256_values) == 1 and isinstance(sha256_values[0], str)
                and sha256_values[0].lower() == artifact["sha256"],
                f"{label}/sbom: shipped package SHA256 mismatch for {spdx_id}")
    closure = set(packages) | {item["SPDXID"] for item in sbom.get("files", [])}
    edges = {spdx_id: set() for spdx_id in closure}
    relationships = sbom.get("relationships", [])
    require(isinstance(relationships, list), f"{label}/sbom: invalid relationships")
    for item in relationships:
        object_keys(item, {"spdxElementId", "relationshipType", "relatedSpdxElement"},
                    f"{label}/sbom relationship", exact=False)
        source, relation, target = (item[key] for key in
                                    ("spdxElementId", "relationshipType", "relatedSpdxElement"))
        for value in (source, relation, target):
            nonempty(value, f"{label}/sbom relationship field")
        if relation in (
            "CONTAINED_BY", "DEPENDENCY_OF", "BUILD_DEPENDENCY_OF", "DEV_DEPENDENCY_OF",
            "OPTIONAL_DEPENDENCY_OF", "PROVIDED_DEPENDENCY_OF", "TEST_DEPENDENCY_OF",
            "RUNTIME_DEPENDENCY_OF",
        ):
            source, target = target, source
        elif relation not in ("CONTAINS", "DEPENDS_ON"):
            continue
        require(source in closure and target in closure,
                f"{label}/sbom: unknown closure relationship endpoint")
        edges[source].add(target)
    reached = set()
    pending = list(roots)
    while pending:
        spdx_id = pending.pop()
        if spdx_id not in reached:
            reached.add(spdx_id)
            pending.extend(edges[spdx_id] - reached)
    require(reached == closure, f"{label}/sbom: packages or files outside the shipped closure")


def verify_license_records(paths, scope, sbom, label):
    components = {item["SPDXID"]: item["licenseConcluded"]
                  for key in ("packages", "files") for item in sbom.get(key, [])}
    for role in ("licenses", "obligations"):
        record = read_json(paths[role])
        object_keys(record, {"scope", "components"}, f"{label}/{role}")
        require(record["scope"] == scope, f"{label}/{role}: scope mismatch")
        object_keys(record["components"], set(components), f"{label}/{role}/components")
        for spdx_id, finding in record["components"].items():
            if role == "licenses":
                object_keys(finding, {"conclusion", "grants"}, f"{label}/{role}/{spdx_id}")
                require(finding["conclusion"] == components[spdx_id],
                        f"{label}/{role}: conclusion mismatch for {spdx_id}")
                prefix, references = "grant_", finding["grants"]
                require(isinstance(references, list) and bool(references),
                        f"{label}/{role}: original grant evidence missing for {spdx_id}")
            else:
                object_keys(finding, {"status", "reason", "evidence"}, f"{label}/{role}/{spdx_id}")
                require(finding["status"] in ("satisfied", "not-applicable"),
                        f"{label}/{role}: unresolved obligations for {spdx_id}")
                nonempty(finding["reason"], f"{label}/{role}/{spdx_id}/reason")
                prefix, references = "proof_", finding["evidence"]
                require(isinstance(references, list)
                        and (bool(references) or finding["status"] == "not-applicable"),
                        f"{label}/{role}: fulfillment evidence missing for {spdx_id}")
            for reference in references:
                require(isinstance(reference, str) and reference.startswith(prefix)
                        and reference in paths,
                        f"{label}/{role}: missing indexed evidence for {spdx_id}")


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

    return sbom


def verify_profile(root, repo, commit, profile, entry, policy, tree, artifact_dir, staging_plan):
    label = f"{repo}/{profile}"
    object_keys(entry, {"architecture", "disposition", "status", "reason", "evidence"}, label)
    for field in ("architecture", "disposition"):
        require(entry[field] == policy[field], f"{label}: unexpected {field}")
    nonempty(entry["reason"], f"{label}/reason")
    status = entry["status"]
    require(status in ("blocked", "verified", "excluded"), f"{label}: invalid status")
    paths = evidence_paths(root, entry["evidence"], label)
    require("source" in paths, f"{label}: missing source SBOM")
    canonical_source = f"evidence/source/{repo}.spdx.json.gz"
    require(entry["evidence"]["source"]["path"] == canonical_source,
            f"{label}: source SBOM must use canonical path {canonical_source}")
    verify_source(paths["source"], repo, commit, tree, label)
    if policy.get("artifact_source_inventory"):
        producer = policy["artifact_source"]
        kind = "artifact_source_inventory"
        require(kind in paths, f"{label}: missing artifact producer source SBOM")
        producer_path = f"evidence/source/{producer['repository']}-{producer['commit']}.spdx.json.gz"
        require(entry["evidence"][kind]["path"] == producer_path,
                f"{label}: artifact producer source SBOM must use canonical path {producer_path}")
        verify_source(paths[kind], producer["repository"], producer["commit"], producer["tree"],
                      f"{label}/artifact producer")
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
    roots, needs_staging = {}, False
    if "artifacts" in required:
        roots, needs_staging = verify_artifact_manifest(
            paths, entry["evidence"], scope, label, artifact_dir, staging_plan,
            policy.get("artifact_source"),
        )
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
    sbom = verify_sbom(paths["sbom"], label)
    if roots:
        verify_spdx_artifacts(sbom, roots, label)
    verify_license_records(paths, scope, sbom, label)
    if needs_staging:
        return f"{label}: stage and verify the shipped artifacts for release readiness"
    return None


def verify_candidate_regression(path, scope, implementation, label):
    record = read_json(path)
    object_keys(record, {"scope", "commits", "suites"}, f"{label}/regression")
    require(record["scope"] == scope, f"{label}/regression: scope mismatch")
    require(record["commits"] == implementation, f"{label}/regression: implementation pin mismatch")
    suites = record["suites"]
    require(isinstance(suites, list) and bool(suites), f"{label}/regression: no test suites")
    covered = set()
    for row in suites:
        object_keys(row, {"repository", "suite", "command", "passed", "failed", "skipped", "skip_reason"},
                    f"{label}/regression suite")
        repo = row["repository"]
        require(isinstance(repo, str) and repo in implementation,
                f"{label}/regression: suite must name an implementing repository")
        for key in ("suite", "command"):
            nonempty(row[key], f"{label}/regression {key}")
        for key in ("passed", "failed", "skipped"):
            require(type(row[key]) is int and row[key] >= 0,
                    f"{label}/regression: invalid {key} count for {row['suite']}")
        require(row["failed"] == 0 and row["passed"] > 0,
                f"{label}/regression: unsuccessful or empty suite {row['suite']}")
        if row["skipped"]:
            nonempty(row["skip_reason"], f"{label}/regression skip reason for {row['suite']}")
        else:
            require(row["skip_reason"] is None, f"{label}/regression: skip reason without skips")
        covered.add(repo)
    require(covered == implementation.keys(), f"{label}/regression: missing implementing repository results")


def load_cf20_owner_approval(root):
    path = evidence_paths(root, {"review": CF20_OWNER_APPROVAL}, "CF-20 owner approval")["review"]
    approval = read_json(path)
    object_keys(approval["decisions"], CANDIDATES - {"Oxylabs"}, "CF-20 owner decisions")
    require(approval["nomination"] == SURICATA_NOMINATION,
            "CF-20 owner approval must name the exact nominated delivery")
    return approval


def verify_candidate(root, name, entry, repositories, *, cf20_approval=None):
    object_keys(entry, {"decision", "reason", "evidence"}, name)
    nonempty(entry["reason"], f"{name}/reason")
    decision = entry["decision"]
    require(decision in ("pending", "adopted", "rejected", "unnecessary"), f"{name}: invalid decision")
    paths = evidence_paths(root, entry["evidence"], name)
    required = {"design"}
    if cf20_approval is not None and name in cf20_approval["decisions"]:
        require(decision == cf20_approval["decisions"][name],
                f"{name}: decision differs from the approved CF-20 disposition")
        require(entry["evidence"].get("owner_approval") == CF20_OWNER_APPROVAL,
                f"{name}: decision requires the exact CF-20 owner approval receipt")
        require(entry["evidence"].get("design") == cf20_approval["decision_packet"],
                f"{name}: decision requires the approved CF-20 decision packet")
        required.add("owner_approval")
    if decision == "pending":
        return f"{name}: {entry['reason']}"
    scope = {"candidate": name, "decision": decision}
    nominated_suricata = name == "Suricata" and decision == "adopted"
    if decision == "adopted":
        required.update({"implementation", "regression"})
    if nominated_suricata:
        require(entry["evidence"].get("nomination") == SURICATA_NOMINATION,
                f"{name}: adoption requires the exact owner-nominated CF-20 delivery")
        required.add("nomination")
        scope["nomination_sha256"] = SURICATA_NOMINATION["sha256"]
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
        if nominated_suricata:
            nomination = read_json(paths["nomination"])
            require(implementation == {
                "Azazel-Edge": nomination["edge_revision"],
                "Azazel-Nexus": nomination["nexus_revision"],
            }, f"{name}: implementation must match both nominated Edge and Nexus revisions")
        for repo, commit in implementation.items():
            require(repo in repositories and (nominated_suricata or repositories[repo]["commit"] == commit),
                    f"{name}: implementation commit does not match the audit pin for {repo}")
            require(repositories[repo]["classification"] == "active",
                    f"{name}: implementation repository must be active: {repo}")
        require(checks["regression"] == "passed", f"{name}: regression has not passed")
        verify_candidate_regression(paths["regression"], scope, implementation, name)
    return None


def verify_profile_policy(spec, label):
    required = {"architecture", "disposition"}
    object_keys(spec, required, f"{label} policy", exact=False)
    if "artifact_source" in spec:
        required.add("artifact_source")
    if "artifact_source_inventory" in spec:
        require("artifact_source" in spec and spec["artifact_source_inventory"] is True,
                f"{label}: producer source inventory requires an artifact source pin")
        required.add("artifact_source_inventory")
    object_keys(spec, required, f"{label} policy")
    nonempty(spec["architecture"], f"{label} policy architecture")
    require(spec["disposition"] in ("distribution", "source-only", "out-of-scope"),
            f"{label}: unexpected policy disposition")
    if "artifact_source" not in spec:
        return
    require(spec["disposition"] == "distribution", f"{label}: artifact source requires a distribution profile")
    source = spec["artifact_source"]
    object_keys(source, {"repository", "commit", "tree"}, f"{label}/artifact source policy")
    repo = source["repository"]
    require(isinstance(repo, str) and repo in REPOSITORIES, f"{label}: unknown artifact source repository")
    for field in ("commit", "tree"):
        match(source[field], r"[0-9a-f]{40}", f"{label}/artifact source {field}")
        require(source[field] != "0" * 40, f"{label}/artifact source {field}: zero pin")


def verify(index_path, artifact_dir=None, staging_plan=None):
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
    cf20_approval = load_cf20_owner_approval(root)
    blockers = []
    if staging_plan is None:
        staging_plan = {}
    for repo, requirement in policy.items():
        object_keys(requirement, {"classification", "profiles", "tree"}, f"{repo} policy")
        match(requirement["tree"], r"[0-9a-f]{40}", f"{repo} policy tree")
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
            verify_profile_policy(spec, f"{repo}/{profile}")
            blocker = verify_profile(root, repo, entry["commit"], profile,
                                     entry["profiles"][profile], spec, requirement["tree"],
                                     artifact_dir, staging_plan)
            if blocker:
                blockers.append(blocker)
    for name, entry in candidates.items():
        blocker = verify_candidate(root, name, entry, repositories, cf20_approval=cf20_approval)
        if blocker:
            blockers.append(blocker)
    if artifact_dir is not None:
        verify_staging_directory(artifact_dir, staging_plan)
    return blockers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("integrity", "readiness", "stage-plan"))
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--artifact-dir", type=Path, help="local staging area for large artifacts")
    args = parser.parse_args()
    staging_plan = {}
    try:
        blockers = verify(args.index, args.artifact_dir, staging_plan)
    except (OSError, ValueError) as exc:
        message = " ".join(str(exc).splitlines())
        print(f"Evidence integrity failed: {message}", file=sys.stderr)
        return 2
    if args.mode == "stage-plan":
        print(json.dumps(staging_plan, sort_keys=True))
        return 0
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
