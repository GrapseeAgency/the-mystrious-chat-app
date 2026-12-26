"""Actual current R7 native existing meadow bind for physically corrected
young original Ginkgo roots. Same original true floor conservative triangle
envelope, exact R7 rooted prior grass field, all 39 age samples. No native."""
import sys,json
from pathlib import Path
import numpy as np,scipy
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-native-r7-grounded-trunk-flare-source-study"))
from actual_r7_rooted_trunk_foot_native_source_pilot import local_face_triangles
from r7_actual_broad_root_foot_old_turf_contact_source import contact
from r5_existing_turf_contact_source import inputs as meadow_inputs,witness,apply_records
from actual_r7_ginkgo_full_age_young_root_birth_source import inputs,AGES,digest,sha
from ginkgo_young_root_birth_physical_geometry_v2 import reshape
def run():
 assert np.__version__=="2.3.5"and scipy.__version__=="1.17.0"
 k="ginkgo";meta,off,flat,roles,hosts,spec,roots,rids,trunk,keys,adult,p,pold=inputs();tri,_=local_face_triangles(len(adult),off,flat,rids,trunk[:10][trunk[:10]>=0])
 proof=P/"ginkgo-Actual-R7-Full-39-Age-Young-Root-Birth-Physical-Correction-Source-Proof.json";d=json.loads(proof.read_bytes());reference=P/"ginkgo-Actual-Original-R6-Root-Directional-Reference.json";refs=json.loads(reference.read_bytes())["original_exact_native_root_direction_reference"];assert not d["failures"];exp={q["index"]:q["actual_new_native_candidate_key_sha256"]for q in d["actual_full_39_source_rows"]if q["kind"]=="saved"}
 new=[]
 for i,a in enumerate(AGES):
  z,detail=reshape(keys[i],refs,roots,trunk,hosts,a);assert digest(z)==exp[i];new.append((a,z))
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";R7=B/"paired-native-r7-grounded-trunk-flare-source-study"
 rows,ends4,fine=meadow_inputs(k,spec,G,R4);p5=R5/f"{k}-r5-actual-existing-turf-contact-proof.json";p6=R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json";p7=R7/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json";a5=json.loads(p5.read_bytes());a6=json.loads(p6.read_bytes());a7=json.loads(p7.read_bytes());ends5=apply_records(rows,ends4,a5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,a6["updated_earlier_root_contact_only_records"]);ends7=apply_records(rows,ends6,a7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7)
 rb=B/"autumn-gold-ginkgo-v52r7f-broad-root-foot-native-reopen-first"/"Native-Lifecycle-Readback.json";native=json.loads(rb.read_bytes());assert sha(rb)==p["actual_R7_native_readback_sha256"]and w7==a7["actual_new_native_grass_witness"]and all(w7[q]==v for q,v in native["actual_native_grass"].items()if q in w7)
 before,w0=contact(spec,rows,tri,[(a,keys[i])for i,a in enumerate(AGES)]);after,w1=contact(spec,rows,tri,new)
 # Never undo an already earlier physical root contact; only a newly
 # introduced true same-grid bound can alter the prior R7 blade fade.
 ends=np.minimum(ends7,np.where(after<before,after,ends7));rec=[[int(rows[i][0]),int(rows[i][1]),float(x),float(y)]for i,(x,y)in enumerate(zip(ends7,ends))if y<x]
 assert np.array_equal(apply_records(rows,ends7,rec),ends);fade,w=witness(spec,rows,ends);assert all(w[q]==v for q,v in w7.items()if q!="fade_sha256")and np.all(fade<=fade7)
 z={"schema":"anuxeve.rare-tree.r8-young-root-actual-R7-existing-turf-contact-source.v1","species":k,"actual_current_R7_master_sha256":p["actual_R7_native_master_sha256"],"actual_current_R7_readback_sha256":p["actual_R7_native_readback_sha256"],"actual_old_R7_turf_proof_sha256":sha(p7),"actual_new_young_root_geometry_proof_sha256":sha(proof),"actual_exact_root_reference_sha256":sha(reference),"actual_old_R7_native_meadow_source_witness":w7,"actual_new_native_meadow_source_witness":w,"actual_old_true_floor_contact_source":w0,"actual_new_true_floor_contact_source":w1,"actual_new_earlier_original_blade_contact_rows":rec,"actual_new_contact_end_sha256":digest(ends),"actual_new_earlier_physical_contact_rows":int(np.count_nonzero(after<before)),"actual_new_earlier_affected_blades":len(rec),"actual_changed_fade_vertices":int(np.count_nonzero(fade!=fade7)),"scope":"Actual native exact R7 original grass/soil and real newly corrected young root exact geometry. Original old physical fade retained, only genuine new earlier true same-grid root contact can change older grass row, all 39 source dates."}
 out=P/"ginkgo-Actual-R7-Young-Root-Birth-True-Turf-Contact-Source-Proof.json"
 with out.open("x")as f:json.dump(z,f,sort_keys=True,indent=2);f.write("\n")
 print(sha(out),"new earlier",z["actual_new_earlier_physical_contact_rows"],"new fade",len(rec),flush=True)
if __name__=="__main__":run()
