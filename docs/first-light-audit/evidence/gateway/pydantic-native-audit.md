---
nav_exclude: true
---

# Pydantic Core 2.46.5 native wheel

The Nexus Gateway bundle contains the CPython 3.13, x86-64, manylinux2014
Pydantic Core wheel. The wheel in the bundle matched the complete
[PyPI wheel bytes](https://files.pythonhosted.org/packages/d3/f2/9e4de77a6271e07a76d2d58b11c091a979c191ed2939bf80067568b369d2/pydantic_core-2.46.5-cp313-cp313-manylinux_2_17_x86_64.manylinux2014_x86_64.whl)
at SHA-256 `6f7b393a8b3da82f5c1fc0751e6d01ac6c55b93c18226a60bdfba4a724efafd1`.
PyPI reports 2,066,633 bytes and an upload at 2026-08-28T09:58:58.531044Z.
The PEP 740 provenance endpoint returned HTTP 404 at inspection. The native
ELF is SHA-256 `c63bccc94fa837683c2bc9f006f3dbe87f0252893135e055e12b7bf8213228ad`.
Its Rust toolchain metadata names rustc 1.98.0 commit
`88d9e12ae178fab0fb5cc050a94da85685d449ea`.

The exact version's
[PyPI sdist](https://files.pythonhosted.org/packages/af/f9/8a06bea35ef8daf588f707784c973a7046e0034c8d8cfb08828eeffb8b75/pydantic_core-2.46.5.tar.gz)
has SHA-256 `10416c15b8839ecc4ef4d0885da76da6fd0f67333a0eb8aff6d93c4b8f2910fc`.
Compared Git blob hashes for every regular file against the `pydantic-core/`
tree in the Pydantic v2.13.5 release commit
`001dea020e0809844e5b17666432c9135a976f46`. All 256 source files matched;
the only additional file was the generated `PKG-INFO`. The exact source
lock hash is `5f04266831ef75fbb5eeb0acd509b85a15f6ebc8a690eed4d7fd191fd11ec108`.
The release workflow's Linux CPython 3.13 job specifies a PGO build via
Maturin, manylinux auto, and the then-current stable Rust toolchain.
[Release source](https://github.com/pydantic/pydantic/tree/001dea020e0809844e5b17666432c9135a976f46/pydantic-core)
· [CI build](https://github.com/pydantic/pydantic/blob/001dea020e0809844e5b17666432c9135a976f46/.github/workflows/ci.yml)
· [PGO recipe](https://github.com/pydantic/pydantic/blob/001dea020e0809844e5b17666432c9135a976f46/.github/actions/core-build-pgo-wheel/action.yml)

| Evidence | Scope |
| --- | --- |
| [ELF crate paths](pydantic-core-elf-crate-paths.txt) | `strings` exposes 26 exact crate names and versions from the shipped ELF. All 26 matched the sdist Cargo lock. Stripping and LTO can remove path strings from linked code. |
| [Source graph](pydantic-core-amd64-source-graph.json) | Ran `cargo metadata --locked --filter-platform x86_64-unknown-linux-gnu --format-version 1` and `cargo tree --locked --offline --target x86_64-unknown-linux-gnu -e normal,build` against the matching sdist. The target graph selects 87 registry crates plus Pydantic Core. These are resolved source inputs and can include build dependencies. |
| [SPDX inventory](pydantic-core-native-wheel-amd64.spdx.json) | Verified all 103 crate archives in the exact source lock by SHA-256, including other platform and optional entries. Recorded declared licenses, original notice checksums and whether the ELF independently exposes the crate path. |
| [Notices](license-sidecar/NOTICE.md) | Preserved the package MIT license, original notices from the lock entries, release Rust standard-library copyright and MIT/Apache texts, and additionally the source-pinned root license texts for the target-only `wit-bindgen-rt` entry. The `r-efi` crate's original `AUTHORS` carries its copyright and license grants. |

The [Rust 1.98.0 standard library component](https://static.rust-lang.org/dist/rust-std-1.98.0-x86_64-unknown-linux-gnu.tar.xz) matched SHA-256
`f5022e6c95a5ad23cca2513dc8281200f585fa188de6370aa37b128a43f876a3`.
Its accompanying original texts are in the sidecar. The public wheel was
verified byte for byte. A publisher build attestation or a matching
reproduction is still needed to confirm the actual enabled Cargo features,
build-image digest, build-tool inputs, compiled crate set and Rust
standard-library component details. The sidecar covers the larger
version-matched source lock while those build details remain open.
