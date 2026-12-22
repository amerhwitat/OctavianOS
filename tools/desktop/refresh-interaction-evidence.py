#!/usr/bin/env python3
"""Refresh hashes binding browser interaction evidence to the shipped shell files."""
import hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/"desktop/aurora-shell"
path=base/"INTERACTION-EVIDENCE.json"
data=json.loads(path.read_text(encoding="utf-8"))
for rel in data["source_files"]:
    p=base/rel
    if not p.is_file():
        raise SystemExit(f"missing evidence source: {p}")
    raw=p.read_bytes()
    data["source_files"][rel]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
print("Refreshed interaction evidence hashes for",len(data["source_files"]),"files")
