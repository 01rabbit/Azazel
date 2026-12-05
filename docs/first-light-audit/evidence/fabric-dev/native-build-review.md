# Fabric native wheel and hosted build evidence

This supplement covers the pinned Fabric development wheel sets from #104 and Pydantic Core 2.46.5 from the Fabric consumer receipt. The exact 2.46.5 amd64 wheel was present in the rehearsed Nexus bundle. The ARM64 wheel matches the separately pinned lock and remains test/development evidence here. The two profiles remain blocked.

## Native evidence

The [linkage receipt](native-linkage.json.gz) records SHA-256 for each of 22 pinned wheel archives and each native member, machine architecture, ELF dynamic dependencies, selected defined symbols, and observed Rust source paths. This used readelf and byte inspection. It did not import the wheels or execute their ELF objects.

| Component | Observed linkage and original materials |
| --- | --- |
| CFFI 2.1.1 | Each of the six wheels defines `cffistatic_ffi_call` and `ffi_prep_cif`. None depends on a shared libffi. The release-source CI builds libffi v3.4.6 with shared libraries disabled and deliberately renames its linked symbol to detect a wrong library. The six wheels carry only CFFI's own LICENSE under dist-info/licenses. The local staging path below pairs all six original wheels with the exact libffi notice. The producer recipe and marker support attribution to the stated input. An exact publisher build image and per-wheel build attestations remain open. [CFFI build recipe](https://github.com/python-cffi/cffi/blob/fd33e7700f0ebafe6f30bd5053f13327221b77a2/.github/workflows/ci.yaml#L164-L185) · [Original libffi license](https://github.com/libffi/libffi/blob/3d0ce1e6fcf19f853894862abcbac0ae78a7be60/LICENSE) |
| PyNaCl 1.6.2 | Both native modules define `sodium_init` and `crypto_aead_aegis128l_encrypt`, and neither depends on a shared libsodium. The wheel notice, PyPI sdist vendor file, pinned PyNaCl vendor tree and libsodium stable upstream LICENSE match exactly. Its configure file identifies the stable 1.0.20 line. The older 1.0.20-RELEASE tag carries a different copyright year. The grant comparison is to the matching stable revision and does not identify the entire vendor source tree with that commit. [Vendored notice](https://github.com/pyca/pynacl/blob/ecf41f55a3d8f1e10ce89c61c4b4d67f3f4467cf/src/libsodium/LICENSE) · [Matching original stable license](https://github.com/jedisct1/libsodium/blob/80c6bab4518aecd197d830c145b5d23e9b932ea3/LICENSE) |
| MarkupSafe 3.0.4 | Six x86_64 and aarch64 extension modules define `PyInit__speedups`. Dynamic dependencies are listed in the receipt. The published source C file and project grant match their exact upstream tag revision. This establishes source/grant identity for the published source, with binary analysis of the wheel and without assuming the publisher's exact compiler or build image. [Extension source](https://github.com/pallets/markupsafe/blob/ece26078ec168ebac69f02877238e68d4b376c91/src/markupsafe/_speedups.c) · [Original license](https://github.com/pallets/markupsafe/blob/ece26078ec168ebac69f02877238e68d4b376c91/LICENSE.txt) |
| Pydantic Core 2.50.5 | Across six wheels, 138 distinct observed Rust source paths locate exact members in 27 crates. All 101 registry archives from the PyPI sdist's Cargo.lock matched their lock checksums. Receipt records 179 original grant-file hashes and Cargo declarations. One lock-only WASI crate, `wit-bindgen-rt 0.39.0`, had no named grant file in its published crate. This is a tracked missing grant for the broader build scope. Embedded paths provide positive attribution for observed crates. They cannot exhaust optimized code, Rust standard library or build tools. |
| Pydantic Core 2.46.5 | Both consumer lock ELFs matched their wheel and architecture pins. Their native source-path and shared-library receipts distinguish AMD64 and ARM64. The separate amd64 source analysis remains applicable to the exact historical amd64 wheel. The ARM64 path check does not establish a platform release or complete independent license review. [Gateway native source audit](../gateway/pydantic-native-audit.md) |

Original file SHA-256 values are `67894089811f93fca47a76f85e017da6f8582d4ba0905963c6e0f1ad6df7a195` for libffi LICENSE, `508a76d186356c0dd807a670ef510964f8724557024796a2c426c6c0e19ab683` for the libsodium grant, and `489a8e1108509ed98a37bb983e11e0f7e1d31f0bd8f99a79c8448e7ff37d07ea` for MarkupSafe LICENSE.txt. MarkupSafe's `_speedups.c` matches SHA-256 `b77b42ea8555efe6e6294aaf08ee69552932f86f000885e958c689c2436d2638`.

## Hosted source job

The three push jobs below tested Fabric revision `5c75f4a6b3948936ad8891f444f5caf4ff3660a9`. All three logs identify runner version `20261111.635`, image `ubuntu-26.04` version `20261116.202.1`, checkout v4 SHA `11d5960a326750d5838078e36cf38b85af677262`, and setup-python v5 SHA `a26af69be951a213d495a4c3e4e4022e16d87065`. The image documentation ref resolves to runner-images `3556d77480d4ddcea99344ba63343bc623f81e59`. The jobs used unconstrained hosted runner and action tags in the workflow. The resolved metadata is evidence for this run. The logs show the isolated pip build but leave the exact backend wheel hash and complete runner image contents unresolved. The separately resolved six wheel sets model additional extras and include both architectures. Neither scope establishes the other's wheel bytes. [Pinned workflow](https://github.com/01rabbit/Azazel-Fabric/blob/5c75f4a6b3948936ad8891f444f5caf4ff3660a9/.github/workflows/ci.yml) · [Image documentation](https://github.com/actions/runner-images/blob/3556d77480d4ddcea99344ba63343bc623f81e59/images/ubuntu/Ubuntu2604-Readme.md)

| CPython | Full API job-log SHA-256 | Job |
| --- | --- | --- |
| 3.10.22 | `0e085d3412d2cfe728f9ce1bfe1b0aa536de94fc3f6d4994dd1c46e321fc1ac1` | [136706363270](https://github.com/01rabbit/Azazel-Fabric/actions/runs/44858555341/job/136706363270) |
| 3.11.18 | `1a5144af4fbaf67b87ce4b535bde28328a8496b4c9f9d3437ab07021bfa09f3d` | [136706363220](https://github.com/01rabbit/Azazel-Fabric/actions/runs/44858555341/job/136706363220) |
| 3.12.16 | `ab2de4a8069cfd29b6a48031bb80df46ae1331d5bddd4409d84a68522462bb7b` | [136706363329](https://github.com/01rabbit/Azazel-Fabric/actions/runs/44858555341/job/136706363329) |

## Replay

Use the exact PyPI development archives named in [the development receipt](python-distributions.json.gz), the two consumer wheels pinned in [the historical consumer receipt](../planes/consumer-closure/fabric-wheel-byte-receipt.json), and all crate archives listed in the linkage receipt. Retrieve crate archives from `https://static.crates.io/crates/NAME/NAME-VERSION.crate` using the name and version in the development sdist's Cargo.lock. These inputs stay outside this evidence tree. GNU binutils readelf is required. For each wheel or crate, the script verifies the outer digest before parsing. It then checks ELF architecture, linkage and symbol fields and verifies that all observed development Rust source paths are present in their original registry archives.

```sh
set -o pipefail
python3 -B dev/replay-fabric-native.py "$DEV_ARCHIVES" "$CONSUMER_WHEELS" "$CRATE_ARCHIVES" |
  cmp - <(gzip -dc docs/first-light-audit/evidence/fabric-dev/native-linkage.json.gz)
gh api repos/01rabbit/Azazel-Fabric/actions/jobs/136706363329/logs | sha256sum
```

## Local CFFI staging

Use a dedicated directory containing all six reviewed CFFI wheels and the [unmodified libffi license](libffi-LICENSE.txt). The stage command checks each archived wheel against the reviewed development receipt, materializes exact copies and checks the companion against its independently verified SHA-256. The verify command refuses an incomplete, changed or augmented set, including a symlinked notice. Keep the companion alongside the wheels when copying the directory. The wheel digests and their upstream CFFI notices are preserved.

```sh
python3 -B dev/stage-fabric-cffi.py "$CFFI_STAGE" --source "$DEV_ARCHIVES"
python3 -B dev/stage-fabric-cffi.py "$CFFI_STAGE"
```

When installing from this local set, select the exact compatible wheel name from the staged directory and retain the companion in the receiving virtual environment. This example uses the reviewed CPython 3.12 x86_64 wheel in a disposable venv. The manual notice step is necessary because pip processes the wheel alone.

```sh
wheel=cffi-2.1.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
python3 -B dev/stage-fabric-cffi.py "$CFFI_STAGE" &&
  install -D -m 0644 "$CFFI_STAGE/libffi-LICENSE.txt" \
    "$CFFI_VENV/share/licenses/cffi-2.1.1/libffi-LICENSE.txt" &&
  "$CFFI_VENV/bin/python" -m pip --disable-pip-version-check install --no-index --no-deps "$CFFI_STAGE/$wheel" &&
  cmp "$CFFI_VENV/share/licenses/cffi-2.1.1/libffi-LICENSE.txt" "$CFFI_STAGE/libffi-LICENSE.txt"
```

This is a development staging and consumption path. Review the exact recipient conveyance, scope-specific native and OS grants, and build/runner provenance before any proposed distribution. The consumer closure additionally requires the exact approved gateway candidate and its recipient notice/source fulfillment. Keep both profiles blocked.
