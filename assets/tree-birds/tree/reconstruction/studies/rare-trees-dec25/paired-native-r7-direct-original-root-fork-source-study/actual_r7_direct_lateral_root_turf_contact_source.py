"""Actual stock-rooted R7 original meadow plus physically welded new lateral
roots. True full existing source terrain-grid triangle/grass wind envelope,
all 39 actual source ages. Original source soil/grass geometry unchanged;
only genuinely earlier new wood contact may update existing fade. No native."""
import sys,json
from pathlib import Path
import numpy as np,scipy
P=Path(__file__).resolve().parent;B=P.parent;Y=B/"paired-native-young-root-birth-physical-source-study";sys.path[:0]=[str(Y),str(B/"paired-native-r7-curved-true-root-surface-source-study"),str(B/"paired-native-r7-grounded-trunk-flare-source-study")]
from actual_r7_root_strip_source_pilot import read_inputs,AGES,source_arrays,local_face_triangles,sha,digest
from read_actual_r7_broad_foot_native_keys import actual
from ginkgo_young_root_birth_physical_geometry_v2 import reshape as young
from direct_original_root_fork_geometry_v4 import layout,reshape
from r7_actual_broad_root_foot_old_turf_contact_source import contact
from r5_existing_turf_contact_source import inputs,witness,apply_records
def run(k):
 assert np.__version__=="2.3.5"and scipy.__version__=="1.17.0"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);keys,p=actual(k,list(range(20)));adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(adult);params,O,F,M,aff,v=layout(roots,adult,off,flat,roles);proof=P/f"{k}-Actual-Current-R7-Direct-Physical-Visible-Lateral-Root-Full-Source-Pilot.json";d=json.loads(proof.read_bytes());assert not d["failures"]and d["actual_source_topology_sha256"]=={"offset":digest(O),"indices":digest(F),"roles":digest(M)};exp={q["index"]:q for q in d["actual_all_source_gate_rows"]if q["kind"]=="saved"};refs=None
 if k=="ginkgo":refs=json.loads((Y/"ginkgo-Actual-Original-R6-Root-Directional-Reference.json").read_bytes())["original_exact_native_root_direction_reference"]
 oldtri,_=local_face_triangles(nv,off,flat,rids,trunk[:10][trunk[:10]>=0]);newtri,_=local_face_triangles(v,O,F,np.r_[rids,np.arange(nv,v,dtype=np.int32)],trunk[:10][trunk[:10]>=0]);new=[]
 for i,a in enumerate(AGES):
  base=young(keys[i],refs,roots,trunk,hosts,a)[0]if k=="ginkgo"else keys[i];x,w=reshape(base,params,v,a);assert digest(x)==exp[i]["actual_new_lateral_root_candidate_sha256"];new.append((a,x))
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";R7=B/"paired-native-r7-grounded-trunk-flare-source-study";rows,ends4,fine=inputs(k,spec,G,R4)
 x5=R5/f"{k}-r5-actual-existing-turf-contact-proof.json";x6=R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json";x7=R7/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json";z5=json.loads(x5.read_bytes());z6=json.loads(x6.read_bytes());z7=json.loads(x7.read_bytes());ends5=apply_records(rows,ends4,z5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,z6["updated_earlier_root_contact_only_records"]);ends7=apply_records(rows,ends6,z7["actual_earlier_original_blade_contact_rows"]);fade7,w7=witness(spec,rows,ends7);assert w7==z7["actual_new_native_grass_witness"]
 before,w0=contact(spec,rows,oldtri,[(a,keys[i])for i,a in enumerate(AGES)]);after,w1=contact(spec,rows,newtri,new);ends=np.minimum(ends7,np.where(after<before,after,ends7));record=[[int(rows[i][0]),int(rows[i][1]),float(x),float(y)]for i,(x,y)in enumerate(zip(ends7,ends))if y<x];assert np.array_equal(apply_records(rows,ends7,record),ends);fade,w=witness(spec,rows,ends);assert np.all(fade<=fade7)and all(w[n]==v for n,v in w7.items()if n!="fade_sha256")
 z={"schema":"anuxeve.rare-tree.r7-direct-lateral-root-existing-ground-turf-source.v1","species":k,"actual_current_R7_master_sha256":p["actual_R7_native_master_sha256"],"actual_current_R7_stock_readback_sha256":p["actual_R7_native_readback_sha256"],"actual_old_R7_turf_source_proof_sha256":sha(x7),"actual_new_direct_lateral_root_source_proof_sha256":sha(proof),"actual_old_native_turf_witness":w7,"actual_new_native_turf_witness":w,"actual_original_true_native_floor_contact_source":w0,"actual_new_true_native_floor_contact_source":w1,"actual_new_earlier_original_blade_contact_rows":record,"actual_new_contact_end_sha256":digest(ends),"actual_new_earlier_physical_root_contact_rows":int(np.count_nonzero(after<before)),"actual_new_earlier_fade_rows":len(record),"actual_changed_fade_vertices":int(np.count_nonzero(fade!=fade7)),"scope":"Exact existing actual R7 native turf and source proof actual new direct lateral root shape. True original terrain-grid root face envelope and old grass wind footprint all 39 original source dates, no soil/camera alteration or native."}
 out=P/f"{k}-Actual-R7-Direct-Lateral-Root-True-Turf-Contact-Source-Proof.json"
 with out.open("x")as f:json.dump(z,f,sort_keys=True,indent=2);f.write("\n")
 print(k,sha(out),"earlier physically",z["actual_new_earlier_physical_root_contact_rows"],"earlier fade",len(record),flush=True)
if __name__=="__main__":run(sys.argv[1])
