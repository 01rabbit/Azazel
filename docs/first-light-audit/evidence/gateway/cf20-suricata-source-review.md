---
nav_exclude: true
---

# CF-20 Suricata packaged rules and configuration

The exact Suricata `1:7.0.10-1+deb13u4` amd64 package read directly from each retained CF-20 recipient volume had SHA-256 `25917d6784aa5c4150361c96b108b2b71ecf714bd14a908d98df45554e8acad6`. The replay checked the exact source archives against the two pinned recipient manifests, then compared payload bytes with source bytes. It applied the Debian patch series in order with changes limited to the rule files and YAML template under review. It rendered the template with the ten observed package configuration substitutions and compared the output byte for byte. [Internal handoff](cf20-debian-internal-handoff.md) · [Rule and YAML hashes](suricata-assets.sha256)

| Installed payload | Source comparison per volume |
| --- | --- |
| 22 regular files under `etc/suricata/rules/` | All match the versioned source. Twenty match the original archive directly. `dnp3-events.rules` and `http2-events.rules` match after replaying the Debian patches. |
| `etc/suricata/suricata.yaml` | Matches the original `suricata.yaml.in` after the Debian patch series and substitutions for the version, directories and build configuration values. The substitution map was recovered from the packaged configuration. |
| `etc/suricata/classification.config` and `etc/suricata/reference.config` | Match the original archive's respective `etc/` members directly. Their hashes are `54c5b94ba7cb7e1371c1c967dd8c3b95960938eaed6cecb8788195c19622cbd6` and `43117fc342eebf1dc4942541b19f2a3a37cf22a3c0e4d0b48e4dbc6d40b81610`. |
| `etc/suricata/threshold.config` | Matches the original archive's root `threshold.config` directly, SHA-256 `656416e74a95b83c647fc4e65447b858113494e05c40cd2f141625e3ebdb25a6`. |

| Retained source input | SHA-256 |
| --- | --- |
| `suricata_7.0.10-1+deb13u4.dsc` | `37f8810e4b1c27dcdf00f3d2a26d87efb83707013b5ad953c8f8af6aa18443e9` |
| `suricata_7.0.10.orig.tar.xz` | `8956f7de394652b7cb7ede4a1715b0c46798ac825d11f08a5785b07dae7a945a` |
| `suricata_7.0.10-1+deb13u4.debian.tar.xz` | `1f04522e19ac2897962978ee148b0bb49e68297a049e93d53201493dfed1929c` |

Both binaries' packaged copyright files match the retained detached notice and the source archive's `debian/copyright`, SHA-256 `eeeb725ad6b8462e4f026eed00655698aabddbb34e6dace154c3b8dddf44b767`. The default `Files: *` stanza names the Open Information Security Foundation and labels the terms `GPL-2`. The 26 source paths above fall under that default. The `debian/*` stanza separately lists the packaging contributors and uses the same label. The original archive's `LICENSE` and `COPYING` are identical GNU General Public License version 2 texts, SHA-256 `8177f97513213526df2cf6184d8ff986c675afb514d4e68a404010521b880643`. [Debian copyright](suricata-debian-copyright.txt)

The standalone `GPL-2` stanza uses the words “GNU Library General Public License” in its opening paragraph. Its label and explicit reference to `/usr/share/common-licenses/GPL-2` point to GNU GPL version 2, consistent with the upstream license files. The retained common-license file has SHA-256 `edaef632cbb643e4e7a221717a6c441a4c1a7c918e6e4d56debc3d8739b233f6` and carries the GPL v2 terms with different FSF contact details and changes to the example at the end. Preserve the original notice and exact upstream license files, and resolve the wording discrepancy before using the Debian notice as a definitive statement of terms.

This comparison covers the rules and configuration already present in the binary package. Review of the compiled Suricata payload and its incorporated dependencies, downstream generated policies and separately fetched rules remains open. The authorized source conveyance terms and evidence of recipient access also remain open.
