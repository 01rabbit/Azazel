# Deception Python and sealed reference evidence

The audit source is Azazel-Deception commit `fe0f44e07b80d2cdbd94a3e2e080415234efaced`. The sealed reference evidence covers the public YAML and the attestation over its canonical semantics. The Python evidence covers a reproducible local candidate build. The referenced OCI image and any live execution have separate review gates.

## Sealed reference source

An independent HTTPS retrieval of the public package YAML matched the Git blob at the audit pin. Using the Deception candidate wheel and Fabric 0.10.0, the installed CLI validated the YAML and reconstructed canonical bytes with SHA-256 `baca710857669a1901afaf18f32c44f7b0d18a913c11dad6030a40aa8785de53`. That digest matched the package's declaration and the subject of the verified GitHub attestation. The package YAML and signer workflow both match the producer revision `d7699c51d1969701fcdde36f6e8dbfa456f2b3de` byte for byte. The [original MIT grant](original-deception-LICENSE.txt) and package YAML were both present in the public commit archive. The [archive receipt](sealed-archive-proof.json) matches those members to the public raw downloads and the two Git pins. The [source SPDX inventory](sealed-source.spdx.json) enumerates the two files in the sealed reference source profile. The [license](sealed-license-findings.json) and [obligation](sealed-obligation-findings.json) findings cover these files in the checked copy. [Source receipt](sealed-reference.json) · [Signing run](https://github.com/01rabbit/Azazel-Deception/actions/runs/31828480886/attempts/1)

The signed semantic payload omits the detached signature locator and declared digest. The YAML's own byte digest is recorded separately. The signing run's Actions artifact listing returned zero retained artifacts on 2026-12-05. The repository's attestation service still returned the signed statement. Replay the verification with the installed Deception CLI and a GitHub CLI that supports attestations. Set `package_yaml` to the received YAML filename.

```sh
azazel-deception validate "$package_yaml"
azazel-deception canonical-payload "$package_yaml" --output reference-package.canonical.json
gh attestation verify reference-package.canonical.json \
  --repo 01rabbit/Azazel-Deception \
  --signer-workflow 01rabbit/Azazel-Deception/.github/workflows/reference-package.yml \
  --source-ref refs/heads/main \
  --source-digest d7699c51d1969701fcdde36f6e8dbfa456f2b3de \
  --deny-self-hosted-runners
```

Verification with the later audit commit substituted as the attestation's source revision failed. The historical workflow used Fabric 0.5.0, while the audit pin uses Fabric 0.10.0. A clean replay from the signing revision and the verified Fabric 0.5.0 release archive produced the identical canonical bytes. The [build-input receipt](sealed-build-inputs.json) records the declared hosted dependencies, the selected local replay environment and the gaps in historical evidence. GitHub returned HTTP 410 for the original job log and all five matching runs' logs, and listed zero retained artifacts for those runs. The available attestation identifies only the Git revision as a resolved dependency. The source-only profile remains blocked on historical build-input provenance or an owner-approved, fully recorded replacement with an accepted review. The standard tier's optional sidecar remains a placeholder. The reference OCI profiles remain blocked under their separate obligations.

## Canonical payload replay from local inputs

The [input receipt](sealed-replay-inputs.json) pins both source archives and eight wheels by size and SHA-256. Stage each file under the receipt's filename using its listed URL. Use Linux x86_64 with CPython 3.12.14 and the specified bundled pip wheel. The replay checks every input, uses a temporary virtual environment, installs with PyPI indexing and dependency resolution disabled, validates the sealed YAML and checks the SHA-256 and byte length of the generated canonical payload.

```sh
python3 -B dev/replay-deception-sealed-source.py \
  --directory /path/to/staged-inputs \
  --output reference-package.canonical.json
```

This records a reproducible build's inputs and exact output. The command produces only a local file. The build backend and imported code retain the host process’s network access. Attestation, publication and runtime activation remain outside this replay.

## Python candidate

Two clean builds using the audited source commit timestamp as `SOURCE_DATE_EPOCH` and `python -m build --wheel --no-isolation` produced the exact same `azazel_deception-0.2.0.dev0-py3-none-any.whl`. Its 38 Python files match the source tree and its license member matches the root MIT grant. The CPython 3.12.14 x86_64 environment installed the candidate along with PyYAML 6.0.3, the audited Fabric 0.10.0 wheel and the recorded Pydantic closure. `uv pip check` passed and the installed Deception CLI produced the canonical payload above. PyYAML's installed wheel license matched its original sdist byte for byte. The installed PyYAML extension exports libyaml version functions, includes the `0.2.5` version string and has no dynamic libyaml dependency. This agrees with the upstream build recipe and original libyaml grant already recorded in the gateway audit. The replay is confined to these selected local wheels. [Python receipt](python-replay.json) · [Fabric release archive evidence](../../fabric-release/README.md)

The release API had zero releases, public PyPI returned HTTP 404 for the project name and retained repository Actions artifacts were reports. The local candidate provides a reproducible review input. Close the distribution profile after obtaining an approved delivery channel and actual wheel or equivalent delivery bytes, pinning the resolved runtime and build surfaces for that delivery, and reviewing native obligations and recipient notices. The wheel's declared Fabric Git dependency still names the tag; the local replay used the independently audited peeled commit and wheel.
