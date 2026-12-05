---
nav_exclude: true
---

# Debian Live BIOS, secondary EFI, and installer source evidence

The [receipt](debian-live-boot-installer-receipt.json.gz) records byte checks
against the ISO in `reviewed-artifacts.sha256`, exact boot producer
inputs, SHA-256 values and signed archive filenames. Boot and installer archive
indexes matched the Debian-signed Trixie InRelease used for the
[firmware grant review](debian-live-original-grants.md).

## BIOS and secondary EFI

- ISOLINUX came from the signed archive's `isolinux` version
  `3:6.04~git20190206.bf6db5b4+dfsg1-3.1`. Applying the boot-information
  table described by libisofs `1.5.6.pl01-1.1` to the package member
  reproduces all 38,912 ISO bytes. The seven ISO COM32 files match the
  BIOS members of the corresponding `syslinux-common` package.
- The first 432 bytes of the hybrid MBR match the same package's
  `isohdpfx.bin` after replacing the first 32 bytes with the Apple
  Partition Map header from libisofs. The following boot pointer locates
  the same BIOS image as the El Torito catalog.
- The secondary root `/efi.img` was reproduced byte for byte, including its
  585,728-byte `BOOTX64.EFI` and all 622,592 FAT image bytes. The exact
  Live build commit recorded in the ISO, `531cdb9854e04d08c3c3770463454d8a5e91b129`,
  generates this image with its `efi-image` script.
  The replay used the signed `grub-common` and `grub-efi-amd64-bin` packages
  at `2.12-9+deb13u4`, dosfstools and mtools, and the ISO's recorded
  build timestamp. This secondary file is separate from the EFI El Torito
  extent at `/boot/grub/efi.img`.

The receipt pins upstream Syslinux and GNU GRUB `COPYING` files and
Debian's packaging copyright inventories. Syslinux's top-level grant
is GPL-2.0-or-later and Debian identifies additional component terms,
including Expat for parts of COM32. GRUB's core grant is GPL-3.0-or-later
with separate terms for some assets. Preserve the applicable licenses and
notices and provide exact corresponding source and packaging for any
conveyed boot components. The Live build EFI script carries
GPL-2.0-or-later and the signed libisofs archive contains the exact
ISO-time patch implementation consulted.

## Installer provenance and exact source versions

The signed Debian Installer `20250803+deb13u8` image checksum list matches
the ISO's text and graphical initrd and kernel bytes at all four paths.
Those checks used the ISO's recorded extents.

The two initrd package status inventories contain 177 distinct package/version
pairs. All 175 real package versions, including 88 without a package
file in the ISO pool, resolve to signed Debian binary and source entries.
The remaining two pairs are synthetic markers emitted by the archived
`debian-installer` build Makefile for the two image targets. The receipt ties
them to that exact build source. Debian's installer build system carries
GPL-2.0-or-later. Its packaging copyright identifies separate component and
artwork grants.

All 40 source files (12,517,995 bytes) for 17 versions outside the previous
ISO pool and Live root filesystem source maps were independently acquired
and matched against signed index entries. The receipt names the licenses and
copyright files found in those exact source archives by member path and
digest. Recipient access, corresponding-source and notice delivery for
the nominated distribution still require evidence. Remaining technical
work includes firmware families outside the grant receipt and any generated
installer payloads that need a direct link to their package member.
