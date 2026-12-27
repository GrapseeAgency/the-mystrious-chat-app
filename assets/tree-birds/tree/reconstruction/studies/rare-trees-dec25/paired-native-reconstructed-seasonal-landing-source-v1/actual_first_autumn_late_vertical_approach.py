#!/usr/bin/env python3
"""Bind actual new native first-cycle final descent to physical clear
settled donor fields. At 78% of release travel, the planned leaf reaches
its fixed ground XY and exact settled rotation, then descends vertically
with frozen release scale. Extend actual conservative swept-root proof
back to that real stored-clock age, not merely after landing. No native GN
mutation or whole-flight branching collision claim."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from extract_reconstructed_saved_clock_and_donors import need,sha
from actual_saved_clock_first_autumn_landing import prepare_geometry,root_sweeps,rotation,layout,evaluate
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True)
 for n in ("clock","v2","cache","stock-source","out"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("clock-sha","v2-sha","cache-sha"):p.add_argument("--"+n,required=True)
 a=p.parse_args();need(not a.out.exists(),"fresh independent source proof")
 m=a.v2/"First-Autumn-Actual-Native-Soil-Aggregate-Proof.json";cm=a.cache/"Reconstructed-Cambial-Source-Cache.json"
 need(sha(m)==a.v2_sha and sha(a.clock)==a.clock_sha and sha(cm)==a.cache_sha,"exact actual source plan, clock and cache")
 v2=json.loads(m.read_bytes());c=json.loads(a.clock.read_bytes());j=json.loads(cm.read_bytes())
 need(v2["actual_native_master_sha256"]==c["actual_native_master_sha256"] and v2["actual_source_cache_sha256"]==a.cache_sha and c["actual_native_source_cache_sha256"]==a.cache_sha and v2["all_actual_full_donor_triangle_vs_real_native_soil_and_previous_root_clear"],"same actual saved native source")
 sys.path.insert(0,str(a.stock_source));from botanical_geometry import lamina
 from botanical_presets import SPEC
 spec=SPEC[a.species];ages,keys,tri=prepare_geometry(a.cache,j);sweep=root_sweeps(ages,keys,tri,spec["height"])
 g=layout(c["actual_native_growth_season_fcurves"]['["Growth age"]']["actual_native_key_rows"]);s=layout(c["actual_native_growth_season_fcurves"]['["Season clock"]']["actual_native_key_rows"])
 def source_age(t):
  f=evaluate(s,np.asarray(t,float),1);return f,evaluate(g,f,0)
 fade=float(source_age([1.32])[1][0]);L,R=json.loads((a.cache/"Original-Organ-Rows.json").read_bytes())
 a.out.mkdir(mode=0o700);metrics=[];held=[];total=0
 for rec in v2["actor_plans"]:
  p0=a.v2/rec["name"];need(sha(p0)==rec["sha256"],"exact actual actor donor terrain plan")
  q=json.loads(p0.read_bytes());i=q["variant"];mode=q["mode"];rows=[r for r in L if r["variant"]==i and (r["spur"]==-1)==(mode=="nursery")]
  V,F,M=lamina(a.species,i,mode=="nursery") if a.species=="sweetgum" else lamina(a.species,i);V=np.asarray(V,np.float32);result=[]
  for rr in q["actual_first_autumn_planned_rows"]:
   row=rows[rr["actual_native_actor_row"]];need(row["index"]==rr["stable_id"] and row["host"]==rr["original_host"],"exact current actor identity and original host")
   phase=float(np.float32(row["phase"]));drop=spec["fall_base"]+phase*spec["fall_spread"];duration=spec["fall_time"]*(.76+.24*phase)
   f,z=source_age([drop+.78*duration]);f=float(f[0]);age=float(z[0]);need(age<=rr["source_arrival_age"]+1e-6,"actual saved clock final approach before settle")
   R0=rotation(.14*math.sin(phase),.12*math.sin(phase*13.),math.tau*phase);local=V.astype(float)@R0.T*rr["source_frozen_release_scale"]
   seat=np.asarray(rr["source_new_f32_ground_m"],float);xy=local[:,:2]+seat[:2];lo=xy.min(0);hi=xy.max(0);zmin=float((local[:,2]+seat[2]).min());top=-1.
   relevant=[p for p in sweep if p[0]<=fade+1e-6 and p[1]>=age-1e-6];need(relevant,"all actual source root sweep intervals")
   for _,_,l,h,r in relevant:
    use=np.all((lo<=h)&(hi>=l),axis=1)
    if use.any():top=max(top,float(r[use].max()))
   clear=zmin-top;new=dict(rr);new["source_late_vertical_approach_start_frame"]=f;new["source_late_vertical_approach_start_age"]=age
   new["source_late_route_fixed_xy_fraction"]=.78;new["actual_late_approach_and_persistence_root_clearance_m"]=clear;new["actual_extended_root_sweep_interval_count"]=len(relevant)
   if clear<.0001:held.append({"actor":q["actual_original_actor_name"],"stable_id":rr["stable_id"],"clearance":clear})
   result.append(new)
  q["actual_first_autumn_planned_rows"]=result;q["source_exact_prior_native_soil_actor_sha256"]=rec["sha256"]
  dest=a.out/p0.name.replace(".json","-Late-Approach.json");dest.write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
  metrics.append({"name":dest.name,"sha256":sha(dest),"bytes":dest.stat().st_size,"actual_eligible_rows":len(result),"minimum_late_approach_and_persistence_root_clearance_m":min((r["actual_late_approach_and_persistence_root_clearance_m"]for r in result),default=None)})
  total+=len(result)
 need(total==v2["actual_all_landing_eligible_rows"],"all actual eligible source rows preserved")
 proof={"schema":"anuxeve.reconstructed-native.actual-first-autumn-late-vertical-approach-v3","species":a.species,"actual_native_master_sha256":v2["actual_native_master_sha256"],"actual_source_cache_sha256":a.cache_sha,
 "actual_saved_clock_donor_source_sha256":a.clock_sha,"actual_native_soil_v2_source_sha256":a.v2_sha,"actual_all_eligible_rows":total,"actual_late_fixed_xy_fraction":.78,
 "actor_plans":metrics,"held":held,"all_late_approach_and_settled_root_clear":not held,"scope":"Actual saved-clock final vertical approach from f=.78 of drop with fixed planned ground XY and identical settled Euler and scale. Entire true donor terrain floor V2 and extended conservative actual root/low-trunk swept wind bounds. Flight before .78, arbitrary native GN evaluation, and optics remain separate."}
 p0=a.out/"First-Autumn-Late-Vertical-Approach-Proof.json";p0.write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(sha(p0),total,"holds",len(held),flush=True)
 if held:sys.exit(3)
if __name__=="__main__":main()
