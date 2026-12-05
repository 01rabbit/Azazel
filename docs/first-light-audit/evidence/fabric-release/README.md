# Fabric release archive replay

The GitHub Releases API listed 16 releases from v0.1.0 through v0.10.0, with zero uploaded assets on each. We obtained both formats of the generated source distribution from GitHub's codeload tag endpoints. A fresh Git clone supplied each canonical tag and its peeled commit. Every regular-file path and SHA-256 digest matched the corresponding Git blob in each format, totalling 2,257 entries per format. The tagged trees contained regular files only. All 16 TAR file digests also matched the earlier [tagged archive inventory](../tagged-archives.json). The [receipt](archives.json) records the hashes and sizes of all 32 containers, the count per tag, the source grant file where present, and graphics filenames and digests.

## Scope and remaining evidence

- **v0.1.0 through v0.4.0** each shipped without a LICENSE file. All four tagged README license sections say `TBD.` and the package metadata declares `TBD`. A later commit added an MIT grant and the other twelve releases include the same 1,083-byte MIT notice. Request an original grant covering these exact four revisions or review an exclusion supported by actual distribution scope. Preserve the historical archives and their recorded terms. [Earliest tagged README](https://github.com/01rabbit/Azazel-Fabric/blob/2ea6cbea720b57556b7ac55e048e74dfaeacf735/README.md#license) · [Grant addition](https://github.com/01rabbit/Azazel-Fabric/commit/f2e206e47ef63000f94fac652c46ad2331b64329)
- The two distinct banner files across these archives are listed for each tag where they occur. The SVG and PNG have separate introduction histories. Obtain design provenance and the applicable grant for the distributed copies, including any incorporated third-party artwork. [SVG history](https://github.com/01rabbit/Azazel-Fabric/commit/3da26c826be02b97dfbeff6bda07377590a80b02) · [PNG history](https://github.com/01rabbit/Azazel-Fabric/commit/4b650c23da22cc34c89315927643452138331a6e)
- **v0.10.0** at `397fcce7a87ca7ab1a5e84bc196c44d70c404907` passed the upstream content-digest and Ed25519 release-owner checks for the signed `src/` and `pyproject.toml` surface. The whole-archive comparison separately covers files outside that manifest. The tag's suite against installed Fabric 0.10.0 on CPython 3.12 passed 2,867 tests with one skip. A separate clean CPython 3.13 environment installed the pinned Fabric wheel `b22356fd672cd60471606d3a7b73ccdba99091e680fedd854381a29d76e21424` offline from the amd64 gateway wheelhouse together with its five runtime wheels. Import resolved inside that environment. [Stable release](https://github.com/01rabbit/Azazel-Fabric/releases/tag/v0.10.0)
- Source release consumers receive the files in these tagged archives. Wheel build tools, host environments, application dependencies and native libraries require separate verification for the profiles that ship or use them. The development main provides ranges for Flask, FastAPI and pytest alongside the setuptools and wheel build inputs. Resolve and preserve those extras per selected environment before signing off the development profile. [Existing Python distribution evidence](../planes/README.md)

## Reproduce a tag comparison

Start in a fresh temporary directory with Git, curl, tar, unzip and jq. Set `RECEIPT` to the absolute path of `archives.json` from this review. Use one new directory per tag. The hashes below validate each exact container before extraction. GitHub's release API can return a tarball with a different root directory name from the codeload endpoint used here.

```sh
set -eu
tag=v0.10.0
git clone --bare https://github.com/01rabbit/Azazel-Fabric.git source.git
commit=$(git --git-dir=source.git rev-parse "refs/tags/$tag^{commit}")
test "$commit" = "$(jq -er --arg tag "$tag" '.[] | select(.tag == $tag).commit' "$RECEIPT")"
for format in tar.gz zip; do
  curl -fsSL "https://codeload.github.com/01rabbit/Azazel-Fabric/$format/refs/tags/$tag" -o "archive.$format"
  field=$format
  if [ "$format" = tar.gz ]; then field=tar; fi
  sha=$(jq -er --arg tag "$tag" --arg field "$field" '.[] | select(.tag == $tag) | .[$field].sha256' "$RECEIPT")
  printf '%s  %s\n' "$sha" "archive.$format" | sha256sum -c -
done
mkdir tree delivered-tar delivered-zip
git --git-dir=source.git archive --format=tar "$commit" -o canonical.tar
tar xf canonical.tar -C tree
tar xzf archive.tar.gz --strip-components=1 -C delivered-tar
unzip -q archive.zip -d delivered-zip
diff -rq tree delivered-tar
diff -rq tree delivered-zip/*/
```

Repeat for each tag in the receipt. To verify the stable signed surface, use a working checkout of the pinned commit, its `tools/rc_digest.py --check release/v0.10.0.digest.json` and `tools/rc_signature.py release/v0.10.0.digest.json --check` with PyNaCl available.
