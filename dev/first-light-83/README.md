# First Light audit verification

From the repository root, run these commands with Python 3.11 or later.

```sh
python3 -m unittest discover -s dev/first-light-83 -v
python3 dev/first-light-83/verify.py integrity
python3 dev/first-light-83/verify.py readiness
```

Both modes validate [the evidence index](../../docs/first-light-audit/index.json).
Integrity returns 0 when the index is complete and internally consistent,
including when it accurately records missing audit work. Readiness returns 1
while any profile is blocked or candidate decision is pending. Either mode
returns 2 for malformed, missing, stale, or inconsistent evidence. Pull
requests and pushes run the integrity checks and publish readiness in the job
summary. An open gate is reported as blocked, and evidence errors fail CI.
Dispatch the `First Light audit` workflow for the explicit, blocking release
readiness job. That job fails when the software audit gate is open. Passing it
grants no hardware, deployment, or operational approval.

## Index and evidence format

`schema_version` is 1. The repository names and candidate names are fixed by
the verifier. [The profile policy](required_profiles.json) fixes the exact
architecture and disposition of each required repository profile. Each
repository has a full commit SHA, its classification, and its profiles.
Each profile has an architecture, disposition, status, reason, and evidence
object. Each candidate has a decision, reason, and evidence object. Use
`blocked` or `pending` when work or a decision is still open. Keep the
specific reason and the available evidence in the index even while blocked.

Every entry includes a `review` evidence reference. Each profile also
includes a `source` reference to the source SPDX 2.3 inventory, with scope
bound to the repository and commit recorded in the index. Evidence keys describe
the file's role. Each reference has a normalized path relative to the index
directory and the lowercase SHA-256 digest of the file's bytes. The verifier
checks every indexed artifact, including partial audit evidence. Symlinks,
paths outside the index directory, empty files, and inconsistent digests
fail integrity. The `evidence/evidence.sha256` manifest also covers every
regular file below `evidence/`, except itself. Each line uses the lowercase
SHA-256, two spaces, and the normalized path relative to `evidence/`.
Regenerate the manifest when adding, changing, or removing an evidence file.
An extra file, omitted entry, duplicate path, symlink, or checksum mismatch
fails integrity even when the index has no direct reference to that file.

## Closing a profile or candidate

For an open entry, the `review` file can be a progress report. Closure
requires an accepted JSON review containing:

- `scope` with the exact `repository`, `commit`, `profile`, `architecture`,
  `disposition`, and `status` for a profile. For candidates it contains
  `candidate` and `decision`.
- `reviewer` identifying the person who reviewed the underlying evidence,
  `result` set to `accepted`, and `open_items` set to an empty array.
- `artifacts` containing every evidence reference except `review`, with
  the same keys, paths and digests as the index.
- `checks` with the findings required below.

A `verified` profile needs distinct `sbom`, `licenses`, and `obligations`
artifacts. The SBOM must be SPDX 2.2 or 2.3 JSON (plain or gzip) with resolved
document metadata, package download locations, file checksums, and resolved
license conclusions for each named package or file. A conclusion must use
recognized [SPDX 3.26.0 identifiers](spdx-identifiers.json) or local
`LicenseRef` entries backed by extracted text. Optional fields such as
`licenseDeclared` may contain SPDX's allowed unresolved values. The
`licenses` artifact records original terms and conclusions. SPDX identifiers
alone cannot establish an upstream grant.

A `distribution` profile additionally needs an `artifacts` JSON manifest.
Its `scope` matches the profile review and its nonempty `artifacts` array
lists each shipped artifact's distinct `name`, exact `architecture`,
positive byte `size`, and `sha256`. Reviewers compare the manifest to the
actual delivery bytes. The review's `checks` has
`license_review` and `obligations` set to `passed`. Its
`coverage` records findings for `runtime`, `development`, `build`,
`optional`, `os`, `oci`, `native`, `rules`, and `data`. Each finding
includes a `status` of `audited` or `not-applicable` and a `reason`.
Record the evidence supporting each finding, including the justification for
every inapplicable category. Only a policy profile marked `out-of-scope` can
be `excluded`, with an `exclusion` artifact and the review check
`distribution_excluded` set to true.

A final candidate decision (`adopted`, `rejected`, or `unnecessary`)
requires a `design` artifact and a `design` check set to `passed`. An
`adopted` candidate also requires distinct `implementation` and `regression`
artifacts. Its `implementation` check maps implementing repository names to
their audited commits. Its `regression` check must be `passed`.

The verifier checks consistency and recorded closure conditions. Reviewers
must authenticate the upstream commit and artifact provenance, assess SBOM
completeness and source license terms, and confirm that the recorded regression
results cover the exact implementation and delivery profiles. Profile policy
changes and closure attestations are part of the audit and require review
alongside their underlying evidence.

The included SPDX identifier and exception names come from the SPDX
License List v3.26.0 at commit `8a04f0303d95c4f932210b118588c662665bd383`.
The file retains only identifier values and the list version.
[SPDX source list](https://github.com/spdx/license-list-data/tree/8a04f0303d95c4f932210b118588c662665bd383/json)
