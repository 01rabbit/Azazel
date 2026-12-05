"""Compare the reviewed Nexus preview's member bytes to the historical inventories."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import tarfile
import zipfile
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/first-light-audit/evidence"
PREVIEW = "b031d4852fbb67f60183db9a064ca062c4120150aa3ce29304a5ab9324bc366d"
OLD_TAGS = {"v0.1.0", "v0.2.0", "v0.3.0", "v0.4.0"}


def inventories():
    zero = json.loads(gzip.decompress((EVIDENCE / "source/Azazel-Zero.spdx.json.gz").read_bytes()))
    digests = {
        checksum["checksumValue"]
        for member in zero["files"]
        for checksum in member["checksums"] if checksum["algorithm"] == "SHA256"
    }
    for release in json.loads((EVIDENCE / "fabric-release/archives.json").read_bytes()):
        digests.update(release["artwork"].values())
        if release["tag"] in OLD_TAGS:
            digests.update(release[fmt]["sha256"] for fmt in ("tar", "zip"))
    with (EVIDENCE / "platforms/pages-and-asset-origins/asset-blobs.tsv").open() as ledger:
        blobs = {row["git_blob"] for row in csv.DictReader(ledger, delimiter="\t")}
    with (EVIDENCE / "platforms/inherited-files.tsv").open() as ledger:
        for row in csv.DictReader(ledger, delimiter="\t"):
            for column in ("upstream_git_blob", "successor_git_blob"):
                if row[column]:
                    blobs.add(row[column])
    return digests, blobs


def inspect(archive):
    digests, blobs = inventories()
    result = {"tar_members": 0, "wheels": 0, "wheel_members": 0, "empty_matches": 0,
              "nonempty_matches": []}

    def check(name, data):
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if hashlib.sha256(data).hexdigest() in digests or blob in blobs:
            if data:
                result["nonempty_matches"].append(name)
            else:
                result["empty_matches"] += 1

    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != PREVIEW:
            raise ValueError("expected the independently recorded amd64 preview digest")
        source.seek(0)
        with tarfile.open(fileobj=source, mode="r:gz") as bundle:
            names = set()
            for member in bundle:
                if not member.isfile() or member.name in names:
                    raise ValueError(f"ambiguous preview member {member.name}")
                names.add(member.name)
                data = bundle.extractfile(member).read()
                check(member.name, data)
                result["tar_members"] += 1
                if member.name.endswith(".whl"):
                    result["wheels"] += 1
                    with zipfile.ZipFile(io.BytesIO(data)) as wheel:
                        if len(wheel.infolist()) != len(set(wheel.namelist())):
                            raise ValueError(f"duplicate wheel member in {member.name}")
                        for entry in wheel.infolist():
                            check(f"{member.name}!{entry.filename}", wheel.read(entry))
                            result["wheel_members"] += 1
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    result = inspect(parser.parse_args().archive)
    print(json.dumps(result, indent=2))
    if result["nonempty_matches"]:
        raise SystemExit(1)
