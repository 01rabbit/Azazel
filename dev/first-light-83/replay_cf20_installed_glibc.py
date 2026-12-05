"""Exercise the nominated Edge binary in a disposable offline Debian filesystem."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile


SOCKET_CONTROL = r"""#include <errno.h>
#include <stdio.h>
#include <sys/socket.h>

int main(void) {
    int pair[2];
    if (socket(AF_INET, SOCK_STREAM, 0) != -1 || errno != EPERM)
        return 1;
    if (socketpair(AF_UNIX, SOCK_STREAM, 0, pair) != -1 || errno != EPERM)
        return 2;
    puts("socket and socketpair refused with EPERM");
    return 0;
}
"""
NO_SOCKETS = r"""{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    {
      "names": ["socket", "socketpair"],
      "action": "SCMP_ACT_ERRNO",
      "errnoRet": 1
    }
  ]
}
"""
WRAPPER = "azazel-edge-core-0.2.0-x86_64.release.tar.gz"
INNER = "azazel-edge-core-0.2.0-x86_64.tar.gz"
VOLUME = "gateway-prereqs-debian13-amd64-wifi.tar"
EDGE = "/opt/azazel/edge-core/bin/azazel-edge-core"
LIBRARY_DIR = "usr/lib/x86_64-linux-gnu"
LOADER = f"{LIBRARY_DIR}/ld-linux-x86-64.so.2"
LIBC = f"{LIBRARY_DIR}/libc.so.6"
GCC = f"{LIBRARY_DIR}/libgcc_s.so.1"
PACKAGE_FILES = {
    "repo/pool/main/g/glibc/libc6_2.41-12+deb13u5_amd64.deb": (
        "b59b0625cd1a791375d40dab23a4d5d3d0641e3d0a773501becdc3725b7f99cf", [LOADER, LIBC],
    ),
    "repo/pool/main/g/gcc-14/libgcc-s1_14.2.0-19_amd64.deb": (
        "3c71917b490d1a17aed43196a2787a256ecf060526cdb20216a74bedc061b150", [GCC],
    ),
}
HASHES = {
    WRAPPER: "8c965735eceb1631a9097af9bd8344e05a8e338e3347b46ef961cd5b52be00eb",
    VOLUME: "750609bea877031f05edc7f91bdff6200f5c95bccd248ce26188ad14dcf6b65b",
    EDGE.lstrip("/"): "f43c861ab6a226f8277cbb5142ab5d6a4d4eaf78ba35e57dba51257c2fd0d833",
    LOADER: "8642358c60bdf4579911381070c69cc7b1a447809b73d483ce799c4421609d21",
    LIBC: "cc7377e8816cefadbb4ee083f5387f67a4a883d90bc273160842a6ac075af662",
    GCC: "30c61ab012a4241bed033725a09b61f5fdd3bb7df95ee852d0b096520524c7af",
}
BANNER = b"GNU C Library (Debian GLIBC "
PATCHED = b"GNU C LibrarY (Debian GLIBC "


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def image_root(files, scratch, control):
    for artifact in (WRAPPER, VOLUME):
        require(file_hash(files / artifact) == HASHES[artifact], f"wrong nominated {artifact}")
    with tarfile.open(files / WRAPPER, "r:gz") as outer:
        with tarfile.open(fileobj=io.BytesIO(outer.extractfile(INNER).read()), mode="r:gz") as inner:
            root = {}
            for member in ("bin/azazel-edge-core", "config/redirect_policy.yaml"):
                root[f"opt/azazel/edge-core/{member}"] = inner.extractfile(member).read()
    with tarfile.open(files / VOLUME, "r:") as volume:
        for package, (checksum, paths) in PACKAGE_FILES.items():
            deb = scratch / Path(package).name
            deb.write_bytes(volume.extractfile(package).read())
            require(file_hash(deb) == checksum, f"wrong nominated package {package}")
            with subprocess.Popen(["dpkg-deb", "--fsys-tarfile", deb], stdout=subprocess.PIPE) as data:
                with tarfile.open(fileobj=data.stdout, mode="r|") as members:
                    for member in members:
                        name = member.name.removeprefix("./")
                        if name in paths:
                            root[name] = members.extractfile(member).read()
                require(data.wait() == 0, f"Debian data extraction failed for {package}")
            deb.unlink()
    for path in (EDGE.lstrip("/"), LOADER, LIBC, GCC):
        require(digest(root[path]) == HASHES[path], f"unexpected member {path}")
    root["usr/bin/socket-control"] = control.read_bytes()
    return root


def image_archive(root):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        directories = sorted({str(parent) for path in root for parent in Path(path).parents} - {"."}
                             | {"usr/lib64", "etc"})
        for name in directories:
            entry = tarfile.TarInfo(name)
            entry.type, entry.mode = tarfile.DIRTYPE, 0o755
            archive.addfile(entry)
        for name, content in sorted(root.items()):
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(content), 0o755 if "/bin/" in name or "/lib/" in name else 0o644
            archive.addfile(entry, io.BytesIO(content))
        for path, target in {
            "lib": "usr/lib", "lib64": "usr/lib64",
            "usr/lib64/ld-linux-x86-64.so.2": "../lib/x86_64-linux-gnu/ld-linux-x86-64.so.2",
        }.items():
            entry = tarfile.TarInfo(path)
            entry.type, entry.linkname, entry.mode = tarfile.SYMTYPE, target, 0o777
            archive.addfile(entry)
    return buffer.getvalue()


def execute(image, command, label, seccomp, logs, *, debug=False):
    options = [
        "--rm", "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
        "--security-opt=no-new-privileges", f"--security-opt=seccomp={seccomp}",
        "--user=65534:65534", "--env", "LC_ALL=C",
    ]
    if debug:
        options.extend(("--env", "LD_DEBUG=files"))
    result = subprocess.run(["docker", "run", *options, image, *command],
                            text=True, capture_output=True, timeout=25, check=False)
    if logs is not None:
        (logs / f"{label}.stdout").write_text(result.stdout, encoding="utf-8")
        (logs / f"{label}.stderr").write_text(result.stderr, encoding="utf-8")
    require(result.returncode == 0, f"{label}: exited {result.returncode}: {result.stderr.strip()}")
    return result


def exercise(root, name, banner, seccomp, logs):
    archive = image_archive(root)
    image = subprocess.check_output(["docker", "image", "import", "--platform=linux/amd64", "-"], input=archive, timeout=40).decode().strip()
    require(image.startswith("sha256:"), "Docker did not return an image ID")
    try:
        control = execute(image, ["/usr/bin/socket-control"], name + "-sockets", seccomp, logs)
        require(control.stdout == "socket and socketpair refused with EPERM\n", "socket control failed")
        glibc = execute(image, ["/" + LIBC], name + "-glibc-banner", seccomp, logs)
        require(banner in glibc.stdout.encode(), "unexpected glibc version banner")
        health = execute(image, [EDGE, "--health"], name + "-edge-health", seccomp, logs, debug=True)
        initialized = sorted(line.split("calling init:", 1)[1].strip()
                             for line in health.stderr.splitlines() if "calling init:" in line)
        expected = [
            "/lib/x86_64-linux-gnu/libc.so.6",
            "/lib/x86_64-linux-gnu/libgcc_s.so.1",
            "/lib64/ld-linux-x86-64.so.2",
        ]
        require(initialized == expected, f"unexpected system library initialization: {initialized}")
        return {
            "filesystem_tar_sha256": digest(archive),
            "libc_sha256": digest(root[LIBC]),
            "health": json.loads(health.stdout),
            "health_stdout_sha256": digest(health.stdout.encode()),
            "libc_banner": glibc.stdout.splitlines()[0],
            "loader_initialization": initialized,
            "socket_control": control.stdout.strip(),
        }
    finally:
        subprocess.check_call(["docker", "image", "rm", image], stdout=subprocess.DEVNULL, timeout=30)


def main(files, scratch, logs):
    security = json.loads(subprocess.check_output(
        ["docker", "info", "--format", "{{json .SecurityOptions}}"], text=True, timeout=15))
    require("name=rootless" in security, "Docker daemon must run rootless")
    architecture = subprocess.check_output(
        ["docker", "info", "--format", "{{.Architecture}}"], text=True, timeout=15).strip()
    require(architecture in {"x86_64", "amd64"}, "Docker daemon must run on x86-64")

    control_source = scratch / "socket-control.c"
    control_source.write_text(SOCKET_CONTROL, encoding="utf-8")
    control = scratch / "socket-control"
    subprocess.run(["cc", "-static", "-O2", "-Wall", "-Wextra", "-Werror", control_source,
                    "-o", control], check=True, timeout=30)
    seccomp = scratch / "no-sockets.json"
    seccomp.write_text(NO_SOCKETS, encoding="utf-8")

    root = image_root(files, scratch, control)
    stock = root[LIBC]
    original = exercise(root, "original", BANNER, seccomp, logs)
    require(stock.count(BANNER) == 1, "stock version banner is ambiguous")
    patched = stock.replace(BANNER, PATCHED)
    require(digest(patched) == "f97bb53d7bf67ac3208431277af1dbaf59861ac97bbcec325f30167fef5d358b",
            "modified libc differs from the reviewed one-byte replacement")
    root[LIBC] = patched
    modified = exercise(root, "modified", PATCHED, seccomp, logs)
    require(original["health"] == modified["health"] and modified["health"]["status"] == "healthy",
            "changed glibc failed Edge health comparison")
    require(original["loader_initialization"] == modified["loader_initialization"],
            "replacement did not reuse the same default library paths")
    return {
        "scope": "unprivileged direct execution at the installed Edge path in an offline disposable Debian filesystem",
        "command": [EDGE, "--health"],
        "docker_version": subprocess.check_output(["docker", "version", "--format", "{{.Server.Version}}"], text=True).strip(),
        "docker_security_options": security,
        "docker_architecture": architecture,
        "nomination_inputs_sha256": HASHES,
        "socket_control_sha256": file_hash(control),
        "options": {
            "network": "none", "socket_and_socketpair": "EPERM", "uid": 65534,
            "read_only": True, "capabilities": [], "no_new_privileges": True,
            "explicit_loader": False, "library_path_override": False,
        },
        "original": original,
        "modified": modified,
        "health_json_equal": True,
        "modified_banner_byte_file_offset": stock.index(BANNER) + BANNER.index(b"y"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, help="directory containing the nominated wrapper and Debian volume")
    parser.add_argument("--logs-dir", type=Path, help="optional existing directory for the captured stdout/stderr")
    args = parser.parse_args()
    if args.logs_dir is not None and not args.logs_dir.is_dir():
        parser.error("--logs-dir must name an existing directory")
    with tempfile.TemporaryDirectory(prefix="edge-installed-replay-") as temporary:
        record = main(args.files.resolve(), Path(temporary), args.logs_dir)
    print(json.dumps(record, indent=2, sort_keys=True))
