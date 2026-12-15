# OctavianOS native NIC driver support

OctavianOS boots the freestanding Koronos kernel. Linux `.ko` modules and Linux kernel driver binaries are not compatible with this kernel and are not copied into or loaded by the native image.

## Native Ethernet implementations now included

The vendored Koronos kernel includes native code in `kernel/core/native_net.cpp` and `kernel/include/chimera/native_net.h`:

| Adapter | Native implementation | Current evidence and limits |
|---|---|---|
| Intel 82540EM / 82545EM / 82574 (E1000 family) | PCI config, MMIO, bus mastering, RX/TX descriptor rings, MAC and link reporting | QEMU packet-I/O acceptance gate; physical NIC testing still required |
| Legacy VirtIO-net PCI | Legacy virtqueue RX/TX, MAC and link reporting | QEMU packet-I/O acceptance gate; modern VirtIO PCI capability transport is not claimed |
| VMware VMXNET3 | PCI device recognition only | Not implemented; no packet I/O claim |
| Wi-Fi (Intel, Realtek, MediaTek, Qualcomm, Broadcom, Atheros) | Not implemented natively | Requires 802.11 management, firmware, regulatory, authentication/WPA and device-specific work |
| Other Ethernet and USB NIC families | Not implemented natively | Vendored Linux source catalog is reference material only |

The native E1000 and legacy VirtIO paths share a freestanding Ethernet/ARP/IPv4/UDP stack with DHCP and DNS. They are actual Koronos-native implementations, not Linux modules.

## QEMU packet-I/O acceptance

Run:

```bash
bash tools/runtime/check-koronos-native-net.sh
```

This builds the vendored Koronos kernel, boots it twice under QEMU user-mode networking (E1000 and legacy VirtIO-net), and checks MAC/link reporting, native TX/RX, DHCP, gateway ARP resolution and DNS A-record resolution. It writes per-adapter logs, a result summary and an ISO checksum under `build/koronos-native-net/`.

QEMU is emulator evidence, not physical hardware validation. No physical NIC, PHY, Wi-Fi, suspend/resume, reset or hotplug result is claimed by this test.

## Linux upstream source catalog

The vendored `drivers/driver-manifest.json` and upstream Linux source inventory are catalogs, not claims that every listed adapter is supported. Linux drivers depend on Linux netdev/NAPI, DMA mapping, PCI/USB, IRQ, firmware-loader and cfg80211/mac80211 APIs. Each additional family requires an individual Koronos HAL/network-stack port, licensing and firmware review, exact device IDs, and packet-I/O tests.

LinuxKoronos is a separate hosted edition. Its ISO can bundle distribution Linux modules and firmware because Linux remains the running kernel there.

## Next native porting priorities

1. Modern VirtIO PCI capability transport.
2. Intel i210/igb/igc and Realtek r8169.
3. Intel ixgbe/i40e/ice, Broadcom tg3/bnxt_en, Mellanox and Marvell.
4. USB CDC-ECM/NCM and vendor USB NICs.
5. Wi-Fi only after native 802.11 management, regulatory and WPA support exists.

Do not mark an adapter supported until its exact driver, firmware provenance, build/ISO hash, emulator results and physical-device results are recorded.
