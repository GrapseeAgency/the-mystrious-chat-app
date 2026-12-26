"""Exact actual R5 adult rounded root and real coarse bark mantle pilot.
Full original affected-triangle strict contact test. Source only.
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
 from r6_actual_basal_cambial_mantle import real_layout,mantle
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,[19]);old=keys[19]
 new,w=shape.reshape(old,roots,meta,1.,k);protect,near=real_layout(trunk,rids,hosts,off,flat);final,relief=mantle(old,new,trunk,protect,near,1.,k);ch=np.flatnonzero(np.any(final!=old,axis=1));assert len(ch)>100 and len(relief)>30 and np.array_equal(old[hosts],final[hosts]) and np.array_equal(new[protect],final[protect])
 tri,fs=local_face_triangles(c["vertices"],off,flat,rids,trunk[:16][trunk[:16]>=0]);alltri,allface=fan_triangles(off,flat);l=screen(final,tri,fs);g=screen_with_prepared(final,alltri,allface,ch)
 body=[]
 for root,row in zip(roots,w):
  q=np.asarray(root["rings"],np.int32);body.append({"axis":root["axis"],"actual_new_profile":row,"current_r5":metrics(old[q]),"future_r6":metrics(final[q])})
 dz=np.linalg.norm(final[relief].astype(float)-old[relief],axis=1)*1000
 z={"schema":"anuxeve.rare-tree.r6-side-root-coarse-mantle-native-adult-pilot.v1","species":k,"actual_r5_native_source":p,"candidate_native_adult_key_sha256":hashlib.sha256(final.tobytes()).hexdigest(),"changed_original_root_vertices":int(np.count_nonzero(np.isin(ch,rids))),"changed_only_protected_away_real_trunk_vertices":len(relief),"actual_coarse_radial_relief_mm_p05_p50_p95_max":np.r_[np.percentile(dz,[5,50,95]),dz.max()].tolist(),"unchanged_actual_root_parent_and_organ_addresses_sha256":hashlib.sha256(new[protect].tobytes()).hexdigest(),"old_exact_organ_hosts":len(hosts),"local_strict":l,"whole_original_foreign_affected":g,"actual_adult_physically_seated_body_sections":body,"scope":"Exact R5 adult key. Real existing rounded side roots and small actual basal trunk tissue radial geometry, fine material relief separately. No old rim, leaf/flower host, mesh topology or native source alteration."};f=P/f"{k}-R6-Actual-Side-Root-Mantle-Adult-Pilot.json"
 with f.open("x")as q:json.dump(z,q,sort_keys=True,indent=2);q.write("\n")
 print(k,len(ch),len(relief),dz.max(),l["strict_nonadjacent_cross_pairs"],g["strict_cross_pairs"],hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
if __name__=="__main__":run(sys.argv[1])
