"""Exact stock-NumPy replay of source-proved R6 new physical meadow.
No SciPy or native application on import; source rows and actual full mesh
must equal independent source contact certificate before native author."""
from __future__ import annotations
import json,hashlib,runpy
from pathlib import Path
import numpy as np
from real_near_meadow_clumped_grass import centers,mesh,witness,digest
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replay(B,k,spec,proof):
 from r5_existing_turf_contact_source import inputs,witness as oldw,apply_records
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";G=B/"paired-fine-root-garden-r3-source-study";R4=B/"paired-r4-curvilinear-root-source-study"
 old,ends4,oldf=inputs(k,spec,G,R4);a=R5/f"{k}-r5-actual-existing-turf-contact-proof.json";b=R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json";q=json.loads(a.read_bytes());z=json.loads(b.read_bytes());ends5=apply_records(old,ends4,q["earlier_actual_blade_contact_records"]);ends6=apply_records(old,ends5,z["updated_earlier_root_contact_only_records"]);oldfade,w6=oldw(spec,old,ends6)
 assert sha(b)==proof["actual_exact_old_r6_turf_proof_sha256"] and w6==z["actual_future_native_mesh_witness"]==proof["actual_exact_old_native_grass_source_witness"]
 rows,sites,patches=centers(spec,old,ends6);end=np.full(len(rows),2.,float);idx={(int(q[0]),int(q[1])):i for i,q in enumerate(rows)}
 for j,l,e in proof["actual_new_contact_records"]:i=idx[int(j),int(l)];assert end[i]==2. and 0.<=e<1.5;end[i]=e
 assert digest(np.asarray(rows,float))==proof["actual_new_source_rows_sha256"] and digest(np.asarray(sites,float))==proof["actual_new_source_patch_centres_sha256"] and digest(end)==proof["actual_new_full_contact_ends_sha256"] and witness(spec,rows,end)==proof["actual_new_source_native_mesh_witness"]
 return rows,end
if __name__=="__main__":
 import sys
 P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/q)for q in ("paired-r6-real-rounded-root-grade-source-study","paired-r5-rounded-buttress-source-study","grounded-cambial-pair-v52-v41-source","paired-r4-curvilinear-root-source-study","paired-fine-root-garden-r3-source-study","grounded-living-meadow-source-study","cambial-optional-ground-source-study","asymmetric-grounded-root-bark-source-study")]
 assert np.__version__=="2.2.4"
 for k,old in ((sys.argv[1],{"ginkgo":"autumn-gold-ginkgo-v51-cambial-crown","sweetgum":"american-sweetgum-v4-cambial-crown"}[sys.argv[1]]),):
  sys.path.insert(0,str(B/old));s=runpy.run_path(str(B/old/"botanical_presets.py"))["SPEC"][k];f=P/f"{k}-Actual-R6-Living-Meadow-Folded-Blades-True-Floor-Contact-v3-Proof.json";proof=json.loads(f.read_bytes());rows,end=replay(B,k,s,proof)
  d={"species":k,"numpy":np.__version__,"actual_contact_proof_sha256":sha(f),"actual_new_stock_native_blade_count":len(rows),"exact_new_native_mesh_witness":proof["actual_new_source_native_mesh_witness"],"all_original_r6_grass_reproduced":True,"scope":"Exact current R6 old native source grass and newly contact-gated physical meadow source replay under stock native NumPy. No native Blender launch or optics."};out=P/f"{k}-Actual-R6-New-Meadow-True-Floor-v3-Native-Stock-224-Proof.json"
  with out.open("x")as q:json.dump(d,q,sort_keys=True,indent=2);q.write("\n")
  print(k,len(rows),sha(out),flush=True)
