"""Verify the forward branding delivered by the Git source archive."""

import hashlib
from pathlib import Path
import subprocess
import tarfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
RETIRED = {
    1_182_255: "9e9ca061e91669e434003d0482c944d6e6ca9efb5b151212ada37fedaa369d80",
    1_325_934: "5e68ce67a2e3f53627108959c7527986b458cb8e9d88abc6c6e4fbd33d46036e",
}
FORWARD = {
    "docs/assets/branding/azazel-wordmark.svg",
    "docs/assets/branding/azazel-series-banner.svg",
}


class UmbrellaBrandingTest(unittest.TestCase):
    def test_source_archive_delivers_forward_branding(self):
        found = set()
        with subprocess.Popen(["git", "archive", "HEAD"], cwd=ROOT, stdout=subprocess.PIPE) as export:
            with tarfile.open(fileobj=export.stdout, mode="r|") as archive:
                for member in archive:
                    if not member.isfile():
                        continue
                    if member.name in FORWARD:
                        with archive.extractfile(member) as contents:
                            self.assertEqual(contents.read(), (ROOT / member.name).read_bytes())
                        found.add(member.name)
                    if member.size in RETIRED:
                        with archive.extractfile(member) as contents:
                            digest = hashlib.file_digest(contents, "sha256").hexdigest()
                        self.assertNotEqual(digest, RETIRED[member.size], f"Retired branding at {member.name}")
            self.assertEqual(export.wait(), 0)
        self.assertEqual(found, FORWARD)
