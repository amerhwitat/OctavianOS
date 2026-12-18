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
# The canonical build script compiles every entry in its sources array and
# links the resulting objects in the matching loop. Validate that real build
# graph rather than requiring an obsolete literal object-list fragment.
match = re.search(r'^sources=\(([^)]*)\)', build, re.MULTILINE)
assert match and 'native_net' in match.group(1).split()
assert 'for src in "${sources[@]}"; do' in build
assert 'link_objects+=( "$BUILD/$src.o" )' in build or 'link_objects+=("$BUILD/$src.o")' in build
assert 'QEMU packet-I/O acceptance' in (root / 'docs/NIC_DRIVER_SUPPORT.md').read_text(encoding='utf-8')
print('OctavianOS NIC support: PASS (native E1000 + legacy VirtIO source, boot hook and QEMU gate present; Wi-Fi not claimed)')
