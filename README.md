# Azazel

![Azazel System Banner](https://raw.githubusercontent.com/01rabbit/Azazel/69bfce20433ce4695f9b7490c08e5ffa7883ab15/docs/assets/images/azazel-banner.png)

Azazel is a cyber defense doctrine and tool family built around one principle: do not merely block the attacker; bind them, slow them, observe them, and buy time.

It applies delaying action to cyberspace through detection, deterministic decision loops, controlled friction, selective redirection, bounded deception environments, and evidence-backed observation.

## Development Status

| Project | Release or CI | Recent activity |
| --- | --- | --- |
| [Azazel-Edge](https://github.com/01rabbit/Azazel-Edge) | [![Azazel-Edge release](https://img.shields.io/github/v/release/01rabbit/Azazel-Edge?display_name=tag&label=release&color=00c2d7)](https://github.com/01rabbit/Azazel-Edge/releases) | [![Azazel-Edge release date](https://img.shields.io/github/release-date/01rabbit/Azazel-Edge?label=release%20date)](https://github.com/01rabbit/Azazel-Edge/releases) |
| [Azazel-Gadget](https://github.com/01rabbit/Azazel-Gadget) | [![Azazel-Gadget release](https://img.shields.io/github/v/release/01rabbit/Azazel-Gadget?display_name=tag&label=release&color=00c2d7)](https://github.com/01rabbit/Azazel-Gadget/releases) | [![Azazel-Gadget release date](https://img.shields.io/github/release-date/01rabbit/Azazel-Gadget?label=release%20date)](https://github.com/01rabbit/Azazel-Gadget/releases) |
| [Azazel-Boot](https://github.com/01rabbit/Azazel-Boot) | — | [![Azazel-Boot last commit](https://img.shields.io/github/last-commit/01rabbit/Azazel-Boot?label=last%20commit)](https://github.com/01rabbit/Azazel-Boot/commits/main) |
| [Azazel-Knowledge](https://github.com/01rabbit/Azazel-Knowledge) | [![Azazel-Knowledge CI](https://img.shields.io/github/actions/workflow/status/01rabbit/Azazel-Knowledge/test.yml?label=CI)](https://github.com/01rabbit/Azazel-Knowledge/actions) | [![Azazel-Knowledge last commit](https://img.shields.io/github/last-commit/01rabbit/Azazel-Knowledge?label=last%20commit)](https://github.com/01rabbit/Azazel-Knowledge/commits/main) |
| [Azazel-Fabric](https://github.com/01rabbit/Azazel-Fabric) | [![Azazel-Fabric release](https://img.shields.io/github/v/release/01rabbit/Azazel-Fabric?display_name=tag&label=release&color=00c2d7)](https://github.com/01rabbit/Azazel-Fabric/releases) | [![Azazel-Fabric release date](https://img.shields.io/github/release-date/01rabbit/Azazel-Fabric?label=release%20date)](https://github.com/01rabbit/Azazel-Fabric/releases) |
| [Azazel-Deception](https://github.com/01rabbit/Azazel-Deception) | [![Azazel-Deception CI](https://img.shields.io/github/actions/workflow/status/01rabbit/Azazel-Deception/ci.yml?label=CI)](https://github.com/01rabbit/Azazel-Deception/actions) | [![Azazel-Deception last commit](https://img.shields.io/github/last-commit/01rabbit/Azazel-Deception?label=last%20commit)](https://github.com/01rabbit/Azazel-Deception/commits/main) |
| [Azazel-Nexus](https://github.com/01rabbit/Azazel-Nexus) | [![Azazel-Nexus CI](https://img.shields.io/github/actions/workflow/status/01rabbit/Azazel-Nexus/ci.yml?branch=main&label=CI)](https://github.com/01rabbit/Azazel-Nexus/actions/workflows/ci.yml) | [![Azazel-Nexus last commit](https://img.shields.io/github/last-commit/01rabbit/Azazel-Nexus?label=last%20commit)](https://github.com/01rabbit/Azazel-Nexus/commits/main) |
| [Azazel-MIO](https://github.com/01rabbit/Azazel-MIO) | — | [![Azazel-MIO last commit](https://img.shields.io/github/last-commit/01rabbit/Azazel-MIO?label=last%20commit)](https://github.com/01rabbit/Azazel-MIO/commits/main) |

**Nexus First Light.** The current milestone follows an observation from Edge intake through explanation, operator status, the UI and the audit trail on an 8 GiB Debian pilot. Hardware acceptance remains open. [First Light tracking issue](https://github.com/01rabbit/Azazel-Nexus/issues/478)

## Core Idea: Delaying Action in Cyberspace

In military tactics, delaying action is not passive retreat. It is an intentional operation to shape enemy movement, reduce enemy tempo, and preserve defender initiative.

Azazel translates this into network defense: detect hostile behavior, decide locally, delay attacker progress, redirect or channel when policy allows, and maintain visibility long enough for effective response.

See also: [Delaying Action](docs/philosophy/delaying-action.md) | [Go no Sen](docs/philosophy/go-no-sen.md)

**Temporal Advantage:** slow the adversary, accelerate the defender, preserve the mission. The goal is measured defensive benefit under safety and legitimate-service constraints; immediate containment is preferred where it is better. See the [development handoff](docs/roadmaps/third-party-development-handoff.md) for the design and evidence rules.

## Why "Scapegoat Gateway"

Azazel can absorb hostile interaction, draw attacker attention away from valuable assets, and redirect suspicious behavior into controlled decoys or coherent deception environments.

The objective is not retaliation. The objective is control, observability, and time for defenders.

See also: [Cyber Scapegoat Gateway](docs/philosophy/cyber-scapegoat-gateway.md)

## Design Principles

- Local-first and offline-capable operation
- Deterministic decisions before AI assistance
- Gradual response instead of binary allow/block
- Deception and delay with bounded impact on legitimate users
- Hardware-aware but portable deployment
- Auditable defensive actions and mode transitions
- Explicit authority separation among decision, contract, knowledge, and deception execution planes

See also: [Deterministic Defense](docs/concepts/deterministic-defense.md) | [Offline Edge Defense](docs/concepts/offline-edge-defense.md)

## Tool Family

| Project | Designation | Codename | Former Name | Role | Target |
|---|---|---|---|---|---|
| [Azazel-Edge Gateway](https://github.com/01rabbit/Azazel-Edge) | AZ-01 | `SENTINEL` | Azazel-Pi | Field-oriented edge SOC/NOC and scapegoat gateway; final deterministic engagement authority | Raspberry Pi 5 / edge networks (design target; HIL pending) |
| [Azazel-Gadget Shield](https://github.com/01rabbit/Azazel-Gadget) | AZ-02 | `TACMOD` | Azazel-Zero | Portable tactical defense on untrusted Wi-Fi; fixed Engage-lite profiles only | Raspberry Pi Zero 2 W / personal use |
| [Azazel-Boot Responder](https://github.com/01rabbit/Azazel-Boot) | AZ-03 | — | Azazel-USB (old alias; not the same meaning as current Boot) | Guidance for user-prepared Debian Live persistence and the existing Nexus tools installer; no Boot-owned OS image or media writer | Separate-PC boot verification remains unverified |
| [Azazel-Knowledge Advisor](https://github.com/01rabbit/Azazel-Knowledge) | AZ-04 | `GRIMOIRE` | Azazel-CTI | Advisory-only tactical CTI / Behavioral CTI node; never commands | Raspberry Pi 4 / on-premises (design target; deployment evidence pending) |
| [Azazel-Fabric Contract](https://github.com/01rabbit/Azazel-Fabric) | AZ-05 | `COVENANT` | Azazel-Common | Shared contracts library — the series' common language, never a decision core | Cross-repository |
| [Azazel-Deception Host](https://github.com/01rabbit/Azazel-Deception) | AZ-06 | `THEATRE` | — | Container-first Engagement Environment Plane; materializes, transitions, records, and resets Edge-approved deception environments | Pi 5 / ARM64 / AMD64 / x86 are design targets; support/HIL unverified |
| [Azazel-Nexus Gateway](https://github.com/01rabbit/Azazel-Nexus) | AZ-07 | `DOMINION` | — | Integrated SOC/NOC field node for cyber operational sustainment. Nexus observes and explains incidents and presents network health to operators. Edge owns security decisions and enforcement. | Rugged x86_64 / Debian 13 (hardware support unverified) |
| [Azazel-MIO](https://github.com/01rabbit/Azazel-MIO) | — | — | — | Mission Intelligence Operator (M.I.O.), the shared Python core for assessment, explanation, and advice | Product-specific adapters own integration and execution |
| Azazel (this repository) | — | — | — | Doctrine, architecture, naming, and product-family entry point | Cross-repository |

Edge, Gadget, and Nexus are defensive deployment classes. Boot is not a deployment class: it provides user-assistance guidance for user-prepared Debian Live persistence and the existing Nexus tools installer, and builds no OS image or media. Deception is the attacker-facing engagement-environment execution class. Fabric and Knowledge are support classes; MIO supplies shared advisory computation and is not another deployment class or decision authority. No AZ designation or separate formal Role suffix is assigned to MIO by this table.

The responsibility rule is:

> Engage expresses intent. Knowledge advises. Fabric describes. Edge decides and enforces. Deception Host materializes, transitions, records, and resets.

MIO's intended role is to organize hypotheses, limitations, explanations, and next safe checks from information supplied by product adapters. Any MIO output remains advisory; it does not authorize an Edge action or a Deception transition. A shared library or a passing isolated test does not establish that every product integration is complete.

Legacy alias mapping: `Azazel-Pi -> Azazel-Edge (formerly)`, `Azazel-Zero -> Azazel-Gadget (formerly)`, `Azazel-USB -> old alias only; not the same meaning as current Azazel-Boot`, `Azazel-CTI -> Azazel-Knowledge (formerly, working name)`, `Azazel-Common -> Azazel-Fabric (formerly)`.

Naming rule summary: formal names use `Azazel-<Form> <Role>`. `Azazel-Deception Host` / AZ-06 / `THEATRE` were ratified on 2026-08-13 after creation of the implementation repository.

## Which Repository Should I Read?

- Start here for doctrine, terminology, naming, responsibility boundaries, and architecture framing.
- Read [Azazel-Edge](https://github.com/01rabbit/Azazel-Edge) for edge SOC/NOC gateway implementation and deterministic engagement authority.
- Read [Azazel-Gadget](https://github.com/01rabbit/Azazel-Gadget) for portable personal tactical defense.
- Read [Azazel-Boot](https://github.com/01rabbit/Azazel-Boot) for guidance on user-prepared Debian Live persistence, use of the existing Nexus tools installer, and separate-PC boot verification. Boot does not build or write the OS image or media.
- Read [Azazel-Knowledge](https://github.com/01rabbit/Azazel-Knowledge) for advisory-only Tactical/Behavioral CTI.
- Read [Azazel-Fabric](https://github.com/01rabbit/Azazel-Fabric) for shared series contracts and interoperability.
- Read [Azazel-Deception](https://github.com/01rabbit/Azazel-Deception) for the container-first deception-environment runtime, reference packages, host capability model, lifecycle, evidence, and reset implementation.
- Read [Azazel-Nexus](https://github.com/01rabbit/Azazel-Nexus) for the integrated field-node control plane, commissioning, local-first runtime, and HIL boundary.
- Read [Azazel-MIO](https://github.com/01rabbit/Azazel-MIO) for the shared advisory core, its assessment and reasoning interfaces, and product-adapter boundaries.

## AZ-06: Engagement Environment Plane

Azazel-Deception Host is not a second arbiter and not a generic autonomous honeypot controller. It receives an approved package/decision boundary, validates local capabilities, materializes the environment through a runtime adapter, records interaction evidence, and performs deterministic termination/reset.

Initial bootstrap scope:

- OCI container baseline
- ARM64 and AMD64
- Docker Compose reference adapter
- static Linux reference package
- host capability discovery
- fail-closed package validation
- non-executing deterministic placement plan
- live activation disabled until Fabric and Edge integration gates are complete

Detailed design: [AZ-06 Container-First Architecture](docs/concepts/azazel-deception-host-container-first.md).

## Documentation Map

- [Series Status Audit](docs/series-status-audit.md) — implementation and hardware-evidence boundary
- [AZ-03 Boot status](docs/products/azazel-boot.md) — current user-prepared Debian Live and Nexus installer guidance scope; separate-PC boot verification remains unverified
- [AZ-06 Deception status](docs/products/azazel-deception.md) — package/runtime and isolation-evidence boundary
- [AZ-07 Nexus status](docs/products/azazel-nexus.md) — integrated-node software and hardware-evidence boundary
- [Philosophy](docs/philosophy/README.md)
- [Concepts](docs/concepts/system-overview.md)
- [AZ-06 Container-First Architecture](docs/concepts/azazel-deception-host-container-first.md)
- [Products](docs/products/README.md)
- [Product Map](docs/products/product-map.md)
- [Nexus and Boot Cross-Repository Development Plan](docs/roadmaps/nexus-boot-program-plan.md)
- [Nexus and Boot R0 Product and Compatibility Baseline](docs/roadmaps/nexus-boot-r0-baseline.md)
- [Third-Party Development Handoff](docs/roadmaps/third-party-development-handoff.md)
- [Naming and Terminology](docs/specs/naming.md)
- [Existing Architecture Docs](docs/architecture/overview.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## Conference / Arsenal Visitor Path

- Arsenal booth, conference profile, or social link
- [Azazel System overview site](https://01rabbit.github.io/Azazel/)
- Doctrine and product selection from this repository
- Implementation deep dive in the product repository matching the deployment role

## Repository Map

- `01rabbit/Azazel`: doctrine, philosophy, naming, and shared architecture
- `01rabbit/Azazel-Edge`: field-deployable edge SOC/NOC gateway and deterministic decision authority
- `01rabbit/Azazel-Gadget`: portable personal tactical defense implementation
- `01rabbit/Azazel-Boot`: AZ-03 guidance for user-prepared Debian Live persistence and the Nexus tools installer
- `01rabbit/Azazel-Knowledge`: advisory-only on-premises Tactical/Behavioral CTI node, AZ-04
- `01rabbit/Azazel-Fabric`: shared contracts and interoperability foundation, AZ-05
- `01rabbit/Azazel-Deception`: container-first Engagement Environment Plane, AZ-06
- `01rabbit/Azazel-Nexus`: integrated field-node control plane and local-first runtime, AZ-07
- `01rabbit/Azazel-MIO`: shared bounded advisory assessment, reasoning, explanation, and evaluation

## License Matrix

- `01rabbit/Azazel`: Apache-2.0
- `01rabbit/Azazel-Edge`: MIT
- `01rabbit/Azazel-Gadget`: MIT
- `01rabbit/Azazel-Knowledge`: MIT
- `01rabbit/Azazel-Fabric`: MIT
- `01rabbit/Azazel-Deception`: MIT
- `01rabbit/Azazel-MIO`: MIT
