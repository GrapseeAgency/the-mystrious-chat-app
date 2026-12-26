"""Actual current native R7 broader base exact source, new young-root
correction from proven exact R6 early tissue. Full 39 actual source ages
and native f32 linear midpoint geometry, same old topology/hosts and all
mature R7 source keys unchanged. No native author/optical launch."""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-native-r7-curved-true-root-surface-source-study"))
from actual_r7_root_strip_source_pilot import read_inputs,AGES,extract_keys,source_arrays,local_face_triangles,screen,screen_with_prepared,fan_triangles,sha,digest
from ginkgo_young_root_birth_physical_geometry import reshape
from read_actual_r7_broad_foot_native_keys import actual
def inputs():
 k="ginkgo";_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];a=B/"autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-author-first"/"Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6.blend";r=B/"autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-reopen-first"/"Native-Lifecycle-Readback.json";old,pold=extract_keys(a,r,n,[19]);keys,p=actual(k,list(range(20)));roots,rids,trunk,_=source_arrays(meta,dense,off,flat);return meta,off,flat,roles,hosts,spec,roots,rids,trunk,keys,old[19],p,pold
def run():
 meta,off,flat,roles,hosts,spec,roots,rids,trunk,keys,oldadult,p,pold=inputs();tri,fs=local_face_triangles(len(oldadult),off,flat,rids,trunk[:16][trunk[:16]>=0]);alltri,allface=fan_triangles(off,flat);prior=P/"ginkgo-Actual-R6-Young-Root-Birth-Physical-Correction-Source-Pilot.json";d=json.loads(prior.read_bytes());expected={(q["kind"],q["age"]):q for q in d["actual_source_rows"]};assert not d["failures"];rec=[];fail=[];prev=None
 def check(old,new,age,kind,ix,detail=None):
  ch=np.flatnonzero(np.any(old!=new,axis=1));assert np.all(np.isin(ch,rids))and not np.any(np.isin(ch,hosts))
  if age<=.345:
   q=expected[(kind,age)];assert digest(old)==q["actual_old_native_key_sha256"] and digest(new)==q["actual_new_physical_young_root_key_sha256"],"exact current R7 same original prior early source and exact proven real R6 correction"
  if age>=.345:assert np.array_equal(old,new)
  w=screen(new,tri,fs);full=screen_with_prepared(new,alltri,allface,ch)if len(ch)and not w["strict_nonadjacent_cross_pairs"]else None
  q={"index":ix,"age":age,"kind":kind,"actual_old_R7_key_sha256":digest(old),"actual_new_native_candidate_key_sha256":digest(new),"actual_changed_original_root_vertices":len(ch),"raw_same_local_strict":w,"actual_whole_changed_source_strict":full}
  if detail is not None:q["physical_source_young_root_body"]=detail
  if w["strict_nonadjacent_cross_pairs"]or (len(ch)and (full is None or full["strict_cross_pairs"])):fail.append(q)
  rec.append(q);print(age,kind,"changed",len(ch),"local",w["strict_nonadjacent_cross_pairs"],"global",full["strict_cross_pairs"]if full else None,flush=True)
 for i,age in enumerate(AGES):
  old=keys[i];new,details=reshape(old,oldadult,roots,trunk,hosts,age)
  if i:
   x=((keys[i-1].astype(float)+old.astype(float))*.5).astype(np.float32);z=((prev.astype(float)+new.astype(float))*.5).astype(np.float32);check(x,z,(AGES[i-1]+age)*.5,"midpoint",i, None)
  check(old,new,age,"saved",i,details);prev=new
 out=P/"ginkgo-Actual-R7-Full-39-Age-Young-Root-Birth-Physical-Correction-Source-Proof.json"
 with out.open("x")as f:json.dump({"species":"ginkgo","actual_current_R7_independent_native":p,"actual_old_R6_adult_reference":pold,"exact_proven_prior_early_geometry_sha256":sha(prior),"actual_full_39_source_rows":rec,"failures":fail,"scope":"Actual current R7 broader root foot original stored all 20 f32 key and 19 native midpoint source. Early geometry exact prior proven correction; all later original R7 native geometry and all original donors/host addresses retained. No native or optical signoff."},f,sort_keys=True,indent=2);f.write("\n")
 print(sha(out),"failures",len(fail),flush=True)
if __name__=="__main__":run()
