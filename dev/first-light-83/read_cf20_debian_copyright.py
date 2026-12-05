#!/usr/bin/env python3
"""Inventory exact copyright texts from the retained CF-20 Debian recipient volumes."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re


EVIDENCE = Path(__file__).resolve().parents[2] / "docs/first-light-audit/evidence/gateway"
DEP5 = re.compile(r"https?://www\.debian\.org/doc/packaging-manuals/copyright-format/1\.0/?")
FIELD = re.compile(r"([A-Za-z0-9][-A-Za-z0-9]*):[ \t]*(.*)")
COMMON = re.compile(r"/?usr/share/common-licenses/[-A-Za-z0-9.+]+")
PROFILE_COUNTS = {"debian-uefi-amd64": 248, "debian-wifi-amd64": 257}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verify(path, expected):
    data = path.read_bytes()
    if sha256(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data


def parse_paragraphs(lines):
    paragraphs = []
    fields = {}
    issues = []
    current = None
    for number, line in enumerate(lines, 1):
        if not line.strip():
            if fields:
                paragraphs.append(fields)
                fields = {}
            current = None
            continue
        if line.startswith((" ", "\t")) and current is not None:
            current.append((number, line.strip()))
            continue
        match = FIELD.fullmatch(line)
        if match is None:
            issues.append([number, "expected-field-or-continuation"])
            current = None
            continue
        name, value = match.groups()
        name = name.lower()
        current = [(number, value.strip())]
        if name in fields:
            issues.append([number, f"duplicate-field:{name}"])
        else:
            fields[name] = current
    if fields:
        paragraphs.append(fields)
    return paragraphs, issues


def license_reference(field):
    number, value = field[0]
    body = [line for line, text in field[1:] if text not in ("", ".")]
    return {"line": number, "label": value, "bodyLines": [body[0], body[-1]] if body else []}


def inspect_copyright(data):
    lines = data.decode("utf-8-sig").splitlines()
    result = {
        "lineCount": len(lines),
        "literalCommonLicensePaths": sorted({match.group().lstrip("/").rstrip(".")
                                            for line in lines for match in COMMON.finditer(line)}),
    }
    first = next((line for line in lines if line.strip()), "")
    declaration = FIELD.fullmatch(first)
    if declaration is None or declaration[1].lower() != "format":
        return {**result, "classification": "free-form"}
    if DEP5.fullmatch(declaration[2].strip()) is None:
        return {**result, "classification": "field-ambiguity", "format": declaration[2],
                "issues": [[lines.index(first) + 1, "unrecognized-format"]]}
    paragraphs, issues = parse_paragraphs(lines)
    stanzas = []
    for index, fields in enumerate(paragraphs):
        number = next(iter(fields.values()))[0][0]
        stanza = {"line": number, "kind": "header"}
        if index:
            if "files" in fields:
                stanza["kind"] = "files"
                stanza["files"] = " ".join(value for _, value in fields["files"]).split()
                for required in ("files", "copyright", "license"):
                    if not any(value for _, value in fields.get(required, [])):
                        issues.append([number, f"missing-or-empty-field:{required}"])
            elif "license" in fields:
                stanza["kind"] = "standalone-license"
                if not license_reference(fields["license"])["bodyLines"]:
                    issues.append([number, "standalone-license-without-body"])
            else:
                stanza["kind"] = "unrecognized"
                issues.append([number, "unrecognized-paragraph"])
        if "license" in fields:
            stanza["license"] = license_reference(fields["license"])
            if not stanza["license"]["label"]:
                issues.append([stanza["license"]["line"], "empty-license-label"])
        stanzas.append(stanza)
    if not any(stanza["kind"] == "files" for stanza in stanzas):
        issues.append([stanzas[0]["line"], "missing-files-paragraph"])
    return {
        **result,
        "classification": "field-ambiguity" if issues else "structured-dep5",
        "format": declaration[2],
        "issues": sorted(issues),
        "stanzas": stanzas,
    }


def inspect_profile(root, pin, expected_count):
    manifest = verify(root / "SHA256SUMS", pin["publisherManifest"]["sha256"])
    hashes = {path: digest for digest, path in
              (line.split("  ", 1) for line in manifest.decode().splitlines())}
    index_raw = verify(root / "notice-inventory.json", hashes["notice-inventory.json"])
    index = json.loads(index_raw)
    files = {row["path"]: row for row in index["files"]}
    documents = {}
    packages = []
    common_files = {}
    seen = set()

    def notice(path):
        relative = PurePosixPath(path)
        if relative.is_absolute() or ".." in relative.parts or path != str(relative):
            raise ValueError(f"Invalid recipient-relative path {path!r}")
        entry = files[path]
        full = Path("notices") / relative
        if hashes[full.as_posix()] != entry["sha256"]:
            raise ValueError(f"Inventory and publisher manifest disagree for {path}")
        data = verify(root / full, entry["sha256"])
        if len(data) != entry["size"]:
            raise ValueError(f"Size mismatch for {path}")
        return data

    for row in sorted(index["packages"], key=lambda item: (
        item["package"], item["version"], item["archiveArchitecture"]
    )):
        key = (row["package"], row["version"], row["archiveArchitecture"])
        if key in seen:
            raise ValueError(f"Duplicate package {key}")
        seen.add(key)
        reference = row["copyright"]
        resolved = reference["resolvedPath"]
        indexed = files[resolved]
        if any(reference[k] != indexed[k] for k in ("size", "sha256", "noticeSourcePackage")):
            raise ValueError(f"Package notice reference disagrees with inventory for {key}")
        if resolved not in documents:
            documents[resolved] = {
                "sha256": reference["sha256"],
                "size": reference["size"],
                **inspect_copyright(notice(resolved)),
            }
        references = reference["commonLicenseReferences"]
        unmapped = set(documents[resolved]["literalCommonLicensePaths"]) - references.keys()
        if unmapped:
            raise ValueError(f"Unmapped literal common-license paths for {key}: {sorted(unmapped)}")
        for common in references.values():
            if common not in common_files:
                data = notice(common)
                common_files[common] = {"sha256": sha256(data), "size": len(data)}
        packages.append({
            "package": key[0],
            "version": key[1],
            "architecture": key[2],
            "binaryMember": row["binaryMember"],
            "binarySha256": row["binary"]["sha256"],
            "sourceVersion": row["mappedSourceVersion"],
            "buildSourceReferences": row["buildSourceReferences"],
            "requestedCopyright": reference["requestedPath"],
            "resolvedCopyright": resolved,
            "copyrightSha256": reference["sha256"],
            "noticeSourcePackage": reference["noticeSourcePackage"],
            "commonLicenseReferences": references,
        })
    if len(packages) != expected_count:
        raise ValueError(f"{root.name}: expected {expected_count} packages, found {len(packages)}")
    extra_documents = {}
    for path in sorted(files.keys() - documents.keys()):
        if path.endswith("/copyright"):
            data = notice(path)
            extra_documents[path] = {
                "sha256": sha256(data), "size": len(data), **inspect_copyright(data)
            }
    return {
        "publisherManifestSha256": sha256(manifest),
        "binaryVolumeSha256": pin["binaryVolume"]["expectedSha256"],
        "noticeInventorySha256": sha256(index_raw),
        "summary": {
            "packageRows": len(packages),
            "distinctCopyrightPaths": len(documents),
            "distinctCopyrightHashes": len({doc["sha256"] for doc in documents.values()}),
            "packageClassifications": dict(Counter(
                documents[row["resolvedCopyright"]]["classification"] for row in packages
            )),
            "documentClassifications": dict(Counter(doc["classification"] for doc in documents.values())),
            "commonLicenseFiles": len(common_files),
        },
        "packages": packages,
        "copyrightDocuments": documents,
        "additionalCopyrightDocuments": extra_documents,
        "commonLicenseFiles": common_files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipient", type=Path)
    parser.add_argument("output", type=Path, help="Write the replayed receipt (.json.gz)")
    args = parser.parse_args()
    pins = json.loads((EVIDENCE / "cf20-debian-internal-handoff.json").read_bytes())["profiles"]
    profiles = {
        profile: inspect_profile(args.recipient / profile, pins[profile], count)
        for profile, count in PROFILE_COUNTS.items()
    }
    receipt = {
        "schemaVersion": 1,
        "scope": "retained-debian-package-copyright-document-field-triage",
        "profiles": profiles,
    }
    data = (json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
    with args.output.open("wb") as output, gzip.GzipFile(fileobj=output, filename="", mode="wb", mtime=0) as zipped:
        zipped.write(data)
    print(json.dumps({profile: value["summary"] for profile, value in profiles.items()}, indent=2))


if __name__ == "__main__":
    main()
