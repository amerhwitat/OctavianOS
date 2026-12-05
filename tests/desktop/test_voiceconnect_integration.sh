#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
SRC=vendor/chimera-ii-os/source
bash -n "$SRC/packaging/voiceconnect/voiceconnect-p2p"
bash -n "$SRC/tools/voiceconnect/install-desktop-integration.sh"
node --check "$SRC/desktop/aurora-shell/assets/apps-voiceconnect.js"
grep -Fq 'voiceconnect-p2p://open' "$SRC/desktop/aurora-shell/assets/apps-voiceconnect.js"
grep -Fq 'Exec=/usr/local/bin/voiceconnect-p2p %u' "$SRC/packaging/voiceconnect/voiceconnect-p2p.desktop"
grep -Fq 'PIN="22f4c74217dc5c1498dab7c7189c17a03fca8598"' "$SRC/packaging/voiceconnect/voiceconnect-p2p"
if grep -Eq 'local demo transport|simulated meter|const CONTACTS' "$SRC/desktop/aurora-shell/assets/apps-voiceconnect.js"; then echo "Mock VoiceConnect UI must not be shipped." >&2; exit 1; fi
node -e 'const f=require("./vendor/chimera-ii-os/source/config/fonts/free-fonts.json"); if(f.families.length!==39) process.exit(1); if(f.families.filter(x=>x.script==="Arabic").length!==24) process.exit(1);'
echo "Octavian VoiceConnect launcher and Arabic/English font integration: PASS"
