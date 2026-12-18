#!/usr/bin/env python3
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = root / 'vendor/chimera-ii-os/source'
catalog = source / 'drivers/driver-manifest.json'
data = json.loads(catalog.read_text(encoding='utf-8'))
assert data['schema'] == 'CHM-DRIVER-MANIFEST-1'
assert data['network'] and data['wifi']
assert any('virtio-net' in item for item in data['network'])

native_cpp = source / 'kernel/core/native_net.cpp'
native_header = source / 'kernel/include/chimera/native_net.h'
boot_source = source / 'kernel/core/koronos.cpp'
build_script = source / 'kernel/build-koronos.sh'
test_script = root / 'tools/runtime/check-koronos-native-net.sh'
assert native_cpp.is_file() and native_header.is_file()
assert test_script.is_file()
cpp = native_cpp.read_text(encoding='utf-8')
boot = boot_source.read_text(encoding='utf-8')
build = build_script.read_text(encoding='utf-8')
assert 'e1000_init_' in cpp and 'virtio_init_' in cpp
assert 'koronos_native_net_selftest' in cpp and 'koronos_native_net_selftest' in boot
# The build script stores source names in a space-delimited array and
# compiles/links every entry in loops. Match the actual build contract instead
# of relying on the obsolete literal `native_net)` suffix.
sources_match = re.search(r"^sources=\(([^)]*)\)", build, re.MULTILINE)
assert sources_match is not None, "Koronos source list is missing"
assert "native_net" in sources_match.group(1).split(), "native_net.cpp is not in the compile source list"
assert 'for src in "${sources[@]}"; do' in build, "Koronos source compile loop is missing"
assert '"$BUILD/$src.o"' in build, "Koronos source objects are not added to the link list"
assert 'native_net' in sources_match.group(1).split(), "native_net.cpp is not in the compile source list"
assert 'QEMU packet-I/O acceptance' in (root / 'docs/NIC_DRIVER_SUPPORT.md').read_text(encoding='utf-8')
print('OctavianOS NIC support: PASS (native E1000 + legacy VirtIO source, boot hook and QEMU gate present; Wi-Fi not claimed)')
