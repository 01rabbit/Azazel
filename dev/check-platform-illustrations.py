"""Verify forward platform assets and credits in a TAR stream."""

import argparse
import hashlib
import re
import sys
import tarfile

RETIRED = {
    67_131: "7388c594bdc21e3f82068cae41083a878bc777ffddad8a2c643edb558628aa24",
    109_262: "a7ed2c50be70afa381f99f5658e534cce85123f2111f7eb287ac58b500365fbe",
    2_270_749: "270cd978314ece77acf6a8025fd1247032851128cd4857a998e80ccf5cba68bd",
    2_526_464: "527af24814820eddeff552bc3c2cb9ca18a7b9d802c097e4dd3f92eacf5275bc",
    3_342_519: "fa6359df2a2c96cab987ab1bef756ee16a83ef87643f00793365b0d0bb05f8f7",
}
ILLUSTRATIONS = {
    "delaying-action-cycle.svg": "5b146277d5361eee949929ed2d036d79735a9cec2fcb6b7094f2e6a2c25fbcc1",
    "gateway-boundary.svg": "4d6fcd0432a9104385e63240d096f622ffcbebf5e7fdbcc6570c1b8ccb4ee1b7",
    "initiative-through-response.svg": "a47e23dbabfc90e06f0cce9b5a0c5f00cb6deb85234ad2cb97e67bd562b3d469",
}

NORMALIZE_NOTICE = "assets/licenses/normalize-css-mit.txt"
NORMALIZE_SHA256 = "89a9a9ace8be9e79bdc962823479bf980e4a14777ebe51b37e669f658e6f25ef"
PHOTO_CREDITS = (
    (b"Wroclaw University Library digitizing rare archival texts",
     b"https://www.flickr.com/photos/97810305@N08/9401451269"),
    (b"j_cadmus", b"https://www.flickr.com/photos/97810305@N08"),
    (b"CC BY 2.0", b"https://creativecommons.org/licenses/by/2.0/"),
)


def verify(archive, prefix):
    expected = {f"{prefix}assets/diagrams/{name}": digest for name, digest in ILLUSTRATIONS.items()}
    expected[f"{prefix}{NORMALIZE_NOTICE}"] = NORMALIZE_SHA256
    credits = f"{prefix}about/credits.md" if prefix else "about/credits.html"
    if prefix:
        notice_link = rb"\]\(\.\./" + re.escape(NORMALIZE_NOTICE.encode()) + rb"\)"
    else:
        notice_link = rb'href="(?:\.\./|/Azazel/|/)' + re.escape(NORMALIZE_NOTICE.encode()) + rb'"'
    seen = set()
    for member in archive:
        path = member.name.removeprefix("./")
        if path == credits:
            if not member.isfile() or path in seen:
                raise ValueError(f"{path}: expected one regular member")
            with archive.extractfile(member) as data:
                content = re.sub(rb"<!--.*?(?:-->|$)", b"", data.read(), flags=re.DOTALL)
            if not re.search(notice_link, content):
                raise ValueError(f"{path}: missing normalize.css license link")
            for label, url in PHOTO_CREDITS:
                link = b"[%s](%s)" % (label, url) if prefix else b'<a href="%s">%s</a>' % (url, label)
                if link not in content:
                    raise ValueError(f"{path}: missing theme photo credit for {label.decode()}")
            seen.add(path)
            continue
        if path in expected:
            if path in seen or not member.isfile():
                raise ValueError(f"{path}: expected one regular member")
            seen.add(path)
        elif not member.isfile() or member.size not in RETIRED:
            continue
        with archive.extractfile(member) as data:
            digest = hashlib.file_digest(data, "sha256").hexdigest()
        if digest == RETIRED.get(member.size):
            raise ValueError(f"{path}: retired illustration bytes in archive")
        if path in expected and digest != expected[path]:
            raise ValueError(f"{path}: incorrect asset digest")
    if missing := (expected.keys() | {credits}) - seen:
        raise ValueError(f"Missing expected files: {', '.join(sorted(missing))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", action="store_true", help="verify an archive rooted at the Pages output")
    args = parser.parse_args()
    try:
        with tarfile.open(fileobj=sys.stdin.buffer, mode="r|*") as archive:
            verify(archive, "" if args.pages else "docs/")
    except (OSError, tarfile.TarError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
