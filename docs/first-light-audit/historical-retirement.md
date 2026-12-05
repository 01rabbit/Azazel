---
title: Historical provenance disposition
nav_exclude: true
---

# Historical provenance disposition and forward replacement

In the 5 December 2026 project handoff the owner confirmed that the older grant records were no longer available and directed the project to close unrecoverable investigations and produce replacements with fresh evidence. The search for those original records is closed. The historic rights findings remain unknown. Existing tags, archived bytes and earlier audit results retain their identities.

| Historical material | Disposition for new First Light deliveries |
| --- | --- |
| Fabric v0.1.0–v0.4.0, whose license records say TBD, and the unverified Fabric artwork | Retire these four source distributions and the unverified artwork from the forward delivery set. Use a reviewed, later source revision with its own MIT notice and verify the replacement source archive, wheel and sdist. [Exact historical revisions and artifact hashes](evidence/fabric-release/archives.json) |
| Zero-derived code, design assets and their Pi/Gadget descendants | Preserve the blob and path records for historical identification. Where a current product still uses a file without established rights, replace or omit it, check the caller and scan the actual new artifact. Changed or derived code requires source-level review in addition to byte comparison. [Inherited file inventory](evidence/platforms/inherited-files.tsv) · [Asset ledger](evidence/platforms/pages-and-asset-origins/asset-blobs.tsv) |
| Historic Tamanegi and ICBM copies | Retire the old font bytes from new source, installation and public asset paths. Replacement evidence must identify the new font, its original grant, the destination files and the rendered behavior. The independently verified Stardos v1.000 grant is available for uses that suit that font. [Font evidence](stardos-and-notice-delivery.md) |

## New amd64 preview readback

The internal software-only Nexus preview was rebuilt from `46f29d11fc9b4d472bf30a6ed1adf1909621c2d3` with a locked Fabric 0.10.0 wheel (SHA-256 `b22356fd672cd60471606d3a7b73ccdba99091e680fedd854381a29d76e21424`). Its archive SHA-256 is `b031d4852fbb67f60183db9a064ca062c4120150aa3ce29304a5ab9324bc366d`. Its four optional slots (Edge, Debian, Knowledge and model) were empty. The issuer signature and final gateway assembly have separate acceptance steps.

Run `python3 dev/replay-legacy-preview.py PATH_TO_PREVIEW.tar.gz` with Python 3.11 or later. The replay verifies the outer digest before checking all 321 TAR members and all 599 ZIP members in the eleven wheels. It compares the four historical Fabric TAR/ZIP pairs and recorded Fabric artwork SHA-256s, the committed Zero file inventory, the 55 rows in the platform artwork/font ledger, and both blob columns in the 287-row inheritance ledger. The sole matching content was the empty byte string, found at 14 paths. There were zero nonempty exact matches. This result covers this preview's member bytes. It cannot identify edited derivatives or describe a future populated Edge slot, an earlier tag download, a web deployment, or the software installed on a device.

A release candidate with changed inputs needs its own archive receipt, notice inventory and independent recheck. The broader profile reviews remain open where the active source or published distribution still includes unresolved material. Existing public tags remain accessible and this disposition grants no new permissions for those bytes.
