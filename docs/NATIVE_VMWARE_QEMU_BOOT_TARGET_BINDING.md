# Native virtual hardware binding across boot targets

The required target lifecycle is **Live, Recovery, Installer and Installed-on-HDD**.
Each target must enumerate PCI before starting its user interface, match exact
vendor/device and class IDs, invoke a native Koronos driver probe callback,
and report only successful bindings. Recovery remains non-destructive;
installer storage writes remain behind explicit user confirmation.

Octavian's E1000 and legacy VirtIO-net packet-I/O gates are useful native
evidence, but do not prove that those drivers are selected and started in all
four boot targets. VMXNET3 remains recognition-only. VMware SVGA, QEMU
VirtIO-GPU and native virtual block drivers remain unavailable. Linux modules
cannot be reused by the freestanding kernel. This contract does not claim those
missing implementations are complete.
