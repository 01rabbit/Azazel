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


def main():
    inventory = json.loads(MANIFEST.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=sorted(inventory["binaryToSource"]))
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()

    sources = sorted({row["source"] for row in inventory["binaryToSource"][args.profile]})
    tasks = [(source, entry) for source in sources for entry in inventory["sourcePackages"][source]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as workers:
        results = [workers.submit(fetch, args.destination, source, entry) for source, entry in tasks]
        for result in concurrent.futures.as_completed(results):
            result.result()
    print(f"Verified {len(tasks)} files for {len(sources)} source versions in {args.destination}")


if __name__ == "__main__":
    main()
