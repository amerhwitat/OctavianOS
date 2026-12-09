#!/usr/bin/env python3
"""Generate opt-in UTF-8 Bash/Zsh aliases from the reviewed Arabic alias registry."""
from __future__ import annotations
import argparse, json, shlex
from pathlib import Path

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registry",type=Path,default=Path(__file__).resolve().parents[1]/"i18n/arabic-command-aliases.json")
    p.add_argument("--output",type=Path,default=Path("chimera-arabic-aliases.sh"))
    a=p.parse_args()
    doc=json.loads(a.registry.read_text(encoding="utf-8"))
    lines=["# Generated from reviewed UTF-8 aliases; source this file only when desired.",
           "# Enable explicitly: source ./chimera-arabic-aliases.sh"]
    for row in doc.get("aliases",[]):
        name=row.get("name",""); command=row.get("command","")
        if not name or not command or any(c in name for c in " \t\n"):
            raise SystemExit("invalid alias entry")
        lines.append("alias "+name+"="+shlex.quote(command))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"generated {len(doc.get('aliases',[]))} UTF-8 aliases: {a.output}")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
