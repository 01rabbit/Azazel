"""Replay Fabric wheel native linkage and the development Rust crate receipts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import tomllib
import zipfile

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/first-light-audit/evidence"
DEV = EVIDENCE / "fabric-dev"
CONSUMER = EVIDENCE / "planes/consumer-closure/fabric-wheel-byte-receipt.json"
ARCHITECTURES = {"x86_64": "Advanced Micro Devices X86-64", "aarch64": "AArch64"}
MARKERS = {"cffistatic_ffi_call", "ffi_prep_cif", "sodium_init", "PyInit__speedups",
           "crypto_aead_aegis128l_encrypt"}
GRANT_NAME = re.compile(r"^(license|licence|notice|copyright|copying|unlicense|authors)", re.I)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, digest):
    if sha256(path.read_bytes()) != digest:
        raise ValueError(f"archive digest mismatch: {path.name}")
    return path


def require_unique_members(names, filename):
    if len(names) != len(set(names)):
        raise ValueError(f"duplicate archive member: {filename}")


def native_receipt(path, names, architecture):
    with zipfile.ZipFile(path) as wheel, tempfile.TemporaryDirectory() as scratch:
        members = wheel.namelist()
        require_unique_members(members, path.name)
        if names is None:
            names = [name for name in members if name.endswith(".so")]
            if len(names) != 1:
                raise ValueError(f"expected one native member in {path.name}")
        for name in names:
            blob = wheel.read(name)
            member = Path(scratch) / "member"
            member.write_bytes(blob)
            output = subprocess.check_output(
                ["readelf", "-h", "-dW", "-Ws", str(member)], env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
                text=True,
            )
            machine, = re.findall(r"^\s*Machine:\s*(\S.*)$", output, re.M)
            if machine != ARCHITECTURES[architecture]:
                raise ValueError(f"wrong ELF machine for {path.name}:{name}: {machine}")
            markers = {
                fields[7] for line in output.splitlines() if (fields := line.split())
                and re.fullmatch(r"\d+:", fields[0]) and len(fields) >= 8
                and fields[6].isdigit() and fields[7] in MARKERS
            }
            crate_paths = {
                item.decode("ascii") for item in re.findall(
                    rb"/registry/src/index\.crates\.io-[a-f0-9]+/([\w.-]+-[0-9][\w.+-]*/[\w./+-]+\.rs)",
                    blob,
                )
            }
            yield {
                "member": name, "sha256": sha256(blob), "machine": machine,
                "needed": sorted(set(re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", output))),
                "defined_symbols": sorted(markers), "rust_source_paths": sorted(crate_paths),
            }


def development_receipt(directory):
    with gzip.open(DEV / "python-distributions.json.gz", "rt") as stream:
        records = json.load(stream)
    for package in records:
        for wheel in package["wheels"].values():
            if wheel["native"]:
                name = wheel["filename"]
                architecture, = {arch for target, filename in package["wheel_by_target"].items()
                                 if filename == name for arch in ARCHITECTURES if target.endswith(arch)}
                path = verified(directory / name, wheel["sha256"])
                yield {
                    "wheel": name, "sha256": wheel["sha256"], "scope": "development",
                    "elf": list(native_receipt(path, wheel["native"], architecture)),
                }


def consumer_receipt(directory):
    record = json.loads(CONSUMER.read_text())["runtime_closure"]["pydantic-core"]
    manifest = record["manifest"]
    amd64_name = Path(manifest["path"]).name
    for architecture, filename, digest in (
        ("x86_64", amd64_name, manifest["sha256"]),
        ("aarch64", amd64_name.replace("x86_64", "aarch64"), record["arm64_lock"]["sha256"]),
    ):
        wheel = verified(directory / filename, digest)
        yield {"wheel": filename, "sha256": digest,
               "scope": "amd64 consumer" if architecture == "x86_64" else "ARM64 lock",
               "elf": list(native_receipt(wheel, None, architecture))}


def crate_receipts(directory, wheel_directory, observed_paths):
    with gzip.open(DEV / "python-distributions.json.gz", "rt") as stream:
        source, = [record["source"] for record in json.load(stream)
                   if record["project"] == "pydantic-core"]
    sdist = verified(wheel_directory / source["filename"], source["sha256"])
    with tarfile.open(sdist, "r:gz") as archive:
        require_unique_members(archive.getnames(), sdist.name)
        lock = archive.extractfile("pydantic_core-2.50.5/Cargo.lock").read()
    observed = {}
    for path in observed_paths:
        crate, _ = path.split("/", 1)
        observed.setdefault(crate, set()).add(path)
    packages = [row for row in tomllib.loads(lock.decode())["package"] if "checksum" in row]
    package_ids = {f"{row['name']}-{row['version']}" for row in packages}
    if not observed.keys() <= package_ids:
        raise ValueError(f"ELF paths absent from Cargo.lock: {observed.keys() - package_ids}")
    for row in packages:
        identity = f"{row['name']}-{row['version']}"
        crate = verified(directory / f"{identity}.crate", row["checksum"])
        with tarfile.open(crate, "r:gz") as tar:
            members = tar.getnames()
            require_unique_members(members, crate.name)
            manifest = tomllib.loads(tar.extractfile(f"{identity}/Cargo.toml").read().decode())
            paths = {entry.name: sha256(tar.extractfile(entry).read()) for entry in tar.getmembers()
                     if entry.isfile() and GRANT_NAME.match(Path(entry.name).name)}
            absent_paths = observed.get(identity, set()) - set(members)
            if absent_paths:
                raise ValueError(f"ELF paths absent from {identity}: {sorted(absent_paths)}")
            metadata = manifest["package"]
            yield {"crate": identity, "sha256": row["checksum"], "declared_license": metadata.get("license"),
                   "declared_license_file": metadata.get("license-file"), "grant_paths": paths,
                   "elf_path_observed": identity in observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development_archives", type=Path)
    parser.add_argument("consumer_wheels", type=Path)
    parser.add_argument("crate_archives", type=Path)
    args = parser.parse_args()
    development = list(development_receipt(args.development_archives))
    consumer = list(consumer_receipt(args.consumer_wheels))
    observed = {path for wheel in development for elf in wheel["elf"]
                for path in elf["rust_source_paths"]}
    crates = list(crate_receipts(args.crate_archives, args.development_archives, observed))
    print(json.dumps({"wheels": development + consumer, "development_crates": crates},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
