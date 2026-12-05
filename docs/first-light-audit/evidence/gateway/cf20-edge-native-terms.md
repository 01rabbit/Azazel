---
nav_exclude: true
---

# Original terms for the nominated Edge system libraries

This review binds the Edge executable from `01bd24e6a64287efe76e2fe10723243efd422e65` to the exact Debian packages in the owner-nominated CF-20 Wi-Fi volume. The executable hash is `f43c861ab6a226f8277cbb5142ab5d6a4d4eaf78ba35e57dba51257c2fd0d833`. The Edge wrapper and Wi-Fi volume both match the nomination. The independent ELF inventory resolves all direct versioned requirements for this executable to the two packages below. The executable has dynamic dependencies on `libgcc_s.so.1`, `libc.so.6` and `ld-linux-x86-64.so.2`, uses the Debian system interpreter path and has no RPATH or RUNPATH. The packages travel in the separate prerequisite volume. [Nomination](cf20-wifi-nomination.json) · [Native linkage](cf20-edge-native-linkage.json)

| Debian binary and corresponding source | Terms observed in the original source |
| --- | --- |
| `libc6 2.41-12+deb13u5` from `glibc@2.41-12+deb13u5` | The original headers in `csu/libc-start.c` and `elf/rtld.c` grant LGPL-2.1-or-later. The former defines the startup API imported by Edge as `__libc_start_main@GLIBC_2.34`. The Debian copyright identifies additional file-specific licenses in glibc. Preserve the full package copyright inventory and its referenced texts. |
| `libgcc-s1 14.2.0-19` from `gcc-14@14.2.0-19` | The upstream `libgcc/unwind-dw2.c` and `libgcc/libgcc2.c` headers grant GPL-3.0-or-later with GCC Runtime Library Exception 3.1. The former includes `libgcc/unwind.inc`, whose header carries the same grant and which implements versioned API functions used by Edge, including `_Unwind_Resume` and `_Unwind_Backtrace`. The recipient package payload has one ELF and links its copyright directory to `gcc-14-base`. The retained detached notice resolves that link. |

The packaging copyright files were independently extracted from both corresponding Debian packaging archives. Each matched the recipient copy byte for byte. All six `.dsc`, upstream archive and Debian packaging archive files matched the retained Wi-Fi recipient receipt, whose digest is `2f305e8a8dbe4678b891c40c43c652a4fe3199acb5e9452ea4e365429d4cb43b`. The original GNU license files remain available verbatim as members of those delivered upstream source archives.

| Observed document | SHA-256 |
| --- | --- |
| glibc source `COPYING.LIB` | `dc626520dcd53a22f727af3ee42c770e56c97a64fe3adb063799d8ab032fe551` |
| GCC source `COPYING3` | `8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903` |
| GCC source `COPYING.RUNTIME` | `9d6b43ce4d8de0c878bf16b54d8e7a10d9bd42b75178153e3af6a815bdc90f74` |
| Recipient `usr/share/doc/libc6/copyright` | `f5788886720a2605a946e81d571e6c8162b09f58d2e2ceb8d36e5768fccd850d` |
| Recipient `usr/share/doc/gcc-14-base/copyright` | `20390f8a6f3b1e4d7cb45dd8652dabb259bbef688cbad839bcdb0b9ba7252f79` |
| Recipient `usr/share/common-licenses/LGPL-2.1` | `20e50fe7aae3e56378ebf0417d9de904f55a0e61e4df315333e632a4d3555d95` |
| Recipient `usr/share/common-licenses/GPL-3` | `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986` |

The GCC exception section in the recipient copyright matches the original exception text after ignoring whitespace. Debian's standalone GPL-3 text updates the source file's URLs. Its standalone LGPL-2.1 text updates the FSF contact references and the sample signatory. These Debian common-license files have distinct byte identities from the upstream texts. The internal recipient already holds both sets through the source and notices paths. [Debian internal recipient evidence](cf20-debian-internal-handoff.md)

The runtime exception grants permission for the combination with independent modules when the target code comes from an eligible compilation process. The handoff records two reproducible builds with rustc 1.100.1, LLVM 23.1.5 and GCC 14.2.0-19. The distribution review must record the applicable exception conclusion and preserve the GPL source and notice obligations for the library package itself. For glibc the system-library dynamic linkage supports the LGPL-2.1 shared-library mechanism. Review the installed path and delivery terms for the ability to use a compatible modified library, and preserve the applicable prominent notice, license text, modification and reverse-engineering rights and source access. This review covers representative original source files and the two exact package notice and source sets. It leaves the complete file-level package review with the Wi-Fi prerequisite profile.

Before closing `edge-core-amd64`, verify that the intended release recipient can obtain the nominated Edge wrapper and exact Debian sources and notices through the authorized release channel. Bind that fulfillment record and original-term conclusions to the exact artifact inventory, selected Edge source and independent review. The retained internal recipient has verified bytes. No release-recipient read-back or installation was performed in this review.

## Replay from the retained recipient inbox

Set `RECIPIENT` to the Wi-Fi recipient directory. From the report's source paths, verify the six corresponding-source files against `requiredSourceFiles` in the nominated recipient JSON. Use the `source` and `notices` directories inside `RECIPIENT` for the comparisons below.

```sh
set -eu
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
glibc="$RECIPIENT/source/glibc@2.41-12+deb13u5"
gcc="$RECIPIENT/source/gcc-14@14.2.0-19"
tar -xOf "$glibc/glibc_2.41-12+deb13u5.debian.tar.xz" debian/copyright > "$scratch/glibc-copyright"
tar -xOf "$gcc/gcc-14_14.2.0-19.debian.tar.xz" debian/copyright > "$scratch/gcc-copyright"
cmp "$scratch/glibc-copyright" "$RECIPIENT/notices/usr/share/doc/libc6/copyright"
cmp "$scratch/gcc-copyright" "$RECIPIENT/notices/usr/share/doc/gcc-14-base/copyright"
tar -xOf "$glibc/glibc_2.41.orig.tar.xz" glibc-2.41/COPYING.LIB > "$scratch/COPYING.LIB"
tar -xOf "$gcc/gcc-14_14.2.0.orig.tar.gz" gcc-14-14.2.0/gcc-14.2.0-dfsg.tar.xz > "$scratch/gcc.tar.xz"
tar -xOf "$scratch/gcc.tar.xz" gcc-14.2.0/COPYING3 > "$scratch/COPYING3"
tar -xOf "$scratch/gcc.tar.xz" gcc-14.2.0/COPYING.RUNTIME > "$scratch/COPYING.RUNTIME"
sha256sum "$scratch"/COPYING*
```
