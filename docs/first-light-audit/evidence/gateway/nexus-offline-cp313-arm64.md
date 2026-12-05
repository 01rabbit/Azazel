---
nav_exclude: true
---

# Merged Nexus CPython 3.13 ARM64 lab package

The [native run from protected main](https://github.com/01rabbit/Azazel-Nexus/actions/runs/47476835005) built the lab bundle from Nexus commit `46f29d11fc9b4d472bf30a6ed1adf1909621c2d3`, the merge of [Nexus #517](https://github.com/01rabbit/Azazel-Nexus/pull/517). A fresh runtime container installed the bundle with networking disabled. The installer verified hashes, used binary-only offline pip, passed `pip check` and imported Python and native modules. The observed profile was `debian-13-arm64-cp313-lab`. The optional Edge, Debian package, Knowledge and model slots were empty. The earlier [CPython 3.12 real-process evidence](../../merged-build-rehearsal.md#native-arm64-software-baseline) covers a separate profile.

The [Actions artifact](https://github.com/01rabbit/Azazel-Nexus/actions/runs/47476835005/artifacts/15914348400) independently downloaded with ZIP SHA-256 `34002be223970a60a9800e9de2ee7ef68f8ddcc3dacd2440ca1330adbe9a945b`, matching GitHub's digest. The [replay receipt](nexus-offline-cp313-arm64.json) records the hashes of all eight evidence members, the count of 320 listed payload files, the build environment's 186 Debian packages, the runtime environment's 98 Debian packages and the different image IDs. Re-encoding the reported manifest as canonical bundle bytes matched the installer's SHA-256 `96a8ac87ff4c203b94e4a312ac9fe01bc228f2fbdc830540b914a80edb59014a`. The reported archive SHA-256 was `3ce82c2c1995581ff31b92d5c7579befe13ca26abde3ac4df53eed797dc655d6`.

## Independent wheel checks

All eleven wheel hashes and sizes agreed between the wheelhouse and bundle manifest. The install report names the same eleven distributions. Nine wheels match the [reviewed ARM64 lock](https://github.com/01rabbit/Azazel-Nexus/blob/46f29d11fc9b4d472bf30a6ed1adf1909621c2d3/packaging/offline/requirements-aarch64-cp313.lock). The audit matched those nine retained wheel files and the retained pure-Python Nexus wheel from the internal pre-issuer handoff to the actual CI digests and sizes. The receipt lists original license or notice members present in those ten wheels. The two acquired native extension files, from PyYAML and Pydantic Core, had AArch64 ELF headers. Their dynamic dependencies and member digests are recorded in the receipt. Pydantic Core's native source/build provenance and the licenses of the packages in both Debian images remain open.

Actions retained the bundle manifest and digest. The outer archive and native Nexus runtime wheel itself are unavailable for independent byte inspection from this run. Its hash is recorded from the matching build and install evidence. The bundle reports no authentication or signature. This is software-only lab evidence. The indexed source inventory remains pinned to the separately audited source tree, and the profile stays blocked. Any distribution decision needs exact wheel and OCI bytes, full software bill of materials and source and notice review. The CF-20 gateway trial also requires its independently signed amd64 candidate and owner authorization.

## Replay

Acquire the Actions ZIP and its artifact metadata, the exact lock at `46f29d11`, and the two wheel directories from the internal `candidate-84c53b7` handoff. The replay requires the reviewed repository, run, artifact, source commit and ZIP digest. Run from the Azazel repository root with Python and GNU binutils available, and compare the output with the committed receipt.

```sh
gh api repos/01rabbit/Azazel-Nexus/actions/artifacts/15914348400 > artifact.json
gh api repos/01rabbit/Azazel-Nexus/actions/artifacts/15914348400/zip > evidence.zip
python3 dev/first-light-83/nexus_arm64_receipt.py evidence.zip artifact.json \
  requirements-aarch64-cp313.lock \
  candidate-84c53b7/arm64-lab-dependencies candidate-84c53b7/wheelhouse
```
