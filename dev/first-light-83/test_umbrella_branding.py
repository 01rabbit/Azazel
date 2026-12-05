"""Verify forward branding and notices in source and Pages exports."""

import hashlib
import io
from pathlib import Path
import subprocess
import sys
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
PAGES_CREDITS = (
    b'<a href="/Azazel/assets/licenses/normalize-css-mit.txt">normalize.css</a>'
    b'<a href="https://www.flickr.com/photos/97810305@N08/9401451269">'
    b'Wroclaw University Library digitizing rare archival texts</a>'
    b'<a href="https://www.flickr.com/photos/97810305@N08">j_cadmus</a>'
    b'<a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>'
)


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


class UmbrellaPagesAssetsTest(unittest.TestCase):
    def run_export_check(self, omit=(), extra=None, pages=True):
        entries = {
            **{
                str(path.relative_to(ROOT / "docs")): path.read_bytes()
                for path in (ROOT / "docs/assets/diagrams").glob("*.svg")
            },
            "assets/licenses/normalize-css-mit.txt": (
                ROOT / "docs/assets/licenses/normalize-css-mit.txt"
            ).read_bytes(),
        }
        if pages:
            entries["about/credits.html"] = PAGES_CREDITS
        else:
            entries = {f"docs/{name}": content for name, content in entries.items()}
            entries["docs/about/credits.md"] = (ROOT / "docs/about/credits.md").read_bytes()
        for path in omit:
            del entries[path]
        entries.update(extra or {})
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            for name, contents in entries.items():
                member = tarfile.TarInfo(name)
                member.size = len(contents)
                archive.addfile(member, io.BytesIO(contents))
        command = [sys.executable, "-B", str(ROOT / "dev/check-platform-illustrations.py")]
        if pages:
            command.append("--pages")
        return subprocess.run(
            command,
            input=stream.getvalue(),
            capture_output=True,
        )

    def test_pages_archive_delivers_original_normalize_notice(self):
        result = self.run_export_check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_pages_archive_rejects_missing_or_changed_normalize_notice(self):
        notice = "assets/licenses/normalize-css-mit.txt"
        missing = self.run_export_check(omit=(notice,))
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn(b"Missing expected files", missing.stderr)
        changed = self.run_export_check(extra={notice: b"MIT"})
        self.assertNotEqual(changed.returncode, 0)
        self.assertIn(b"incorrect asset digest", changed.stderr)

    def test_pages_archive_rejects_missing_credits_link(self):
        result = self.run_export_check(extra={"about/credits.html": b"<p>assets/licenses/normalize-css-mit.txt</p>"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"missing normalize.css license link", result.stderr)

    def test_hidden_credits_do_not_count(self):
        result = self.run_export_check(extra={"about/credits.html": b"<!--" + PAGES_CREDITS + b"-->"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"missing normalize.css license link", result.stderr)

    def test_source_archive_delivers_credits(self):
        result = self.run_export_check(pages=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_source_and_pages_reject_altered_photo_credits(self):
        markdown = (ROOT / "docs/about/credits.md").read_bytes()
        for pages, path, content in (
            (True, "about/credits.html", PAGES_CREDITS),
            (False, "docs/about/credits.md", markdown),
        ):
            for original in (b"9401451269", b"j_cadmus", b"https://creativecommons.org/licenses/by/2.0/"):
                with self.subTest(pages=pages, original=original):
                    result = self.run_export_check(
                        extra={path: content.replace(original, b"other")}, pages=pages,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(b"missing theme photo credit", result.stderr)
