"""Inventory the exact contents of a Git tree, without executing project code."""
import argparse
import gzip
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def build(repo, name, commit):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])

    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("provide a full commit object ID")
    timestamp = git("show", "-s", "--format=%ct", commit)
    created = datetime.fromtimestamp(int(timestamp), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = git("ls-tree", "-rz", commit).split(b"\0")
    files = []
    relationships = []
    with subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for entry in filter(None, entries):
            header, path = entry.split(b"\t", 1)
            mode, kind, oid = header.split()
            if kind != b"blob":
                raise ValueError(f"separate source inventory needed for {path!r}")
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            reported, obj_type, size = proc.stdout.readline().split()
            if reported != oid or obj_type != b"blob":
                raise ValueError("unexpected Git object")
            blob = proc.stdout.read(int(size))
            if len(blob) != int(size) or proc.stdout.read(1) != b"\n":
                raise ValueError("truncated Git object")
            fid = f"SPDXRef-File-{len(files)+1}"
            files.append({"fileName": "./"+path.decode("utf-8"), "SPDXID": fid,
                          "checksums": [{"algorithm": alg, "checksumValue": hashlib.new(alg.lower(), blob).hexdigest()}
                                        for alg in ("SHA1", "SHA256")],
                          "licenseConcluded": "NOASSERTION", "licenseInfoInFiles": ["NOASSERTION"],
                          "copyrightText": "NOASSERTION",
                          "comment": "git mode "+mode.decode()+", blob "+oid.decode()})
            relationships.append({"spdxElementId": "SPDXRef-Source", "relationshipType": "CONTAINS",
                                  "relatedSpdxElement": fid})
        proc.stdin.close()
        if proc.wait():
            raise ValueError("git cat-file failed")
    verification = hashlib.sha1("".join(sorted(f["checksums"][0]["checksumValue"] for f in files)).encode()).hexdigest()
    return {"spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT",
            "name": name+"-source", "documentNamespace": f"https://github.com/01rabbit/{name}/commit/{commit}/spdx/source-v1",
            "creationInfo": {"created": created, "creators": ["Tool: Azazel-source-sbom-1"]},
            "documentDescribes": ["SPDXRef-Source"],
            "packages": [{"name": name, "SPDXID": "SPDXRef-Source", "versionInfo": commit,
                          "downloadLocation": f"git+https://github.com/01rabbit/{name}.git@{commit}",
                          "filesAnalyzed": True, "licenseConcluded": "NOASSERTION",
                          "licenseDeclared": "NOASSERTION", "licenseInfoFromFiles": ["NOASSERTION"],
                          "copyrightText": "NOASSERTION", "packageVerificationCode": {"packageVerificationCodeValue": verification}}],
            "files": files, "relationships": relationships}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("checkout", "name", "commit", "output"):
        parser.add_argument(arg)
    args = parser.parse_args()
    encoded = json.dumps(build(args.checkout, args.name, args.commit), separators=(",", ":"), ensure_ascii=False).encode()
    with Path(args.output).open("wb") as target:
        with gzip.GzipFile(filename="", fileobj=target, mode="wb", mtime=0) as compressed:
            compressed.write(encoded)
