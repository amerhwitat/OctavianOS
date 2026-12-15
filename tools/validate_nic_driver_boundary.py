#!/usr/bin/env python3
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
catalog = root / 'vendor/chimera-ii-os/source/drivers/catalog/nic-reference-catalog.json'
data = json.loads(catalog.read_text(encoding='utf-8'))
assert data['status'] == 'reference-only-not-ported'
assert data['policy']['never_load_linux_windows_or_macos_kernel_binaries'] is True
assert data['policy']['exact_device_match_required'] is True
assert data['policy']['firmware_separate_license_and_hash'] is True
doc = (root / 'docs/NIC_DRIVER_SUPPORT.md').read_text(encoding='utf-8')
assert 'not compatible with this kernel' in doc
assert 'do not yet have functioning probe/RX/TX callbacks' in doc
print('OctavianOS NIC driver boundary: PASS (native NIC support not claimed)')
