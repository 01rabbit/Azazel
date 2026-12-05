#!/usr/bin/env python3
"""Replay the Nexus CPython 3.13 ARM64 lab evidence and available wheel bytes."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

TARGET = "debian-13-aarch64-cp313"
PROFILE = "debian-13-arm64-cp313-lab"
PURPOSE = "lab-software-verification"
SOURCE_COMMIT = "46f29d11fc9b4d472bf30a6ed1adf1909621c2d3"
REPOSITORY_ID = 1375451524  # 01rabbit/Azazel-Nexus
RUN_ID = 47476835005
ARTIFACT_ID = 15914348400
ZIP_SHA256 = "34002be223970a60a9800e9de2ee7ef68f8ddcc3dacd2440ca1330adbe9a945b"
LOCK_SHA256 = "c3c96333c049b050a712f14b4c132930cb5cb527440804c2e0b1272b82902c06"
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


def unique_mapping(pairs, kind):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate {kind}: {key}")
        result[key] = value
    return result


def read_json(raw):
    return json.loads(raw, object_pairs_hook=lambda pairs: unique_mapping(pairs, "JSON key"))


def inventory(text):
    return unique_mapping((line.split("\t") for line in text.splitlines()), "Debian package")


def lock_entries(raw):
    lock_text = raw.decode().replace("\\\n", "")
    pairs = []
    for line in lock_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([^\s]+)==([^\s]+) +--hash=sha256:([0-9a-f]{64})", line)
        require(match is not None, f"invalid lock entry: {line}")
        name, version, checksum = match.groups()
        canonical_name = re.sub(r"[-_.]+", "-", name).lower()
        pairs.append((canonical_name, (f"{canonical_name}=={version}", checksum)))
    return dict(unique_mapping(pairs, "lock package").values())


def wheel_members(entries):
    by_path = unique_mapping(((row["path"], row) for row in entries), "manifest path")
    wheels = {path: row for path, row in by_path.items() if row["kind"] == "wheel"}
    unique_mapping(((row["requirement"], path) for path, row in wheels.items()), "manifest requirement")
    return wheels


def check_artifact(artifact, raw):
    require(artifact["id"] == ARTIFACT_ID
            and artifact["name"] == f"arm64-cp313-lab-evidence-{SOURCE_COMMIT}",
            "unexpected Actions artifact identity")
    run = artifact["workflow_run"]
    require(run["id"] == RUN_ID and run["head_branch"] == "main" and run["head_sha"] == SOURCE_COMMIT
            and run["repository_id"] == run["head_repository_id"] == REPOSITORY_ID,
            "unexpected Actions run source")
    require(artifact["digest"] == f"sha256:{ZIP_SHA256}" and digest(raw) == ZIP_SHA256,
            "Actions artifact digest mismatch")


def wheel_record(payload, filename):
    licenses = {}
    native = {}
    with ZipFile(payload) as archive, TemporaryDirectory() as scratch:
        members = unique_mapping(((info.filename, info) for info in archive.infolist()),
                                 "wheel ZIP member")
        for name, info in members.items():
            if info.is_dir():
                continue
            basename = Path(name).name.upper()
            if "/licenses/" in name or basename.startswith(("COPYING", "LICENSE", "NOTICE")):
                licenses[name] = digest(archive.read(info))
            if name.endswith(".so"):
                obj = archive.read(info)
                scratch_file = Path(scratch) / "native.so"
                scratch_file.write_bytes(obj)
                report = subprocess.check_output(
                    ["readelf", "-h", "-d", str(scratch_file)], text=True, encoding="utf-8",
                    env={**os.environ, "LC_ALL": "C"}
                )
                require(re.search(r"^\s*Machine:\s+AArch64\s*$", report, re.MULTILINE),
                        f"{filename}:{name} is not AArch64")
                native[name] = {"sha256": digest(obj),
                                "needed": re.findall(r"\(NEEDED\).*?\[(.+?)\]", report)}
    require(licenses, f"{filename} carries no license evidence")
    return {"license_members": licenses, "native_members": native}


def replay(path, artifact, lock, wheel_dirs):
    raw = path.read_bytes()
    check_artifact(artifact, raw)
    with ZipFile(BytesIO(raw)) as archive:
        members = unique_mapping(((info.filename, info) for info in archive.infolist()),
                                 "Actions ZIP member")
        require(set(members) == NAMES, "unexpected Actions artifact members")
        files = {name: archive.read(info) for name, info in members.items()}

    manifest = read_json(files["manifest.json"])
    wheelhouse = read_json(files["wheels/wheelhouse.json"])
    installed = read_json(files["install.json"])
    require(all(doc["target"] == TARGET for doc in (manifest, wheelhouse, installed)),
            "target mismatch")
    identity = manifest["repository_identity"]
    require(identity == wheelhouse["repository_identity"] and identity["commit"] == SOURCE_COMMIT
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

    require(digest(lock) == LOCK_SHA256, "source lock digest mismatch")
    locked = lock_entries(lock)
    members = wheel_members(manifest["artifacts"])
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
            record.update(wheel_record(BytesIO(raw_wheel), filename))
        wheels[filename] = record
    require(not locked and not members and sorted(requirements) == sorted(runtime_report["distributions"]),
            "wheel lock, manifest or installed set differs")
    bundle_digest, bundle_name = files["bundle.sha256"].decode().split()
    require(re.fullmatch(r"[0-9a-f]{64}", bundle_digest) and bundle_name == "lab.tar.gz",
            "invalid outer bundle digest")
    return {
        "source_commit": SOURCE_COMMIT, "target": TARGET, "artifact_id": ARTIFACT_ID,
        "run_id": RUN_ID, "actions_zip_sha256": ZIP_SHA256,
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
    parser.add_argument("lock", type=Path)
    parser.add_argument("wheel_dirs", nargs="+", type=Path)
    args = parser.parse_args()
    result = replay(args.evidence_zip, read_json(args.artifact_metadata.read_bytes()),
                    args.lock.read_bytes(), args.wheel_dirs)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
