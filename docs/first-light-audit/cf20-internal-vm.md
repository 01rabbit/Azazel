# CF-20 candidate software rehearsal

Candidate owner nomination SHA-256 `b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48`, profile `debian-wifi-amd64`, Nexus `a4f2249726a81d4ca9ab5e38e418c1b95748c026`, Edge `01bd24e6a64287efe76e2fe10723243efd422e65`.

- Booted a disposable clone of the retained clean Debian 13.8 amd64 VM under QEMU 10.0.13 TCG with 8 GiB, virtual TPM 2.0, Secure Boot enabled and restricted management on loopback. Writable disk overlays were anonymous memory files. The guest observed kernel `6.12.117+deb13-amd64` and CPython 3.13.5.
- Copied the four nominated files and reproduced candidate verification in the guest from a clean exact-revision checkout. Provisioned the independently owner-approved issuer anchor in the clone before the product verifier ran. `python3 -B tools/verify_cf20_delivery.py DELIVERY NOMINATION OWNER_SHA256` accepted the scope and companions.
- Ran file-only APT update, simulation, and native Debian package install from the exact Wi-Fi prerequisite volume with Debian's archive keyring. Applied persistent masks before APT. Installed `hostapd`, `dnsmasq-base`, `iw`, `suricata`, `wpasupplicant` and their dependencies. `iproute2` and `nftables` were already installed. The non-template daemon units were verified masked and inactive. Verified the template masks with `is-enabled`, which accepts template unit names.
- The first Nexus installer invocation correctly refused because the clean clone lacked Debian's Python venv support. Installed `python3-venv` and `acl` from the same signed offline Debian volume and retried against the same archive.

Scope is exact-candidate software rehearsal with a virtual Ethernet observation link. The nominated Wi-Fi gateway topology, the physical audit, trial authorization, and hardware gates remain open.

## Offline Nexus installer

The exact Nexus archive passed installation through the real systemd stage using `python3 -I tools/offline_bundle.py install ... --run-installer --installer-option=--gateway`. The installer observed `debian-13-amd64-cp313`, installed eleven wheels offline with hashes enforced, passed the import and pip checks, and exited 0. Extracted manifest SHA-256 was `3dc52991a7a97a57c45b99eb1f70b610dda39bf362be60d5e444fbc1d0c39663`. Both Edge runtime roles were still masked and the gateway inactive. The installer reported `bundle_authenticated: false` for the unsigned outer bundle. Issuer authentication of the inner Edge manifest was verified with the distinct CF-20 verifier before installation.

Staged the signed Edge archive and its components using the documented installation paths. The installed Edge preflight service passed for the expected payload SHA-256 `79dd1eb07ec71ad1f731cad62f33209e66bc235ae50666ae1b3c8bedc4e8189c`.

The installed status CLI independently reported `digest_verified=true` and `issuer_authenticated=true` with no revocation list or rollback floor yet, before activation. Prepared a dedicated TPM2-enrolled LUKS2 commissioning filesystem and a separate VM-only data filesystem. The installed tools accepted the signed commissioning draft and full proposal after checking current virtual hardware. The software-only approval key was kept on the workspace side and never installed in the guest.

The controller accepted the rehearsal operator's signed seven-unit approval. On the first reboot, the TPM unlocked commissioning storage, the controller reported seven grants, and the scoped units stayed inactive as expected on the grant boot. The second reboot recorded seven grants again and started the expected daemons. The Edge probe oneshot completed successfully. The signed gateway role was outside this passive approval scope.

## Live passive event

With the exact signed Edge process running in observe-only mode, connected an isolated capture fixture to the virtual observation NIC. Sent one benign UDP test marker through the local wire. The Debian Suricata process generated exactly one alert. The Edge log reported `throttle` with `dry_run=true`. Independently verified the incident and durable audit ledgers and correlated the matching incident-open records at incident sequence 2 and audit sequence 1. The installed CLI `status-view/4` and authenticated UI `ui-model/1` returned the same incident, action, severity, state, count, and deterministic handoff explanation. The UI test exercised the installed login, session and view HTTP endpoints on loopback.

The packet was a passive rehearsal marker under a dedicated harness rule. The candidate's gateway capture rules and Wi-Fi traffic path are separate tests.

## Exact-candidate status finding

The settled start boot showed a false negative in the Edge readiness row. The installed status CLI retained `edge_core.ready=false`, `status=not-running` and `running=failed`, even though systemd reported the Edge service active/running and the live event traversed Edge. The other four package and health checks passed. The issuer was authenticated and the rollback floor was held.

The governed one-shot probe reported `azazel-edge-core.service is inactive/dead`. It finished at 81.325 s after boot, and Edge entered active state at 82.883 s. The probe is ordered after the activation controller. The Edge service waits for the observation watcher as well, and the probe has no corresponding order constraint or automatic refresh after Edge starts. The readiness row therefore reflects a pre-start snapshot. This leaves the normal passive startup status check incomplete even though event processing, CLI incident projection, UI and audit passed.

## Approval withdrawal and role-order correction

The first role-order replay reused the interactive order from an earlier VM fixture whose observation link had a different interface name. Independent comparison of the signed draft against current guest identities found that it had swapped the two virtual link roles. The unbind drill subsequently detached the link that was commissioned as management and timed out waiting for observation withdrawal. That timeout is invalid as an observation-loss test. The first live event remains evidence for the isolated test capture through Edge, intake, CLI, UI and audit. It does not establish that the capture NIC matched the signed observation binding. The Edge probe ordering finding remains valid because the signed watcher and Edge were active and the timestamps identify a separate startup ordering problem.

Withdrew the first approval by moving both approval files to protected retention. The next normal boot granted zero units. There were no grant markers and all seven scoped units were inactive. The installed approval tool refused reinstalling the withheld pair at the retained high-water floor. The exact software was kept installed for corrected commissioning, generation publication and a replacement approval above the floor.

The corrected draft bound the dedicated observation NIC and management NIC independently by permanent address and bus path. Retained the old role evidence and the previous detached M.I.O. profile signature under protected commissioning storage. The installed review accepted the corrected full proposal after the profile directory was reprovisioned, then the activation CLI published a new generation and installed the newly signed approval at sequence 2. Its normal grant boot recorded seven grants while the scoped units remained inactive. The start boot is checked separately.

## Corrected signed-link result

The replacement approval passed both prescribed grant and start boots. Sent a fresh benign marker through the independently verified signed observation NIC. Suricata produced exactly one matching live alert. Edge returned `throttle` with `dry_run=true`. Incident sequence 5 and durable audit sequence 2 matched. The status CLI and authenticated UI again agreed on the complete incident and deterministic handoff explanation. This replay supersedes the preliminary live event for commissioning-to-observation evidence.

The Edge running-status issue reproduced with the corrected role bindings. The probe exited at 116.472 s with the cached result `inactive/dead`. Edge entered active/running at 121.388 s.

## Corrected runtime withdrawal

Unbound the signed observation NIC's virtual driver while keeping the management interface available. The CLI and authenticated UI reported `commissioning_required` with reason `observation_identity_changed`. The observation watcher and Edge producer stopped. Intake stayed active, refused a new connection from the old producer account before receiving event data, and retained its prior accepted count. Existing grant markers did not change. Restored the same virtual device for the same-boot hold and next-boot recovery checks.

After driver rebind, the same virtual NIC passed signed inventory review. Within the same boot, the CLI and UI still reported `commissioning_required`. The watcher and producer remained stopped. Intake still refused, and the accepted counts and grant markers remained unchanged. On the next ordinary verified boot, the unchanged sequence-2 approval recorded seven grants, the expected services started and the passive gate returned to `ready`. Issuer authentication and the held rollback floor persisted. The separately cached Edge running-status row still showed the known false negative.

## Reproduction commands and checks

1. Use the exact clean Nexus checkout at `a4f2249726a81d4ca9ab5e38e418c1b95748c026`. On the software-rehearsal VM, provision the separately approved issuer anchor under the documented protected configuration path. Run `python3 -B tools/verify_cf20_delivery.py "$DELIVERY_DIR" "$NOMINATION" "$OWNER_SHA256"` after copying the nominated files.
2. Persistently mask the Debian hostapd, wpa_supplicant, nftables and Suricata service units and applicable templates before APT. Verify and extract the prerequisite volume. Use `apt-get -o Dir::Etc::sourcelist=/etc/apt/azazel-gateway.list -o Dir::Etc::sourceparts=- -o Dir::State::lists=/var/lib/apt/azazel-gateway-lists -o Acquire::Languages=none` for `update`, the package simulation and installation. The dedicated source uses the extracted `file:` repository with the Debian archive keyring. Install `dnsmasq-base hostapd iproute2 iw nftables suricata wpasupplicant python3-venv acl` with `--no-install-recommends`.
3. Run `python3 -I tools/offline_bundle.py install --bundle "$NEXUS_BUNDLE" --into /var/lib/azazel-offline/bundle --venv /opt/azazel-nexus/venv --python /usr/bin/python3 --run-installer --installer-option=--gateway` and check installer exit 0, import and pip checks, then masked runtime roles and inactive gateway. Stage the three signed Edge files and expand the archive at the documented root-owned Edge installation path. Check the installed Edge preflight result and issuer readout before activation.
4. With PCR-bound LUKS2 commissioning storage and the separate data mount ready, use installed deployment initialization, operator enrollment, `commission`, `commission-review`, `proposal-export` and `proposal-review --check-current-hardware`. Sign on the software-rehearsal workstation using `tools/operator_sign.py` with the respective `commissioning`, `commissioning-proposal` and `activation` purposes. Compare the signed roles with the current virtual NIC identities before activation. Use `generation-publish`, `request` and `install` through the installed activation CLI, then verify controller results, markers and unit state on the distinct grant and start boots.
5. On the commissioned, isolated, unnumbered observation interface, run `suricata -c /etc/suricata/suricata.yaml -i "$OBS_IF" --runmode single -S "$REHEARSAL_RULES" -l /var/log/suricata` with the dedicated inert-marker rule. Send one benign virtual-wire frame. Verify the single matching alert, matching Edge dry-run action, both protected ledger chains, the CLI `azazel-nexus status --json` and the UI's loopback login/session and view requests. Use the settled `systemctl show` unit timestamps and the protected one-shot result to compare the Edge running-status snapshot with actual Core startup.
6. For approval-file withdrawal, retain the old pair privately and remove both from the active approval path. Check zero grants and no markers after an ordinary boot. Reinstalling the old pair must refuse at the retained floor. Install a fresh signed approval above the floor. In this replay, the replacement approval also named the newly published generation with corrected roles.
7. For runtime withdrawal, record ready CLI and UI plus active watcher, producer and intake. Unbind only the signed observation NIC's virtual driver. Check stopped watcher and producer, live intake with a refusal on the old producer credentials, unchanged accepted count and grants, and matching CLI/UI refusal. Bind the same virtual device again, review the signed inventory, and check hold in the existing boot before the ordinary recovery reboot.

## Evidence digests

| Record | SHA-256 |
| --- | --- |
| Nominated delivery verifier | `41f5240a5cdc329eb5c897deb385693387ad1acf670d9e91da89c8ce63ee2659` |
| Signed Debian gateway package installation | `7786eadc2a7e2c095df104af6b74cd9b951d63e5fdb3f88afdccc6a6f4e97152` |
| Nexus package and systemd installation | `c056dcb1bbc615d73eeb5d967a25b8f3782a6a2822e16cc2d76308cb486a1602` |
| Approval withdrawal and sequence-2 recovery | `e08f4bcd8073a5094e5ff5a69c2f1d9d3bd5c6e52e4a02cc6f04e54be5c7722e` |
| Corrected signed-link event correlation | `d7a6d89136ac2e681e3801a6730441006b1e7fe8cffc40470ce8b2ec3044374c` |
| Corrected normal-boot probe timing | `0e08dfd37d765a5a0c85dd4c604fa215f25c023794894c41b2b1e93341b3a546` |
| Corrected link withdrawal, hold and boot recovery | `1f211c4c3233fb8b5a276bd0c968ea2b845afdae15ae0bdde0e2bb38039af098` |
| Final status facts | `887fbee121911940d5a863fc5d0226dbe3aaae5376416d3dc1c7831ec4330c13` |
| Combined sanitized evidence index | `2090b41dfba5c33477bc99d555ac2afbf2515f2eb0ec912d5aef64b118c260fa` |

[Sanitized result and log digests](evidence/gateway/cf20-internal-vm.json)
