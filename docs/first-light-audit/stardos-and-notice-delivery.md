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

## Recipient verification at the product merge commits

The checked source archives and Edge Pages deployment contained the 34,820-byte v1.000 font and the 4,424-byte OFL identified above. Each checked pair matched both upstream SHA-256 values. The following SHA-256 values identify the complete archives downloaded for this verification.

| Recipient artifact | Retrieved archive SHA-256 |
| --- | --- |
| [Edge source TAR at merge `4e149c21a2382f35a366cfd2ea4b4406388608f7`](https://codeload.github.com/01rabbit/Azazel-Edge/tar.gz/4e149c21a2382f35a366cfd2ea4b4406388608f7) | `cffd9bf64d50eca55c7874db87bd5b3ecd6986445490e6105fef0dd7c46d6cfa` |
| [Edge deployed Pages ZIP, artifact 15911107403](https://github.com/01rabbit/Azazel-Edge/actions/runs/47469931066/artifacts/15911107403) | `d917fbb00a6d7a94d63ca16505974e5cdf93b7449f9b89baf7904b7388475c3a` |
| [Gadget source TAR at merge `31fe8dc0aeaa7ff7d074e11166cab5c889051bc5`](https://github.com/01rabbit/Azazel-Gadget/archive/31fe8dc0aeaa7ff7d074e11166cab5c889051bc5.tar.gz) | `19e26fa221dd49b3ed04822070e64fb030dbeb457328270cea044ee9ed23b4f1` |
| [Gadget source ZIP at the same merge](https://github.com/01rabbit/Azazel-Gadget/archive/31fe8dc0aeaa7ff7d074e11166cab5c889051bc5.zip) | `ce2f1be0213acce46e90c7d358a4485537d70e30f27fca59f54844c1bcfcc922` |

**Edge.** The extracted source contained `fonts/StardosStencilBold-9mzn.ttf` and `fonts/StardosStencil-OFL.txt`. The delivery test ran the standalone installer’s directory and asset stages (2 and 7) against a temporary root and verified the hashes of both staged files. The merged Pages deployment produced the ZIP above. Its digest matched GitHub’s artifact metadata. The nested `artifact.tar` had SHA-256 `b8a3f6f4c3af8ed4d8d9c6bd45e08b495430fc11b837c4d93f1a145dd31d792e`. A local run of the archive verifier against the downloaded artifact and independent downloads of the two live files confirmed the Pages font and notice at their public paths. [Merge PR](https://github.com/01rabbit/Azazel-Edge/pull/629) · [Deployment](https://github.com/01rabbit/Azazel-Edge/actions/runs/47469931066) · [Published font](https://01rabbit.github.io/Azazel-Edge/fonts/StardosStencilBold.ttf) · [Published notice](https://01rabbit.github.io/Azazel-Edge/fonts/StardosStencil-OFL.txt)

**Gadget.** The TAR metadata and ZIP comment identified the merge commit. Both extracted source trees matched, including `fonts/StardosStencilBold-9mzn.ttf` and `fonts/StardosStencil-OFL.txt`. Both files matched the pinned upstream bytes and the delivery test passed in each tree. The device renderer reads this directory from the checkout. [Merge PR](https://github.com/01rabbit/Azazel-Gadget/pull/27)

**Still pending.** Read back the Edge pair under `/opt/azazel-edge/fonts/` and the Gadget pair in the active checkout when an authorized device installation takes place. Verify the actual tag archives when new releases ship. Historical archive notices, ownership of other inherited code, and the separate ICBM and Tamanegi findings remain open.

Gadget #26 previously removed its Tamanegi font from the forward source tree. Its merge commit is `2de4d9d584b0e864e54e699f2ad530208f47840a`. [Gadget #26](https://github.com/01rabbit/Azazel-Gadget/pull/26)

## Umbrella Pages notice delivery

The successful follow-up Pages build at `966fe17d5ec2e3fb7643a047fb6ddd4b483fdbf1` delivered an 89-file artifact including `about/credits.html`. All six files under `assets/licenses/` match the reviewed source bytes. Artifact ZIP SHA-256 `2ac238d4e4c64af4747e9e06c8d0b2f10a97f9fd1ca236dc6f5a29a98afd54f8`. Artwork grants and the build image’s component-level obligations still require review. [Deployment](https://github.com/01rabbit/Azazel/actions/runs/47445931430) · [Artifact](https://github.com/01rabbit/Azazel/actions/runs/47445931430/artifacts/15900285517)
