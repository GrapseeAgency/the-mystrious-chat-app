"""Source-only mature current/previous annual leaf cohort count envelope.
Actual original native R6 rows and mature host eligibility. All actual
original released leaves persist through autumn/winter; non-sampled ground
layer gradually thins before spring canopy overlaps, old sampled IDs last
longer. No extra source geometry duplication or native launch."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import read_inputs,R3
from selective_native_key_read import extract_keys
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0,1);return z*z*(3.-2.*z)
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);adult=keys[19];cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rs=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1];idx=np.asarray([q["index"]for q in rs],np.int32);host=np.asarray([q["host"]for q in rs],np.int32);phase=np.asarray([q["phase"]for q in rs],np.float32).astype(float);age=np.asarray([q["age"]for q in rs],np.float32).astype(float);size=np.asarray([q["scale"]for q in rs],np.float32).astype(float);samp=idx%4==0;en=sm(age,age+.071,1.)*sm(.055,.175,adult[host,2].astype(float));scale=size*en
 stock=json.loads(r.read_bytes());N=next(q["native_organ_counts"].get("leaf",0)for q in stock["frames"]if q["frame"]==506);need=int(np.count_nonzero(scale>.018))==N;assert need
 drop=spec["fall_base"]+phase*spec["fall_spread"];duration=spec["fall_time"]*(.76+.24*phase);assert np.max(drop+duration)<1
 counts=[]
 for p0 in np.linspace(0.,1.,201):
  curr=scale*sm(spec["flush"]+phase*spec["flush_spread"],spec["flush"]+phase*spec["flush_spread"]+.068,p0)
  carry=np.where(samp,1.-sm(.135,.32,p0),1.-sm(.04,.16,p0));prev=scale*carry
  f=np.clip((p0-drop)/duration,0,1);act=curr>.018
  q={"season_phase":float(p0),"actual_current_attached_source":int(np.sum(act&(f==0))),"actual_current_falling_source":int(np.sum(act&(f>0)&(f<1))),"actual_current_settled_source":int(np.sum(act&(f==1))),"actual_previous_sampled_litter_source":int(np.count_nonzero((prev>.018)&samp)),"actual_previous_unsampled_litter_source":int(np.count_nonzero((prev>.018)&~samp))}
  q["actual_combined_visible_instanced_rows"]=sum(v for k,v in q.items()if k!="season_phase");counts.append(q)
 best=max(counts,key=lambda q:q["actual_combined_visible_instanced_rows"])
 d={"schema":"anuxeve.rare-tree.actual-original-mature-leaf-annual-carry-instance-budget-source.v1","species":k,"actual_native_R6_source":p,"actual_original_row_cache_sha256":sha(cache),"actual_old_native_full_mature_leaf_count":N,"actual_later_mature_leaf_release_eligible_rows":N,"actual_old_sampled_persistent_release_eligible_rows":int(np.count_nonzero((scale>.018)&samp)),"actual_latest_source_settling_clock":float(np.max(drop+duration)),"actual_previous_layer_decay_clock":{"sampled":[.135,.32],"unsampled":[.04,.16]},"actual_peak_combined_count":best,"actual_peak_ratio_to_original_mature_canopy":best["actual_combined_visible_instanced_rows"]/N,"actual_source_exact_shape_count_samples":counts,"scope":"Actual R6 mature original row eligibility count equals independently evaluated stock summer. Mathematical source count envelope for one current and one previous annual source identity per row/epoch; all current leaves persist through settle, prior winter layer thins smoothly. Native allocation/optics still require independent bound; opacity/decay is a performance-conscious approximation."}
 f=P/f"{k}-Actual-Mature-Annual-Single-Identity-Instance-Budget-Source.json"
 with f.open("x")as w:json.dump(d,w,sort_keys=True,indent=2);w.write("\n")
 print(k,sha(f),best,d["actual_peak_ratio_to_original_mature_canopy"],flush=True)
if __name__=="__main__":run(sys.argv[1])
