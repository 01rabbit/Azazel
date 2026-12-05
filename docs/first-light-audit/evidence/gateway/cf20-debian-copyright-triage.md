---
nav_exclude: true
---

# CF-20 Debian prerequisite copyright triage

The replay read the retained recipient's original Debian package copyright
documents for every binary in both CF-20 volumes. The prior internal handoff
matched these documents to the delivered Debian archive members. This replay
pins the same publisher manifests and verifies the notice inventory and each
copyright file by SHA-256. It also verifies the retained common-license files
referenced by the package records. [Internal handoff](cf20-debian-internal-handoff.md)

| Profile | Package rows | Resolved copyright paths | Distinct copyright SHA-256 values | Structured DEP-5 rows | Free-form rows | Field ambiguity rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `debian-uefi-amd64` | 248 | 232 | 151 | 218 | 26 | 4 |
| `debian-wifi-amd64` | 257 | 241 | 157 | 224 | 29 | 4 |

The receipt records each binary's exact member, version, architecture, hash,
source mapping, requested copyright path, resolved copyright path and hash.
It reports file patterns, verbatim license labels and line references for
DEP-5 stanzas. Each volume also contains the same additional copyright
template inside the `ca-certificates` examples. Its bytes were verified and
its fields recorded outside the package counts. Each profile has 12 verified
common-license target files. [Compressed JSON receipt](cf20-debian-copyright-triage.json.gz)

Structured DEP-5 means the declared format and paragraph fields passed the
replay's checks. Field ambiguity means a format declaration was present and
the replay flagged a structural issue. Free-form means the opening field
did not declare DEP-5. The same four rows have field ambiguities in both
profiles.

| Package | Observed field issue |
| --- | --- |
| `grub-efi-amd64-signed` | Line 5 starts a signature stanza with a `public-domain` label and no `Copyright` field. The header limits the document to the signed-source package. |
| `shim-helpers-amd64-signed` | Line 5 has the same field pattern for the shim helper signature stanza. The header limits the document to the signed-source packages. |
| `libelf1t64` | Lines 68 and 134 repeat `Comment` fields within their respective paragraphs. |
| `liblzma5` | Line 18 opens the header `License` field with an empty label and a multiline summary. |

The Wi-Fi volume adds three free-form rows to those shared with the UEFI
volume, `libnl-3-200`, `libnl-genl-3-200` and `libnl-route-3-200`.
The receipt retains the exact copyright paths and hashes for manual review.

Reviewers still need to match the applicable terms to binary payloads and
corresponding source, including upstream notices, Debian packaging,
exceptions and built-in components. The four ambiguous rows require review
against their original text and source. The free-form rows require manual
review. The structured rows still require interpretation of file patterns,
license expressions, and terms referenced by the document. Approval of the
conveyance method and evidence of actual recipient access remain open.

Run from the repository root with `RECIPIENT_ROOT` set to the directory
containing both retained profile directories.

```sh
python3 dev/first-light-83/read_cf20_debian_copyright.py "$RECIPIENT_ROOT" /tmp/cf20-debian-copyright-triage.json.gz
gzip -dc /tmp/cf20-debian-copyright-triage.json.gz > /tmp/cf20-debian-copyright-triage.json
gzip -dc docs/first-light-audit/evidence/gateway/cf20-debian-copyright-triage.json.gz | cmp /tmp/cf20-debian-copyright-triage.json -
```
