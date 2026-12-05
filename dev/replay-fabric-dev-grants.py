"""Fetch or read the pinned Fabric development distributions and replay their notice hashes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import email
import gzip
import hashlib
import io
import json
import re
from pathlib import Path
import tarfile
from urllib.parse import urlsplit
from urllib.request import urlopen
import zipfile

RECEIPT = (Path(__file__).resolve().parents[1] / "docs/first-light-audit/evidence"
           / "fabric-dev/python-distributions.json.gz")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_container(row, directory):
    filename = row["filename"]
    if Path(filename).name != filename:
        raise ValueError(f"invalid distribution filename: {filename}")
    if directory is None:
        parsed = urlsplit(row["url"])
        if parsed.scheme != "https" or parsed.netloc != "files.pythonhosted.org":
            raise ValueError(f"unexpected distribution origin: {row['url']}")
        with urlopen(row["url"], timeout=90) as response:
            data = response.read(row["bytes"] + 1)
    else:
        data = (directory / filename).read_bytes()
    if len(data) != row["bytes"] or sha(data) != row["sha256"]:
        raise ValueError(f"distribution bytes differ: {filename}")
    return data


def notice(path):
    name = path.rsplit("/", 1)[-1].lower()
    return any(token in name for token in ("license", "licence", "copying", "notice", "copyright", "authors"))


def check_unique_members(names, filename):
    seen = set()
    for name in names:
        if name in seen:
            raise ValueError(f"duplicate archive member: {filename}/{name}")
        seen.add(name)


def source_notices(row, directory):
    filename = row["filename"]
    blob = io.BytesIO(read_container(row, directory))
    if filename.endswith(".zip"):
        with zipfile.ZipFile(blob) as archive:
            members = archive.infolist()
            check_unique_members((member.filename for member in members), filename)
            return {
                member.filename: sha(archive.read(member))
                for member in members if not member.is_dir() and notice(member.filename)
            }
    with tarfile.open(fileobj=blob) as archive:
        members = archive.getmembers()
        check_unique_members((member.name for member in members), filename)
        return {
            member.name: sha(archive.extractfile(member).read())
            for member in members if member.isfile() and notice(member.name)
        }


def replay(project, directory):
    originals = source_notices(project["source"], directory)
    wheels = project["wheels"]
    if set(project["wheel_by_target"].values()) != wheels.keys():
        raise ValueError(f"unknown or unreferenced wheel: {project['project']}")
    for key, wheel in wheels.items():
        if key != wheel["filename"]:
            raise ValueError(f"wheel label differs: {key}")
        with zipfile.ZipFile(io.BytesIO(read_container(wheel, directory))) as archive:
            members = archive.namelist()
            check_unique_members(members, wheel["filename"])
            native = [name for name in members if name.endswith((".so", ".a")) or ".so." in name]
            if native != wheel["native"]:
                raise ValueError(f"native-member inventory differs: {wheel['filename']}")
            names = {f.filename for f in archive.infolist() if not f.is_dir() and notice(f.filename)}
            if names != wheel["grants"].keys():
                raise ValueError(f"notice inventory differs: {wheel['filename']}")
            metadata, = (p for p in archive.namelist() if p.count("/") == 1 and p.endswith(".dist-info/METADATA"))
            dist_info = metadata.rsplit("/", 1)[0]
            headers = email.message_from_bytes(archive.read(metadata))
            name = re.sub(r"[-_.]+", "-", headers.get("Name", "").lower())
            if name != project["project"]:
                raise ValueError(f"project name differs: {wheel['filename']}")
            for key, expected in (
                ("Version", project["version"]), ("Requires-Python", wheel["requires_python"]),
                ("License-Expression", wheel["license_expression"]),
            ):
                if headers.get(key) != expected:
                    raise ValueError(f"{key} differs: {wheel['filename']}")
            if headers.get_all("Requires-Dist", []) != wheel["requires_dist"]:
                raise ValueError(f"dependency declarations differ: {wheel['filename']}")
            for path in headers.get_all("License-File", []):
                if f"{dist_info}/licenses/{path}" not in names and f"{dist_info}/{path}" not in names:
                    raise ValueError(f"missing declared notice: {wheel['filename']}/{path}")
            for name in names:
                evidence = wheel["grants"][name]
                actual = sha(archive.read(name))
                matches = {p for p, digest in originals.items() if digest == actual}
                if not matches or actual != evidence["sha256"] or matches != set(evidence["sdist_matches"]):
                    raise ValueError(f"source grant differs: {wheel['filename']}/{name}")
    return sum(len(w["grants"]) for w in project["wheels"].values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, help="offline directory containing the reviewed wheels and sdists")
    args = parser.parse_args()
    projects = json.loads(gzip.decompress(RECEIPT.read_bytes()))
    with ThreadPoolExecutor(max_workers=4) as pool:
        result = pool.map(lambda project: replay(project, args.directory), projects)
        print(f"Verified {sum(result)} matching wheel/source notice files.")
