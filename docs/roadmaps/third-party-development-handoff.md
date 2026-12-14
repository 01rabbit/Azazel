---
title: Third-Party Development Handoff
nav_exclude: true
---

# Azazel Series: Third-Party Development Handoff

Status: active development handoff baseline  
Last updated: 2026-12-06
Audience: an external engineering team taking responsibility for one or more Azazel repositories.

This is the entry point for continuing the series without relying on private
context. It states the current product intent, authority boundaries, active
work ownership, and rules for extending the system without reviving retired
designs.

## 1. Read in this order

1. This handoff, then the [series naming specification](../specs/naming.md).
2. The [Nexus and Boot program plan](nexus-boot-program-plan.md) for the full
   cross-repository architecture, safety gates, and release evidence.
3. The [R0 product and compatibility baseline](nexus-boot-r0-baseline.md) for
   current targets, known version facts, and open R0 work.
4. The receiving repository's README, security policy, contribution rules,
   architecture/design documents, and tests.
5. The linked active Issue, its explicit acceptance criteria, and its current
   dependencies.

Do not treat an old closed issue, a historical changelog entry, an archived
roadmap, or a demonstration artifact as current product authority.

## 2. Permanent design decisions

| Decision | Required interpretation |
|---|---|
| Deterministic-first | Azazel-Edge-derived deterministic arbitration is the only decision and enforcement authority. |
| Advisory planes | M.I.O., Knowledge, local/remote models, and user interfaces provide bounded advice, explanations, or presentation; they cannot execute an action. |
| Deception plane | Deception materializes only an approved bounded environment; it does not select, authorize, or extend an engagement. |
| Fabric | Fabric owns reusable descriptive contracts and fixtures, never a decision core or deployment authority. |
| Standalone operation | Nexus remains useful in Core without external Knowledge, Deception, remote cognition, or cloud connectivity. Boot is a helper-tool scaffold, not a Core runtime. |
| Capability gating | Effective capability is the intersection of resource, topology, verified assets, trust, and health. RAM alone never enables capture, enforcement, or deception. |
| Commissioning | Interface roles are based on inventory plus explicit operator confirmation. Never infer internal/external roles from names, link state, or a default route alone. |
| Failure behavior | Optional-component failure degrades `FULL -> LITE -> CORE`; it never grants a new authority or blocks the deterministic control path. |
| Evidence claims | Command success is not proof of network or tactical effect. Facts, inferences, and unknowns remain distinct. |

## Temporal Advantage Doctrine (2026-12-04)

**Slow the adversary. Accelerate the defender. Preserve the mission.**
The objective is measured defensive advantage, not a larger feature inventory.
The owner-directed issue contracts are [Azazel #62](https://github.com/01rabbit/Azazel/issues/62) and [#67](https://github.com/01rabbit/Azazel/issues/67). Prefer immediate containment where it is safer or more effective; never force delay or deception. Safety, legitimate-service continuity, bounded authority, audit, recovery and resource limits are hard gates, not trade-offs for additional dwell time.

Every proposed change must name its contribution to adversary progress suppression, correct defender response time, legitimate-service continuity, or indispensable safety/reliability, and its falsifiable acceptance evidence. Defer unrelated features; choose the simpler design when it wins. A useful AI answer is not proof of faster correct operator response.

Nexus's standalone target is Edge + M.I.O. (including admitted on-premises AI) + Knowledge Lite + Deception Lite. External full nodes are optional extensions, not prerequisites. Edge alone decides and enforces; M.I.O./Knowledge advise operators only in Nexus; Deception materializes only bounded Edge-approved environments. Model failure never transfers authority or stops basic defense. This is a target, not an implemented or verified claim.

Reuse the comparison contract in #67 (including Edge #393); do not invent a parallel metric framework. Measure time to simulated protected-objective arrival and independently scored correct response completion from the same origin; report their difference only where both are observed, distinguish prevention, censoring, failures and missing data. Compare immediate containment, fixed delay, simpler equivalent defenses and delivered integrated capabilities under matching workloads, with preregistered margins, legitimate-service and resource gates, component ablations and honest negative results. Human response claims require independent operator evidence.

## Isolated research and development delivery (2026-12-06)

The owner reports that First Light was executed as planned. This is an
execution report, not formal acceptance, measured HIL evidence, or closure of
the pinned-candidate audit. [Nexus #478](https://github.com/01rabbit/Azazel-Nexus/issues/478)
and [Azazel #83](https://github.com/01rabbit/Azazel/issues/83) retain their
original evidence and acceptance requirements.

Independent research development may proceed without changing the First Light
candidate, deployed environment, signed records, procedures, configuration,
pins, or gate criteria. The executable work register is
[Azazel #67](https://github.com/01rabbit/Azazel/issues/67); the doctrine owner is
[#62](https://github.com/01rabbit/Azazel/issues/62). Use the following priority
order to select the next eligible bounded slice, not to bypass dependencies.

| Priority / owner | Next deliverable | Boundary and prerequisite |
|---|---|---|
| P0 [Edge #393](https://github.com/01rabbit/Azazel-Edge/issues/393) | Offline benefit evidence and negative controls; first [PR #631](https://github.com/01rabbit/Azazel-Edge/pull/631) | Review and CI before adoption; no efficacy or HIL claim |
| P0 [Edge #400](https://github.com/01rabbit/Azazel-Edge/issues/400) | Map safety invariants to existing scope, lease, readback, recovery and cumulative-impact tests | Reuse existing mechanism; no new live authority |
| P1 [Edge #396](https://github.com/01rabbit/Azazel-Edge/issues/396) | Design and bounded offline comparison of existing eligible response alternatives | Preserve [Edge #408](https://github.com/01rabbit/Azazel-Edge/issues/408) research gates; no live control-path replacement |
| P1 [Nexus #190](https://github.com/01rabbit/Azazel-Nexus/issues/190) | Minimal Mission Thread mapping, intent assurance and component ADR proposals | Respect Nexus AGENTS and accepted ADRs; no new runtime before individual design approvals and prerequisites |
| P1 [M.I.O. #58](https://github.com/01rabbit/Azazel-MIO/issues/58), [Knowledge #66](https://github.com/01rabbit/Azazel-Knowledge/issues/66) | Offline advisory-quality, abstention, provenance and operator-effect evaluation | No product pin changes or decision authority; no independent human benefit claim without human evidence |
| P2 [Deception #30](https://github.com/01rabbit/Azazel-Deception/issues/30), [Fabric #23](https://github.com/01rabbit/Azazel-Fabric/issues/23), [Gadget #18](https://github.com/01rabbit/Azazel-Gadget/issues/18) | Minimal isolated-environment evaluation design, existing contract review, constrained local-defense evaluation | Existing approvals, compatibility and isolation gates; no live expansion |
| Hardware [Nexus #478](https://github.com/01rabbit/Azazel-Nexus/issues/478), [#513](https://github.com/01rabbit/Azazel-Nexus/issues/513), [#190](https://github.com/01rabbit/Azazel-Nexus/issues/190), [#4](https://github.com/01rabbit/Azazel-Nexus/issues/4) | Formal First Light acceptance, First Defense, component and integrated benefit validation | Preserve the hardware sequence, actual evidence and operator authorization |

Mission assurance is the objective; temporal advantage is an operational effect,
not a requirement to delay every threat. Distinguish performance of a mechanism
from measured effectiveness for a protected mission. Derive the protected
service and dependency scope from existing commissioning and service objectives.
Use the existing #67 / Edge #393 comparison contract, keep missing observations
distinct from verified non-completion, and include simpler defenses that can
outperform the candidate. Preserve the already registered evaluation corpus and
do not create a second runner.

Use isolated branches and one bounded PR per work slice. Record the base SHA,
owning issue, dependencies, tests and their results, failure/stop conditions,
and the next eligible step. Independent offline implementation and tests may
proceed where local contracts permit; Nexus design work remains design-only
until its own approvals and prerequisites. Do not restore retired components,
admit providers, enable enforcement, or deploy research changes to the pilot.
New dependencies or candidate changes require their normal approval and
candidate-specific license/SBOM/revalidation gates. The plan neither changes
First Light acceptance nor asserts hardware success.

## 3. Product map and ownership

| Repository | Product responsibility | Do not put here |
|---|---|---|
| [Azazel](https://github.com/01rabbit/Azazel) | doctrine, naming, product map, series-level plans, authority rules | product runtime code |
| [Azazel-Edge](https://github.com/01rabbit/Azazel-Edge) | deterministic reference core, evidence/arbiter/audit semantics, bounded M.I.O. cognitive contracts, lightweight concept and Pi validation | generic rugged-PC installer assumptions or a second authority |
| [Azazel-Gadget](https://github.com/01rabbit/Azazel-Gadget) | constrained personal defensive implementation | general series contracts or Nexus deployment policy |
| [Azazel-Knowledge](https://github.com/01rabbit/Azazel-Knowledge) | advisory CTI and signed Knowledge Lite artifacts | commands, enforcement, or authoritative decisions |
| [Azazel-Fabric](https://github.com/01rabbit/Azazel-Fabric) | versioned shared contracts, fixtures, release truth | product policy, privileged execution, topology control |
| [Azazel-Deception](https://github.com/01rabbit/Azazel-Deception) | bounded environment materialization, evidence, reset | engagement choice, routing, final approval |
| [Azazel-Nexus](https://github.com/01rabbit/Azazel-Nexus) | persistent rugged x86_64 integration, commissioning, M.I.O. provider lifecycle, embedded Lite components, recovery, integrated HIL | a replacement decision authority or device-specific Edge defaults |
| [Azazel-Boot](https://github.com/01rabbit/Azazel-Boot) | guidance for user-prepared Debian Live, user-configured persistence, the existing Nexus tools installer, and separate-PC verification; possible future bounded helper | installing/building/writing OS media, managing persistence, duplicating Nexus installer behavior, or creating another authority |

## 4. Edge and Nexus succession rule

Nexus is the successor integration product for validated Edge concepts. Edge is
not obsolete: it remains the reference implementation for deterministic core
behavior and a bounded proving ground for future concepts.

| Work type | Default home |
|---|---|
| Arbiter, evidence semantics, audit meaning, Outcome-as-Evidence, M.I.O. SituationFrame/hypothesis/grounding, no-model fallback | Edge |
| rugged x86_64 commissioning, model/provider operation, local/remote routing, Mission Packs, Knowledge Lite embedding, integrated degraded-mode and HIL | Nexus |
| reusable wire shapes, fixtures, compatibility and release truth | Fabric |
| signed knowledge content and full advisory-node behavior | Knowledge |
| bounded decoy runtime and reset evidence | Deception |

An experiment begins in Edge when it tests a lightweight core concept. It may be
adopted by Nexus only after its contract, authority boundary, failure behavior,
test evidence, and rollback/recovery behavior are explicit. A Nexus capability
is backported to Edge only through a new issue naming the minimal
reference-core value. Do not reopen a closed historical Edge issue as a
shortcut.

The detailed successor rule and the required inheritance ledger are tracked in
[Azazel-Nexus #7](https://github.com/01rabbit/Azazel-Nexus/issues/7).

## 5. Active starting points

### Current Nexus pilot (supersedes historical R0 starting points)

Follow [Nexus AGENTS](https://github.com/01rabbit/Azazel-Nexus/blob/main/AGENTS.md) and the active [#511](https://github.com/01rabbit/Azazel-Nexus/issues/511) gateway correction, then [#478](https://github.com/01rabbit/Azazel-Nexus/issues/478) First Light. [#513](https://github.com/01rabbit/Azazel-Nexus/issues/513) First Defense and [#190](https://github.com/01rabbit/Azazel-Nexus/issues/190) linked-loop design follow; #4, #115 and #93 own validation. Read their current dependencies before starting. Historical R0 entries below are background, not authorization to revive closed or retired work.

### Historical Nexus R0 integration

- [#2](https://github.com/01rabbit/Azazel-Nexus/issues/2): align specification, Fabric source of truth, and product-local provisioning.
- [#3](https://github.com/01rabbit/Azazel-Nexus/issues/3): signed offline M.I.O. Mission Pack lifecycle.
- [#4](https://github.com/01rabbit/Azazel-Nexus/issues/4): rugged x86_64 M.I.O. HIL and degraded-mode validation.
- [#5](https://github.com/01rabbit/Azazel-Nexus/issues/5): runtime profiles, local/remote routing, and deterministic degradation.
- [#6](https://github.com/01rabbit/Azazel-Nexus/issues/6): embedded Knowledge Lite and optional full-node advisory integration.
- [#7](https://github.com/01rabbit/Azazel-Nexus/issues/7): Edge-to-Nexus inheritance ledger and successor rules.

### Edge reference core and proof

- [#400](https://github.com/01rabbit/Azazel-Edge/issues/400): Outcome-as-Evidence proof; no hot-path replacement.
- [#372](https://github.com/01rabbit/Azazel-Edge/issues/372): Pi-class evaluation/replay evidence.
- [#305](https://github.com/01rabbit/Azazel-Edge/issues/305): bounded fact/observation export to Knowledge.
- [#408](https://github.com/01rabbit/Azazel-Edge/issues/408): current execution order and research gates.
- [#325](https://github.com/01rabbit/Azazel-Edge/issues/325) and [#358](https://github.com/01rabbit/Azazel-Edge/issues/358): Edge-controlled AZ-06 integration and security gates.

### R0 cross-repository work

- [Fabric release compatibility](https://github.com/01rabbit/Azazel-Fabric/blob/main/docs/release-compatibility.md): current release truth and observed consumer pins. The R0 truth-reconciliation issue is closed; do not reopen it for new integration work.
- [Knowledge #73](https://github.com/01rabbit/Azazel-Knowledge/issues/73): bounded signed Knowledge Lite artifact.
- [Deception #35](https://github.com/01rabbit/Azazel-Deception/issues/35): assurance truth and bounded Lite profiles.
- [Boot ADR-0012](https://github.com/01rabbit/Azazel-Boot/blob/main/docs/adr/0012-existing-environment-tooling.md): Boot scope and proposal gate for future user-assistance tools.
- [Boot #61](https://github.com/01rabbit/Azazel-Boot/issues/61): current-image persistence guidance against Nexus paths; [Boot #63](https://github.com/01rabbit/Azazel-Boot/issues/63): user-run separate-PC boot and persistence observation. The earlier Boot builder/writer/P1-P2-P3 scope is retired; these issues do not authorize media writes or imply quarantine.

## 6. Delivery rules for an external team

Before implementing, write or update an issue that names:

- the owning repository and the contract owner;
- the authority boundary and what must remain advisory/descriptive;
- exact release/pin or immutable image/asset version;
- resource, topology, verified-asset, trust, and health gates separately;
- standalone/degraded behavior and what is unavailable in each state;
- audit/provenance, rollback, recovery, and failure-injection expectations;
- test evidence required before making an operational claim.

Use released packages and signed assets. Do not copy product source trees into
Nexus or Boot. Do not convert a configuration overlay, package manifest, model
response, M.I.O. recommendation, or capability report into executable
authority.

For a change that affects a protected network, an installation path, a service
unit, enforcement, storage, trust, or recovery procedure, require a reviewed
implementation plan and a safe test environment before rollout.

## Work selection and handoff for humans and coding agents

Before editing, read the current default branch, applicable AGENTS/CONTRIBUTING, accepted ADRs, active issue and its comments, dependencies and overlapping open PRs. Record the base SHA, issue, owner, scoped files, intended outcome, prerequisites, tests, stop conditions and expected evidence in the issue or PR. Claim a distinct work slice; coordinate if another worker already owns overlapping files. Do not treat an issue as blanket permission to bypass an accepted ADR or deploy on hardware. Where contracts disagree, record the conflict and seek the owning decision; do not silently choose a weaker interpretation.

Implement one bounded purpose per branch/PR. Read neighboring tests and preserve compatibility. Run applicable focused and regression tests, compare failures to baseline, and record exact commands, results, skipped/not-run cases, evidence paths and remaining blockers. Report changed files and dependency state, and give a next worker the next actionable step. A draft or green CI is not proof of hardware or efficacy. Never fabricate measurements, skip gates, disclose hardware identifiers, modify protected branch settings, merge without the required approval, or perform physical/production actions without explicit authorization.

## 7. Status language

Use these terms precisely:

- **target contract**: intended behavior; not yet release evidence;
- **implemented**: code and focused tests exist;
- **verified**: declared test/evidence gate has passed;
- **supported**: documented release, security/support posture, and operational
  evidence exist for the declared environment;
- **experimental**: bounded concept/HIL work; not a production claim;
- **retired**: intentionally not inherited; link the successor or rationale.

Never collapse these into a blanket claim that a product, model, environment,
or security property is complete.

## 8. Handoff completion check

An external team should be able to answer “yes” to all of the following before
starting implementation:

- Do we know which repository owns the requested behavior and which owns its
  shared contract?
- Can we identify the only decision/enforcement authority?
- Do we know the active issue rather than an archived or closed predecessor?
- Can the requested feature fail without breaking Core operation?
- Are resource capacity and topology eligibility being evaluated separately?
- Is there a testable rollback/recovery and audit story?
- Are we making only claims supported by current evidence?

If any answer is “no,” update this handoff or the owning issue before writing
product code.
