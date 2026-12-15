#!/usr/bin/env python3
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
catalog = root / 'vendor/chimera-ii-os/source/drivers/driver-manifest.json'
data = json.loads(catalog.read_text(encoding='utf-8'))
assert data['schema'] == 'CHM-DRIVER-MANIFEST-1'
assert data['network'] and data['wifi']
assert any('virtio-net' in item for item in data['network'])
doc = (root / 'docs/NIC_DRIVER_SUPPORT.md').read_text(encoding='utf-8')
assert 'not compatible with this kernel' in doc
assert 'do not yet have functioning probe/RX/TX callbacks' in doc
assert 'Linux `.ko` modules' in doc
print('OctavianOS NIC driver boundary: PASS (native NIC support not claimed)')
