#!/usr/bin/env python3
"""Report which Linux/Bash catalogue commands are actually available on this host."""
from __future__ import annotations
import argparse, json, os, re, shutil, sys
from pathlib import Path

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog", type=Path, default=Path(__file__).resolve().parents[1]/"commands/chimera-command-list.json")
    p.add_argument("--output", type=Path, default=Path("command-provider-report.json"))
    a=p.parse_args()
    doc=json.loads(a.catalog.read_text(encoding="utf-8"))
    names=doc.get("linux_bash", [])
    rows=[]
    for name in names:
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_.+-]+",name):
            rows.append({"name":name,"status":"shell-syntax-or-special-token","provider":None})
            continue
        path=shutil.which(name)
        rows.append({"name":name,"status":"available-on-PATH" if path else "provider-missing","path":path})
    result={
      "schema":"CHM-HOST-COMMAND-PROVIDER-REPORT-1",
      "source_catalog":str(a.catalog),
      "platform":"linux",
      "catalogue_entries":len(names),
      "available":sum(x["status"]=="available-on-PATH" for x in rows),
      "missing":sum(x["status"]=="provider-missing" for x in rows),
      "special_shell_tokens":sum(x["status"]=="shell-syntax-or-special-token" for x in rows),
      "policy":"PATH presence is discovery evidence only; it does not prove option, semantic, license, or conformance compatibility.",
      "commands":rows
    }
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"catalogue={len(names)} available={result['available']} missing={result['missing']} special={result['special_shell_tokens']} report={a.output}")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
