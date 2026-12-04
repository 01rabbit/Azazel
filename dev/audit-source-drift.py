"""Compare source inputs at the default branch to a previously audited Git tree."""
import gzip
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs/first-light-audit"


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def compare(repo, commit, source, query=api):
    base = "repos/01rabbit/" + repo
    branch = query(base)["default_branch"]
    current = query(base + "/commits/" + branch)
    if current["sha"] == commit:
        return []
    tree = query(base + "/git/trees/" + current["commit"]["tree"]["sha"] + "?recursive=1")
    if tree["truncated"]:
        raise ValueError("GitHub tree truncated")
    old = {}
    for item in source["files"]:
        # The source-SBOM generator records the exact tree mode and blob ID.
        _, _, mode, _, oid = item["comment"].split()
        old[item["fileName"].removeprefix("./")] = (mode.rstrip(","), oid)
    new = {item["path"]: (item["mode"], item["sha"]) for item in tree["tree"] if item["type"] != "tree"}
    return sorted(path for path in old.keys() | new.keys() if old.get(path) != new.get(path))


def main():
    index = json.loads((AUDIT / "index.json").read_text())
    changed = False
    for name, entry in sorted(index["repositories"].items()):
        with gzip.open(AUDIT / "evidence/source" / (name + ".spdx.json.gz"), "rt") as handle:
            paths = compare(name, entry["commit"], json.load(handle))
        if paths:
            changed = True
            print(f"{name}: {len(paths)} changed paths since {entry['commit']}")
            for path in paths:
                print("  " + ascii(path))
    if changed:
        print("Review the listed differences before substituting any newer source for the pinned candidate.")
    return int(changed)


if __name__ == "__main__":
    raise SystemExit(main())
