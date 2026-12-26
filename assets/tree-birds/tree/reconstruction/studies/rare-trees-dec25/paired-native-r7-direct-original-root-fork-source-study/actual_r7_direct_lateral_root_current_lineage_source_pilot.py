"""Actual current R7 masters direct physically visible welded native lateral
root source pilot. Sweetgum current original source unchanged. Ginkgo
additionally composes exact source-proven physical young root birth (not
native authored yet) to eliminate the actual prior early source crossings.
Current later original R7 shape keys and all host IDs retained. No Blender.
"""
import sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;Y=B/"paired-native-young-root-birth-physical-source-study";sys.path[:0]=[str(Y),str(B/"paired-native-r7-curved-true-root-surface-source-study")]
from actual_r7_root_strip_source_pilot import read_inputs,AGES,source_arrays,local_face_triangles,screen,screen_with_prepared,fan_triangles,face_topology,sha,digest
from read_actual_r7_broad_foot_native_keys import actual
from ginkgo_young_root_birth_physical_geometry_v2 import reshape as young
from direct_original_root_fork_geometry_v4 import layout,reshape
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);keys,p=actual(k,list(range(20)));adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(adult);params,O,F,M,aff,v=layout(roots,adult,off,flat,roles);tp=face_topology(O,F);assert tp["nonmanifold_edges"]==tp["winding_bad"]==0
 youngproof=None;expected=None
 if k=="ginkgo":
  youngproof=Y/"ginkgo-Actual-R7-Full-39-Age-Young-Root-Birth-Physical-Correction-Source-Proof.json";d=json.loads(youngproof.read_bytes());refs=json.loads((Y/"ginkgo-Actual-Original-R6-Root-Directional-Reference.json").read_bytes())["original_exact_native_root_direction_reference"];assert not d["failures"];expected={q["index"]:q["actual_new_native_candidate_key_sha256"]for q in d["actual_full_39_source_rows"]if q["kind"]=="saved"}
 ch=np.arange(nv,v,dtype=np.int32);tri,fs=local_face_triangles(v,O,F,np.r_[rids,ch],trunk[:16][trunk[:16]>=0]);alltri,allface=fan_triangles(O,F);results=[];bad=[]
 def check(old,base,new,age,kind,i,w=None):
  assert np.array_equal(new[:nv],base)and np.array_equal(new[hosts],old[hosts])
  mod=np.flatnonzero(np.any(old!=base,axis=1));assert np.all(np.isin(mod,rids));changed=np.r_[mod,ch];loc=screen(new,tri,fs);full=screen_with_prepared(new,alltri,allface,changed)if not loc["strict_nonadjacent_cross_pairs"]else None
  q={"index":i,"age":age,"kind":kind,"actual_original_R7_native_sha256":digest(old),"actual_same_original_root_body_after_proven_young_source_sha256":digest(base),"actual_new_lateral_root_candidate_sha256":digest(new),"actual_changed_existing_original_root_vertices":len(mod),"raw_same_local_strict":loc,"actual_global_all_changed_source_strict":full}
  if w is not None:q["actual_physical_new_lateral_root_sections"]=w
  if loc["strict_nonadjacent_cross_pairs"]or full is None or full["strict_cross_pairs"]:bad.append(q)
  results.append(q);print(k,age,kind,"local",loc["strict_nonadjacent_cross_pairs"],"global",full["strict_cross_pairs"]if full else"held",flush=True)
 # Actual adult source anatomy early check first; then complete actual 39
 # stock source dates including the old preexisting early defect interval.
 new,w=reshape(adult,params,v,1.);check(adult,adult,new,1.,"adult_first",19,w)
 prev=prevbase=None
 for i,age in enumerate(AGES):
  old=keys[i];base=young(old,refs,roots,trunk,hosts,age)[0]if k=="ginkgo"else old
  if expected is not None:assert digest(base)==expected[i]
  new,w=reshape(base,params,v,age)
  if i:
   x=((keys[i-1].astype(float)+old.astype(float))*.5).astype(np.float32);y=((prevbase.astype(float)+base.astype(float))*.5).astype(np.float32);z=((prev.astype(float)+new.astype(float))*.5).astype(np.float32);check(x,y,z,(AGES[i-1]+age)*.5,"native_midpoint",i)
  check(old,base,new,age,"saved",i,w);prev=new;prevbase=base
 out=P/f"{k}-Actual-Current-R7-Direct-Physical-Visible-Lateral-Root-Full-Source-Pilot.json";d={"schema":"anuxeve.rare-tree.r7-direct-visible-original-lateral-root-source-pilot.v1","species":k,"actual_current_R7_native_source":p,"separate_ginkgo_proven_young_source_composition_sha256":sha(youngproof)if youngproof else None,"actual_original_native_vertices":nv,"actual_new_native_source_vertices":v,"actual_exact_original_stable_host_addresses":len(hosts),"actual_native_direct_lateral_root_source_topology":tp,"actual_original_removed_face_ids":[f for q in params for f in q["native_old_source_socket_faces"]],"actual_new_lateral_root_socket_params":params,"actual_source_topology_sha256":{"offset":digest(O),"indices":digest(F),"roles":digest(M)},"actual_all_source_gate_rows":results,"failures":bad,"scope":"Actual current R7 same original tree, two physical directly welded lateral roots with small visible irregular near-grade shoulders and genuinely buried tapered continuations. Ginkgo early source composition explicitly not native yet. Exact all original old addresses preserved. No native author or visual signoff."}
 with out.open("x")as f:json.dump(d,f,sort_keys=True,indent=2);f.write("\n")
 print(k,sha(out),"failures",len(bad),tp,flush=True)
if __name__=="__main__":run(sys.argv[1])
