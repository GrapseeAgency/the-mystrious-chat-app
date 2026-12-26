"""Exact R5 actual current adult source R6 rounded side body pilot, full
native original local + foreign affected-triangle strict gate. No native.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs
from selective_native_key_read import extract_keys
def run(k):
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays
 from root_r4_actual_section_read import metrics
 from exact_local_crossing import local_face_triangles,screen
 from paired_primary_collar_full_foreign_gate import fan_triangles,screen_with_prepared
 import r6_living_side_root_body_v2 as shape
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,[19]);old=keys[19];new,w=shape.reshape(old,roots,meta,1.,k);ch=np.flatnonzero(np.any(new!=old,axis=1));assert len(ch)>100 and np.all(np.isin(ch,rids)) and np.array_equal(old[hosts],new[hosts])
 tri,fs=local_face_triangles(c["vertices"],off,flat,rids,trunk[:9][trunk[:9]>=0]);alltri,allface=fan_triangles(off,flat);l=screen(new,tri,fs);g=screen_with_prepared(new,alltri,allface,ch)
 body=[]
 for root,row in zip(roots,w):
  q=np.asarray(root["rings"],np.int32);body.append({"axis":root["axis"],"actual_new_profile":row,"current_r5":metrics(old[q]),"future_r6":metrics(new[q])})
 z={"schema":"anuxeve.rare-tree.r6-native-side-rounded-root-adult-pilot.v1","species":k,"actual_r5_native_source":p,"candidate_native_adult_key_sha256":hashlib.sha256(new.tobytes()).hexdigest(),"changed_only_existing_root_vertices":len(ch),"old_exact_organ_hosts":len(hosts),"local_strict":l,"whole_original_foreign_affected":g,"actual_adult_physically_seated_body_sections":body,"scope":"Exact R5 actual original adult key geometry and candidate new model. Full original affected triangles and local strict source collision screen. True unchanged authored planar grade floor interval. No native or art acceptance."};f=P/f"{k}-R6-Actual-Root-Adult-Pilot-v2.json"
 with f.open("x")as q:json.dump(z,q,sort_keys=True,indent=2);q.write("\n")
 print(k,len(ch),l["strict_nonadjacent_cross_pairs"],g["strict_cross_pairs"],hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
if __name__=="__main__":run(sys.argv[1])
