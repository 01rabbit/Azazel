"""Read ELF dependency and version-node metadata from the nominated CF-20 files."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

NOMINATION = Path(__file__).resolve().parents[2] / "docs/first-light-audit/evidence/gateway/cf20-wifi-nomination.json"
# Only these two reviewed Debian packages supply the selected executable's loader and DSOs.
DEBS = {
    "libc6": "repo/pool/main/g/glibc/libc6_2.41-12+deb13u5_amd64.deb",
    "libgcc-s1": "repo/pool/main/g/gcc-14/libgcc-s1_14.2.0-19_amd64.deb",
}
LIBDIR = "./usr/lib/x86_64-linux-gnu/"
PROVIDERS = {
    "libc.so.6": ("libc6", LIBDIR + "libc.so.6"),
    "ld-linux-x86-64.so.2": ("libc6", LIBDIR + "ld-linux-x86-64.so.2"),
    "libgcc_s.so.1": ("libgcc-s1", LIBDIR + "libgcc_s.so.1"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def member(archive, name):
    matches = [row for row in archive if row.name == name]
    if len(matches) != 1 or not matches[0].isfile():
        raise ValueError(f"Expected exactly one regular member {name}")
    return archive.extractfile(matches[0]).read()


def reviewed_file(directory, record):
    path = directory / record["name"]
    expected = record["sha256"]
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"Delivery hash mismatch for {path.name}")
    return io.BytesIO(data)


def metadata(path):
    output = subprocess.check_output(
        ["readelf", "-W", "-h", "-l", "-d", "-V", str(path)],
        env={**os.environ, "LC_ALL": "C"}, text=True,
    )
    if not re.search(r"Machine:\s+Advanced Micro Devices X86-64", output):
        raise ValueError(f"Unexpected ELF architecture for {path.name}")
    requirements = {}
    definitions = set()
    library = None
    section = ""
    for line in output.splitlines():
        if line.startswith("Version "):
            section = line.split()[1]
            library = None
        if section == "needs":
            if match := re.search(r"File: (\S+)", line):
                library = match[1]
                requirements[library] = []
            if match := re.search(r"Name: (\S+)", line):
                requirements[library].append(match[1])
        if section == "definition" and (match := re.search(r"Name: (\S+)", line)):
            definitions.add(match[1])
    loaders = re.findall(r"Requesting program interpreter: ([^\]]+)", output)
    return {
        "sha256": digest(path.read_bytes()),
        "needed": sorted(re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", output)),
        "version_needs": {name: sorted(values) for name, values in requirements.items()},
        "interpreter": loaders[0] if loaders else None,
    }, definitions


def inventory(directory):
    spec = json.loads(NOMINATION.read_text())
    wrapper = reviewed_file(directory, spec["files"]["edge_notices"])
    volume = reviewed_file(directory, spec["files"]["debian"])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with tarfile.open(fileobj=wrapper) as outer:
            payload = member(outer, "azazel-edge-core-0.2.0-x86_64.tar.gz")
        with tarfile.open(fileobj=io.BytesIO(payload)) as inner:
            (root / "azazel-edge-core").write_bytes(member(inner, "bin/azazel-edge-core"))
        providers = {}
        with tarfile.open(fileobj=volume) as media:
            for package, deb_path in DEBS.items():
                deb = member(media, deb_path)
                deb_file = root / (package + ".deb")
                deb_file.write_bytes(deb)
                data = subprocess.check_output(["dpkg-deb", "--fsys-tarfile", str(deb_file)])
                with tarfile.open(fileobj=io.BytesIO(data)) as files:
                    for library, (owner, location) in PROVIDERS.items():
                        if owner == package:
                            (root / library).write_bytes(member(files, location))
                            providers[library] = {"deb_member": deb_path, "deb_sha256": digest(deb), "path": location}
                    if package == "libc6":
                        loader_link = files.getmember("./usr/lib64/ld-linux-x86-64.so.2")
                        if not loader_link.issym() or loader_link.linkname != "../lib/x86_64-linux-gnu/ld-linux-x86-64.so.2":
                            raise ValueError("Unexpected Debian loader symlink")
        objects = {}
        definitions = {}
        for name in ["azazel-edge-core", *providers]:
            objects[name], definitions[name] = metadata(root / name)
        if objects["azazel-edge-core"]["interpreter"] != "/lib64/ld-linux-x86-64.so.2":
            raise ValueError("Unexpected Edge interpreter")
        for name, obj in objects.items():
            if not set(obj["needed"]) <= providers.keys():
                raise ValueError(f"Unmapped dependency for {name}")
            for provider, versions in obj["version_needs"].items():
                if provider not in providers or not set(versions) <= definitions[provider]:
                    raise ValueError(f"Missing version provider for {name}: {provider}")
    return {"nexus_revision": spec["nexus_revision"], "edge_revision": spec["edge_revision"],
            "wrapper_sha256": spec["files"]["edge_notices"]["sha256"],
            "volume_sha256": spec["files"]["debian"]["sha256"],
            "elf_objects": objects, "providers": providers}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path)
    print(json.dumps(inventory(parser.parse_args().files), indent=2, sort_keys=True))
