# CF-20 candidate software rehearsal

Candidate owner nomination SHA-256 `b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48`, profile `debian-wifi-amd64`, Nexus `a4f2249726a81d4ca9ab5e38e418c1b95748c026`, Edge `01bd24e6a64287efe76e2fe10723243efd422e65`.

- Booted a disposable clone of the retained clean Debian 13.8 amd64 VM under QEMU 10.0.13 TCG with 8 GiB, virtual TPM 2.0, Secure Boot enabled and restricted management on loopback. Writable disk overlays were anonymous memory files. The guest observed kernel `6.12.117+deb13-amd64` and CPython 3.13.5.
- Copied the four nominated files and reproduced candidate verification in the guest from a clean exact-revision checkout. Provisioned the independently owner-approved issuer anchor in the clone before the product verifier ran. `python3 -B tools/verify_cf20_delivery.py DELIVERY NOMINATION OWNER_SHA256` accepted the scope and companions.
- Ran file-only APT update, simulation, and native Debian package install from the exact Wi-Fi prerequisite volume with Debian's archive keyring. Applied persistent masks before APT. Installed `hostapd`, `dnsmasq-base`, `iw`, `suricata`, `wpasupplicant` and their dependencies. `iproute2` and `nftables` were already installed. The non-template daemon units were verified masked and inactive. Template unit masks were verified through `is-enabled`; systemd does not accept template names as running instances.
- The first Nexus installer invocation correctly refused because the clean clone lacked Debian's Python venv support. Installed `python3-venv` and `acl` from the same signed offline Debian volume and retried against the same archive.

The VM uses synthetic network interfaces. This evidence cannot advance physical audit, trial authorization or hardware gates. A reproduction with the exact package and a passive virtual Ethernet link does not qualify the nominated Wi-Fi gateway topology.

## Offline Nexus installer

The exact Nexus archive passed installation through the real systemd stage using `python3 -I tools/offline_bundle.py install ... --run-installer --installer-option=--gateway`. The installer observed `debian-13-amd64-cp313`, installed eleven wheels offline with hashes enforced, passed the import and pip checks, and exited 0. Extracted manifest SHA-256 was `3dc52991a7a97a57c45b99eb1f70b610dda39bf362be60d5e444fbc1d0c39663`. Both Edge runtime roles were still masked and the gateway inactive. The installer reported `bundle_authenticated: false` for the unsigned outer bundle. Issuer authentication of the inner Edge manifest was verified with the distinct CF-20 verifier before installation.

Staged the signed Edge archive and its components using the documented installation paths. The installed Edge preflight service passed for the expected payload SHA-256 `79dd1eb07ec71ad1f731cad62f33209e66bc235ae50666ae1b3c8bedc4e8189c`.

The installed status CLI independently reported `digest_verified=true` and `issuer_authenticated=true` with no revocation list or rollback floor yet, before activation. Prepared a dedicated TPM2-enrolled LUKS2 commissioning filesystem and a separate VM-only data filesystem. The installed tools accepted the signed commissioning draft and full proposal after checking current virtual hardware. The software-only approval key was kept on the workspace side and never installed in the guest.

The controller accepted the rehearsal operator's signed seven-unit approval. On the first reboot, the TPM unlocked commissioning storage, the controller reported seven grants, and the scoped units stayed inactive as expected on the grant boot. The second reboot recorded seven grants again and started the expected daemons. The Edge probe oneshot completed successfully. The signed gateway role was outside this passive approval scope.

## Live passive event

The first passive trial assigned the signed observation role to the virtual management NIC and the signed management role to the isolated test link. An external fixture captured the packet on the test link and supplied EVE to the exact running Edge process. This trial tests the downstream event path only. Sent one benign UDP test marker through the local wire. The Debian Suricata process generated exactly one alert. The Edge log reported `throttle` with `dry_run=true`. Independently verified the incident and durable audit ledgers and correlated the matching incident-open records at incident sequence 2 and audit sequence 1. The installed CLI `status-view/4` and authenticated UI `ui-model/1` returned the same incident, action, severity, state, count, and deterministic handoff explanation. The UI test exercised the installed login, session and view HTTP endpoints on loopback.

The packet was a passive rehearsal marker under a dedicated harness rule. The candidate's gateway capture rules and Wi-Fi traffic path are separate tests.

## Exact-candidate status finding

The settled start boot showed a false negative in the Edge readiness row. The installed status CLI retained `edge_core.ready=false`, `status=not-running` and `running=failed`, even though systemd reported the Edge service active/running and the live event traversed Edge. The other four package and health checks passed. The issuer was authenticated and the rollback floor was held.

The governed one-shot probe reported `azazel-edge-core.service is inactive/dead`. It finished at 81.325 s after boot, and Edge entered active state at 82.883 s. The probe is ordered after the activation controller. The Edge service waits for the observation watcher as well, and the probe has no corresponding order constraint or automatic refresh after Edge starts. The readiness row therefore reflects a pre-start snapshot. This leaves the normal passive startup status check incomplete even though event processing, CLI incident projection, UI and audit passed.

The attempted unbind on the original trial removed the link signed as management. The expected observation-withdrawal predicate timed out. Removing the approval before the next boot produced zero grants and no active managed units. The rollback sequence check refused the previously consumed approval. Recovery requires a newly reviewed proposal and approval; these results do not establish a successful Wi-Fi outage/recovery.
