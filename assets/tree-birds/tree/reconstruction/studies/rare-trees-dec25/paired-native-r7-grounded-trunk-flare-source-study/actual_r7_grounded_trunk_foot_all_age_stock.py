"""Actual exact R6 original 20 age keys and 19 native linear mids. True
source broad physical basal trunk flare toward old root sectors, no changed
topology, original organ hosts/old deep roots and earlier keys exact."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from actual_r7_rooted_trunk_foot_native_source_pilot import P,B,read_inputs,extract_keys,source_arrays,fan_triangles,screen_with_prepared,local_face_triangles,screen,sha,digest,reshape
from actual_petiole_lifetime_frame_source import AGES
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,list(range(20)));roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(keys[19]);ti,fi=local_face_triangles(nv,off,flat,rids,trunk[:22][trunk[:22]>=0]);tr,fs=fan_triangles(off,flat);out=[];fails=[];prev=None
 allowed=np.unique(np.r_[rids,trunk[:18][trunk[:18]>=0]])
 def check(old,new,age,kind,i=None):
  ch=np.flatnonzero(np.any(new!=old,axis=1));assert np.all(np.isin(ch,allowed)) and np.array_equal(old[hosts],new[hosts])and all(np.array_equal(old[np.asarray(r["rings"],np.int32)[5:]],new[np.asarray(r["rings"],np.int32)[5:]])for r in roots)
  loc=screen(new,ti,fi)if len(ch)else None;full=screen_with_prepared(new,tr,fs,ch)if len(ch)else None;x={"kind":kind,"age":age,"old_sha256":digest(old),"candidate_sha256":digest(new),"actual_changed_original_vertices":len(ch),"local_strict":loc,"whole_strict":full}
  if i is not None:x["index"]=i
  if loc and (loc["strict_nonadjacent_cross_pairs"] or full["strict_cross_pairs"]):fails.append(x)
  out.append(x);print(k,kind,round(age,5),len(ch),loc["strict_nonadjacent_cross_pairs"]if loc else 0,full["strict_cross_pairs"]if full else 0,flush=True)
 for i,age in enumerate(AGES):
  x=keys[i];new,w=reshape(x,roots,trunk,hosts,age,k)
  if prev is not None:check(((keys[i-1].astype(float)+x.astype(float))*.5).astype(np.float32),((prev.astype(float)+new.astype(float))*.5).astype(np.float32),.5*(AGES[i-1]+age),"midpoint")
  check(x,new,age,"saved_key",i);prev=new
 pilot=P/f"{k}-Actual-R7-Broad-Rooted-Trunk-Foot-Adult-Pilot.json";ap=json.loads(pilot.read_bytes());q={"schema":"anuxeve.rare-tree.r7-broad-true-rooted-trunk-foot-all-age-source.v1","species":k,"numpy":np.__version__,"actual_exact_R6_original_native_source":p,"original_stable_hosts":len(hosts),"actual_all_age_rows":out,"actual_stock_adult_sha256":digest(prev),"actual_stock_adult_matches_prior_double_pilot":digest(prev)==ap["actual_adult_candidate_sha256"],"actual_stock_adult_physical_root_foot":w,"actual_adult_source_pilot_sha256":sha(pilot),"failures":fails,"scope":"Actual original native R6 root collar and lower trunk geometrically broad cambial foot. All old topology and stable donor hosts and deep roots remain exact; actual original all saved ages and midpoints strict source. Native and matched visual art separately gated."};f=P/f"{k}-Actual-R7-Broad-Rooted-Trunk-Foot-All-Age-Stock-Proof.json"
 with f.open("x")as z:json.dump(q,z,sort_keys=True,separators=(",",":"));z.write("\n")
 print(k,"all-age",len(fails),q["actual_stock_adult_matches_prior_double_pilot"],sha(f),flush=True)
if __name__=="__main__":run(sys.argv[1])
