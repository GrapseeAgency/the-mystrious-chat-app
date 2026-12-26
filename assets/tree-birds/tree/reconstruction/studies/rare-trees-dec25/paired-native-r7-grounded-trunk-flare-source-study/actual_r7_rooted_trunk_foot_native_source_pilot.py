import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-native-r7-curved-true-root-surface-source-study"),str(B/"paired-r6-real-rounded-root-grade-source-study"),str(B/"paired-r5-rounded-buttress-source-study"),str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"grounded-cambial-pair-v52-v41-source"),str(B/"paired-primary-collar-birth-seat-c1-source-study")]
from actual_r7_root_strip_source_pilot import read_inputs,extract_keys,source_arrays,fan_triangles,screen_with_prepared,local_face_triangles,screen,sha,digest
from r7_rooted_trunk_foot_buttress import reshape
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);old=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);nv=len(old)
 z,x=reshape(old,roots,trunk,hosts,1.,k);ch=np.flatnonzero(np.any(z!=old,axis=1));ti,fi=local_face_triangles(nv,off,flat,rids,trunk[:22][trunk[:22]>=0]);loc=screen(z,ti,fi);tr,fs=fan_triangles(off,flat);full=screen_with_prepared(z,tr,fs,ch)
 d={"species":k,"actual_r6_native_source":p,"actual_adult_source_before_sha256":digest(old),"actual_adult_candidate_sha256":digest(z),"actual_physical_broad_trunk_foot":x,"actual_strict_local":loc,"actual_whole_changed_face_strict":full,"scope":"True existing cambial root foot and lower trunk physical flare to real native root shoulders; exact unrelated wood and actual host/deep roots preserved. Source adult pilot, no native art or full age proof."};f=P/f"{k}-Actual-R7-Broad-Rooted-Trunk-Foot-Adult-Pilot.json"
 with f.open("x")as q:json.dump(d,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),x["changed"],x["actual_max_flare_radial_m"],loc["strict_nonadjacent_cross_pairs"],full["strict_cross_pairs"],flush=True)
if __name__=="__main__":run(sys.argv[1])
