#!/usr/bin/env python3
"""Read back wheel members from the exact nominated CF-20 Wi-Fi bundle."""

import base64
import csv
from email.parser import BytesParser
from hashlib import sha256
import io
import json
from pathlib import Path
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from zipfile import ZipFile

evidence = Path(__file__).resolve().parents[2] / "docs/first-light-audit/evidence"
nomination = json.loads((evidence / "gateway/cf20-wifi-nomination.json").read_bytes())
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("usage: python3 read_cf20_wifi_wheels.py NOMINATED_BUNDLE")
bundle_path = Path(sys.argv[1])

def receipt(data):
    return {"sha256": sha256(data).hexdigest(), "size": len(data)}

def native(data, historical):
    with tempfile.TemporaryDirectory(prefix="core45-wheel-") as tmp:
        path = Path(tmp) / "member"
        path.write_bytes(data)
        metadata = subprocess.check_output(["readelf", "-h", "-d", "-p", ".comment", str(path)], text=True, env={**os.environ, "LC_ALL": "C"})
    return {
        **receipt(data),
        "machine": re.search(r"Machine:\s+(.+)", metadata).group(1),
        "needed": re.findall(r"\(NEEDED\).*?\[(.+?)\]", metadata),
        "compiler_comment": re.findall(r"^\s*\[\s*\w+\]\s+(.+)$", metadata, re.M),
        "matches_historical_native_member": historical == receipt(data)["sha256"],
    }

legacy = json.loads((evidence / "gateway/nexus-native-objects.json").read_bytes())
old_wheels = {}
for name in ("mio", "fabric"):
    older = json.loads((evidence / f"planes/consumer-closure/{name}-wheel-byte-receipt.json").read_bytes())
    old_wheels["azazel-" + name] = older["member"]["sha256"]
    if name == "fabric":
        for dependency, row in older["runtime_closure"].items():
            old_wheels[dependency] = row["manifest"]["sha256"]

bundle_bytes = bundle_path.read_bytes()
archive_hash = receipt(bundle_bytes)
assert archive_hash["sha256"] == nomination["files"]["nexus"]["sha256"]
wheels = {}
with tarfile.open(fileobj=io.BytesIO(bundle_bytes), mode="r:gz") as bundle:
    original_notice = receipt(bundle.extractfile("source/LICENSE").read())
    for member in bundle:
        if not member.name.startswith("wheels/"):
            continue
        assert member.isfile()
        content = bundle.extractfile(member).read()
        with ZipFile(io.BytesIO(content)) as wheel:
            names = [name for name in wheel.namelist() if not name.endswith("/")]
            assert len(names) == len(set(names))
            metadata_path, = [name for name in names if name.endswith(".dist-info/METADATA")]
            info_dir = metadata_path.removesuffix("METADATA")
            package = BytesParser().parsebytes(wheel.read(metadata_path))
            record_name = info_dir + "RECORD"
            records = list(csv.reader(io.StringIO(wheel.read(record_name).decode())))
            assert len(records) == len(names) and {row[0] for row in records} == set(names)
            licenses, objects = {}, {}
            for name, digest, size in records:
                data = wheel.read(name)
                if name == record_name:
                    assert not digest and not size
                    continue
                assert int(size) == len(data)
                assert digest == "sha256=" + base64.urlsafe_b64encode(sha256(data).digest()).decode().rstrip("=")
                if name.startswith(info_dir + "licenses/") or name == info_dir + "LICENSE":
                    licenses[name] = receipt(data)
                if data.startswith(b"\x7fELF"):
                    objects[name] = native(data, legacy.get(name, {}).get("sha256"))
            name = package["Name"].lower().replace("_", "-")
            assert name not in wheels
            row = {
                **receipt(content),
                "path": member.name,
                "version": package["Version"],
                "verified_record_members": len(records),
                "metadata_license_expression": package.get("License-Expression"),
                "license_members": licenses,
                "native_members": objects,
            }
            if name in old_wheels:
                row["matches_audited_consumer_wheel"] = row["sha256"] == old_wheels[name]
            if name in nomination["nexus_wheels"]:
                assert row["sha256"] == nomination["nexus_wheels"][name]
            wheels[name] = row
assert len(wheels) == 11
assert original_notice in wheels["azazel-nexus"]["license_members"].values()
print(json.dumps({
    "nexus_archive": archive_hash,
    "nexus_source_license": original_notice,
    "nexus_source_commit": nomination["nexus_revision"],
    "scope": "Nominated CF-20 Wi-Fi bundle wheel/RECORD/notice/native read-back",
    "wheels": wheels,
}, indent=2, sort_keys=True))
