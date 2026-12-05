---
title: Pre-signing candidate checks
nav_exclude: true
---

# Pre-signing checks for the merged Edge and Nexus sources

On December 5, 2026, two clean native builds of the amd64 gateway package used
Edge commit `84c53b7fda4afb934cbe23a7a14204a1e23097b1`. The package is a
candidate for issuer review. The audit index still describes its historical
distribution profiles. Before changing a Nexus production pin, the issuer
must authenticate the candidate and sign the canonical manifest target and a
reviewer must verify the detached signature and notices against these bytes.

| Item | SHA-256 |
| --- | --- |
| Edge release wrapper, 851618 bytes | `3f2171c6ad11cefae90d8de138748b591f81b7fd1a20a936cd06b817d4a0264d` |
| Inner payload | `79dd1eb07ec71ad1f731cad62f33209e66bc235ae50666ae1b3c8bedc4e8189c` |
| License companion | `7b5dcaebb1fe01180d24e72fed4f9473c7d301e7d04608936d45946ec6591106` |
| Package manifest, on-disk JSON | `595816065d35453ef71d9e0606489ae1e5f4d38f04ace2ea407b4bc6c748b81e` |
| Canonical manifest signing target, 2440 bytes | `fd5be3df5ac48c824f239414cd89a0490fe6f9b4ede31b557b000edfb2ce0a08` |

Pin the source revision and run the gateway release build twice using the
[Edge packaging procedure](https://github.com/01rabbit/Azazel-Edge/blob/84c53b7fda4afb934cbe23a7a14204a1e23097b1/docs/nexus-core-package.md).
Compare the two wrappers and acquire one into an empty destination using the
wrapper digest above. Independent checks compared all 17 crate archive hashes
with the lock, the crates' 34 original notice files with their copies, and
all 49 indexed notice files with their checksums. The two payload members
matched their manifest sizes and hashes. Use the issuer helper in the
[reviewed Nexus tree](https://github.com/01rabbit/Azazel-Nexus/blob/6bce0c644ebe71e0c448db64e1fcc902cebd8932/src/azazel_nexus/edge_issuer.py)
to regenerate the target on the issuer workstation.

## Native ARM64 software baseline

At Nexus commit `6bce0c644ebe71e0c448db64e1fcc902cebd8932`, the native
CPython 3.12 real-process suite exited 0 with 513 plus 4 tests passed. The
[run](https://github.com/01rabbit/Azazel-Nexus/actions/runs/47454035703)
published [artifact 15903192723](https://github.com/01rabbit/Azazel-Nexus/actions/runs/47454035703/artifacts/15903192723).
The retained ZIP SHA-256 is `f16724c3e18c334a391d429b62e2106e724b713ad23f3ef50bda8f8fe946d69d`;
the SHA-256 of its run.log is `f4eb53b6521b7bc49ee4beb2bab0a00c48c60fb31cdd37c3eb1641f0b206e175`.
A subsequent candidate that changes the product pins needs fresh evidence.
The formal amd64 gateway trial, CPython 3.13 offline delivery and all physical
measurements require separate acceptance evidence.
