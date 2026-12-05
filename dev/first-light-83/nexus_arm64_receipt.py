#!/usr/bin/env python3
"""Replay the Nexus CPython 3.13 ARM64 lab evidence and available wheel bytes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

TARGET = "debian-13-aarch64-cp313"
PROFILE = "debian-13-arm64-cp313-lab"
PURPOSE = "lab-software-verification"
NAMES = {
    "build-debian-packages.txt", "build-image-id.txt", "bundle.sha256",
    "install.json", "manifest.json", "runtime-debian-packages.txt",
    "runtime-image-id.txt", "wheels/wheelhouse.json",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def inventory(text):
    packages = dict(line.split("\t") for line in text.splitlines())
    require(len(packages) == len(text.splitlines()), "duplicate Debian package")
    return packages


def wheel_record(payload, filename):
    licenses = {}
    native = {}
    with ZipFile(payload) as archive, TemporaryDirectory() as scratch:
        for name in archive.namelist():
            if archive.getinfo(name).is_dir():
                continue
            basename = Path(name).name.upper()
            if "/licenses/" in name or basename.startswith(("COPYING", "LICENSE", "NOTICE")):
                licenses[name] = digest(archive.read(name))
            if name.endswith(".so"):
                obj = archive.read(name)
                scratch_file = Path(scratch) / "native.so"
                scratch_file.write_bytes(obj)
                report = subprocess.check_output(
                    ["readelf", "-h", "-d", str(scratch_file)], text=True, encoding="utf-8"
                )
                require(re.search(r"^\s*Machine:\s+AArch64\s*$", report, re.MULTILINE),
                        f"{filename}:{name} is not AArch64")
                native[name] = {"sha256": digest(obj),
                                "needed": re.findall(r"\(NEEDED\).*?\[(.+?)\]", report)}
    require(licenses, f"{filename} carries no license evidence")
    return {"license_members": licenses, "native_members": native}


def replay(path, artifact, head, lock, wheel_dirs):
    raw = path.read_bytes()
    require(artifact["digest"] == f"sha256:{digest(raw)}", "Actions artifact digest mismatch")
    require(artifact["name"] == f"arm64-cp313-lab-evidence-{head}", "artifact name mismatch")
    run = artifact["workflow_run"]
    require(run["head_branch"] == "main" and run["head_sha"] == head
            and run["repository_id"] == run["head_repository_id"], "unexpected Actions run source")
    with ZipFile(path) as archive:
        require(len(archive.namelist()) == len(NAMES) and set(archive.namelist()) == NAMES,
                "unexpected Actions artifact members")
        files = {name: archive.read(name) for name in NAMES}

    manifest = json.loads(files["manifest.json"])
    wheelhouse = json.loads(files["wheels/wheelhouse.json"])
    installed = json.loads(files["install.json"])
    require(all(doc["target"] == TARGET for doc in (manifest, wheelhouse, installed)),
            "target mismatch")
    identity = manifest["repository_identity"]
    require(identity == wheelhouse["repository_identity"] and identity["commit"] == head
            and identity["worktree_state"] == "clean", "checkout identity mismatch")
    require(wheelhouse["builder"]["machine"] == "aarch64"
            and wheelhouse["builder"]["python"] == "3.13", "builder architecture or Python mismatch")
    require(manifest["slots"] == {name: row["state"] for name, row in installed["slots"].items()}
            and manifest["slots"] == dict.fromkeys(("deb", "edge-package", "knowledge", "model"), "empty"),
            "lab slots differ")
    manifest_digest = digest((json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode())
    require(installed["manifest_sha256"] == installed["recheck"]["manifest_sha256"] == manifest_digest
            and installed["recheck"]["recheck"] == "pass", "canonical manifest recheck mismatch")
    runtime_report = installed["install"]
    require(runtime_report["observed_platform"] == {"platform_profile_id": PROFILE, "purpose": PURPOSE}
            and runtime_report["imports"] == runtime_report["pip_check"] == "pass",
            "offline install outcome mismatch")
    require(len(manifest["artifacts"]) == sum(installed["counts"].values())
            == installed["recheck"]["files"], "payload counts differ")
    require(installed["bundle_authenticated"] is False and installed["signature"]["present"] is False,
            "unexpected bundle signature status")
    build_id = files["build-image-id.txt"].decode().strip()
    runtime_id = files["runtime-image-id.txt"].decode().strip()
    require(build_id != runtime_id, "build and runtime used the same image")
    build = inventory(files["build-debian-packages.txt"].decode())
    runtime = inventory(files["runtime-debian-packages.txt"].decode())
    tooling = {"gcc", "make", "git", "python3-dev"}
    require(tooling <= build.keys() and not tooling & runtime.keys()
            and "python3-venv" in runtime, "unexpected build tools or runtime inventory")

    lock_text = lock.decode().replace("\\\n", "")
    locked = {requirement.lower(): checksum for requirement, checksum in re.findall(
        r"^([^#\s]+==[^\s]+) +--hash=sha256:([0-9a-f]{64})$", lock_text, re.MULTILINE
    )}
    members = {row["path"]: row for row in manifest["artifacts"] if row["kind"] == "wheel"}
    requirements = set()
    wheels = {}
    for wheel in wheelhouse["wheels"]:
        filename = wheel["file"]
        require(Path(filename).name == filename and filename not in wheels, "invalid wheel filename")
        member = members.pop(f"wheels/{filename}")
        for field in ("sha256", "size", "requirement"):
            require(member[field] == wheel[field], f"{filename} {field} mismatch")
        requirement = wheel["requirement"]
        require(requirement not in requirements, "duplicate wheel requirement")
        requirements.add(requirement)
        if requirement in locked:
            require(locked.pop(requirement) == wheel["sha256"], f"{filename} lock hash mismatch")
        else:
            require(requirement.split("==")[0] in {"azazel-nexus", "azazel-nexus-runtime"},
                    f"{filename} missing from the lock")
        paths = [root / filename for root in wheel_dirs if (root / filename).is_file()]
        record = {**wheel, "bytes_verified": bool(paths)}
        if paths:
            for payload in paths:
                raw_wheel = payload.read_bytes()
                require(len(raw_wheel) == wheel["size"] and digest(raw_wheel) == wheel["sha256"],
                        f"{filename} downloaded wheel mismatch")
            record.update(wheel_record(paths[0], filename))
        wheels[filename] = record
    require(not locked and not members and requirements == set(runtime_report["distributions"]),
            "wheel lock, manifest or installed set differs")
    bundle_digest, bundle_name = files["bundle.sha256"].decode().split()
    require(re.fullmatch(r"[0-9a-f]{64}", bundle_digest) and bundle_name == "lab.tar.gz",
            "invalid outer bundle digest")
    return {
        "source_commit": head, "target": TARGET, "artifact_id": artifact["id"],
        "run_id": run["id"], "actions_zip_sha256": digest(raw),
        "evidence_members": {name: digest(payload) for name, payload in files.items()},
        "canonical_manifest_sha256": manifest_digest, "bundle_sha256_reported": bundle_digest,
        "lock_sha256": digest(lock), "manifest_entries": len(manifest["artifacts"]),
        "builder": wheelhouse["builder"], "images": {
            "build": {"image_id": build_id, "debian_packages": build},
            "runtime": {"image_id": runtime_id, "debian_packages": runtime},
        },
        "install": {"observed_platform": runtime_report["observed_platform"],
                    "imports": runtime_report["imports"], "pip_check": runtime_report["pip_check"],
                    "bundle_authenticated": installed["bundle_authenticated"],
                    "slots": installed["slots"]},
        "wheels": wheels,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_zip", type=Path)
    parser.add_argument("artifact_metadata", type=Path)
    parser.add_argument("head")
    parser.add_argument("lock", type=Path)
    parser.add_argument("wheel_dirs", nargs="+", type=Path)
    args = parser.parse_args()
    result = replay(args.evidence_zip, json.loads(args.artifact_metadata.read_bytes()), args.head,
                    args.lock.read_bytes(), args.wheel_dirs)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
