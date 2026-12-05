---
title: MIO standalone IR candidate replay
nav_exclude: true
---

# Standalone incident-response wheel replay

The original wheel and coordinator acceptance manifest for the historical ARM64 VM trial are unavailable for this audit. This Linux x86_64 replay inventories the public candidate source, its packaged notices and a newly built wheel. The hash below identifies the replay wheel only. The historical trial, the pinned MIO main CI profile and the Nexus guidance wheel each have a separate identity. [Original trial and package identity](https://github.com/01rabbit/Azazel-MIO/pull/31) · [Candidate tree](https://github.com/01rabbit/Azazel-MIO/tree/822865726c0eb8d834799f28fedce0a439cb0f45)

| Input or result | Verified identity |
| --- | --- |
| Source commit | `822865726c0eb8d834799f28fedce0a439cb0f45`, tree `3f3d4a2d1ac277fcdfba999c6aa7cbc88cb9b54b` |
| Source inventory | 89 tracked files. Running `python3 dev/source-sbom.py CHECKOUT Azazel-MIO 822865726c0eb8d834799f28fedce0a439cb0f45 OUT.gz` produces SHA-256 `836db48df07754f7271b5473dca99c209636ffc488699ed1a0dde69d80180cb3` |
| Replay builder | CPython 3.12.14, `setuptools-84.0.0-py3-none-any.whl` SHA-256 `51a52592b3b99e102b609654876bd65f19f999935166d1352678931132b0c670` |
| Replay output | `azazel_mio-0.1.0.dev20261107+git6899323.ir1-py3-none-any.whl`, 172,482 bytes, SHA-256 `31778d2ea5b114a8933a4ef5f52e31abfd336d87226a9f7014fb827fc8cafc64` |
| Embedded notices | `LICENSE` SHA-256 `d062326d342dbd0c8b87adade05a1b0c79426acf25e853bbfaa72d872de6b369`; Edge attribution `LICENSES/edge-tactical-scorer-MIT.txt` SHA-256 `9353c0b60ebfa3474c0ddc908eaf16fd980d00f5e77d87e58758884c3297e505` |

Produce two independent source directories with `git archive` at the full source commit. Use a clean build venv with the pinned backend installed using `--no-index --no-deps`. In each source directory, set `SOURCE_DATE_EPOCH=1794013836` and run the following command with that interpreter and a separate, existing absolute output directory.

```sh
python -c 'import setuptools.build_meta, sys; setuptools.build_meta.build_wheel(sys.argv[1])' "$OUTPUT_DIR"
```

Both archives matched byte for byte. Each of the 39 members was unique and had exactly one RECORD row. Every declared digest and size matched the member, including the two notices. All 32 package files matched the corresponding Git blobs under `src/`. The metadata declared MIT and zero runtime Python requirements. A fresh runtime venv installed the wheel using `--no-index --no-deps` and ran `mio-ir --help`.

The candidate source suite ran with CPython 3.12.14 and pytest 9.2.0. It passed 1,472 tests and 278 subtests. One test skipped because the local filesystem distinguishes filename case. The archived VM trial's binary identity and guest inventory remain unverified. A newly nominated standalone delivery requires its own recipient copy, build and guest provenance, and review. The source replay leaves the `mio-standalone-ci` entry open.
