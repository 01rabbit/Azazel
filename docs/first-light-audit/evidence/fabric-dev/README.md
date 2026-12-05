# Fabric development and optional Python dependencies

We resolved a review snapshot for Fabric source commit `5c75f4a6b3948936ad8891f444f5caf4ff3660a9`. It covers the eight roots below, using the declared package ranges, build requirements and CI's signature-check dependency. This subset of `fabric-main-dev` models both web extras together. The GitHub CI uses the test extra and PyNaCl. The consumer wheel shipped with Nexus has its own audit profile and dependency versions. [Package inputs](https://github.com/01rabbit/Azazel-Fabric/blob/5c75f4a6b3948936ad8891f444f5caf4ff3660a9/pyproject.toml) · [CI matrix](https://github.com/01rabbit/Azazel-Fabric/blob/5c75f4a6b3948936ad8891f444f5caf4ff3660a9/.github/workflows/ci.yml)

| CPython | Linux x86_64 manylinux2014 | Linux aarch64 manylinux2014 |
| --- | ---: | ---: |
| 3.10 | 31 packages | 31 packages |
| 3.11 | 29 packages | 29 packages |
| 3.12 | 29 packages | 29 packages |

The six resolutions used uv 0.13.9 with binary-only selection. At capture we independently traversed the exact wheel metadata from the eight roots, evaluated markers and extras per target, and checked the selected versions and closure. Across these targets we retrieved 51 unique wheels and 35 project-version source distributions from PyPI. Their combined size was 49,963,563 bytes. The [compressed JSON receipt](python-distributions.json.gz) records the immutable hashes, original distribution URLs, target mapping, runtime declarations, native members and source-member matches.

All 114 wheel files whose basenames included `license`, `licence`, `copying`, `notice`, `copyright` or `authors` matched files byte for byte in their own published source distribution. Every `License-File` declaration resolves to a packaged file. The comparison includes vendored notice files when discoverable under these names. Native members were present in cffi, MarkupSafe, pydantic-core and PyNaCl. Further work includes attribution of the actual linked Rust/C components, vendored components and grants against their originating projects, the hosted runner image and action/toolchain closure, and distribution-specific obligations. Architecture-specific test execution and legal approval remain separate.

## Reproduce

The resolution roots are `pydantic>=2,<3`, `Flask>=2`, `fastapi>=0.100`, `pytest>=7`, `setuptools>=68`, `wheel`, `pip` and `PyNaCl`. Put one on each line of `roots.in`. To repeat the original targeting, use this command with `PYTHON_VERSION` set to 3.10, 3.11 or 3.12 and `PLATFORM` to x86_64-manylinux_2_17 or aarch64-manylinux_2_17. A future resolution can select newer versions. The saved receipt identifies the reviewed selections.

```sh
uv pip compile roots.in --no-python-downloads --index-url https://pypi.org/simple \
  --only-binary :all: --python-platform "$PLATFORM" --python-version "$PYTHON_VERSION"
```

Run the comparison from the series repository root. Each outer archive is checked against the receipt before opening it. For offline replay, provide all the exact files named by the receipt using `--directory PATH`. The script compares original source matches, installed grant paths, declared license files, project identity, native-member lists and dependency declarations. It rejects duplicate member names in wheel and source archives. Replay verifies the pinned bytes and the dependency declarations recorded in the receipt. The marker, extra and constraint evaluation was a separate capture-time check. To resolve dependencies again, run the uv command above.

```sh
python3 -B dev/replay-fabric-dev-grants.py
```
