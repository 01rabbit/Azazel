# CF-20 nominated Wi-Fi amd64 wheel notice companion

Assembled and independently rebuilt the private `cf20-wheel-notices.zip` at SHA-256 `381192d56c09eb0fe4b2f357a460e2bcf969c3acbcd333a848e0ed0a4a93cec0` (1,282,515 bytes). The exact outer archive is `nexus-a4f2249-qa-signed-edge.tar.gz`, SHA-256 `59659ad4666ec9604cc186554d10b84ff655d55f58203f8609fefd65b76a280e`. Its internal `MANIFEST.json` is SHA-256 `3dc52991a7a97a57c45b99eb1f70b610dda39bf362be60d5e444fbc1d0c39663`.

Validated the SHA-256 and size of all 11 wheels against that manifest, rechecked the two Nexus wheel hashes against the nomination, and checked wheel ZIP CRCs. The companion preserves 12 package notices, including the runtime MIT grant from the enclosed `source/LICENSE`, and 189 historical native notice files validated against the existing audit checksums. Both PyYAML and Pydantic Core matched the historically reviewed wheel hashes and the ELF hashes. PyYAML read-back confirmed the LibYAML version and dynamic symbol on the nominated bytes. Nexus runtime ELF SHA-256 is `7c6241e38e82f42b8a5093c6b56230f76e5fef0d834897ec4fcdcf0a4cff2bbb`. Its dynamic dependency list contains `libc.so.6`. The 208 ZIP members passed CRC and exact read-back checks. A second generated ZIP matched the first byte for byte.

The Pydantic Rust materials cover the version-matched source lock and the observed Rust standard-library version. Publisher build image, features, linked crate closure and exact build inputs remain open. This local companion supplies original notice materials for pairing. Actual recipient pairing, separate Debian and Edge obligations, and profile approval remain open.

Reproduce from the [builder](../../dev/first-light-83/cf20-wheel-notices/build.py) and its neighboring [NOTICE.md](../../dev/first-light-83/cf20-wheel-notices/NOTICE.md) with Python 3 and GNU readelf. The archive stores sorted paths, fixed timestamps and permissions, and uncompressed bytes.

```sh
# From the repository root, set CANDIDATE_DIR to the private nomination directory.
python3 dev/first-light-83/cf20-wheel-notices/build.py "$CANDIDATE_DIR" \
  docs/first-light-audit/evidence/gateway /tmp/cf20-wheel-notices-rebuilt.zip
sha256sum /tmp/cf20-wheel-notices-rebuilt.zip
```
