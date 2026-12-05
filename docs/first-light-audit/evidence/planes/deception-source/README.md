# Deception Python and sealed reference evidence

The audit source is Azazel-Deception commit `fe0f44e07b80d2cdbd94a3e2e080415234efaced`. The sealed reference evidence covers the public YAML and the attestation over its canonical semantics. The Python evidence covers a reproducible local candidate build. The referenced OCI image and any live execution have separate review gates.

## Sealed reference source

An independent HTTPS retrieval of the public package YAML matched the Git blob at the audit pin. Using the Deception candidate wheel and Fabric 0.10.0, the installed CLI validated the YAML and reconstructed canonical bytes with SHA-256 `baca710857669a1901afaf18f32c44f7b0d18a913c11dad6030a40aa8785de53`. That digest matched the package's declaration and the subject of the verified GitHub attestation. The package YAML and signer workflow both match the producer revision `d7699c51d1969701fcdde36f6e8dbfa456f2b3de` byte for byte. The repository's MIT grant is recorded separately from the attestation. [Source receipt](sealed-reference.json) · [Signing run](https://github.com/01rabbit/Azazel-Deception/actions/runs/31828480886/attempts/1)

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

Verification with the later audit commit substituted as the attestation's source revision failed. The source-only profile still needs an accepted scope review covering its own MIT grant, source delivery and declared build inputs. The standard tier's optional sidecar remains a placeholder. The reference OCI profiles remain blocked under their separate obligations.

## Python candidate

Two clean builds using the audited source commit timestamp as `SOURCE_DATE_EPOCH` and `python -m build --wheel --no-isolation` produced the exact same `azazel_deception-0.2.0.dev0-py3-none-any.whl`. Its 38 Python files match the source tree and its license member matches the root MIT grant. The CPython 3.12.14 x86_64 environment installed the candidate along with PyYAML 6.0.3, the audited Fabric 0.10.0 wheel and the recorded Pydantic closure. `uv pip check` passed and the installed Deception CLI produced the canonical payload above. PyYAML's installed wheel license matched its original sdist byte for byte. The installed PyYAML extension exports libyaml version functions, includes the `0.2.5` version string and has no dynamic libyaml dependency. This agrees with the upstream build recipe and original libyaml grant already recorded in the gateway audit. The replay is confined to these selected local wheels. [Python receipt](python-replay.json) · [Fabric release archive evidence](../../fabric-release/README.md)

The release API had zero releases, public PyPI returned HTTP 404 for the project name and retained repository Actions artifacts were reports. The local candidate provides a reproducible review input. Close the distribution profile after obtaining an approved delivery channel and actual wheel or equivalent delivery bytes, pinning the resolved runtime and build surfaces for that delivery, and reviewing native obligations and recipient notices. The wheel's declared Fabric Git dependency still names the tag; the local replay used the independently audited peeled commit and wheel.
