#!/usr/bin/env python3
"""Exercise the nominated x86-64 Edge binary with an isolated glibc modification."""

import ctypes
import errno
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

WRAPPER_NAME = "azazel-edge-core-0.2.0-x86_64.release.tar.gz"
INNER_NAME = "azazel-edge-core-0.2.0-x86_64.tar.gz"
VOLUME_NAME = "gateway-prereqs-debian13-amd64-wifi.tar"
EDGE_HASH = "f43c861ab6a226f8277cbb5142ab5d6a4d4eaf78ba35e57dba51257c2fd0d833"
LIBC_HASH = "cc7377e8816cefadbb4ee083f5387f67a4a883d90bc273160842a6ac075af662"
PACKAGES = {
    "repo/pool/main/g/glibc/libc6_2.41-12+deb13u5_amd64.deb":
        "b59b0625cd1a791375d40dab23a4d5d3d0641e3d0a773501becdc3725b7f99cf",
    "repo/pool/main/g/gcc-14/libgcc-s1_14.2.0-19_amd64.deb":
        "3c71917b490d1a17aed43196a2787a256ecf060526cdb20216a74bedc061b150",
}
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C"}


def digest(source):
    if isinstance(source, bytes):
        return hashlib.sha256(source).hexdigest()
    with source.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def no_sockets():
    """Refuse all new socket and socketpair calls in this child only."""
    api = ctypes.CDLL("libseccomp.so.2")
    api.seccomp_init.argtypes = [ctypes.c_uint32]
    api.seccomp_init.restype = ctypes.c_void_p
    api.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    api.seccomp_rule_add.argtypes = [
        ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint,
    ]
    api.seccomp_load.argtypes = [ctypes.c_void_p]
    api.seccomp_release.argtypes = [ctypes.c_void_p]
    context = api.seccomp_init(0x7FFF0000)  # SCMP_ACT_ALLOW
    require(context, "unable to initialize socket filter")
    try:
        for name in (b"socket", b"socketpair"):
            number = api.seccomp_syscall_resolve_name(name)
            require(number >= 0, "unable to resolve socket syscall")
            action = 0x00050000 | errno.EPERM  # SCMP_ACT_ERRNO
            require(api.seccomp_rule_add(context, action, number, 0) == 0,
                    "unable to add socket filter")
        require(api.seccomp_load(context) == 0, "unable to load socket filter")
    finally:
        api.seccomp_release(context)


def execute(command, cwd, env=ENV):
    return subprocess.run(
        command, cwd=cwd, env=env, capture_output=True, text=True,
        check=True, timeout=15, preexec_fn=no_sockets,
    )


def main(files):
    with (files / WRAPPER_NAME).open("rb") as wrapper, (files / VOLUME_NAME).open("rb") as volume:
        return exercise(wrapper, volume)


def exercise(wrapper, volume):
    wrapper_hash = hashlib.file_digest(wrapper, "sha256").hexdigest()
    volume_hash = hashlib.file_digest(volume, "sha256").hexdigest()
    wrapper.seek(0)
    volume.seek(0)
    require(wrapper_hash == "8c965735eceb1631a9097af9bd8344e05a8e338e3347b46ef961cd5b52be00eb",
            "Edge wrapper outside the nomination")
    require(volume_hash == "750609bea877031f05edc7f91bdff6200f5c95bccd248ce26188ad14dcf6b65b",
            "Debian volume outside the nomination")
    with tempfile.TemporaryDirectory(prefix="edge-replace-") as directory:
        scratch = Path(directory)
        with tarfile.open(fileobj=wrapper, mode="r:gz") as outer:
            with tarfile.open(fileobj=io.BytesIO(outer.extractfile(INNER_NAME).read()), mode="r:gz") as inner:
                edge_bytes = inner.extractfile("bin/azazel-edge-core").read()
                policy = inner.extractfile("config/redirect_policy.yaml").read()
        require(digest(edge_bytes) == EDGE_HASH, "unexpected Edge executable")
        require(digest(policy) == "54a6a12a46bc929b87c59229cf94be8c8f313a4047046b8582c0f267031c4350",
                "unexpected Edge redirect policy")
        edge_root = scratch / "opt/azazel/edge-core"
        edge = edge_root / "bin/azazel-edge-core"
        edge.parent.mkdir(parents=True)
        edge.write_bytes(edge_bytes)
        edge.chmod(0o755)
        (edge_root / "config").mkdir()
        (edge_root / "config/redirect_policy.yaml").write_bytes(policy)

        root = scratch / "debian"
        with tarfile.open(fileobj=volume, mode="r:") as outer:
            for name, sha256 in PACKAGES.items():
                deb = scratch / Path(name).name
                with outer.extractfile(name) as member, deb.open("wb") as output:
                    shutil.copyfileobj(member, output)
                require(digest(deb) == sha256, "unexpected Debian package")
                subprocess.run(["dpkg-deb", "-x", deb, root], check=True, env=ENV)
        libs = root / "usr/lib/x86_64-linux-gnu"
        libc = libs / "libc.so.6"
        loader = libs / "ld-linux-x86-64.so.2"
        stock = libc.read_bytes()
        require(digest(stock) == LIBC_HASH, "unexpected libc ELF")
        loader_hash = digest(loader)
        gcc_hash = digest(libs / "libgcc_s.so.1")
        test_socket = (
            "import errno, socket\n"
            "try: socket.socket()\n"
            "except OSError as err: assert err.errno == errno.EPERM\n"
            "else: raise SystemExit('socket unexpectedly allowed')"
        )
        execute([sys.executable, "-c", test_socket], scratch)
        command = [loader, "--inhibit-cache", "--library-path", libs]
        health = execute([*command, edge, "--health"], scratch)

        # One byte in the loadable version banner changes. Its ABI and code stay intact.
        before = b"GNU C Library (Debian GLIBC "
        after = b"GNU C LibrarY (Debian GLIBC "
        require(stock.count(before) == 1, "unexpected libc banner")
        changed = stock.replace(before, after, 1)
        libc.write_bytes(changed)
        require(len(stock) == len(changed) and digest(libc) != LIBC_HASH, "invalid modified libc")
        require(after in execute([*command, libc], scratch).stdout.encode(), "modified banner was not executed")
        mapping = execute([*command, "--list", edge], scratch).stdout
        for soname in ("libc.so.6", "libgcc_s.so.1", "ld-linux-x86-64.so.2"):
            require(str(libs / soname) in mapping, f"{soname} did not resolve to the extracted packages")
        alternative = execute([*command, edge, "--health"], scratch, {**ENV, "LD_DEBUG": "files"})
        require(f"calling init: {libc}" in alternative.stderr, "modified libc init was not observed")
        stock_health = json.loads(health.stdout)
        changed_health = json.loads(alternative.stdout)
        require(stock_health == changed_health and changed_health["status"] == "healthy",
                "unexpected or differing Edge health")
        require(digest(edge) == EDGE_HASH and digest(loader) == loader_hash
                and digest(libs / "libgcc_s.so.1") == gcc_hash, "a control input changed")
        return {
            "scope": "offline isolated one-shot Edge health probe with a compatible libc banner modification",
            "wrapper_sha256": wrapper_hash,
            "volume_sha256": volume_hash,
            "edge_sha256": digest(edge),
            "libc_original_sha256": digest(stock),
            "libc_modified_sha256": digest(libc),
            "loader_sha256": loader_hash,
            "libgcc_sha256": gcc_hash,
            "modified_banner_byte_file_offset": stock.index(before) + before.index(b"y"),
            "socket_control": "socket refused with EPERM",
            "modified_banner_executed": True,
            "private_library_resolution_verified": True,
            "modified_libc_initialization_observed": True,
            "health_json_equal": True,
            "health": changed_health,
        }


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]).resolve()), indent=2, sort_keys=True))
