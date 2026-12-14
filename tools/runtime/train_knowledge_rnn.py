#!/usr/bin/env python3
"""Train Octavian's knowledge RNN from the shared Chimera reviewed corpus."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
VENDOR=ROOT/"vendor/chimera-ii-os/source"
sys.path.insert(0,str(VENDOR))
from tools.cognition.trainable_rnn_lm import CharRNN,extract_strings
DB=ROOT/"data/neural/knowledge_database.json"
OUT=ROOT/"runtime/cognition/trained-knowledge-rnn.json"
def main():
 data=json.loads(DB.read_text(encoding="utf-8"))
 rows=[e for e in data.get("entries",[]) if e.get("review_status")=="seeded-reviewed"]
 corpus=[]
 for row in rows: extract_strings(row,corpus)
 corpus=list(dict.fromkeys(corpus))
 if len(corpus)<20: raise SystemExit("insufficient reviewed shared knowledge")
 chars=sorted(set("".join(corpus)+" \n"))
 model=CharRNN(chars,hidden=16,seed=7)
 losses=model.train(corpus,epochs=20,learning_rate=0.01)
 digest=hashlib.sha256("\n".join(corpus).encode("utf-8")).hexdigest()
 model.save(OUT,{"source":"data/neural/knowledge_database.json","reviewed_entries":len(rows),
  "training_sequences":len(corpus),"corpus_sha256":digest,"epochs":len(losses),
  "initial_mean_nll":losses[0],"final_mean_nll":losses[-1],"seed":7,
  "scope":"small character-level RNN; advisory scoring only; not an LLM"})
 loaded=CharRNN.load(OUT)
 if abs(loaded.score(corpus[0])-model.score(corpus[0]))>1e-8: raise SystemExit("checkpoint round-trip failed")
 print(json.dumps({"status":"trained-and-validated","entries":len(rows),"sequences":len(corpus),
  "loss_first":losses[0],"loss_last":losses[-1],"output":str(OUT)}))
if __name__=="__main__": main()
