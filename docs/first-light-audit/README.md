---
title: First Light audit
permalink: /first-light-audit/
---

# First Light software and redistribution audit

**Decision for this snapshot: formal CF-20 First Light is blocked.** This audit pins the source of all eleven repositories. Its package and license evidence covers the artifacts identified below. The readiness check identifies the remaining profile reviews and feature decisions individually. A successful evidence integrity check confirms that the recorded files match their hashes. [Owner decision #83](https://github.com/01rabbit/Azazel/issues/83) · [Nexus entry criteria #478](https://github.com/01rabbit/Azazel-Nexus/issues/478)

| Review | Evidence and outstanding work |
| --- | --- |
| Gateway and installation media | Actual Nexus amd64 bundle, nested Edge executable, wheel files, Debian prerequisites, Debian Live media, and arm64 test base. Record source fulfillment, native library closure, final issuer and exact artifact delivery before release. [Gateway audit](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/gateway) |
| Fabric, Knowledge, MIO and Deception | Consumer and locally built wheels, native dependencies, Knowledge data rights, and both architectures of the published Deception reference image. Package-level license metadata requires reconciliation with original terms. [Plane audits](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/planes) |
| Azazel, Boot, Gadget, Pi and Zero | Source origins, published artifacts and explicit exclusions. Inherited historical assets remain relevant in current products. [Platform audits](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/platforms) · [Exact Stardos origin and deployed notices](stardos-and-notice-delivery.md) |
| External capabilities | Ten candidates, the capabilities already available, and the decisions and regression evidence for each. [Selective adoption](adoption.md) |

The release survey retrieved 30 source archives listed on GitHub Releases across the eleven repositories. For each, it checked the archive commit against the tag, hashed the archive and inventoried files named LICENSE or NOTICE. Image registries, private handoffs and CI artifacts have independent coverage in the profile reports. [Tagged archive receipts](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/evidence/tagged-archives.json)

### Verified bounded profiles

Boot's complete pinned source tree and its directly executed Python scaffold have separate original-license and notice records. The build backend, development environment and any future installable artifact are tracked separately. The MIO guidance wheel used by the existing gateway candidate has an exact bundle-member receipt, a software replay and the two original MIT attributions. Its wheel can be validated from the retained internal candidate bundle. [Boot source](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/platforms/boot-source) · [Boot scaffold](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/platforms/boot-scaffold) · [MIO consumer-wheel evidence](https://github.com/01rabbit/Azazel/tree/main/docs/first-light-audit/evidence/planes/consumer-closure)

Both Debian prerequisite source sets were also preserved as an internal 504-file companion. An offline replay rebuilt the 151 UEFI and 157 Wi-Fi source-package sets and verified every included file. The companion checksum list has SHA-256 `f80d8c75b72ef492fa70db18e2469b8f2c05bba3b47efab31dc8062167d6401b`. Recipient delivery, per-package obligations and the separate Debian Live ISO still require evidence before distribution.

## Reproduce the decision

From the root of this repository, run the following with Python 3. The first command checks required profiles, pinned source identities and evidence bytes. The second returns 1 for unresolved work, 2 for invalid evidence, or 0 when the nominated software evidence and required distribution bytes validate. The release workflow separately authenticates the protected-main review, verifies the upstream commit trees, and reruns the source inventory from independently fetched commits. Run the same byte-level comparison with `python3 -B dev/replay-audit-sources.py`.

```sh
python3 dev/first-light-83/verify.py integrity
python3 dev/first-light-83/verify.py readiness
```

For the source inventory, provide a checkout containing the pinned Git commit, its canonical repository name, the full hash, and an output filename to `python3 dev/source-sbom.py`. Compare its compressed output byte for byte with the indexed artifact. The file hashes cover tracked blob bytes including symlink targets. File-level `NOASSERTION` explicitly preserves cases where the source inventory establishes identity only. Use the product and architecture reports to trace licenses and redistribution obligations. [Machine-readable index](https://github.com/01rabbit/Azazel/blob/main/docs/first-light-audit/index.json) · [CI and evidence format](https://github.com/01rabbit/Azazel/tree/main/dev/first-light-83)

For a release run, dispatch the workflow at the nominated protected-main merge commit with its merged audit PR number and full SHA. The reviewed PR head tree must match the merge tree. Where the index lists staged payloads, provide them at the paths printed by `python3 dev/first-light-83/verify.py stage-plan`. Locally use `readiness --artifact-dir PATH`. The workflow can obtain the same files from a nominated immutable Actions artifact in the repository. It compares their sizes and SHA-256 values to the reviewed evidence.

The weekly source comparison reports default-branch changes relative to these pins. A later change calls for a new review before substituting artifacts built from it. For this audit record itself, generated evidence and docs will also appear in the umbrella comparison. When a product candidate changes, record both the audited predecessor and the exact new build. Recompute the affected package inventory, notices, regressions, evidence hashes, and scope-bound review before promoting it.

## Release handoff

Resolve each open entry with its product owner. Where the exact bytes or an original grant cannot be verified, obtain the missing evidence or remove or replace the asset in the affected distribution and review the rebuilt bytes. An exclusion needs a documented scope and independent checking against what actually ships. For a source offer or corresponding-source duty, record the delivery mechanism and verify it for the exact binary version.

Once the software readiness command returns 0 on the reviewed candidate, attach that commit, output, digests and references to the First Light worksheet. Hardware-specific proofs remain with the Nexus hardware campaign. [Gateway acceptance #511](https://github.com/01rabbit/Azazel-Nexus/issues/511) · [First Light #478](https://github.com/01rabbit/Azazel-Nexus/issues/478)

The [pre-signing candidate checks](merged-build-rehearsal.md) record the subsequent merged Edge rebuild and Nexus native software baseline.

The [MIO standalone replay](mio-standalone-replay.md) identifies the separate historical incident-response candidate, its newly reproduced wheel and the limits of the original VM evidence.
