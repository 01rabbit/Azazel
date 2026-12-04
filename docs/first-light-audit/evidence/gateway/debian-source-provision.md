---
nav_exclude: true
---

# Frozen Debian prerequisite sources

The two prerequisite volumes contain 505 binary package records across both
profiles. The [source map](debian-prereqs-corresponding-source.json) maps each
binary to its exact Debian source name and version using its binary
`Source` field or the corresponding source version in the signed index.
The UEFI volume resolves to 151 unique source versions and the Wi-Fi volume
resolves to 157. All binary records resolved against the signed Trixie
`main/source/Sources.xz` that accompanied the two volumes' InRelease.

The matching index is exactly 10,538,456 bytes with SHA-256
`b449439c113900c8607c1005f7a1ec0704d0f3b7376ba312b2150c79e4e4e06c`.
The [Debian by-hash URL](https://deb.debian.org/debian/dists/trixie/main/source/by-hash/SHA256/b449439c113900c8607c1005f7a1ec0704d0f3b7376ba312b2150c79e4e4e06c)
and the size/hash recorded in the [verified InRelease](README.md#verification-record)
bind the source index to the exact binary metadata. The map preserves each
source entry's .dsc and associated source files, sizes, SHA-256 digests and
official Debian pool URLs.

On 2026-12-04, all 504 distinct file digests (527,176,214 bytes) were
independently downloaded and verified against that index. The
[retrieval record](debian-prereqs-source-retrieval.json) lists the verified
SHA-256 values. This establishes availability on that date. Debian's pool can
rotate old files when stable receives updates. The source retrieval is
separate from actual conveyance to recipients.

From this directory, stage sources in a durable release staging directory
with Python 3.11 or later. The script retries safely on rerun and checks each
existing or downloaded file by size and SHA-256 before use.

```sh
python fetch-debian-prereqs-source.py debian-wifi-amd64 /path/to/release/source
python fetch-debian-prereqs-source.py debian-uefi-amd64 /path/to/release/source
```

The Wi-Fi selection covers the UEFI selection's source set. A Debian source
directory contains its .dsc and source archives. The .dsc can be used as
the starting point for extraction with `dpkg-source -x` and for auditing
Debian patches, build scripts and copyright files. The distributor must
choose a conveyance method permitted by each license, preserve the exact
sources it promises, include the applicable notices and check that the
recipient can access them. This record supplies SHA-256 anchors and verified
locations. It does not accompany any actual product shipment, and it omits
the separate Debian Live ISO's boot data, firmware and distinct binary
versions.
