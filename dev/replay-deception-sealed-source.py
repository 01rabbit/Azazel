"""Reproduce the signed Deception reference payload from verified local inputs."""
import argparse
import ensurepip
import hashlib
from importlib.resources import files
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv


RECEIPT = (
    Path(__file__).resolve().parents[1]
    / "docs/first-light-audit/evidence/planes/deception-source/sealed-replay-inputs.json"
)


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_receipt(path):
    return json.loads(path.read_text(), object_pairs_hook=unique_object)


def validate_inputs(receipt):
    filenames = set()
    projects = set()
    for row in receipt["sources"] + receipt["wheels"]:
        filename = row["filename"]
        project = row["project"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]*", filename):
            raise ValueError(f"invalid input filename: {filename}")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", project):
            raise ValueError(f"invalid project name: {project}")
        normalized_project = re.sub(r"[-_.]+", "-", project).lower()
        if filename in filenames:
            raise ValueError(f"duplicate input filename: {filename}")
        if normalized_project in projects:
            raise ValueError(f"duplicate input project: {project}")
        filenames.add(filename)
        projects.add(normalized_project)


def stage_input(row, directory, staging):
    filename = row["filename"]
    target = staging / filename
    shutil.copyfile(directory / filename, target)
    if target.stat().st_size != row["bytes"] or sha256(target) != row["sha256"]:
        raise ValueError(f"input differs from receipt: {filename}")
    return target


def unpack_source(path, destination):
    with tarfile.open(path) as archive:
        members = archive.getmembers()
        names = [PurePosixPath(member.name) for member in members]
        roots = {name.parts[0] for name in names if name.parts}
        if len(set(names)) != len(names):
            raise ValueError(f"duplicate normalized source archive path: {path.name}")
        if len(roots) != 1:
            raise ValueError(f"expected one source archive root: {path.name}")
        for name, member in zip(names, members):
            if (
                not name.parts or name.is_absolute() or ".." in name.parts
                or name.as_posix() != member.name or "\\" in member.name
                or re.search(r"^[A-Za-z]:|[\x00-\x1f\x7f]", member.name)
                or not (member.isfile() or member.isdir())
            ):
                raise ValueError(f"unsafe or non-normalized source archive path: {member.name}")
        destination.mkdir()
        archive.extractall(destination, members=members, filter="data")
    return destination / roots.pop()


def publish_payload(candidate, output, receipt):
    digest = sha256(candidate)
    if candidate.stat().st_size != receipt["canonical_payload_bytes"] or digest != receipt["canonical_payload_sha256"]:
        raise ValueError("canonical payload differs from receipt")
    with candidate.open("rb") as source, output.open("xb") as target:
        shutil.copyfileobj(source, target)
    return digest


def replay(directory, output, receipt):
    validate_inputs(receipt)
    environment = receipt["environment"]
    current = (platform.python_version(), sys.implementation.name, platform.system(), platform.machine())
    expected = tuple(environment[key] for key in ("python", "implementation", "system", "machine"))
    if current != expected:
        raise ValueError(f"replay requires {' '.join(expected)}")

    pip_name = f"pip-{environment['bundled_pip']}-py3-none-any.whl"
    pip_wheel = files(ensurepip) / "_bundled" / pip_name
    if hashlib.sha256(pip_wheel.read_bytes()).hexdigest() != environment["bundled_pip_sha256"]:
        raise ValueError("bundled pip wheel differs from receipt")

    with tempfile.TemporaryDirectory(prefix="deception-sealed-") as temporary:
        root = Path(temporary)
        staged = root / "inputs"
        staged.mkdir()
        wheels = [stage_input(row, directory, staged) for row in receipt["wheels"]]
        sources = {
            row["project"]: unpack_source(stage_input(row, directory, staged), root / row["project"])
            for row in receipt["sources"]
        }
        package = sources["azazel-deception"] / receipt["source_package_path"]
        if sha256(package) != receipt["source_package_sha256"]:
            raise ValueError("reference YAML differs from receipt")

        venv.EnvBuilder(with_pip=True).create(root / "venv")
        python = root / "venv/bin/python"
        env = {
            "PATH": os.defpath,
            "PIP_CONFIG_FILE": os.devnull,
            "SOURCE_DATE_EPOCH": str(receipt["source_date_epoch"]),
            "TZ": "UTC",
        }
        pip = [python, "-I", "-m", "pip", "--disable-pip-version-check", "--no-cache-dir"]
        pip_version = subprocess.check_output([*pip, "--version"], cwd=root, env=env, text=True)
        if pip_version.split()[1] != environment["bundled_pip"]:
            raise ValueError(f"bundled pip differs from receipt: {pip_version.strip()}")
        install = [*pip, "install", "--no-index", "--no-deps", "--no-build-isolation"]
        subprocess.run([*install, *wheels], cwd=root, env=env, check=True)
        subprocess.run([*install, *sources.values()], cwd=root, env=env, check=True)
        subprocess.run([*pip, "check"], cwd=root, env=env, check=True)

        cli = [python, "-I", "-m", "azazel_deception"]
        subprocess.run([*cli, "validate", package], cwd=root, env=env, check=True)
        candidate = root / "reference-package.canonical.json"
        subprocess.run(
            [*cli, "canonical-payload", package, "--output", candidate],
            cwd=root, env=env, check=True,
        )
        digest = publish_payload(candidate, output, receipt)
        print(f"Verified canonical payload sha256:{digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True, help="directory with all receipt inputs")
    parser.add_argument("--output", type=Path, required=True, help="new file for the verified canonical payload")
    args = parser.parse_args()
    try:
        replay(args.directory, args.output, load_receipt(RECEIPT))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
