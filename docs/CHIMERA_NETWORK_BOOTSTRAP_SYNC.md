# Chimera network bootstrap sync — platform adaptation

Upstream: `amerhwitat/ChimeraIIOS` commit
`e42c8c9ff6a4e8eb4be464733cddfa9ff8d1d45f` (2026-12-08).

This sync ports the Linux-hosted NIC inventory and boot-target policy into this
repository:

- `config/network/nic-boot-targets.json`
- `tools/network/nic_probe.py`
- `tools/network/nic_bootstrap.sh`
- deterministic sysfs-fixture tests under `tests/network/`

The probe identifies PCI/bus bindings, bound drivers, interface state and
hypervisor adapters including VMware vmxnet3, QEMU virtio-net, VirtualBox
e1000 and Hyper-V hv_netvsc. Recovery remains read-only; installer NIC
requirements can be bypassed only through the explicit offline path; the
probe itself does not run DHCP clients or write network configuration.

## Important platform boundary

This is a Linux-hosted userspace/media/installer/recovery capability. It does
**not** add native E1000, vmxnet3, virtio-net or Hyper-V drivers to the
freestanding Koronos kernel, and it does not prove kernel-level networking.
The upstream manifest explicitly records
`native_kernel_nic.implemented = false`. Native driver work requires separate
device-driver implementations, interrupt/DMA integration, packet-path tests
and hardware/QEMU acceptance evidence.

The shared tests use synthetic sysfs fixtures. They are contract tests, not
physical-hardware acceptance. The new GitHub Actions workflow runs the
configuration validator, pytest suite and shell syntax check.

## Remaining integration

- Wire the helper into each OS's own Live/Installer/Recovery launch lifecycle.
- Connect DHCP and persistent configuration to that OS's existing network
  manager; the copied probe does not perform either operation itself.
- Validate VMware vmxnet3 and QEMU virtio-net in the OS-specific boot matrix.
- Keep native kernel networking status separate from Linux-hosted NIC support.
