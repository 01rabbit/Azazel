---
title: Gateway, Edge, Fabric and MIO profile review
nav_exclude: true
---

# Gateway, Edge, Fabric and MIO profile review

The owner selected Nexus `a4f2249726a81d4ca9ab5e38e418c1b95748c026` with Edge `01bd24e6a64287efe76e2fe10723243efd422e65` and the Wi-Fi prerequisite volume. The reviewed audit still pins separate repository source snapshots. The [nomination](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-wifi-nomination.json) and the review below identify the exact bytes read back for this candidate. [Nexus owner nomination](https://github.com/01rabbit/Azazel-Nexus/pull/519#pullrequestreview-6201858137) · [Edge issuer approval](https://github.com/01rabbit/Azazel-Edge/issues/424#issuecomment-7432992339)

## Selected Wi-Fi delivery

The selected Nexus checkout’s verifier passed against a clean detached checkout and all four exact files under the independently recorded nomination hash. The verifier used the explicit approved issuer anchor for software read-back. It authenticated the nested Edge manifest and matched the Edge payload and manifest bytes to the separately pinned wrapper. The wrapper checksum list and all 49 indexed notice files verified, including original crate and Rust standard-library notices. The outer Nexus archive is unsigned. Physical device trust, revocation, rollback-floor state and installed behavior require their own evidence. [Nexus verifier](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/tools/verify_cf20_delivery.py) · [Edge native linkage](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-edge-native-linkage.json)

The [wheel read-back](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-wifi-wheel-readback.json) verifies the 11 wheel archives and each wheel’s RECORD. Fabric, all five of its default runtime wheels and the MIO guidance wheel match the audited consumer bytes. The PyYAML and Pydantic Core x86-64 ELFs match the earlier rehearsal. The new Nexus runtime ELF is SHA-256 `7c6241e38e82f42b8a5093c6b56230f76e5fef0d834897ec4fcdcf0a4cff2bbb` and depends directly on `libc.so.6`. Its wheel carries no embedded notice. The enclosing bundle’s `source/LICENSE` matches the nominated Git checkout and the embedded license of the separate Nexus library wheel. Arrange the required native notices, including LibYAML 0.2.5 and the applicable Pydantic Core Rust material, for the exact recipient delivery. The earlier sidecar lists those texts against the earlier rehearsal. [Fabric consumer receipt](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/planes/consumer-closure/fabric-wheel-byte-receipt.json) · [MIO consumer receipt](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/planes/consumer-closure/mio-wheel-byte-receipt.json) · [Earlier sidecar](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/license-sidecar/NOTICE.md)

Run the wheel replay from this repository with Python 3.11 or newer and GNU readelf.

```sh
python3 -B dev/first-light-83/read_cf20_wifi_wheels.py "$NOMINATED_NEXUS_BUNDLE" |
  cmp - docs/first-light-audit/evidence/gateway/cf20-wifi-wheel-readback.json
```

For the full delivery replay, run from a clean detached Nexus checkout at the nominated SHA. Point `CF20_HANDOFF` to the retained nomination and files directory. The explicit local trust object represents the approved anchor in a software replay.

```sh
python3 -B - "$CF20_HANDOFF" <<'PY'
from pathlib import Path
import sys
from tools import verify_cf20_delivery as delivery

root = Path(sys.argv[1])
digest = "b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48"
spec = delivery.nomination((root / "nomination.json").read_bytes(), digest)
trust = delivery.IssuerTrust(
    config="configured", anchor=delivery.CF20_EDGE_ISSUER, revocation_status="none"
)
delivery.verify(root / "files", spec, trust=trust)
PY
```

## Remaining profile evidence

| Profile | Observed scope and required evidence |
| --- | --- |
| `edge-core-amd64` | The selected signed manifest, exact payload and 49-file notice pairing passed read-back. Complete scope-bound review of original rights and delivery obligations on the selected release, including linked Debian libraries. [Gateway audit](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/README.md) |
| `edge-core-arm64` | All three Edge GitHub Releases list zero uploaded assets. For an ARM64 Core binary release, capture the actual target package, exact compiler and locks, linked objects and original grants, and verify recipient delivery separately. [Edge releases](https://github.com/01rabbit/Azazel-Edge/releases) |
| `edge-raspberry-pi-standalone` | The installer staging and actual published font and notice after #630 passed read-back. [Receipt](https://github.com/01rabbit/Azazel-Edge/pull/630#issuecomment-7432864134) Freeze the Raspberry Pi OS Trixie ARM64 image and its installed, optionally fetched and generated software and data before scope-specific review. [Stardos read-back](stardos-and-notice-delivery.md) · [Gateway audit](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/README.md) |
| `edge-tagged-source` | Git tree read-back for v0.1.0 through v0.1.2 found the known Stardos blob at both `fonts/StardosStencilBold-9mzn.ttf` and `docs/fonts/StardosStencilBold.ttf`. The archived trees also carry `fonts/icbmss20.ttf` at blob `0d22ecf00c76755939fab6b7f640de3d53870e44`. The tags’ inventory contains the root MIT text only. Review legacy ICBM rights or the archive disposition and exact delivery of the Stardos OFL for these historical tags. [Tagged receipts](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/tagged-archives.json) · [Forward font disposition](historical-retirement.md) |
| `fabric-main-dev` | The six resolved development wheel sets include native linkage evidence and a verified original libffi notice in local staging. The exact hosted-run backend, runner package provenance, compiler/build graph, remaining original grants and rights fulfillment for the actual dev distribution are open. [Native review](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/fabric-dev/native-build-review.md) |
| `fabric-nexus-wheel` | Exact Fabric and five runtime wheels in the nominee match historical wheel hashes. The Pydantic Core publisher graph and recipient conveyance of the applicable native notices remain open. [Pydantic native source audit](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/pydantic-native-audit.md) |
| `fabric-release` | All 16 public release archive pairs were byte-inventoried. The four TBD-license versions and the two unresolved artwork files were retired from new deliveries. The public archive rights remain unresolved. The forward source, wheel and sdist were read back after Fabric #92; review grant coverage and recipient obligations for the intended distribution. [Replacement read-back](https://github.com/01rabbit/Azazel-Fabric/pull/92#issuecomment-7432003467) [Archive replay](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/fabric-release/README.md) · [Historical disposition](historical-retirement.md) |
| `mio-standalone-ci` | The historical replay wheel, pinned main source CI, and selected guidance wheel have three distinct identities. The historical ARM64 VM wheel, acceptance manifest and guest inventory are unavailable. A standalone delivery also needs exact build and CI inputs and an independently reviewed recipient copy. [Historical replay](mio-standalone-replay.md) |
| `nexus-arm64-test` | The retained `6bce0c6` evidence ZIP matched SHA-256 `f16724c3e18c334a391d429b62e2106e724b713ad23f3ef50bda8f8fe946d69d`; its log records 513 plus 4 passing tests. The earlier inspected OCI base layer inventory covers 467 Debian packages. Verify the actual wheel bytes, linked native libraries, builder and assembled test environment. [Native software baseline](merged-build-rehearsal.md#native-arm64-software-baseline) · [Baseline OCI inventory](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/nexus-test-arm64-base-image.spdx.json) |
| `nexus-debian-live` | The selected operator acquires the original ISO from Debian. A proposal to convey the archived ISO needs original firmware grant decisions, including Intel ISH and the Broadcom WC121 text, remaining installer-generated member evidence and authorized source, notice and agreement fulfillment. The installer review resolved 175 real package versions and reproduced the secondary EFI image. [Installer sources](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/debian-live-boot-installer.md) · [Firmware terms](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/debian-live-firmware-nonfree.md) |
| `nexus-gateway-cp313` | Both exact Nexus wheel pins and the full selected archive passed read-back. The outer release identity, native build provenance and non-Edge wheel notice pairing still need review. [Candidate and exact package records](cf20-wifi-adoption.md) |
| `nexus-offline-cp313-arm64` | The CPython 3.13 lab run reported 11 wheel pins, with ten wheel files independently verified. Capture the full lab archive and locally built runtime wheel, then close both OCI environments and native provenance. [Lab package evidence](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/nexus-offline-cp313-arm64.md) |
| `nexus-tools-and-optional` | The nominated delivery has empty Knowledge and model slots, and the Debian volume travels separately. Each proposed optional tool, fetched rule, model, or external data input still requires an actual source and build inventory with applicable rights. [Tool adoption review](cf20-wifi-adoption.md) |
| `nexus-uefi-prereqs` | Internal read-back covered 248 packages, 484 direct source files and six extra `Built-Using` files. The UEFI topology has a draft nomination. Complete grant review and prove source and notice access if selected. [Debian recipient read-back](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-debian-internal-handoff.md) |
| `nexus-wifi-prereqs` | The selected 257-package binary volume and its internal receipt match the nomination. The read-back covered 504 direct source and six extra `Built-Using` files. Complete original package terms and documented source and notice access for actual recipients. [Debian recipient read-back](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-debian-internal-handoff.md) |

## Pinned MIO main CI

The GitHub API lists zero uploaded artifacts for the pinned MIO source commit `bf1461519de0d2335d559546173667bca3212aef` push run. Its two jobs both report 1,535 passed, one skipped and 278 subtests passed. Both used runner `20261028.624` and Ubuntu 24.04 image `20261101.360.1`, checkout v4 `11d5960a326750d5838078e36cf38b85af677262` and setup-python v5 `a26af69be951a213d495a4c3e4e4022e16d87065`. Pip reported iniconfig 2.3.1, packaging 26.3, pluggy 1.7.0, Pygments 2.21.0 and pytest 9.2.0. The logs identify resolved versions, while exact installed wheel bytes, hosted OS provenance and original terms still need review. [Workflow](https://github.com/01rabbit/Azazel-MIO/blob/bf1461519de0d2335d559546173667bca3212aef/.github/workflows/core-tests.yml) · [Run](https://github.com/01rabbit/Azazel-MIO/actions/runs/42748738428)

| CPython | GitHub API job log SHA-256 | Job |
| --- | --- | --- |
| 3.11.18 | `c96b644ecc71463dfc6876770c314ed2a50f2e99a13e9f8774c4ec593f358d98` | [129607019512](https://github.com/01rabbit/Azazel-MIO/actions/runs/42748738428/job/129607019512) |
| 3.12.16 | `ef42464773ebbb9c708d27941e25bfa051547a3d2c4467e8d9060c2d73358e93` | [129607019755](https://github.com/01rabbit/Azazel-MIO/actions/runs/42748738428/job/129607019755) |

## Native library and Debian grant checks

The Wi-Fi Debian volume supplies all three libraries named by the signed Edge ELF and their recursive dependencies. GNU readelf matched required version nodes against the exact library files extracted from the nominated libgcc-s1 and libc6 packages. This check reads metadata only; installation, symbol resolution on the running CF-20 and licensing determinations remain separate. Replay with `python3 -B dev/first-light-83/read_cf20_edge_linkage.py "$CF20_HANDOFF/files"`. [Linkage records](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-edge-native-linkage.json) · [Original package copyright triage](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/cf20-debian-copyright-triage.md)
