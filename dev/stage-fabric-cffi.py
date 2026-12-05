"""Stage or verify the reviewed Fabric CFFI wheel and libffi notice set."""
import argparse
from contextlib import suppress
import gzip
import hashlib
import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/first-light-audit/evidence/fabric-dev"
NOTICE_NAME = "libffi-LICENSE.txt"
NOTICE_SHA256 = "67894089811f93fca47a76f85e017da6f8582d4ba0905963c6e0f1ad6df7a195"


def wheel_pins():
    with gzip.open(EVIDENCE / "python-distributions.json.gz", "rt") as stream:
        package, = (row for row in json.load(stream) if row["project"] == "cffi")
    wheels = package["wheels"]
    if (package["version"] != "2.1.1" or len(wheels) != 6
            or set(package["wheel_by_target"].values()) != wheels.keys()):
        raise ValueError("expected the six reviewed Fabric development CFFI wheels")
    return {name: row["sha256"] for name, row in wheels.items()}


def checked_bytes(directory, name, digest):
    if Path(name).name != name or not name:
        raise ValueError(f"invalid staged filename: {name}")
    path = directory / name
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular file: {path}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return data


def verify(directory, wheels):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("expected a regular staging directory")
    expected = {**wheels, NOTICE_NAME: NOTICE_SHA256}
    actual = {path.name for path in directory.iterdir()}
    if expected.keys() != actual:
        raise ValueError(f"staging contents differ: missing {sorted(expected.keys() - actual)}, "
                         f"extra {sorted(actual - expected.keys())}")
    for name, digest in expected.items():
        checked_bytes(directory, name, digest)


def stage(source, destination, wheels):
    files = {name: checked_bytes(source, name, digest) for name, digest in wheels.items()}
    files[NOTICE_NAME] = checked_bytes(EVIDENCE, NOTICE_NAME, NOTICE_SHA256)
    destination.mkdir()
    written = []
    try:
        # Write the notice first. A consumer verifies the entire set before use.
        for name in (NOTICE_NAME, *wheels):
            with (destination / name).open("xb") as stream:
                written.append(destination / name)
                stream.write(files[name])
        verify(destination, wheels)
    except (OSError, ValueError):
        for path in written:
            path.unlink(missing_ok=True)
        with suppress(OSError):
            destination.rmdir()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--source", type=Path, help="stage from a directory of exact PyPI wheels")
    args = parser.parse_args()
    try:
        wheels = wheel_pins()
        if args.source is None:
            verify(args.destination, wheels)
        else:
            stage(args.source, args.destination, wheels)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Fabric CFFI staging refused: {error}\n")
    print(f"Verified {len(wheels)} CFFI wheels and the original libffi notice in {args.destination}.")


if __name__ == "__main__":
    main()
