---
nav_exclude: true
---

# CF-20 Debian prerequisite internal recipient read-back

The CF-20 candidate uses one prerequisite volume, selected for the approved
topology. The operator obtains the Debian Live ISO directly from Debian.
The review of the historic ISO remains relevant to any separate proposal to
convey that ISO.

Both prerequisite variants were staged and placed in the private audit
recipient inbox. The read-back ran in a separate process using the inbox
paths, the reviewed source verifier, the Debian archive keyring and the
publisher's manifest digests. It verified every delivered file, authenticated
the signed archive indexes, streamed the binary archives, and independently
matched each detached notice to the original Debian package member. Shared
documentation links resolved to the corresponding notices within the
selected volume. The check used no package installation or network requests.

| Profile | Binary copyrights resolved | Detached notice files | Direct source files | Extra `Built-Using` files |
| --- | ---: | ---: | ---: | ---: |
| `debian-uefi-amd64` | 248/248 | 259 | 484 | 6 |
| `debian-wifi-amd64` | 257/257 | 268 | 504 | 6 |

The signed binary metadata identified `linux@6.12.117-1` for the signed
kernel and `lzo2@2.10-3` for `grub-common`. Both are separate from the
previous direct-source set. Their six files were delivered with each
prerequisite volume and verified against the signed Trixie source index.
All copyright and referenced common-license files checked by the read-back
were present. The [receipt summary](cf20-debian-internal-handoff.json) pins
the exact binary and private read-back receipt for each topology.

This internal read-back establishes receipt and byte identity for the
specified files. The package license review and evidence for the authorized
conveyance method and actual release recipient remain open.
