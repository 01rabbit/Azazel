# Nexus Gateway and Edge Core rehearsal artifacts

This notice accompanies the files below. SHA-256 identifies the precise bytes covered.

| Artifact | SHA-256 |
| --- | --- |
| `azazel-nexus-gateway-amd64-d6a5633.tar.gz` | `eeda835cfc8468d80beb415976912238d97e75a011179569ec48e3b4883ed713` |
| `azazel-edge-core-0.2.0-x86_64.tar.gz` | `f173a3a4a8eceb6dcd612221496d260e3235797670f3dbbf2d3787a23d04c749` |

The same Edge Core bytes are present in the Nexus archive. Nexus is from
`d6a5633a62f02121118d3fc4f2e7c86c939e797f`. Standalone Edge Core is from
`503564fa53fa9d8d61c2954c8ac22c66fb508d1c`. The respective product copyright
and MIT grants are in [Nexus/LICENSE](Nexus/LICENSE) and [Edge/LICENSE](Edge/LICENSE).

- [Edge/crates](Edge/crates) preserves the original notice and license files
  from the 17 crate archives selected by the Edge Cargo lock. The accompanying
  [Edge SPDX inventory](../edge-core-amd64.spdx.json) records each crate archive
  checksum, declared license and notice checksum. Some lock entries support code
  generation at build time. The annex preserves those texts too.
- [Edge/rust-std-1.100.1](Edge/rust-std-1.100.1) preserves the matching Rust
  toolchain's standard-library copyright document and the license texts it uses.
  Decompress `COPYRIGHT-library.html.gz` next to the `licenses` directory to
  read the original HTML. The binary's ELF `.comment` names rustc 1.100.1
  (`20ddd0171`). Host-linked ELF libraries are covered by the Debian media
  audit separately.
- [wheels](wheels) preserves the actual wheels' packaged license and notice
  files including M.I.O.'s copied Edge tactical-scorer MIT attribution and
  the PSF license for `typing-extensions`. The Nexus runtime wheel relies on
  the Nexus notice from the enclosing bundle. If distributed as a wheel
  independently, its wheel release needs the Nexus text in the wheel or with
  the delivered wheel.
- [Pydantic Core native crate notices](wheels/pydantic-core-rust) preserve
  the lock-selected source archives' notices and Rust 1.98.0 standard-library
  texts. The exact ELF exposes 26 of the source lock's crate versions. The
  [wheel audit](../pydantic-native-audit.md) records the larger source lock and
  the actual binary evidence.
- [libyaml 0.2.5](wheels/libyaml-0.2.5/License) preserves the original MIT
  license. The actual PyYAML wheel exports the statically linked
  `yaml_get_version` symbol and contains the `0.2.5` version string without
  a libyaml dynamic dependency. Its upstream build recipe defaults to
  libyaml tag `0.2.5` (commit `2c891fc7a770e8ba2fec34fc6b545c672beb37e6`).
  [PyYAML build recipe](https://github.com/yaml/pyyaml/blob/49790e73684bebad1df05ef8d828fa12f685bffb/.github/workflows/ci.yaml)
  · [libyaml original](https://github.com/yaml/libyaml/blob/2c891fc7a770e8ba2fec34fc6b545c672beb37e6/License)

Keep the entire sidecar beside the byte-identical product archives in the
handoff folder or outer delivery container. Keep both the archives and the
sidecar's checksum list in the handoff manifest. The standalone Edge slot has
a restricted file set and a digest-bound manifest, so its companion notices
travel alongside the signed slot. The product signer and release owner must
check the actual delivery layout, the separately distributed license texts,
and the closure items in the [artifact audit](../README.md) before release.

The sidecar covers the original texts identified above. Distribution remains
blocked pending the exact native `pydantic-core` wheel closure, Debian source
and firmware redistribution review, and the release authorization described in
the [artifact audit](../README.md).
