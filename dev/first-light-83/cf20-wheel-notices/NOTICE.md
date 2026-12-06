# CF-20 Wi-Fi amd64 Nexus wheel notices

Keep this companion with the Nexus archive `nexus-a4f2249-qa-signed-edge.tar.gz`, SHA-256 `59659ad4666ec9604cc186554d10b84ff655d55f58203f8609fefd65b76a280e`. The candidate is Nexus revision `a4f2249726a81d4ca9ab5e38e418c1b95748c026` for Debian 13 x86-64 and CPython 3.13.

- `wheels/` preserves original copyright and license text from ten wheels. The Nexus runtime copy comes from the same delivered archive's `source/LICENSE` and matches the Nexus wheel license. The M.I.O. wheel supplies the copied Edge tactical scorer's MIT attribution. The typing-extensions wheel supplies its PSF license.
- `native/libyaml-0.2.5/` preserves the upstream MIT text for LibYAML statically linked into PyYAML 6.0.3. The exact ELF exports `yaml_get_version`, contains the 0.2.5 version string and has no dynamic LibYAML dependency. [Original LibYAML license](https://github.com/yaml/libyaml/blob/2c891fc7a770e8ba2fec34fc6b545c672beb37e6/License)
- `native/pydantic-core-rust/` preserves original Rust crate terms and Rust 1.98.0 standard-library copyright and license texts for the retained Pydantic Core 2.46.5 wheel. The exact ELF exposes 26 matching crate identities. Decompress the Rust copyright HTML next to its `licenses` directory to read it. `evidence/` records the larger upstream source lock, target source graph, ELF observations and SPDX inventory. Publisher build image, features, linked crate set and exact build inputs remain unverified.
- `inventory.json` records wheel, native object, and outer archive hashes and observed system-provided ELF dependencies. `SHA256SUMS` verifies every other companion member. Consult the separate Debian and Edge materials for their system library and Edge terms.

This is a local candidate for internal review. Actual recipient pairing, remaining native build provenance and release approval remain open.
