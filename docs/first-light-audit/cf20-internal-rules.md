# CF-20 Suricata validation for the nominated Wi-Fi package

The offline test passed with Debian Suricata `1:7.0.10-1+deb13u4` amd64 and the exact rule and YAML bytes embedded in the nominated signed Edge Core. Configuration validation loaded 13 rules with zero failures. The benign positive fixture produced exactly one EVE alert, SID 9901102 rev 1, “AZAZEL OPENCANARY HTTP probe”, action `allowed`. The adjacent-port control produced zero EVE alerts.

## Artifact identity and native runtime

The selected Wi-Fi prerequisite volume `gateway-prereqs-debian13-amd64-wifi.tar` has nomination SHA-256 `750609bea877031f05edc7f91bdff6200f5c95bccd248ce26188ad14dcf6b65b`. It contains `repo/pool/main/s/suricata/suricata_7.0.10-1+deb13u4_amd64.deb`, SHA-256 `25917d6784aa5c4150361c96b108b2b71ecf714bd14a908d98df45554e8acad6`.

Inside `nexus-a4f2249-qa-signed-edge.tar.gz`, the embedded Edge archive `edge/azazel-edge-core-0.2.0-x86_64.tar.gz` contains `bin/azazel-edge-core` with SHA-256 `f43c861ab6a226f8277cbb5142ab5d6a4d4eaf78ba35e57dba51257c2fd0d833`. Both source assets from Edge `01bd24e6a64287efe76e2fe10723243efd422e65` occur exactly once as contiguous byte sequences in that executable.

| Runtime input | Source or package path | SHA-256 | Edge binary byte offset |
| --- | --- | --- | --- |
| `suricata.yaml` | `rust/azazel-edge-core/src/gateway-suricata.yaml` | `5f7def8e32cff6568d21952b3dd96e33283133d8474cc9ebb561c47ffebd94ec` | 146611 |
| `azazel-lite.rules` | `security/suricata/azazel-lite.rules` | `46ca4c1bfe6308c891fe753eed1a40256f5a6996c59124131864a983da5ccb76` | 147399 |
| Classification config | Debian `/etc/suricata/classification.config` | `54c5b94ba7cb7e1371c1c967dd8c3b95960938eaed6cecb8788195c19622cbd6` | |
| Reference config | Debian `/etc/suricata/reference.config` | `43117fc342eebf1dc4942541b19f2a3a37cf22a3c0e4d0b48e4dbc6d40b81610` | |
| Threshold config | Debian `/etc/suricata/threshold.config` | `656416e74a95b83c647fc4e65447b858113494e05c40cd2f141625e3ebdb25a6` | |

The signed Edge source writes both embedded assets in `/run/azazel-edge-gateway-source/<epoch>/` and executes `/usr/bin/suricata --af-packet=br0 --init-errors-fatal -c suricata.yaml -S azazel-lite.rules -l .` from that directory. The YAML specifies `HOME_NET` as `172.16.0.0/24`, enables EVE alert and stats output, and names the package classification file. Suricata defaults to the package reference and threshold files when the YAML omits their paths. The native command uses the exclusive rule switch `-S`, so the packaged Debian generic rule files and the generic Debian Suricata YAML are outside this runtime selection. [Exact Edge gateway source](https://github.com/01rabbit/Azazel-Edge/blob/01bd24e6a64287efe76e2fe10723243efd422e65/rust/azazel-edge-core/src/gateway.rs)

## Replay results

Both Ethernet PCAPs contain one checksum-valid synthetic TCP SYN from `172.16.0.20:51000` to `172.16.0.10`. Only the destination port and corresponding TCP checksum differ.

| Fixture | Destination | SHA-256 | EVE alert count |
| --- | --- | --- | --- |
| [syn-18080.pcap](../../dev/first-light-83/cf20-smoke/syn-18080.pcap) | TCP 18080 | `094a43d9315a3c92ec1f06d564638d3b64e685de3c7d2f24aaacec4c301757fb` | 1 |
| [syn-18081.pcap](../../dev/first-light-83/cf20-smoke/syn-18081.pcap) | TCP 18081 | `630789c7e331cbc1f6d67b4a89be735035e701d05c10f56a850acb19b95696bb` | 0 |

The replay ran without networking or package installation on the Debian 13 workspace host. It mapped the exact Debian Suricata executable and dependencies missing from the host into memory, using the host loader and available system libraries. The harness ran `-T -v` and two PCAP replays with `--runmode single` because the embedded AF_PACKET workers mode is unavailable for PCAP files. It used `--set` to resolve the three byte-identical Debian configuration files in the temporary area. The embedded YAML and rule bytes were left intact.

For a commissioned isolated CF-20 run, use an authorized test station and an authorized destination in the captured `172.16.0.0/24` route. One HTTP request to a permitted static listener on TCP 18080 supplies the initial SYN. The corresponding single control connection uses TCP 18081. Read back the epoch-specific assets, classifier files, actual capture process, and the positive SID in EVE. Correlate the alert through the installed Edge/Nexus observation path, incident, explanation, status/UI and audit. The offline result establishes rule parsing and sensor alert emission for the synthetic packet. The live AF_PACKET bridge, commissioned Wi-Fi route and downstream receipts require separate run evidence.
