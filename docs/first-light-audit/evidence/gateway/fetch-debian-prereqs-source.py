#!/usr/bin/env python3
"""Fetch the exact corresponding source inputs recorded for a Debian DEB volume."""

import argparse
import concurrent.futures
import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
from pathlib import Path

VOLUMES = {
    "debian-uefi-amd64": "pilot-prereqs-uefi-amd64-v2.tar",
    "debian-wifi-amd64": "gateway-prereqs-debian13-amd64-wifi.tar",
}
MANIFEST = Path(__file__).with_name("debian-prereqs-corresponding-source.json")


def observed_file(path):
    with path.open("rb") as source_file:
        return {"size": os.fstat(source_file.fileno()).st_size,
                "sha256": hashlib.file_digest(source_file, "sha256").hexdigest()}


def matches(path, entry):
    return (path.is_file() and path.stat().st_size == entry["size"]
            and observed_file(path)["sha256"] == entry["sha256"])


def fetch(root, source, entry):
    source_dir = root / source
    source_dir.mkdir(parents=True, exist_ok=True)
    destination = source_dir / entry["name"]
    if matches(destination, entry):
        return

    with tempfile.NamedTemporaryFile(dir=source_dir, delete=False) as temporary:
        staged = Path(temporary.name)
        try:
            with urllib.request.urlopen(entry["url"], timeout=60) as stream:
                shutil.copyfileobj(stream, temporary)
            temporary.flush()
            if not matches(staged, entry):
                raise ValueError(f"Size or SHA-256 mismatch for {entry['url']}")
            staged.replace(destination)
        finally:
            staged.unlink(missing_ok=True)


def verify_delivery(profile, volume, destination, tasks):
    """Read the recipient's binary and sources using only reviewed local pins."""
    volume_name = VOLUMES[profile]
    pins = MANIFEST.with_name("reviewed-artifacts.sha256").read_text().splitlines()
    digests = [line.split()[0] for line in pins if line.split()[1] == volume_name]
    if len(digests) != 1:
        raise ValueError(f"Expected one reviewed binary volume pin for {profile}")
    if volume.is_symlink() or not volume.is_file():
        raise ValueError("A regular binary volume is required")
    binary = observed_file(volume)
    if binary["sha256"] != digests[0]:
        raise ValueError(f"Binary volume digest differs from {profile}")
    if destination.is_symlink() or not destination.is_dir():
        raise ValueError("A source delivery directory is required")
    files = []
    required = set()
    for source, entry in tasks:
        folder = destination / source
        path = folder / entry["name"]
        relative = path.relative_to(destination).as_posix()
        expected = {"size": entry["size"], "sha256": entry["sha256"]}
        if folder.is_symlink() or path.is_symlink() or not path.is_file():
            raise ValueError(f"Delivered source missing or differs: {relative}")
        observed = observed_file(path)
        if observed != expected:
            raise ValueError(f"Delivered source missing or differs: {relative}")
        required.add(relative)
        files.append({"path": relative, "expected": expected, "observed": observed})

    def listing_error(error):
        raise error

    extras = []
    for root, dirs, names in os.walk(destination, followlinks=False, onerror=listing_error):
        for name in [*names, *(name for name in dirs if (Path(root) / name).is_symlink())]:
            relative = (Path(root) / name).relative_to(destination).as_posix()
            if relative not in required:
                extras.append(relative)
    return {
        "schemaVersion": 1,
        "scope": "offline-byte-verification",
        "profile": profile,
        "binaryVolume": {"reviewedName": volume_name, "expectedSha256": digests[0],
                         "observed": binary},
        "requiredSourceFiles": sorted(files, key=lambda entry: entry["path"]),
        "extraEntries": sorted(extras),
    }


def main():
    inventory = json.loads(MANIFEST.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=sorted(inventory["binaryToSource"]))
    parser.add_argument("destination", type=Path)
    parser.add_argument("--verify-delivery", type=Path, metavar="BINARY_VOLUME",
                        help="offline: verify the binary volume and existing corresponding source files")
    parser.add_argument("--receipt", action="store_true",
                        help="write a successful verification receipt as JSON to stdout")
    args = parser.parse_args()
    if args.receipt and args.verify_delivery is None:
        parser.error("--receipt requires --verify-delivery")

    sources = sorted({row["source"] for row in inventory["binaryToSource"][args.profile]})
    tasks = [(source, entry) for source in sources for entry in inventory["sourcePackages"][source]]
    if args.verify_delivery is not None:
        try:
            receipt = verify_delivery(args.profile, args.verify_delivery, args.destination, tasks)
        except (OSError, ValueError) as error:
            parser.exit(1, f"Delivery verification failed: {error}\n")
        if args.receipt:
            print(json.dumps(receipt, indent=2))
        else:
            print(f"Verified {args.profile} binary volume and {len(tasks)} delivered files "
                  f"from {len(sources)} source versions")
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as workers:
        results = [workers.submit(fetch, args.destination, source, entry) for source, entry in tasks]
        for result in concurrent.futures.as_completed(results):
            result.result()
    print(f"Verified {len(tasks)} files for {len(sources)} source versions in {args.destination}")


if __name__ == "__main__":
    main()
