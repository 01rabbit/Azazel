#!/usr/bin/env bash
# Rebuild the current stage-plan from public source, without the private handoff.
set -euo pipefail

builder=$(realpath -e "${1:?expected Nexus builder checkout}")
delivery=$(realpath -m "${2:?expected new delivery directory}")
audit_dir=$(cd -- "$(dirname -- "$0")" && pwd)
expected_builder=00739e750ca5746864042a5f9cfdc8d7170f9482
[[ $(git -C "$builder" rev-parse HEAD) == "$expected_builder" ]]
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

# Use tracked files only, including when replayed from a developer checkout.
git -C "$builder" archive --format=tar "$expected_builder" > "$scratch/builder.tar"
mkdir "$scratch/nexus"
tar -xf "$scratch/builder.tar" -C "$scratch/nexus"

python3 -m venv "$scratch/backend"
python="$scratch/backend/bin/python"
"$python" -I -m pip install --disable-pip-version-check --only-binary=:all: --require-hashes --no-deps \
    -r "$scratch/nexus/packaging/offline/build-backend.lock"
mkdir "$scratch/delivery" "$scratch/delivery/wheels"
"$python" -I - "$scratch" <<'PY'
import sys
from pathlib import Path

scratch = Path(sys.argv[1])
sys.path.insert(0, str(scratch / "nexus" / "tools"))
from build_wheelhouse import build_source_wheel

build_source_wheel("azazel-mio", scratch, scratch / "delivery/wheels",
                   [sys.executable, "-I", "-m", "pip", "--disable-pip-version-check"])
PY
# This also rejects a future plan requiring any different or additional byte.
python3 -B "$audit_dir/verify.py" integrity --artifact-dir "$scratch/delivery"
mkdir "$delivery"
cp -R "$scratch/delivery/wheels" "$delivery/"
