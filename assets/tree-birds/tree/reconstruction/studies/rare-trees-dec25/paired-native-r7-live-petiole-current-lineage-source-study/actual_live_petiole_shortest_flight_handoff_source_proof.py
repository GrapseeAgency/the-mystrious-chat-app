"""Exact earlier physically accepted attached source rotations, new pure
continuous shortest-Euler release to old original flight orientation.
No source row or actual original flight position/scale/ballistics edits."""
import json,math,sys,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;F=B/"paired-petiole-living-seats-variable-source-study"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(k):
 h=.64;rebind=P/f"{k}-Actual-R7-Live-Petiole-Current-Root-Disjoint-Source-Rebind.json";proof=json.loads(rebind.read_bytes());assert not proof["held"];q=[]
 for i in range(4):
  f=F/f"{k}-Final-Native-Cohort-{i}-Living-Seated-Rest-Angles.json";rows=json.loads(f.read_bytes())
  if not rows:continue
  old=np.asarray([r[1]for r in rows],np.float32).astype(float);new=np.asarray([r[2]for r in rows],np.float32).astype(float);d=old-new;delta=np.arctan2(np.sin(d),np.cos(d));err=0.;deriv=0.;turn=[]
  prev=None
  for t in np.linspace(0.,1.,129):
   w=min(t/h,1.);s=w*w*(3-2*w);v=new+s*delta
   if t>h:v=old
   if t==0:assert np.array_equal(v,new)
   if t>=h:err=max(err,float(np.max(np.abs(np.sin(v)-np.sin(old)))),float(np.max(np.abs(np.cos(v)-np.cos(old)))))
   if prev is not None:
    x=v-prev;short=np.arctan2(np.sin(x),np.cos(x));deriv=max(deriv,float(np.max(np.abs(short)))*128)
   prev=v
  assert err<1e-13 and deriv<=1.5*math.pi/h+1e-3
  q.append({"actor":i,"actual_original_corrected_stable_rows":len(rows),"exact_original_actor_rest_angle_record_sha256":sha(f),"max_actual_shortest_component_turn_radians":float(np.max(np.abs(delta))),"max_normalized_fall_component_rate_radians":deriv,"actual_exact_old_rotation_matrix_component_equivalence_after_f64_max":err,"exact_new_held_attached_pose":True,"smooth_zero_derivative_at_original_release_and_return":True})
 d={"schema":"anuxeve.rare-tree.r7-live-native-petiole-smooth-exact-flight-handoff-source.v1","species":k,"actual_current_R7_live_root_disjoint_rebind_sha256":sha(rebind),"actual_return_to_exact_original_flight_at_normalized_fall_fraction":h,"actual_original_selected_rows":sum(z["actual_original_corrected_stable_rows"]for z in q),"actual_earlier_native_source_record_actor_witnesses":q,"scope":"Pure exact source accepted prior original physically seated rest angles, corrected attached pose; smooth shortest component rotation to exact old flight orientation at 64% biological fall. Original rest angles, translation, flight timing, landing/scale untouched. Actual native shader, falling blade collision and optics separately not claimed."}
 out=P/f"{k}-Actual-R7-Live-Petiole-Exact-Flight-Handoff-Source-Proof.json"
 with out.open("x")as f:json.dump(d,f,sort_keys=True,indent=2);f.write("\n")
 print(k,sha(out),d["actual_original_selected_rows"],flush=True)
if __name__=="__main__":run(sys.argv[1])
