#!/usr/bin/env python3
"""Train Octavian's local advisory RNN from reviewed OS knowledge."""
from __future__ import annotations
import hashlib, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
VENDOR=ROOT/"vendor/chimera-ii-os/source"
sys.path.insert(0,str(VENDOR))
from tools.cognition.trainable_rnn_lm import CharRNN, extract_strings, select_training_sequences
SOURCES=[ROOT/"data/neural/knowledge_database.json",ROOT/"runtime/cognition/shared_curated_knowledge.json"]
OUT=ROOT/"runtime/cognition/trained-knowledge-rnn.json"
REGISTRY=ROOT/"runtime/cognition/training_runs.json"
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 corpus=[]
 for path in SOURCES:
  if not path.is_file(): raise SystemExit("missing reviewed training source: "+str(path))
  extract_strings(json.loads(path.read_text(encoding="utf-8")),corpus)
 corpus=list(dict.fromkeys(corpus))
 available_sequences=len(corpus)
 corpus=select_training_sequences(corpus,64)
 if len(corpus)<30: raise SystemExit("insufficient reviewed corpus; refusing to train")
 chars=sorted(set("".join(corpus)+" \n"))
 model=CharRNN(chars,hidden=16,seed=17)
 losses=model.train(corpus,epochs=12,learning_rate=0.01)
 dataset_hash=hashlib.sha256(b"".join(p.read_bytes() for p in SOURCES)).hexdigest()
 model.save(OUT,{"sources":[str(p.relative_to(ROOT)) for p in SOURCES],"training_sequences":len(corpus),"available_training_sequences":available_sequences,"max_sequences":64,
  "corpus_sha256":dataset_hash,"epochs":len(losses),"initial_mean_nll":losses[0],
  "final_mean_nll":losses[-1],"seed":17,"hidden_size":16,
  "scope":"small character-level vanilla RNN; advisory scoring only; not an LLM"})
 loaded=CharRNN.load(OUT)
 if abs(loaded.score(corpus[0])-model.score(corpus[0]))>1e-8: raise SystemExit("checkpoint round-trip failed")
 run_id=os.environ.get("GITHUB_RUN_ID")
 run={"run_id":int(run_id) if run_id else None,
  "run_url":("https://github.com/"+os.environ["GITHUB_REPOSITORY"]+"/actions/runs/"+run_id) if run_id else None,
  "status":"trained-and-roundtrip-validated","model_family":"RNN",
  "architecture":"character-level vanilla RNN","model_file":"runtime/cognition/trained-knowledge-rnn.json",
  "checkpoint_sha256":sha(OUT),"dataset_sha256":dataset_hash,
  "training":{"training_sequences":len(corpus),"vocabulary":len(chars),"hidden_size":16,
   "epochs":len(losses),"loss_first":losses[0],"loss_last":losses[-1],"seed":17},
  "scope":"advisory knowledge-text scoring only; no command execution authority"}
 REGISTRY.parent.mkdir(parents=True,exist_ok=True)
 reg=json.loads(REGISTRY.read_text(encoding="utf-8"))
 reg.setdefault("runs",[])
 if not any(x.get("run_id")==run["run_id"] and run["run_id"] is not None for x in reg["runs"]): reg["runs"].append(run)
 reg["latest_local_knowledge_rnn"]=run
 REGISTRY.write_text(json.dumps(reg,indent=2)+"\n",encoding="utf-8")
 (ROOT/"runtime/cognition/training_run_latest.json").write_text(json.dumps(run,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"status":run["status"],"sequences":len(corpus),"loss_first":losses[0],"loss_last":losses[-1],"checkpoint_sha256":run["checkpoint_sha256"]}))
if __name__=="__main__": main()
