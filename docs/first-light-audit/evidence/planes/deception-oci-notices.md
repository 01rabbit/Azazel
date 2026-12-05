# Reference web image package sources and notices

The two reference OCI platforms contain the same 68 installed APK names and versions. Each name and version matches its platform's pinned SPDX package inventory. The scanner adds a synthetic `sbom` entry. The [package ledger](deception-oci-package-sources.tsv) records the installed database's original license expressions, origins and control checksums. An APK control checksum identifies package metadata and differs from the SHA-256 of a downloaded APK archive.

| linux platform | Platform manifest SHA-256 | Config SHA-256 | Installed APK database SHA-256 |
| --- | --- | --- | --- |
| amd64 | c5a93538074b500e3bc4e1b6387655aeb23c31e68e42c4370822cd92fc3160f8 | f8dfe9c8c483a8474a08e454fa0acfaba68f588c7fce138c4c274e9a689a6847 | 1689d854f15631bb0c59da21310bc4a607fa6411babe6ccc5623077d72f54d60 |
| arm64 | a91395cf3b1de630917d05387585fe2783609f859961f5813c99e0ff7e89e6da | 15ecd4ab9526c9a121f7cd4108c473cadf11ca2efc92e292882cd475969f54c9 | 6dbdd36154e364079a499c4f791afbf932ca9ab0c2d966ad5fb4ff98635c6f02 |

For 63 APKs the installed database includes a packaging commit. All 53 distinct origin/commit pairs resolved to an Alpine APKBUILD. Fetch the ledger's recipe path at its exact commit from [Alpine aports](https://github.com/alpinelinux/aports) and compare the recorded SHA-256 before examining its source archives, patches and build instructions. The five nginx.org packages carry an empty packaging commit field. Leave those fields empty in reproductions.

Five regular files occur under `usr/share/licenses/` in each image. They matched the five package-specific original COPYRIGHT files byte for byte in [nginx/pkg-oss 1.27.5-1](https://github.com/nginx/pkg-oss/tree/45a3cf7729d8fd7bc52c81e4c73b1a5abc5260fa/docs), including the distinct notice for the njs module. Each file maps to `docs/<package>.copyright` there. The [nginx 1.27.5 LICENSE](https://github.com/nginx/nginx/blob/6ac8b69f06bc10d5503f636da888fa70095b151c/LICENSE) and [njs 0.8.10 LICENSE](https://github.com/nginx/njs/blob/9d3e71ca656b920e3e63b0e647aca8e91669d29a/LICENSE) are distinct release documents. A matching packaging notice establishes notice identity only.

## Alpine APK provenance

The [Alpine APK receipt](deception-oci-alpine-apks.tsv) lists every installed Alpine package separately for `linux/amd64` and `linux/arm64`. On each platform, 37 exact APKs came from the Alpine 3.21 repository and 13 from Alpine virt 3.21.3 and 3.21.4 release ISOs. Another eight amd64 APKs came from the x86_64 extended 3.21.3 and 3.21.4 ISOs. Each ISO matched Alpine's published SHA-256 before the listed member was read. The standard 3.21.3 and 3.21.4 ISOs for both architectures yielded no further matches. The same release catalog offered extended ISOs for x86_64. All ten immutable filesystem layers of each pinned Deception manifest were inspected, including the inherited base layers. They contained no APK archives, APK indexes or package-cache members. The receipt records observations from 2026-12-05 UTC. Repository availability can change.

For each retrieved APK, compare the byte count and SHA-256 of the whole APK. Split the APK's three concatenated gzip streams into signature, control and payload. The `Q1` prefix followed by the Base64 encoding of the SHA-1 of the compressed control stream matches the checksum from that platform's installed database. The RSA signature in `.SIGN.RSA.<key>` verifies over those compressed control bytes with the corresponding image key under `etc/apk/keys/`. For these APKs, OpenSSL's `dgst -sha1 -verify` checks the signature format. Both image keys also match the checksum-listed copies at the pinned `alpine-keys` packaging commit. The signed `.PKGINFO` matches the installed name, version, origin and packaging commit. It declares either the target architecture or `noarch`. Its `datahash` matches the SHA-256 of the compressed payload stream. This ties the installed package-control identity to the retrieved Alpine signed APK and its declared packaging revision.

## nginx.org APK provenance

The [APK receipt](deception-oci-nginx-apks.tsv) records five nginx.org packages for each platform. The archived nginx.org Alpine 3.21 mainline APKs identify the matching name, version and architecture in their control metadata. For each APK, SHA-1 of its compressed control stream, encoded as Base64 with the `Q1` prefix, equals the installed control checksum. The RSA signature verifies over that compressed stream using each export's `etc/apk/keys/nginx_signing.rsa.pub`. SHA-256 of the compressed payload stream equals `datahash` in `.PKGINFO`. The whole-archive SHA-256, source URL and signing-key digest are recorded separately. The exact producer build revision and linkage to its complete source inputs remain open for all five packages on each platform.

## Source archive and recipe-input replay

The [source-input ledger](deception-oci-source-inputs.tsv) lists all 72 files in the selected AOM, BusyBox and XZ APKBUILD checksum lists. Each source archive, local patch, configuration and packaging file listed there was retrieved and independently matched the recipe SHA-512. Re-acquire each file from its recorded URL and use its byte length and checksum to verify the transfer. The [source notice ledger](deception-oci-source-notices.tsv) records eight exact license or patent documents from the three verified archives. They establish the following review inputs:

- AOM 3.11.0 supplies a two-clause copyright grant in LICENSE and a separate Alliance for Open Media Patent License 1.0. Its original files provide the reviewer with the terms behind the scanner's custom expression.
- BusyBox 1.37.0 LICENSE specifies GPL version 2 only. This replay includes its 68 recipe inputs. Fulfillment still requires the applicable complete corresponding source, build/installation material and an actual delivery route.
- XZ 5.6.3 COPYING attributes 0BSD to liblzma and identifies other licenses for distinct components. Compare the specific files and build of the shipped xz-libs subpackage against that mapping before assigning its redistribution obligations.

The [additional Alpine input receipt](deception-oci-alpine-source-inputs.tsv) covers the other 50 Alpine origins on both platforms. For 49 origins, retrieve 131 checksum-listed files using the listed URLs and verify byte counts and SHA-512 digests against the pinned APKBUILDs. The successful retrievals comprised 78 files from the exact aports tree and 53 from Alpine's v3.21 distfiles cache. The pinned `alpine-base` recipe for `alpine-release` has no external source or checksum list. Along with the previous three-origin receipt, the combined coverage is 203 checksum-listed files across 52 origins. This checks the declared inputs and recipe bytes. Review generated or fetched build-time material, complete corresponding source and original grants separately.

## Offline comparison

Resolve the platform descriptor from the [reviewed multiarch index](deception-oci-index.json). Pull that manifest, create a stopped container, check its config digest against the table, and export it. Substitute the chosen platform and its manifest digest in these commands. Docker does not start a container during this inspection.

```sh
image=ghcr.io/01rabbit/azazel-deception-reference-web@sha256:$manifest
docker pull --platform "linux/$arch" "$image"
id=$(docker create --platform "linux/$arch" "$image")
docker inspect --format '{{.Image}}' "$id"
docker export -o "$arch.tar" "$id"
docker rm "$id"
tar -xOf "$arch.tar" lib/apk/db/installed | sha256sum
tar -tf "$arch.tar" | awk '/^usr\/share\/licenses\/.*\/COPYRIGHT$/'
```

Hash each notice directly with `tar -xOf "$arch.tar" "$path" | sha256sum` and compare it with the ledger. Read package, version, origin, packaging commit, license and APK control checksum from the installed database fields `P`, `V`, `o`, `c`, `L` and `C`. Use the column for the inspected architecture when comparing APK control checksums.

## Open distribution work

| Platform | Alpine APK archive identity | nginx.org build linkage still to verify | Recipient delivery |
| --- | --- | --- | --- |
| linux/amd64 | 58 of 63 matched, 5 exact archives open | All five packages in the x86_64 APK receipt | Open for all 68 packages |
| linux/arm64 | 50 of 63 matched, 13 exact archives open | All five packages in the aarch64 APK receipt | Open for all 68 packages |

The APK receipt records the exact versions and control checksums for the packages still missing. The CDN returned HTTP 404 for each exact archive at its recorded platform URL.

- `linux/amd64`: `libpng`, `libxml2`, `libxpm`, `libxslt`, `tiff`.
- `linux/arm64`: `brotli-libs`, `c-ares`, `ca-certificates`, `curl`, `libcurl`, `libexpat`, `libpng`, `libxml2`, `libxpm`, `libxslt`, `nghttp2-libs`, `tiff`, `xz-libs`.

Both profile decisions remain blocked. Original-grant review, applicable complete corresponding source and build/installation material, and binary notice fulfillment remain open. Before closure, retain a recipient-side receipt for each exact platform manifest showing its release or delivery URL, retrieval of the applicable notice and source materials or documented offer, and the digests of the files actually received. The stopped exports establish what is present in the image. The upstream retrievals establish review inputs.
