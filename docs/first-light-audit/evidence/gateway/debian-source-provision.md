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

## Offline check at the receiving end

Select the reviewed profile and identify the binary archive received. Mount the
corresponding source directories read-only. From this directory run the check
below with the reviewed script, manifest and artifact pins. It reads each
required source file and the binary volume without network access or writes.
The check requires every source file listed for the selected profile and
rejects a missing file, a size or hash mismatch, or a symlink in the required
file or its package directory. A larger source collection is accepted.
Extra file and symlink paths are recorded without verifying their contents
or following extra symlinks. Ordinary directories organize the files.

```sh
python3 fetch-debian-prereqs-source.py debian-wifi-amd64 /media/source \
  --verify-delivery /media/binary/gateway-prereqs-debian13-amd64-wifi.tar
python3 fetch-debian-prereqs-source.py debian-uefi-amd64 /media/source \
  --verify-delivery /media/binary/pilot-prereqs-uefi-amd64-v2.tar
```

Add `--receipt` to the offline command and redirect stdout to a JSON file
outside the source directory. Success yields the expected binary volume SHA-256,
the observed binary size and SHA-256, and the full required file inventory with
the expected and observed sizes and SHA-256 values for each relative path.
Failure emits no verification receipt.

Offline rehearsals against retained binary archives and independently
reconstructed source directories verified [504 Wi-Fi files](debian-wifi-source-receipt.json)
from 157 source versions and [484 UEFI files](debian-uefi-source-receipt.json)
from 151 versions. Each receipt lists the generated `SHA256SUMS` as extra.
These byte matches leave delivery obligations open. Record the authorized
conveyance method, evidence that recipients can access the exact sources through
that method, and evidence of notice delivery separately for the nominated
distribution.

## Debian Live supplementary installer pool

For the Debian 13.8.0 amd64 Standard ISO pinned in the artifact list, 140
installer-pool source versions were absent from the signed Standard source
tar. The retained binary-to-source locator manifest (SHA-256
`7b322a4b040ce7c999608b65a1376b9525ec48a614b18a2ec7d037a62d7925d5`)
identified these versions in the signed Debian archive indexes. Internal
acquisition and offline replay verified all 374 files, totaling 179,520,027
bytes, against those index entries. To check this supplementary set, use a
reviewed checkout and run the command from its preserved source directory:

```sh
sha256sum --strict --check /path/to/evidence/gateway/debian-live-extra-source.sha256
```

The checksum list identifies the exact relative filenames within each source
version directory. Remaining ISO review includes firmware and microcode
distribution grants, installer-only payloads, EFI and BIOS correspondence,
recipient source delivery and notices.
