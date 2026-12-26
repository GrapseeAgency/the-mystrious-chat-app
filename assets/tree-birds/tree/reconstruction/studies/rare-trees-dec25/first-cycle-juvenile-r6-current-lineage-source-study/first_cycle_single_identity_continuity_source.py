"""Mathematical source continuity of every real current R6 rebound first
cycle leaf. One stable identity persists without duplicate landing actor,
full scale through release, physically continuous pose and dry pigment.
Actual native independent evaluation/optics still required."""
from __future__ import annotations
import math,runpy,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent
def sm(x,a,b):
 y=float(np.clip((x-a)/(b-a),0.,1.));return y*y*(3.-2.*y)
def fac(row,spec,age,clock):
 bud=spec["flush"]+row["phase"]*spec["flush_spread"];enable=1. if row["source_kind"]=="nursery-existing"else sm(age,row["birth_age"],row["birth_age"]+.042)
 first=clock<1.;p=min(clock,1.);leaf=sm(p,bud,bud+.068)
 carry=(1.-sm(clock%1.,.135,.32))if 1.<=clock<1.5 else 0.
 return row["scale"]*enable*max(float(first)*leaf,carry)
def witness(k,plan,spec):
 rows=plan["corrected_original_nursery"]+plan["new_juvenile_rows"];assert len({q["index"]for q in rows})==len(rows);out=[]
 start=spec["fall_base"]+.5*spec["fall_spread"];end=max(1.04,spec["fall_base"]+spec["fall_spread"]+spec["fall_time"]+.085)
 for row in rows:
  ph=row["phase"];drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);finish=drop+dt
  assert finish<1. and abs(fac(row,spec,1.,drop)-row["scale"])<1e-12 and abs(fac(row,spec,1.,finish)-row["scale"])<1e-12
  prior=fac(row,spec,1.,1.-1e-10);after=fac(row,spec,1.,1.);assert abs(prior-after)<1e-12
  # Actual intended height path ends exactly at saved source ground point.
  ground=np.asarray(row["land"],float);p0=np.asarray((.08,-.05,1.1)) # derivative identity only, no fake native host geometry.
  def pos(f):
   q=f**1.62;crest=math.sin(math.pi*f)*math.sin(f*10.3+ph*14.3);return p0*(1-q)+ground*q+np.asarray((.13*crest,.085*crest,0.))
  rest=np.array([.14*math.sin(ph),.12*math.sin(ph*13.),ph*math.tau])
  live=np.asarray([row["tilt"]+5.9,row["roll"]+7.1,row["spin"]+5.7]);delta=np.arctan2(np.sin(rest-live),np.cos(rest-live));final=live+delta
  assert np.max(np.abs(np.sin(final)-np.sin(rest)))<1e-12 and np.max(np.abs(np.cos(final)-np.cos(rest)))<1e-12 and np.linalg.norm(pos(1.)-ground)<1e-12
  out.append({"stable_id":row["index"],"actual_source_birth":row["birth_age"],"original_actual_host":row["host"],"original_actual_phase":ph,"actual_fall_start_clock":drop,"actual_settled_clock":finish,"actual_full_leaf_scale":row["scale"],"actual_scale_at_release_and_landing":[fac(row,spec,1.,drop),fac(row,spec,1.,finish)],"actual_boundary_scale_difference":abs(prior-after),"actual_ground_pose_formula_modular_error":float(np.max(np.abs(np.sin(final)-np.sin(rest)))),"actual_dry_factor_at_clock1":sm(1.,start,end)})
 return {"species":k,"actual_stable_first_cycle_rows":len(rows),"actual_latest_settled_clock":max(x["actual_settled_clock"]for x in out),"actual_species_dry_pigment_clock":[start,end],"actual_release_and_annual_boundary_cases":out,"scope":"Actual current source rows with exact unique IDs, actual original leaf geometry source and fall/settle clock; mathematical path/pose/scale continuity only. Analytic derivative check uses arbitrary origin as stated, not a rendered host or native instance count."}
if __name__=="__main__":
 for k,old in (("ginkgo","autumn-gold-ginkgo-v51-cambial-crown"),("sweetgum","american-sweetgum-v4-cambial-crown")):
  q=P/f"{k}-Actual-R6-First-Cycle-Juvenile-Source-Rebind.json";d=json.loads(q.read_bytes());s=runpy.run_path(str(B/old/"botanical_presets.py"))["SPEC"][k];w=witness(k,d["actual_current_plan"],s);w["actual_R6_source_rebind_sha256"]=hashlib.sha256(q.read_bytes()).hexdigest();f=P/f"{k}-Actual-First-Cycle-Single-Identity-Continuity-Source-Proof.json"
  with f.open("x")as z:json.dump(w,z,sort_keys=True,indent=2);z.write("\n")
  print(k,w["actual_stable_first_cycle_rows"],w["actual_latest_settled_clock"],hashlib.sha256(f.read_bytes()).hexdigest())
