"""Actual R5 exact native source R6 rounded side root and true coarse basal
mantle, all 20 saved native ages /19 linear midpoints. Stock NumPy arithmetic
with actual native previous source and both actual local/full original changed
triangle gates. Real source grid grade interval. No Blender launch.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs,AGES
from selective_native_key_read import extract_keys
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def run(k):
 need=np.__version__=="2.2.4";assert need
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays
 from root_r4_actual_section_read import metrics
 from exact_local_crossing import local_face_triangles,screen
 from paired_primary_collar_full_foreign_gate import fan_triangles,screen_with_prepared
 import r6_living_side_root_body_v2 as shape
 from r6_actual_basal_cambial_mantle import real_layout,mantle
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat);a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,list(range(20)))
 protect,near=real_layout(trunk,rids,hosts,off,flat);allowed=np.unique(np.r_[rids,trunk[trunk>=0]])
 tri,fs=local_face_triangles(c["vertices"],off,flat,rids,trunk[:16][trunk[:16]>=0]);alltri,allface=fan_triangles(off,flat)
 out={};rows=[];fails=[]
 def check(old,new,age,kind,index=None):
  ch=np.flatnonzero(np.any(new!=old,axis=1));assert np.all(np.isin(ch,allowed)) and np.array_equal(old[hosts],new[hosts])
  # All exact actual source changed root and true relief physical surfaces.
  l=screen(new,tri,fs)if len(ch)else None;g=screen_with_prepared(new,alltri,allface,ch)if len(ch)else None
  rr={"kind":kind,"age":age,"old_sha256":digest(old),"candidate_sha256":digest(new),"changed_existing_vertices":len(ch),"changed_root_vertices":int(np.count_nonzero(np.isin(ch,rids))),"changed_original_coarse_basal_trunk_vertices":int(np.count_nonzero(~np.isin(ch,rids))),"strict_gate":l,"whole_actual_changed_face_gate":g}
  if index is not None:rr["index"]=index
  if l and (l["strict_nonadjacent_cross_pairs"]or g["strict_cross_pairs"]):fails.append(rr)
  print(k,kind,round(age,5),len(ch),l["strict_nonadjacent_cross_pairs"]if l else 0,g["strict_cross_pairs"]if g else 0,flush=True);return rr
 for i in range(20):
  key=keys[i]
  old=key;rooted,w=shape.reshape(old,roots,meta,AGES[i],k);new,relief=mantle(old,rooted,trunk,protect,near,AGES[i],k);assert np.array_equal(rooted[protect],new[protect]);out[i]=new
  if i:
   age=.5*(AGES[i-1]+AGES[i]);aa=((keys[i-1].astype(float)+old.astype(float))*.5).astype(np.float32);bb=((out[i-1].astype(float)+new.astype(float))*.5).astype(np.float32);rows.append(check(aa,bb,age,"midpoint"))
  rows.append(check(old,new,AGES[i],"saved_key",i))
 adult=out[19];old=keys[19];adultpilot=P/f"{k}-R6-Actual-Side-Root-Mantle-Adult-Pilot.json";assert json.loads(adultpilot.read_bytes())["candidate_native_adult_key_sha256"]==digest(adult)
 body=[]
 for root in roots:
  q=np.asarray(root["rings"],np.int32);oldq=old[q].astype(float);newq=adult[q].astype(float);lo,hi=shape.tops_bounds(newq)
  body.append({"axis":root["axis"],"r5_original":metrics(oldq),"r6_new":metrics(newq),"actual_new_source_grade_conservative_top_m":lo.max(1).tolist(),"actual_new_source_grade_conservative_bottom_m":hi.min(1).tolist()})
 z={"schema":"anuxeve.rare-tree.r6-side-rounded-root-and-coarse-basal-mantle-all-age-native-source.v1","species":k,"actual_r5_parent_master_sha256":c["encoded_sha"],"actual_r5_parent_stock_readback_sha256":c["readback_sha"],"actual_current_native_key_source":p,"numpy":np.__version__,"exact_original_organ_hosts":len(hosts),"all_age_witnesses":rows,"actual_adult_key_sha256":digest(adult),"actual_adult_root_section_grade_body":body,"exact_adult_pilot_sha256":hashlib.sha256(adultpilot.read_bytes()).hexdigest(),"failures":fails,"scope":"Actual R5 original native source all 20 saved age and19 linear midpoint root/real coarse basal cambial geometry candidate. Only rooted existing root rings/collars and protected-away original lower trunk relief. Same existing authored terrain, deep roots, organ host and topology. Full strict actual affected local and all original foreign triangle source screen. Optical or native acceptance not claimed."}
 f=P/f"{k}-R6-Actual-Side-Root-Mantle-All-Age-Stock-Proof.json"
 with f.open("x")as q:json.dump(z,q,sort_keys=True,separators=(",",":"));q.write("\n")
 print(k,"COMPLETE failures",len(fails),"sha",hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
if __name__=="__main__":run(sys.argv[1])
