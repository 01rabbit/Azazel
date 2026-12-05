---
nav_exclude: true
---

# Debian Live firmware-nonfree grants and payload correspondence

The [receipt](debian-live-firmware-nonfree-receipt.json.gz) covers the exact
`firmware-nonfree 20250410-2` source family in the reviewed Debian 13.8 amd64
Standard Live ISO. The Debian 13 stable InRelease signature and non-free
firmware Sources index were independently verified. The complete 318,206,080
byte original source archive was streamed through its signed SHA-256 and the
two packaging source inputs matched their signed entries. The receipt records
only artifact locators, digests, source member names, and notice references.

All 2,502 regular firmware members in the 23 payload packages matched their
source by path, size, and SHA-256. Of these, 2,489 came from the original archive
and 13 from the Debian packaging overlay. Their 1,526 symlinks resolve in the
reviewed inventory to 1,514 regular members, 11 directories, and an exact
copyright file. The other two packages, `firmware-linux` and
`firmware-linux-nonfree`, are metapackages with no payload members of their
own. The Debian copyright file matches the copy in the ISO filesystem.
The receipt records 2,463 matching upstream WHENCE rows, 2,358 of which point
to retained notice files referenced in those sections. A section can cite
notices for several related files. Use the original terms to select the
applicable notices for each nominated file.

## Clear grants with notice evidence still required

The exact `firmware-bnx2` and `firmware-bnx2x` entries carry inline Broadcom
grants in WHENCE for distribution of firmware data in hexadecimal or an
equivalent format with the accompanying copyright notice. The exact
`firmware-myricom` entries have the original permissive license with
notice and non-endorsement provisions. These three have both byte and
original grant coverage. Any conveyance still needs the applicable
copyright and license documentation for the selected bytes.

## Rights and notice questions for the selected distribution

| Package or payload | Condition or missing evidence |
| --- | --- |
| `firmware-ipw2x00`, `firmware-ivtv` | The exact Debian overlay contains the firmware and installation EULAs. The packaging copyright adds the Intel or Hauppauge OEM/IHV/ISV terms. Role, hardware scope, recipient acceptance and placement of the applicable agreement affect distribution. |
| `firmware-cirrus`, `firmware-nvidia-graphics` | Cirrus limits the grant to complete, unmodified copies for its semiconductor devices and requires passing on its agreement. NVIDIA's open-source exception covers unmodified copies with the license for qualifying operating systems and includes hardware limitations. Verify that the proposed distribution meets the applicable terms. |
| `firmware-atheros`, `firmware-iwlwifi`, and other device-specific grants | Qualcomm grants can require device-specific notices alongside the binary and limit permitted combinations. Intel's wireless notices include a limited patent grant tied to the software and qualifying operating-system combinations. Carry the notices identified for the actual selection and assess the original conditions for that distribution. |
| `firmware-intel-misc`, Intel ISH member `intel/ish/ish_lnlm.bin` | The bytes match, and Debian assigns an Intel grant. The original WHENCE row points to `LICENCE.ish`, which Debian's repack explicitly excludes with an NDA concern. Obtain the applicable original terms or omit that member from the nominated distribution. |
| `firmware-brcm80211`, board configuration text files | Twenty-five exact source files carry `GPL-2.0+` SPDX headers, while Debian lists their pattern as GPL-2. The exact `brcmfmac43362-sdio.WC121.txt` has no SPDX header or dedicated WHENCE record. Resolve the grant for that file and preserve the original headers and sources for the others. |
| Remaining mixed firmware packages | Twenty-nine regular members have a WHENCE section but lack an explicit Debian copyright file-pattern match in this replay. The receipt locates those members and upstream sections. Resolve the per-file grant rather than treating a package summary as authority. |

The evidence establishes the contents of the existing Debian ISO package
family. The Debian Live profile stays blocked for remaining grant and
generated-installer correspondence decisions and for actual source,
notice, and agreement delivery for the nominated distribution.
