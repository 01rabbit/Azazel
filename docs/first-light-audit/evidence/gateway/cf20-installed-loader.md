---
nav_exclude: true
---

# Installed-path glibc compatibility exercise

The unchanged nominated Edge executable ran as UID 65534 at `/opt/azazel/edge-core/bin/azazel-edge-core --health` in two disposable rootless Docker filesystems. Both runs reported `healthy` with identical health JSON. Each root used Debian's merged-`/usr` layout and the exact loader and libgcc from the nominated packages. The modified root replaced only libc with a compatible copy whose version banner contains a one-byte change at file offset 1,745,196. Direct execution of libc in the modified root printed the changed banner. [Replay record](cf20-installed-loader.json)

| Check | Original and modified run |
| --- | --- |
| ELF interpreter | `/lib64/ld-linux-x86-64.so.2` |
| Observed libc and libgcc initialization | `/lib/x86_64-linux-gnu/libc.so.6` and `/lib/x86_64-linux-gnu/libgcc_s.so.1` |
| Network and process permissions | Docker network none, socket and socketpair refused with `EPERM`, no effective capabilities, no new privileges, read-only root |
| Edge health entry point | Direct invocation with the ELF interpreter and default library search, with no loader cache in the roots |

The roots contain the files needed for the exercise and use the host kernel through Docker. The result records conventional installed-path compatibility for the sampled library and one-shot Edge command. The commissioned gateway, systemd, AppArmor, CF-20 hardware and full Debian installation have separate acceptance scopes. The temporary containers, imported images, socket control and seccomp profile were removed.

## Replay

Use x86-64 Linux with a rootless Docker daemon, Python 3.11 or newer, `dpkg-deb`, and a C compiler that can link a static socket control. The [replay script](../../../../dev/first-light-83/replay_cf20_installed_glibc.py) checks the exact Edge wrapper and Debian volume hashes before testing, compiles the embedded socket control in a temporary directory and emits JSON to stdout. To retain per-command stdout and stderr, pass `--logs-dir` with an existing directory outside the repository.

```sh
python3 -B dev/first-light-83/replay_cf20_installed_glibc.py "$CF20_FILES" > /tmp/cf20-edge-installed-path-replay.json
```

Compare the input and libc digests, default loader initialization, socket refusal and health results with the recorded values. The filesystem tar hash includes the compiled socket control and may differ with a different compiler toolchain.
