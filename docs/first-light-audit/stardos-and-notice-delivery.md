---
title: Embedded font and notice delivery follow-up
nav_exclude: true
---

# Embedded Stardos origin and follow-up notice delivery

This supplements the [pinned platform review](https://github.com/01rabbit/Azazel/blob/966fe17d5ec2e3fb7643a047fb6ddd4b483fdbf1/docs/first-light-audit/evidence/platforms/README.md). The pinned review and its accepted excluded-profile attestations retain their original evidence hashes.

## Original binary and grant

Vendored SHA-256 `77d4b32606cddd6b52ec5769812652604270e6b70173aa57600920e18cb9fd11`.

The 34,820-byte vendored TTF exactly matches v1.000 in the initial Google Fonts commit, Git blob `ded612e00a1e8ca64ce3117b8b0df69eba38e743`. Its paired original `OFL.txt` (4,424 bytes, SHA-256 `88d3abd47414e7912d0d2eb44ca89e0b1bd7c43cc2ebe58a8a75281ad75a0f60`) declares Vernon Adams' 2011 copyright, SIL OFL-1.1 and Reserved Font Names “Stardos” and “Stardos Stencil.” The later v1.001 fontbook fix accounts for the different binary on current upstream. Preserve the copyright and full license on redistribution. [Original v1.000 binary](https://github.com/google/fonts/blob/90abd17b4f97671435798b6147b698aa9087612f/ofl/stardosstencil/StardosStencil-Bold.ttf) · [Same-commit grant](https://github.com/google/fonts/blob/90abd17b4f97671435798b6147b698aa9087612f/ofl/stardosstencil/OFL.txt) · [v1.001 upstream change](https://github.com/google/fonts/commit/f3dc433a635e80e201e2290fa4804fced4d057f8)

## Archived and current products

The v1.000 TTF names the copyright and gives an OFL URL. Scanning all regular members of the GitHub source archives for Edge v0.1.0, v0.1.1 and v0.1.2 and Gadget v0.1.0 and v0.2.0 found the exact font and no copy of the full grant with its reserved-name line. Source exports from Edge `84c53b7` and Gadget `2de4d9d` had the same finding. Zero is archived. Preserve the outstanding notice disposition for historical deliveries. The separate Edge amd64 gateway payload from `84c53b7` contains only its executable and redirect policy. [Tagged source archive receipts](https://github.com/01rabbit/Azazel/blob/966fe17d5ec2e3fb7643a047fb6ddd4b483fdbf1/docs/first-light-audit/evidence/tagged-archives.json)

## Recipient verification pending product merges

The product PRs propose the delivery paths below. Record each full merge SHA from its PR and independently verify the following recipient artifacts before recording notice delivery.

| Product PR | Recipient paths | Evidence to capture |
| --- | --- | --- |
| [Edge #629](https://github.com/01rabbit/Azazel-Edge/pull/629) | Tagged or commit-pinned source export at `fonts/StardosStencilBold-9mzn.ttf` and `fonts/StardosStencil-OFL.txt`. Standalone installation under `/opt/azazel-edge/fonts/` with the same filenames. Published Pages artifact at `fonts/StardosStencilBold.ttf` and `fonts/StardosStencil-OFL.txt`. | Source archive URL and digest, installed file readback from an authorized installation, and the successful Pages run and downloaded `github-pages` artifact ID and digest for the merged SHA. Verify both file digests for all three paths. |
| [Gadget #27](https://github.com/01rabbit/Azazel-Gadget/pull/27) | Source checkout and GitHub source export under `fonts/` with `StardosStencilBold-9mzn.ttf` and `StardosStencil-OFL.txt`. The e-paper status renderer uses this same directory on the device. | Source archive URL and digest at the merged SHA, both file digests in the extracted tree, and readback from the same tree if used in an authorized installation. Verify the actual tag archive when a new tag ships. |

Until the product PRs merge and their recipient artifacts are checked, the exact merge SHAs and recipient verification remain pending. The historical archives, ownership of other inherited code, and the separate ICBM and Tamanegi findings remain open.

Gadget #26 previously removed its Tamanegi font from the forward source tree. Its merge commit is `2de4d9d584b0e864e54e699f2ad530208f47840a`. [Gadget #26](https://github.com/01rabbit/Azazel-Gadget/pull/26)

## Umbrella Pages notice delivery

The successful follow-up Pages build at `966fe17d5ec2e3fb7643a047fb6ddd4b483fdbf1` delivered an 89-file artifact including `about/credits.html`. All six files under `assets/licenses/` match the reviewed source bytes. Artifact ZIP SHA-256 `2ac238d4e4c64af4747e9e06c8d0b2f10a97f9fd1ca236dc6f5a29a98afd54f8`. Artwork grants and the build image’s component-level obligations still require review. [Deployment](https://github.com/01rabbit/Azazel/actions/runs/47445931430) · [Artifact](https://github.com/01rabbit/Azazel/actions/runs/47445931430/artifacts/15900285517)
