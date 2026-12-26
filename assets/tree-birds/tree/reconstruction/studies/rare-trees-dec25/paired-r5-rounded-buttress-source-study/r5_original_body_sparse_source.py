"""Exact source-only per-age original round root coordinate records. Native
author need not load a second old .blend; same raw f32 values from exact
original native source, and future original current-R4 candidate SHA gate.
Each record is a real discrete original authored age, not binary splitting.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from r5_exact_native_inputs import B,HERE,AGES,actual_r4,R4
from r5_exact_original_root_body_read import read_original

def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def info(p):q=p.read_bytes();return {"bytes":len(q),"sha256":hashlib.sha256(q).hexdigest()}
def write(p,d):
 with p.open("x") as f:json.dump(d,f,sort_keys=True,separators=(",",":"),allow_nan=False);f.write("\n")
def body_indices(roots):
 ids=np.asarray([int(v) for r in roots for row in r["rings"] for v in row],dtype=np.int32)
 assert len(ids)==7*13*14 and len(np.unique(ids))==len(ids)
 return ids
def generate(k):
 assert np.__version__=="2.2.4"
 indices=list(range(13,20));keys,w,roots,rids,trunk,meta,dense,off,flat,roles,hosts,spec,m,rb=actual_r4(k,indices)
 original,old=read_original(k,indices);ids=body_indices(roots);proof=json.loads((HERE/f"{k}-r5-rounded-original-root-body-all-age-stock-proof.json").read_bytes());assert not proof["failures"]
 expected={r["index"]:r for r in proof["all_age_witnesses"] if r["kind"]=="saved_key"}
 import r5_rounded_original_root_body as geometry
 rows={}
 for i in indices:
  x=original[i][ids];orig=keys[i].copy();orig[ids]=x
  z,_=geometry.reshape(keys[i],orig,roots,meta,AGES[i],k);assert digest(z)==expected[i]["candidate_sha256"]
  n=f"{k}-original-native-root-body-age-{AGES[i]:.3f}.json";p=HERE/n
  write(p,{"schema":"anuxeve.rare-tree.actual-original-round-root-body-age-record.v1","species":k,"age":AGES[i],"index":i,"original_native_full_key_sha256":old["actual_exact_original_key_sha256s"][i-13],"original_native_root_index_sha256":digest(ids),"actual_original_root_subset_sha256":digest(x),"actual_original_root_subset_count":len(ids),"original_root_coordinates_f32":x.tolist()})
  rows[str(i)]={"file":n,**info(p),"candidate_stock_current_native_key_sha256":expected[i]["candidate_sha256"]}
 p=HERE/f"{k}-actual-original-root-body-record-manifest.json"
 write(p,{"schema":"anuxeve.rare-tree.actual-original-round-root-body-record-manifest.v1","species":k,"actual_r4_parent_master_sha256":R4[k]["encoded_sha"],"actual_source_original_body":old,"actual_original_root_vertex_ids":ids.tolist(),"actual_original_root_index_sha256":digest(ids),"records":rows,"scope":"Exact source current native candidate replayed from actual older original native root-ring f32 values plus unchanged actual R4 key body. Real discrete ages, no opaque format or native launch."})
 print(k,info(p))
def load_original_subset(k,roots,old,index,stage=HERE):
 if index<13:return old
 p=stage/f"{k}-actual-original-root-body-record-manifest.json";m=json.loads(p.read_bytes());ids=body_indices(roots)
 assert m["species"]==k and m["actual_original_root_vertex_ids"]==ids.tolist() and m["actual_original_root_index_sha256"]==digest(ids)
 q=m["records"][str(index)];rp=stage/q["file"];assert info(rp)=={i:q[i] for i in ("bytes","sha256")};r=json.loads(rp.read_bytes());x=np.asarray(r["original_root_coordinates_f32"],dtype=np.float32)
 assert r["index"]==index and r["age"]==AGES[index] and r["actual_original_root_subset_count"]==len(ids) and r["original_native_root_index_sha256"]==digest(ids) and x.shape==(len(ids),3) and digest(x)==r["actual_original_root_subset_sha256"]
 old2=old.copy();old2[ids]=x
 return old2
if __name__=="__main__":generate(sys.argv[1])
