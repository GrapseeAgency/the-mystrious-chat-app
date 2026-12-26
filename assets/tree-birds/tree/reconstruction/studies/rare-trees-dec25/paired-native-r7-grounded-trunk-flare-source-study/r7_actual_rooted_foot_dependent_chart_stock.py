"""Actual current native R6 P/D/A and curved source charts read byte exact.
New real broad rooted trunk foot recomputes physical local frame, same
original geometry-address/donor/birth fields; no shader/old source change."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from actual_r7_rooted_trunk_foot_native_source_pilot import P,B,read_inputs,extract_keys,source_arrays,sha,reshape
from r5_bark_actual_stock_source import read_fields,bits
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat);old=keys[19];new,z=reshape(old,roots,trunk,hosts,1.,k)
 from asymmetric_bark_fields import local_fields
 from paired_root_r4_curvilinear_grain import fields
 oldpr=P/f"{k}-Actual-R7-Broad-Rooted-Trunk-Foot-All-Age-Stock-Proof.json";cert=json.loads(oldpr.read_bytes());assert not cert["failures"] and bits(new)["sha256"]==cert["actual_stock_adult_sha256"]
 prev,exact=read_fields(a,r,n);assert np.array_equal(prev["rest"],old)
 prior=(prev["rest"],prev["flow"],prev["birth"]);b,w=local_fields(meta,dense,old,new,*prior);c0,w0=fields(meta,dense,off,flat,roles,old);assert np.array_equal(c0[0],prev["radial"])and np.array_equal(c0[1],prev["axial"]);c1,w1=fields(meta,dense,off,flat,roles,new)
 R=np.flatnonzero(np.any(c0[0]!=c1[0],axis=1));A=np.flatnonzero(c0[1]!=c1[1]);root=np.unique(np.r_[rids,trunk[trunk>=0]]);outsideA=np.setdiff1d(A,root);outsideR=np.setdiff1d(R,root);adda=np.abs(c1[1][outsideA]-c0[1][outsideA]);ads=np.linalg.norm(c1[0][outsideR]-c0[0][outsideR],axis=1)
 assert np.array_equal(b[2],prior[2])and np.all(np.isfinite(c1[0]))and np.all(np.isfinite(c1[1]))
 d={"schema":"anuxeve.rare-tree.r7-rooted-foot-actual-dependent-bark-stock.v1","species":k,"numpy":np.__version__,"actual_r6_master_sha256":n["encoded_sha"],"actual_r6_native_readback_sha256":n["readback_sha"],"actual_root_geometry_proof_sha256":sha(oldpr),"actual_old_exact_native_fields":exact,"actual_old_native_fields":{q:bits(v)for q,v in zip(("rest","flow","birth"),prior)},"actual_new_native_fields":{q:bits(v)for q,v in zip(("rest","flow","birth"),b)},"actual_local_bark_update":w,"actual_old_exact_chart":w0,"actual_new_chart":w1,"actual_changed_original_radial_vertices":len(R),"actual_changed_original_axial_vertices":len(A),"actual_outside_root_trunk_radial_changes":len(outsideR),"actual_max_radial_outside_root_trunk_m":float(ads.max(initial=0)),"actual_attached_axial_arc_changes":len(outsideA),"actual_max_attached_axial_arc_shift_m":float(adda.max(initial=0)),"scope":"Actual native R6 old P/D/A and physical chart exact. New literal actual original rooted foot source local material frame recomputed with true centreline arc continuity; prior role material graphs unchanged."}
 f=P/f"{k}-Actual-R7-Broad-Rooted-Foot-Dependent-Bark-Stock-Proof.json"
 with f.open("x")as z:json.dump(d,z,sort_keys=True,indent=2);z.write("\n")
 print(k,sha(f),len(R),len(A),"outside radial",len(outsideR),ads.max(initial=0),"arc",len(outsideA),adda.max(initial=0),flush=True)
if __name__=="__main__":run(sys.argv[1])
