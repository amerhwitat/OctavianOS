#!/usr/bin/env bash
set -Eeuo pipefail
DIR="${1:?Usage: verify-init-frames.sh FRAME_DIR}"
python3 - "$DIR" <<'PY'
import json,pathlib,struct,sys
p=pathlib.Path(sys.argv[1]); m=json.loads((p/"manifest.json").read_text(encoding="utf-8"))
frames=sorted(p.glob("frame-*.png")); expected=(int(m.get("width",0)),int(m.get("height",0)))
if expected!=(800,600): raise SystemExit(f"SVGA dimensions must be 800x600, got {expected}")
if not frames or len(frames)!=m.get("count"): raise SystemExit("frame count mismatch")
for f in frames:
 b=f.read_bytes()
 if len(b)<24 or not b.startswith(b"\x89PNG\r\n\x1a\n"): raise SystemExit(f"invalid PNG: {f}")
 if struct.unpack(">II",b[16:24])!=expected: raise SystemExit(f"wrong frame dimensions: {f}")
print(f"[OK] verified {len(frames)} SVGA PNG frames")
PY
