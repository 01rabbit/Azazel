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
Dispatch the `First Light audit` workflow on protected main with the exact
approved merge commit and its review PR. The blocking release readiness job
can download a nominated immutable Actions staging artifact using its run and
artifact IDs, then checks the staged files against the audited manifest. The
job fails when the software audit gate is open. Passing it grants no hardware,
deployment, or operational approval.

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
includes a `source` reference to the source SPDX 2.3 inventory at
`evidence/source/<repository>.spdx.json.gz`, with scope
bound to the repository and commit recorded in the index. The verifier checks
that file path, mode and Git blob ID entries reconstruct the audited repository
tree pinned in policy. It also checks the package verification code against
the inventory's per-file SHA-1 values and checks that the source package
contains each inventory entry. The tree check authenticates the declared Git
object identities against policy. A reviewer uses the upstream checkout to
verify the raw file checksums themselves. Evidence keys describe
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

For every verified profile, the
`licenses` and `obligations` JSON records each contain the profile `scope`
and `components` keyed by every SPDX package and file ID. A license finding
has the SPDX `conclusion` and a nonempty `grants` list of indexed `grant_`
evidence roles naming the original license text. An obligations finding
contains a `status` of `satisfied` or `not-applicable`, a `reason`, and
an `evidence` array of indexed `proof_` roles. A satisfied finding requires
at least one fulfillment artifact.

A `distribution` profile additionally needs an `artifacts` JSON manifest.
Its `scope` matches the profile review and its nonempty `artifacts` array
lists each shipped artifact's distinct `name`, exact `architecture`,
positive byte `size`, lowercase `sha256`, package `spdx_id`, and
`delivery` object.

When the profile policy nominates a historical build producer through
`artifact_source`, the manifest must carry the identical `artifact_source`
object with its `repository`, `commit`, and Git `tree`. The artifact
manifest's review-bound SHA-256 covers that pin. It describes the build
producer independently of the repository's default source inventory. For profiles
with `artifact_source_inventory` enabled, the index also binds the producer's
source inventory. Integrity checks its commit and tree, and source replay
regenerates its file list from the nominated Git commit.

- `delivery.kind` of `indexed` uses `delivery.path` relative to the index
  directory. A separate `shipped_` evidence reference names that exact file.
- `delivery.kind` of `staged` uses `delivery.path` relative to a clean staging
  directory. Set `delivery.origin` to either a public HTTPS URL without
  credentials, query or fragment, or an object with `bundle_sha256` and
  `member` for a private handoff bundle. `bundle_sha256` records the
  nonzero lowercase SHA-256 of the complete bundle. `member` is the
  normalized relative POSIX path within the bundle.
- The separate `retrieval` evidence JSON contains the
  same `scope`, the staged `artifacts` keyed by path with exact `name`,
  `sha256`, `size` and `origin`, and a `verification` string documenting
  how the upstream release or private bundle and digest were authenticated.
  Retain its supporting evidence in the indexed review.
- For private origins, add a separate `bundle_receipt` evidence JSON with
  the profile `scope` and `bundles` keyed by each exact outer digest. Each
  bundle entry has `provenance` explaining acquisition and verification and
  `members` keyed by every private origin's exact member path, each with
  the member's `sha256` and byte `size`. Verify the original outer bundle
  digest before extraction during handoff. The release verifier checks the
  receipt against the indexed delivery plan and independently hashes the
  actual staged member. The private bundle itself can stay in its existing
  handoff channel.

For staging, use `python3 dev/first-light-83/verify.py stage-plan` to produce
the checked path-to-record JSON map. Stage the exact bytes from an owner-approved
source through an existing delivery mechanism, then run `python3 dev/first-light-83/verify.py readiness --artifact-dir PATH`.
The verifier checks each staged file's size and digest. A supplied staging
directory must contain exactly the planned files and their parent directories,
with no symlinks or other file types. An empty plan permits an absent or
empty staging directory. Integrity can run without external artifacts. Readiness is blocked while staged bytes
are missing. The verifier performs no network retrieval.

### Stage the MIO wheel for a protected-main run

The manual **First Light delivery staging** workflow reproduces today's only
staged file from the public, immutable MIO source with the pinned Nexus
builder and hash-locked build backend. It checks the rebuilt directory
against the complete reviewed inventory, including byte length and SHA-256.
The indexed receipt retains the separately verified private bundle's original
provenance. The workflow never retrieves that bundle. An expanded or changed
staging plan requires an updated producer before using this route.

Dispatch `first-light-stage.yml` on protected `main` with the merged audit
PR number (`review_pr`) and the reviewed merge SHA (`audit_commit`). Default
dispatches and PR checks only rebuild and verify the wheel. Keep the
`FIRST_LIGHT_PUBLICATION_COMMIT` repository variable unset during hosted
validation. After the reviewed merge, dispatch with `publish=false` and
confirm the exact protected-main review check and the rebuild passed, the
publish step skipped, and the run has no artifacts. Dispatch the blocking
audit on the same reviewed commit with this dry run's ID and an unrelated
artifact ID. Verify the selection is refused before download. Test a rerun
of the dry run and verify the audit rejects the resulting run attempt.

Publication requires separate owner authorization for the exact current
protected-main SHA via `FIRST_LIGHT_PUBLICATION_COMMIT`, plus an explicit
`publish=true` on a fresh dispatch. Its summary records the immutable
`artifact_id`, producing `artifact_run`, and commit. Use both IDs with
the same PR and SHA in `first-light-audit.yml` before the 30-day expiry.
The release check verifies that the original attempt completed successfully
and the publish step succeeded before it checks artifact identity and expiry.
Run IDs with a later attempt are rejected because artifact metadata does not
identify the attempt that created them. Use a fresh dispatch for retries.
The existing local private handoff remains available. Release readiness
verifies the downloaded bytes again and retains all substantive blockers.

For a local rehearsal with Python 3 and venv, run
`bash dev/first-light-83/rebuild-staged-mio.sh NEXUS_CHECKOUT NEW_DIRECTORY`
with the Nexus checkout at `00739e750ca5746864042a5f9cfdc8d7170f9482`.
It archives the pinned builder source and uses a temporary build directory.
Use a Python linked to classic zlib, as in the Ubuntu 24.04 runner:
zlib-ng compression can change the wheel digest.

The distribution SBOM's `documentDescribes` must contain exactly the
artifact package IDs. Each root package `name` and `SHA256` checksum match
the delivery manifest. Every SPDX package and file must be reachable from
these roots through containment or dependency relationships.

The review's `checks` has `license_review` and `obligations` set to `passed`.
Its `coverage` records findings for `runtime`, `development`, `build`,
`optional`, `os`, `oci`, `native`, `rules`, and `data`. Each finding
includes a `status` of `audited` or `not-applicable` and a `reason`.
Record the evidence supporting each finding, including the justification for
every inapplicable category. Only a policy profile marked `out-of-scope` can
be `excluded`, with an `exclusion` artifact and the review check
`distribution_excluded` set to true.

A final candidate decision (`adopted`, `rejected`, or `unnecessary`)
requires a `design` artifact and a `design` check set to `passed`. An
`adopted` candidate also requires distinct `implementation` and `regression`
artifacts. Its `implementation` check maps active implementing repositories
to their audited commits. Its `regression` check must be `passed`, and the
regression artifact must be JSON with the candidate `scope`, the exact same
`commits` map, and a nonempty `suites` array covering every implementing
repository. Each suite records its `repository`, `suite` name, exact
`command`, integer `passed`, `failed`, and `skipped` counts, and
`skip_reason` text when there are skips (`null` otherwise). Each suite
must report at least one pass and zero failures. Count errors as failures.

The verifier checks structural closure assertions and the bytes it reads.
A reviewer name, an attested check, or a digest identifies evidence and
does not confer merge or release authority. Obtain authorization through the
repository's trusted review and release process for the exact audited commit,
policy, index and artifacts. Reviewers authenticate upstream provenance,
assess SBOM completeness and source license terms, and confirm that regression
results cover the exact implementation and delivery profiles.

The included SPDX identifier and exception names come from the SPDX
License List v3.26.0 at commit `8a04f0303d95c4f932210b118588c662665bd383`.
The file retains only identifier values and the list version.
[SPDX source list](https://github.com/spdx/license-list-data/tree/8a04f0303d95c4f932210b118588c662665bd383/json)
