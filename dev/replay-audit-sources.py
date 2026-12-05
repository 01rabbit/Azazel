"""Replay the source-file hashes against each immutable upstream Git commit."""
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile


def replay(generator, repo, commit, inventory):
    with tempfile.TemporaryDirectory() as bare:
        subprocess.run(["git", "init", "--bare", "--quiet", bare], check=True)
        subprocess.run(["git", "-C", bare, "fetch", "--quiet", "--depth=1", "--no-tags",
                        f"https://github.com/01rabbit/{repo}.git", commit], check=True)
        generated = generator.build(bare, repo, commit)
    with gzip.open(inventory, "rt") as source:
        if generated != json.load(source):
            raise ValueError(f"{repo}: source replay differs at {commit}")
    print(f"{repo} {commit}: verified {len(generated['files'])} tracked files", flush=True)


def main():
    dev = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("source_sbom", dev / "source-sbom.py")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    audit = dev.parent / "docs/first-light-audit"
    index = json.loads((audit / "index.json").read_text())
    policy = json.loads((dev / "first-light-83/required_profiles.json").read_text())
    # Integrity validates the canonical set of names, full Git IDs and evidence paths.
    subprocess.run(["python3", str(dev / "first-light-83/verify.py"), "integrity",
                    "--index", str(audit / "index.json")], check=True)
    for repo, entry in index["repositories"].items():
        replay(generator, repo, entry["commit"], audit / "evidence/source" / (repo + ".spdx.json.gz"))
        for profile, profile_policy in policy[repo]["profiles"].items():
            if profile_policy.get("artifact_source_inventory"):
                producer = profile_policy["artifact_source"]
                inventory = entry["profiles"][profile]["evidence"]["artifact_source_inventory"]["path"]
                replay(generator, producer["repository"], producer["commit"], audit / inventory)


if __name__ == "__main__":
    main()
