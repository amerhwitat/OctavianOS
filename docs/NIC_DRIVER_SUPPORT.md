# OctavianOS NIC driver support boundary

OctavianOS boots the freestanding Koronos kernel. Linux `.ko` modules and Linux kernel driver binaries are not compatible with this kernel and must not be copied into or loaded by the native image.

The vendored Chimera driver catalog is a research/porting reference. Linux Ethernet, wireless and USB networking implementations require individual ports to Koronos PCI/USB, DMA/IOMMU, interrupt, network-stack, firmware, reset and hotplug contracts. A source URL or PCI ID entry is not an implemented driver.

Current native network baseline: the kernel contains PCI discovery and VirtIO NIC inventory descriptors, but the VirtIO entries do not yet have functioning probe/RX/TX callbacks. The generic PCI network descriptor is not a packet driver. Do not describe native Ethernet or Wi-Fi as production-supported until real packet I/O and hardware/emulator tests pass.

LinuxKoronos is a separate hosted edition. Its ISO can bundle Debian's Linux kernel modules and firmware because Linux remains the running kernel there.

## Porting and acceptance order

1. VirtIO-net in QEMU (modern and legacy transports).
2. Intel e1000e/igb/igc.
3. Realtek r8169.
4. Intel ixgbe/i40e/ice and Broadcom tg3/bnxt_en.
5. USB CDC-ECM/NCM and vendor USB NICs.
6. Wi-Fi families (iwlwifi, ath, rtw88/rtw89, mt76, brcmfmac) after 802.11 management, regulatory and WPA support exists.

Each port must pin upstream source revision, retain SPDX provenance, review firmware separately, use exact hardware IDs, and pass DMA/IRQ/reset/hotplug/packet-I/O tests before being marked native-supported.
