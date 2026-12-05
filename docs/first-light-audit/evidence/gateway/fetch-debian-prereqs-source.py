#!/usr/bin/env python3
"""Fetch the exact corresponding source inputs recorded for a Debian DEB volume."""

import argparse
import concurrent.futures
import hashlib
import json
import shutil
import tempfile
import urllib.request
from pathlib import Path

VOLUMES = {
    "debian-uefi-amd64": "pilot-prereqs-uefi-amd64-v2.tar",
    "debian-wifi-amd64": "gateway-prereqs-debian13-amd64-wifi.tar",
}
MANIFEST = Path(__file__).with_name("debian-prereqs-corresponding-source.json")


def matches(path, entry):
    if not path.is_file() or path.stat().st_size != entry["size"]:
        return False
    with path.open("rb") as source_file:
        return hashlib.file_digest(source_file, "sha256").hexdigest() == entry["sha256"]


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
    with volume.open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != digests[0]:
            raise ValueError(f"Binary volume digest differs from {profile}")
    if destination.is_symlink() or not destination.is_dir():
        raise ValueError("A source delivery directory is required")
    for source, entry in tasks:
        folder = destination / source
        path = folder / entry["name"]
        if folder.is_symlink() or path.is_symlink() or not matches(path, entry):
            raise ValueError(f"Delivered source missing or differs: {source}/{entry['name']}")


def main():
    inventory = json.loads(MANIFEST.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=sorted(inventory["binaryToSource"]))
    parser.add_argument("destination", type=Path)
    parser.add_argument("--verify-delivery", type=Path, metavar="BINARY_VOLUME",
                        help="offline: verify the binary volume and existing corresponding source files")
    args = parser.parse_args()

    sources = sorted({row["source"] for row in inventory["binaryToSource"][args.profile]})
    tasks = [(source, entry) for source in sources for entry in inventory["sourcePackages"][source]]
    if args.verify_delivery is not None:
        try:
            verify_delivery(args.profile, args.verify_delivery, args.destination, tasks)
        except (OSError, ValueError) as error:
            parser.exit(1, f"Delivery verification failed: {error}\n")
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
