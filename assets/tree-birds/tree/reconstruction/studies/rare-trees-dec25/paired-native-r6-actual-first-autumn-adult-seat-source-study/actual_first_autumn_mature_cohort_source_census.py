"""Actual original R6 mature-organ rows and original native stored growth
keys. Quantify prior original ground seats built at mature rest rather than
the true first-year tree size, and possible retroactive litter after late
branch growth. Pure source-linear clock estimate; not native optical proof."""
import sys,json,hashlib,runpy,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import read_inputs,R3,AGES
from selective_native_key_read import extract_keys
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def interp(keys,ages,ids):
 ages=np.asarray(ages,float);ii=np.clip(np.searchsorted(AGES,ages,side="right")-1,0,len(AGES)-2);out=np.empty((len(ids),3),float)
 for j in np.unique(ii):
  s=np.flatnonzero(ii==j);w=(ages[s]-AGES[j])/(AGES[j+1]-AGES[j]);out[s]=keys[j][ids[s]].astype(float)*(1.-w[:,None])+keys[j+1][ids[s]].astype(float)*w[:,None]
 return out
def run(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,list(range(20)));oldsrc=B/R3[k]["old_dir"];q=runpy.run_path(str(oldsrc/"botanical_presets.py"));age=np.asarray(q["AGE_KEYS"],float);year=np.asarray(q["YEAR_KEYS"],float)
 def age_at_clock(clock):return np.interp(np.interp(clock,year[:,1],year[:,0]),age[:,0],age[:,1])
 cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";lr,repro=json.loads(cache.read_bytes());rows=[q for q in lr if q["spur"]!=-1];ids=np.asarray([q["host"]for q in rows],np.int32);birth=np.asarray([q["age"]for q in rows]);ph=np.asarray([q["phase"]for q in rows]);size=np.asarray([q["scale"]for q in rows]);stable=np.asarray([q["index"]for q in rows],np.int32)
 drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);dage=age_at_clock(drop);endage=age_at_clock(1.13);at=interp(keys,dage,ids);adult=keys[19][ids].astype(float)
 # Original exact source uses adult host x/y/z to compute every annual
 # ground target, including first-year leaves at tiny host positions.
 def land(q):return np.column_stack((q[:,0]+.87+.68*np.sin(17.2*ph)+.25*q[:,2],q[:,1]+.56*np.cos(16.3*ph)))
 before=land(adult);young=land(at);dist=np.linalg.norm(before-young,axis=1)
 enabled=sm(birth,birth+.071,dage)*sm(.055,.175,at[:,2]);live=size*enabled>.018
 old_litter=stable%4==0;old_new_litter=size*sm(birth,birth+.12,endage)*sm(.28,.54,endage)>.018;retro=old_litter&old_new_litter&~live
 src_travel=np.linalg.norm(before-at[:,:2],axis=1);new_travel=np.linalg.norm(young-at[:,:2],axis=1)
 # A conservative subset born before the earlier surrounding age key,
 # independently of the exact default native Bezier handles. Their actual
 # source phase is eligible well before first autumn, not a guessed cohort.
 solid=birth+.071<.36;solid&=at[:,2]>.175
 z={"schema":"anuxeve.rare-tree.r6-first-autumn-mature-seat-source-census.v1","species":k,"actual_current_native_master":p,"actual_current_native_stock_readback_sha256":sha(r),"original_exact_organ_rows_sha256":sha(cache),"actual_original_mature_source_rows":len(rows),"actual_original_sampled_litter_rows":int(old_litter.sum()),"source_linear_age_first_abscission_range":[float(dage.min()),float(dage.max())],"source_linear_first_year_old_actual_eligible_rows":int(live.sum()),"source_robust_preexisting_birth_rows":int(solid.sum()),"actual_original_adult_vs_first_year_landing_target_distance_m":{"median_source_eligible":float(np.median(dist[live])),"p90_source_eligible":float(np.quantile(dist[live],.9)),"max_source_eligible":float(dist[live].max()),"first_year_eligible_landing_target_shift_gt1m":int(np.count_nonzero(live&(dist>1))),"first_year_eligible_landing_target_shift_gt3m":int(np.count_nonzero(live&(dist>3))),"definitely_earlier_birth_landing_target_shift_gt1m":int(np.count_nonzero(solid&(dist>1)))},
 "original_adult_target_travel_median_first_year_eligible":float(np.median(src_travel[live])),"local_first_year_source_target_travel_median":float(np.median(new_travel[live])),"source_linear_retroactive_litter_rows":int(retro.sum()),"source_example_late_litter_original_IDs":stable[retro][:20].tolist(),"actual_earlier_stage_stock_context":[x for x in json.loads(r.read_bytes())["frames"]if x["frame"]in(1,82,233)],"scope":"Actual current exact native R6 twenty stored wood source keys and actual original row cache. Old mature landing target formula demonstrably uses adult coordinates; pure source-linear scene age inversion only, not actual native FCurve or observed video count. Conservative early birth subset real addresses; native exact source FCurve correction and optical review required."}
 f=P/f"{k}-Actual-R6-First-Autumn-Mature-Cohort-Source-Census.json"
 with f.open("x")as q:json.dump(z,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),z["source_linear_first_year_old_actual_eligible_rows"],z["actual_original_adult_vs_first_year_landing_target_distance_m"],"retro",z["source_linear_retroactive_litter_rows"],flush=True)
if __name__=="__main__":run(sys.argv[1])
