# Reference web image package sources and notices

The two reference OCI platforms contain the same 68 installed APK names and versions. Each name and version matches its platform's pinned SPDX package inventory. The scanner adds a synthetic `sbom` entry. The [package ledger](deception-oci-package-sources.tsv) records the installed database's original license expressions, origins and control checksums. An APK control checksum identifies package metadata and differs from the SHA-256 of a downloaded APK archive.

| linux platform | Platform manifest SHA-256 | Config SHA-256 | Installed APK database SHA-256 |
| --- | --- | --- | --- |
| amd64 | c5a93538074b500e3bc4e1b6387655aeb23c31e68e42c4370822cd92fc3160f8 | f8dfe9c8c483a8474a08e454fa0acfaba68f588c7fce138c4c274e9a689a6847 | 1689d854f15631bb0c59da21310bc4a607fa6411babe6ccc5623077d72f54d60 |
| arm64 | a91395cf3b1de630917d05387585fe2783609f859961f5813c99e0ff7e89e6da | 15ecd4ab9526c9a121f7cd4108c473cadf11ca2efc92e292882cd475969f54c9 | 6dbdd36154e364079a499c4f791afbf932ca9ab0c2d966ad5fb4ff98635c6f02 |

For 63 APKs the installed database includes a packaging commit. All 53 distinct origin/commit pairs resolved to an Alpine APKBUILD. Fetch the ledger's recipe path at its exact commit from [Alpine aports](https://github.com/alpinelinux/aports) and compare the recorded SHA-256 before examining its source archives, patches and build instructions. The five nginx.org packages carry an empty packaging commit field. Leave those fields empty in reproductions.

Five regular files occur under `usr/share/licenses/` in each image. They matched the five package-specific original COPYRIGHT files byte for byte in [nginx/pkg-oss 1.27.5-1](https://github.com/nginx/pkg-oss/tree/45a3cf7729d8fd7bc52c81e4c73b1a5abc5260fa/docs), including the distinct notice for the njs module. Each file maps to `docs/<package>.copyright` there. The [nginx 1.27.5 LICENSE](https://github.com/nginx/nginx/blob/6ac8b69f06bc10d5503f636da888fa70095b151c/LICENSE) and [njs 0.8.10 LICENSE](https://github.com/nginx/njs/blob/9d3e71ca656b920e3e63b0e647aca8e91669d29a/LICENSE) are distinct release documents. A matching packaging notice establishes notice identity only.

## Source archive and recipe-input replay

The [source-input ledger](deception-oci-source-inputs.tsv) lists all 72 files in the selected AOM, BusyBox and XZ APKBUILD checksum lists. Each source archive, local patch, configuration and packaging file listed there was retrieved and independently matched the recipe SHA-512. Re-acquire each file from its recorded URL and use its byte length and checksum to verify the transfer. The [source notice ledger](deception-oci-source-notices.tsv) records eight exact license or patent documents from the three verified archives. They establish the following review inputs:

- AOM 3.11.0 supplies a two-clause copyright grant in LICENSE and a separate Alliance for Open Media Patent License 1.0. Its original files provide the reviewer with the terms behind the scanner's custom expression.
- BusyBox 1.37.0 LICENSE specifies GPL version 2 only. This replay includes its 68 recipe inputs. Fulfillment still requires the applicable complete corresponding source, build/installation material and an actual delivery route.
- XZ 5.6.3 COPYING attributes 0BSD to liblzma and identifies other licenses for distinct components. Compare the specific files and build of the shipped xz-libs subpackage against that mapping before assigning its redistribution obligations.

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

Other notice locations or original source trees may carry terms for the remaining software. Review the complete components, original grants, source and build materials, binary notice delivery and applicable copyleft conditions before either profile can be approved for redistribution. The APKBUILD comparison covers recipe bytes. For the other origins, source archives and recipe-referenced patches still require verification. Recipient delivery remains open for every origin. The five packaging notice matches do not by themselves identify a producer commit for those binary builds. Both profile decisions remain blocked.
