---
nav_exclude: true
---

# Debian Live firmware and regulatory database grant evidence

This record covers four packages from the exact Debian 13.8.0 amd64 Standard
Live ISO pinned in `reviewed-artifacts.sha256`. The
[compressed JSON receipt](debian-live-original-grants.json.gz) records the
Debian archive URLs, exact source versions, archive sizes and SHA-256 values,
original grant member paths and hashes, and the package payload comparisons.
The ten Debian source files matched the checksums in the exact Trixie
`main` and `non-free-firmware` source indexes. Both indexes and the
`main/debian-installer` amd64 binary index matched the signed InRelease.
The Debian 13 stable release signature was verified with the Debian archive
keyring.

| Exact package | Regular payload members compared | Original notices and conditions |
| --- | --- | --- |
| `amd64-microcode 3.20250311.1` | All 12 match their source archive members by path, size and hash. The additional firmware entry is a link. | Preserve the applicable `LICENSE.amd-ucode`, `LICENSE.amd-sev`, and `LICENSE.amd_pmf` notices. AMD's grants distinguish the binary families, restrict reverse engineering, and include additional conditions for endorsement, third-party rights and export. Review the original text for the selected distribution. |
| `intel-microcode 3.20260925.1~deb13u1` | 102 of 133 match their source members directly, allowing Debian's documented `.initramfs` suffix. Debian's recipe reproduces all 133, including the 31 differing files. | The original `license` carries the 2018–2021 Intel copyright, permits unmodified binary redistribution with the notice and disclaimer in the accompanying materials, and restricts endorsement and reverse engineering. Carry the original notice, which has a different copyright date from Debian's packaging summary. |
| `firmware-sof-signed 2025.01-1` | All 432 match members of the SOF archive after accounting for Debian's installed path prefix. Links are outside the regular-file comparison. | The archive includes `LICENCE.Intel`, `LICENCE.NXP`, and `Notice.NXP`. Preserve the relevant copyright notices, conditions and disclaimers for the exact binary selection. The Intel text limits its patent grant to the software alone and includes additional contributor notices. Review the selected files against the applicable grant before conveyance. |
| `wireless-regdb 2026.09.03-1~deb13u1` | All four regular rootfs database and signature files match upstream or Debian source archive members. | The original `LICENSE` is ISC and requires the copyright and permission notices in all copies. Debian's `debian/copyright` identifies additional packaging notices. |

## Installer database

The exact `wireless-regdb-udeb 2026.09.03-1~deb13u1` archive matched its
Debian-signed binary index entry. Both installer initrd inventories match its
`regulatory.db` and `regulatory.db.p7s` bytes. The database matches the
upstream member in the Debian original source archive. The detached signature
matches `debian/regulatory.db.p7s` from the Debian packaging archive.
OpenSSL CMS verification passed with the public certificates from that
packaging archive. Platform trust and RF configuration remain separate.

## Intel packaging replay and remaining release evidence

The Intel replay ran the archived Debian `intel-ucode-fw64` target with
`iucode-tool 2.3.1-3` from the signed Trixie amd64 binary index. All 133
regular package firmware files matched by size and SHA-256 after accounting
for the packaging suffix. Running the same tool's early firmware packaging
over those outputs reproduced the Live initrd's 15,105,024-byte
`kernel/x86/microcode/GenuineIntel.bin`. This ties the exact payloads to
Debian's selection and regrouping recipe for review under Intel's original
grant. Remaining work covers firmware packages outside this receipt,
installer-only payloads, and BIOS and secondary EFI provenance.
The signed archive and member hashes establish what was inspected. Actual
recipient access, conveyance and notice delivery still require evidence for
the nominated distribution.
