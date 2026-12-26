"""Actual R6 native old Ginkgo young root source physical correction pilot.
All original welded topology/host IDs exact. Check same unmodified full
local root/trunk and global changed-face source geometry strict gates.
"""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-native-r7-curved-true-root-surface-source-study"))
from actual_r7_root_strip_source_pilot import read_inputs,AGES,extract_keys,source_arrays,local_face_triangles,screen,screen_with_prepared,fan_triangles,sha,digest
from ginkgo_young_root_birth_physical_geometry import reshape
def run():
 k="ginkgo";_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];a=B/"autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-author-first"/"Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6.blend";r=B/"autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-reopen-first"/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,list(range(10))+[19]);adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);tri,fs=local_face_triangles(len(adult),off,flat,rids,trunk[:16][trunk[:16]>=0]);alltri,allface=fan_triangles(off,flat);rec=[];fail=[];prev=None
 def check(old,new,age,kind,detail=None):
  ch=np.flatnonzero(np.any(old!=new,axis=1));need=np.all(np.isin(ch,rids))and not np.any(np.isin(ch,hosts));assert need
  w=screen(new,tri,fs);full=screen_with_prepared(new,alltri,allface,ch)if len(ch)and not w["strict_nonadjacent_cross_pairs"] else None
  q={"age":age,"kind":kind,"actual_old_native_key_sha256":digest(old),"actual_new_physical_young_root_key_sha256":digest(new),"actual_changed_original_root_vertices":len(ch),"raw_same_local_strict":w,"actual_whole_changed_source_strict":full}
  if detail is not None:q["physical_source_young_root_body"]=detail
  if w["strict_nonadjacent_cross_pairs"]or (full is not None and full["strict_cross_pairs"]):fail.append(q)
  rec.append(q);print(round(age,6),kind,"changed",len(ch),"local",w["strict_nonadjacent_cross_pairs"],"global",full["strict_cross_pairs"]if full else None,flush=True)
 for i in range(10):
  old=keys[i];new,details=reshape(old,adult,roots,trunk,hosts,AGES[i])
  if i:
   x=((keys[i-1].astype(float)+old.astype(float))*.5).astype(np.float32);z=((prev.astype(float)+new.astype(float))*.5).astype(np.float32);check(x,z,(AGES[i-1]+AGES[i])*.5,"midpoint")
  check(old,new,AGES[i],"saved",details);prev=new
 out=P/"ginkgo-Actual-R6-Young-Root-Birth-Physical-Correction-Source-Pilot.json"
 with out.open("x")as f:json.dump({"species":k,"actual_exact_R6_native_source":p,"actual_source_old_young_census_sha256":sha(P/"ginkgo-Actual-R6-Original-Young-Root-Birth-Source-Census.json"),"actual_source_rows":rec,"failures":fail,"scope":"Actual existing native original seven young roots/collars physical birth source; source-only strict raw local and whole affected face gate; no native or optical claim."},f,sort_keys=True,indent=2);f.write("\n")
 print(sha(out),"failures",len(fail),flush=True)
if __name__=="__main__":run()
