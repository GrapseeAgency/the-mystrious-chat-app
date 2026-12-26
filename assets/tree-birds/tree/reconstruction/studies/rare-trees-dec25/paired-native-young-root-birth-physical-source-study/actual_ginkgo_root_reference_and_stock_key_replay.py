"""Exact actual R6 adult native root directional reference with independent
stock NumPy replay on the actual current native R7 20 source keys. Only seven
numeric original physical root directions are needed by root native author;
no second original Blender master opened in that native process."""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
from actual_r7_ginkgo_full_age_young_root_birth_source import inputs,AGES,digest,sha
from ginkgo_young_root_birth_physical_geometry_v2 import reshape,reference_dirs
def run():
 assert np.__version__=="2.2.4"
 meta,off,flat,roles,hosts,spec,roots,rids,trunk,keys,adult,p,pold=inputs();proof=P/"ginkgo-Actual-R7-Full-39-Age-Young-Root-Birth-Physical-Correction-Source-Proof.json";z=json.loads(proof.read_bytes());assert not z["failures"]
 dirs=reference_dirs(adult,roots);d={str(i):[q.tolist()for q in v]for i,v in dirs.items()};reference={"species":"ginkgo","actual_R6_original_adult_source_sha256":digest(adult),"actual_original_R6_source":pold,"original_exact_native_root_direction_reference":d,"scope":"Only actual seven original adult R6 source root direction vectors, exact native existing source; no guessed geometry."}
 ref=P/"ginkgo-Actual-Original-R6-Root-Directional-Reference.json"
 with ref.open("x")as f:json.dump(reference,f,sort_keys=True,indent=2);f.write("\n")
 # Exact JSON f64 roundtrip used by native authorized source author.
 got=json.loads(ref.read_bytes())["original_exact_native_root_direction_reference"];assert all(np.array_equal(np.asarray(got[str(i)][j],float),v[j])for i,v in dirs.items()for j in (0,1))
 expected={q["index"]:q for q in z["actual_full_39_source_rows"]if q["kind"]=="saved"};rows=[]
 for i,a in enumerate(AGES):
  old=keys[i];x,detail=reshape(old,got,roots,trunk,hosts,a);w=expected[i];assert digest(old)==w["actual_old_R7_key_sha256"] and digest(x)==w["actual_new_native_candidate_key_sha256"] and np.array_equal(x[hosts],old[hosts]);rows.append({"index":i,"age":a,"actual_stock_candidate_sha256":digest(x),"changed":int(np.count_nonzero(np.any(x!=old,axis=1)))})
 out=P/"ginkgo-Actual-R7-Young-Root-Birth-Stock-224-Exact-Key-Replay.json"
 with out.open("x")as f:json.dump({"species":"ginkgo","numpy":np.__version__,"actual_current_R7_independent_native":p,"actual_native_source_full_age_strict_proof_sha256":sha(proof),"actual_exact_original_reference_sha256":sha(ref),"actual_20_original_stock_replay_rows":rows,"scope":"Exact stock NumPy f32 key replay of proven 39-date source candidate. Native author source can reuse exact seven original reference vectors, actual R7 old keys and unchanged older host addresses."},f,sort_keys=True,indent=2);f.write("\n")
 print("reference",sha(ref),"stock replay",sha(out),flush=True)
if __name__=="__main__":run()
