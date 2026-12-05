---
nav_exclude: true
---

# Boot, Deception, Gadget and Knowledge profile review

Reviewed 2026-12-05 against the [audit index](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/index.json). The 16 profiles below remain blocked. GitHub listed no Releases entries for Boot, Deception or Knowledge, and PyPI returned 404 for those project names. Gadget listed two release tags with zero uploaded assets. Deception's reference web image is a separate registry distribution.

## Boot

Checksums passed for the retained package replays and merged-main receipts. The two merged-main package jobs at `96d47a1997e534cbecab1a9f1a105d854c9d77b5` ran 14 tests each on CPython 3.11.18 and 3.12.16 and checked the source MIT grant in both package formats. Replaying the two retained Nexus archives reproduced the existing receipt byte for byte. Each archive has an empty Knowledge slot and contains neither the standalone Boot nor Knowledge package. [Merged CI](https://github.com/01rabbit/Azazel-Boot/actions/runs/47471309414) · [Handoff receipt](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/gateway/boot-knowledge-payload-receipt.json)

| Profile | Remaining evidence |
| --- | --- |
| `boot-dev-ci` | Finish the runner license inventory and Ruff's actual compiled dependency, original notice and compiler/build provenance review. Merged CI identifies the exact runner, actions, interpreter, development resolution and setuptools 84.0.0 backend. It needs scope-bound review for promotion from the earlier audit pin. |

## Deception

The local-input replay on CPython 3.12.14 validated the package and independently reproduced `baca710857669a1901afaf18f32c44f7b0d18a913c11dad6030a40aa8785de53` from signing revision `d7699c51d1969701fcdde36f6e8dbfa456f2b3de` with Fabric 0.5.0. This matches the canonical subject from the earlier verified signature. The current host GitHub CLI lacks the attestation verifier, so the fresh replay establishes subject identity. For the reference OCI images, 58 of 63 amd64 and 50 of 63 arm64 Alpine packages match retrieved signed APKs. All five nginx.org APKs on each architecture match installed control identities and signatures. The existing source receipt verifies 203 checksum-listed inputs across 52 Alpine origins. Edge retains deterministic decision and enforcement authority. [Canonical replay and earlier attestation](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/planes/deception-source/README.md) · [OCI package and source receipts](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/planes/deception-oci-notices.md) · [Authority contract](https://github.com/01rabbit/Azazel/issues/83)

| Profile | Remaining evidence |
| --- | --- |
| `deception-python` | Obtain an approved recipient channel and the exact wheel or installation set, with pinned native obligations including the actual PyYAML and LibYAML, the resolved Fabric build and recipient notices. The reproducible local build carries the Deception MIT notice. |
| `deception-sealed-reference` | Recover the original signer job's actual runner, action, interpreter and package/build inputs, or obtain owner acceptance of a fully recorded replacement signing run and scope review. The original job logs expired and the attestation resolves the Git revision only. |
| `deception-reference-oci-amd64` | Recover five missing exact Alpine APKs, establish producer build/source linkage for five nginx.org APKs, finish original-term review, and verify delivery of notices and applicable complete corresponding source for the exact amd64 manifest. |
| `deception-reference-oci-arm64` | Recover 13 missing exact Alpine APKs, establish producer build/source linkage for five nginx.org APKs, finish original-term review, and verify delivery of notices and applicable complete corresponding source for the exact arm64 manifest. |

## Gadget

The current Git tree `91de4d36aa351c6943318dca01a3c81a485964d9` retains all 102 tracked inherited runtime and installer paths. It has 81 exact Zero matches and 21 changed descendants. Each path and blob matches the latest retained candidate ledger, including the inherited Suricata updater required by installer stage 40. The default unit enable list includes the WebUI unit. Its venv, Caddy configuration and restart require feature selection. [Current tree](https://github.com/01rabbit/Azazel-Gadget/tree/91de4d36aa351c6943318dca01a3c81a485964d9) · [Zero import tree](https://github.com/01rabbit/Azazel-Zero/tree/700e6903a696c2cf2ebc7f8f056d182571e2e3a8) · [Inheritance ledger](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/platforms/inherited-files.tsv)

The retrieved Pages ZIP matches the API SHA-256 `61820f4cbfbb6b8be4157c79a65139fb245d39cc764db0266f4d7b1d0a3bfd35`. Its nested tar has SHA-256 `16bbf379443056c84c405cd2f275562b18e8cb17ec6a9db0a779d28aaa180f02`. All 66 regular file paths and bytes match the merged docs Git blobs, including the current wordmark, software EPD previews and associated notices. HTML retains 36 floating Tailwind, 34 Font Awesome 6.4.0 and 36 Google Fonts stylesheet references. The Google CSS requests Oswald, Roboto Mono and Rajdhani in two query variants. [Pages run](https://github.com/01rabbit/Azazel-Gadget/actions/runs/47484198540) · [Exact Pages artifact](https://github.com/01rabbit/Azazel-Gadget/actions/runs/47484198540/artifacts/15916949304)

Fresh codeload tarballs matched the indexed SHA-256, commit headers and file counts. The 201-file `v0.1.0` release tarball has 135 same-path Zero blob matches and no LICENSE or NOTICE. The 236-file `v0.2.0` tarball has 133 same-path matches and the Gadget MIT LICENSE. Both contain the historical Stardos, Tamanegi and ICBM font binaries. [Indexed tarballs](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/tagged-archives.json) · [Historical disposition](historical-retirement.md)

The current unit job recorded 71 passes and one skip on CPython 3.11.18 and Ubuntu runner image `20261129.15.1`. The 13 installed distributions included Pillow 13.0.0, PyYAML 6.0.4, Pydantic Core 2.50.5 and Fabric 0.9.0. The reported Fabric ref `9367cffd61a52df5a02a83bb68909e13bae8a9d3` is an annotated tag object which the API peeled to the audited commit `ee2ab8cf5173b5967481d2452dfd5fd8cf76ade6`. The source-archive job also passed. The job-log SHA-256 values are `70ca401b6b7cd4cf9d721759f7fdd8615d4d52b932cc3a4d460181e00877273f` and `332a3f9155e3b62e3eeafcccfb2bf6510adbd30f7df43b03a4029c0257357d28`. [Unit job](https://github.com/01rabbit/Azazel-Gadget/actions/runs/47484198469/job/145561934695) · [Source-archive job](https://github.com/01rabbit/Azazel-Gadget/actions/runs/47484198469/job/145561934914)

| Profile | Remaining evidence |
| --- | --- |
| `gadget-pages` | Resolve browser-delivered Tailwind, Font Awesome and Google Fonts variants to actual resources and grants. Finish reviewing web asset provenance and hosted build inputs for the latest verified Pages archive. |
| `gadget-pi-default-arm64` | Nominate the exact arm64 Pi OS and APT snapshot plus the installed output. Verify Suricata rule inputs and generated output, default service state, runtime notices and rights to inherited installed paths. |
| `gadget-pi-default-armhf` | Nominate the exact armhf Pi OS and APT snapshot plus the installed output. Verify armhf availability, Suricata rule inputs and generated output, default service state, runtime notices and rights to inherited installed paths. |
| `gadget-pi-optional-arm64` | Select the arm64 feature combinations and capture the actual install or cache. Pin and review their optional APT and pip inputs, Waveshare source, fonts, OpenCanary, WebUI/Caddy, ntfy and portal viewer where selected. |
| `gadget-pi-optional-armhf` | Select the armhf feature combinations and capture the actual install or cache. Verify armhf optional/native availability, pin the selected backend, asset and download inputs, and meet their original-term obligations. |
| `gadget-python-dev-ci` | Pin and finish exact wheel/native, build backend and toolchain provenance and notices for the observed test stack and hosted runner. |
| `gadget-release-source` | Resolve inherited rights and original font terms for both exact historical archives. The older archive also lacks a license member. Follow the owner's historical disposition where rights remain unavailable. |
| `gadget-source` | Establish Zero-derived source and asset grants, or verify replacements and exclusion in a nominated forward tree. All 102 tracked inherited runtime and installer paths remain in the latest merge. |

## Knowledge

The retained package proof and merged-main Compose ZIPs passed their checksum checks. Current main `9740013c56459c2fae6008555e70d8ddea523165` carries the MITRE grant inside the 706-entry source conformance fixture. The earlier local wheel and sdist omit that fixture and preserve the project LICENSE. The current amd64 and arm64 Compose jobs report their image configs and installed inventories with Fabric 0.10.0 at the audited commit. They publish inventory artifacts only. The retained Nexus candidates contain no signed Knowledge feed-derived bundle. Knowledge remains advisory. [Merged Compose run](https://github.com/01rabbit/Azazel-Knowledge/actions/runs/47476941942) · [Native input review](README.md#boot-ci-and-knowledge-native-dependency-evidence) · [Lite export policy](https://github.com/01rabbit/Azazel-Knowledge/blob/9740013c56459c2fae6008555e70d8ddea523165/config/lite-export-policy.yaml)

| Profile | Remaining evidence |
| --- | --- |
| `knowledge-python` | Nominate the recipient wheel or install set with its exact optional/native dependencies and verify delivered original notices. The observed Compose closure needs separate LibYAML 0.2.6 and libffi 3.4.6 notices if reused. |
| `knowledge-pi-feeds-bundles-arm64` | Obtain the exact recipient OCI image with OS/base and native closure, and the selected signed feed bundle with input-to-output lineage, original terms and notices. Current arm64 CI supplies smoke inventories. |
| `knowledge-pi-feeds-bundles-armhf` | Resolve exact armhf base and native builds. The Python 3.11 wheel survey found compatible armv7l wheels for Pydantic Core only among the four observed native distributions. Verify the built recipient image and selected signed data lineage, terms and notices. |
