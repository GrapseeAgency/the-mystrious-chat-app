"""True original R5 rooted grass contact end replay; actual R6 raised round
side body and true coarse trunk local triangles drive earlier source fades.
No fake ground raised to hide roots, never resurrect old retired blades.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np,scipy
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r5-rounded-buttress-source-study";sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(R)]
from actual_petiole_lifetime_frame_source import PINS,read_inputs,AGES
from selective_native_key_read import extract_keys
def dig(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(k):
 assert np.__version__=="2.3.5" and scipy.__version__=="1.17.0"
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays
 from exact_local_crossing import local_face_triangles
 from grounded_tuft_field_r3 import contacts
 from r5_existing_turf_contact_source import inputs,witness,apply_records
 from r6_actual_basal_cambial_mantle import real_layout,mantle
 from r6_living_side_root_body_v2 import reshape
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,list(range(20)))
 rb=json.loads(r.read_bytes());g=B/"paired-fine-root-garden-r3-source-study";r4=B/"paired-r4-curvilinear-root-source-study";rows,ends4,fine=inputs(k,spec,g,r4);oldproof=R/f"{k}-r5-actual-existing-turf-contact-proof.json";r5=json.loads(oldproof.read_bytes())
 ends5=apply_records(rows,ends4,r5["earlier_actual_blade_contact_records"]);fade5,w5=witness(spec,rows,ends5);assert w5==r5["future_native_mesh_witness"] and all(w5[x]==rb["actual_grass"][x] for x in w5 if x in rb["actual_grass"])
 count=r5["actual_exact_old_r4_raw_contact_replayed"]["actual_prior_exact_basal_ring_count"];assert count==10;tri,_=local_face_triangles(len(keys[19]),off,flat,rids,trunk[:count][trunk[:count]>=0])
 oldkeys=[(age,keys[i])for i,age in enumerate(AGES)];old_c,old_w=contacts(spec,rows,tri,oldkeys)
 old_saved=r5["actual_new_rounded_root_source_contact"];assert old_w==old_saved,"actual exact original R5 raw turf physical contact replay"
 rp=P/f"{k}-R6-Actual-Side-Root-Mantle-All-Age-Stock-Proof.json";proof=json.loads(rp.read_bytes());assert not proof["failures"];expected={q["index"]:q["candidate_sha256"]for q in proof["all_age_witnesses"]if q["kind"]=="saved_key"}
 protect,near=real_layout(trunk,rids,hosts,off,flat);newkeys=[]
 for i,age in enumerate(AGES):
  q=keys[i];z,_=reshape(q,roots,meta,age,k);new,_=mantle(q,z,trunk,protect,near,age,k);assert dig(new)==expected[i],"actual stock geometry exact independent managed replay";newkeys.append((age,new))
 new_c,new_w=contacts(spec,rows,tri,newkeys);end6=np.minimum(ends5,new_c);records=[[int(rows[i][0]),int(rows[i][1]),float(x),float(y)]for i,(x,y)in enumerate(zip(ends5,end6))if y<x]
 assert np.array_equal(apply_records(rows,ends5,records),end6)
 fade6,w6=witness(spec,rows,end6);assert all(w6[x]==w5[x]for x in w5 if x!="fade_sha256") and np.all(fade6<=fade5)
 d={"schema":"anuxeve.rare-tree.r6-actual-original-grass-side-body-contact-source.v1","species":k,"actual_r5_parent_master_sha256":c["encoded_sha"],"actual_r5_stock_readback_sha256":c["readback_sha"],"actual_r5_prior_turf_source_proof_sha256":sha(oldproof),"actual_r6_geometry_proof_sha256":sha(rp),"actual_exact_r5_raw_contact_replayed":old_w,"actual_same_prior_basal_ring_count":count,"actual_r6_round_root_and_basal_contact":new_w,"actual_old_native_mesh_witness":w5,"actual_future_native_mesh_witness":w6,"actual_earlier_affected_blades":len(records),"actual_changed_fade_vertices":int(np.count_nonzero(fade6!=fade5)),"updated_earlier_root_contact_only_records":records,"future_contact_end_sha256":dig(end6),"all_existing_source_grass_except_earlier_contact_exact":True,"scope":"Actual existing physically rooted R5 grass positions/roles/clock retained; new R6 raised true round root body and near basal geometry source earlier physical contact only. No terrain move, hidden cosmetic grass mask or old retirement reset."}
 f=P/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json"
 with f.open("x")as q:json.dump(d,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),"earlier blades",len(records),flush=True)
if __name__=="__main__":run(sys.argv[1])
