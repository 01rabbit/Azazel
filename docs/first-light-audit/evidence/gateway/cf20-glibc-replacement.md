---
nav_exclude: true
---

# Compatible glibc replacement exercise for the nominated Edge executable

The original signed Edge executable passed its one-shot health check with both the original Debian glibc and a compatible locally modified copy. Each run produced the same `azazel-edge-core/health/v1` JSON with status `healthy`. The test changed exactly one byte in the glibc version banner at file offset 1,745,196. It executed the resulting library as an ELF to observe the modified banner. It then executed the unchanged Edge with the Debian loader, observed the modified glibc initialization in the loader trace and verified that the interpreter, libc and libgcc all resolved to the privately extracted Debian packages. [Nominated delivery](cf20-wifi-nomination.json) · [Native linkage](cf20-edge-native-linkage.json) · [Original terms](cf20-edge-native-terms.md)

| Input or output | SHA-256 |
| --- | --- |
| Nominated Edge executable | `f43c861ab6a226f8277cbb5142ab5d6a4d4eaf78ba35e57dba51257c2fd0d833` |
| Nominated Debian `libc.so.6` | `cc7377e8816cefadbb4ee083f5387f67a4a883d90bc273160842a6ac075af662` |
| Modified `libc.so.6` | `f97bb53d7bf67ac3208431277af1dbaf59861ac97bbcec325f30167fef5d358b` |
| Debian loader, unchanged | `8642358c60bdf4579911381070c69cc7b1a447809b73d483ce799c4421609d21` |
| Debian `libgcc_s.so.1`, unchanged | `30c61ab012a4241bed033725a09b61f5fdd3bb7df95ee852d0b096520524c7af` |

The exercise uses an unprivileged temporary directory, extracts the two signed-index Debian package bytes with `dpkg-deb -x`, and runs the loader with an explicit private library path and disabled loader cache. It runs without installing packages or starting a service. Before loading any test executable, a per-child seccomp rule denies both socket creation syscalls. A control program attempting to open a socket receives `EPERM`.

## Installed path and remaining terms

The selected Nexus runbook places the signed Edge package, its manifest and detached signature under `/opt/azazel/edge-core` as root-owned files. The gateway units execute `/opt/azazel/edge-core/bin/azazel-edge-core` directly. Their systemd hardening controls service activity and includes read-only system paths for the service. The packaged ELF invokes the Debian system interpreter at `/lib64/ld-linux-x86-64.so.2` and has no RPATH or RUNPATH. The package pin and installed component checks cover the Edge artifact and manifest components. The checked gateway prerequisite helper checks Debian package state and expected executable paths. The installed-package observation reports package rows rather than file hashes. The integration script validates host prerequisites and provisions integration state, while Debian system packages are provisioned through the offline media path. [Gateway runbook](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/gateway-transit.md) · [Gateway unit](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/packaging/systemd/azazel-edge-gateway.service) · [Edge package checks](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/src/azazel_nexus/edge_package.py) · [Debian prerequisites and installation](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/debian-live-install.md)

The isolated loader exercise establishes compatibility for the sampled modified library and one-shot Edge program. It leaves the installed unit and commissioned gateway path untested. The profile review still needs documented release terms and notices, including applicable LGPL-2.1 Section 6 conditions, verification that the intended recipient can use a compatible modified library through the supported installation, authorized access to corresponding source and notices, and independent acceptance tied to the exact source and artifacts. The [Mac receipt](cf20-owner-mac-receipt.json) establishes owner access to the exact source and notice set delivered in that ZIP.

## Reproduce

Use x86-64 Linux with Python 3.11 or newer, the Debian `dpkg-deb` extraction tool, and `libseccomp.so.2`. Point `CF20_FILES` to the retained nominated files directory. The replay checks the outer and package digests before exercising copied bytes.

```sh
python3 -B dev/first-light-83/replay_cf20_glibc.py "$CF20_FILES" | cmp - docs/first-light-audit/evidence/gateway/cf20-glibc-replacement.json
```
