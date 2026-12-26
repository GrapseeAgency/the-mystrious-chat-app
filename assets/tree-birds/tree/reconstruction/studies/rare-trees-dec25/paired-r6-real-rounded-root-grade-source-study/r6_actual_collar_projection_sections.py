"""Actual R5 unchanged first root/collar and original native lens projection.
Measures where the current pointed visible side silhouette is sourced, not a
new image. Root slot source data only.
"""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs
from selective_native_key_read import extract_keys
def unit(x):return x/np.linalg.norm(x)
def run(k):
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays,grade
 from root_r4_actual_section_read import metrics
 a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json"
 keys,pr=extract_keys(a,r,c,[19]);roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 recdir=B/("ginkgo-v52r5-native-root-crop-f0506-first" if k=="ginkgo" else "sweetgum-v41r5-native-root-front-f0506-first");rp=recdir/"Native-Cambial-Review-Receipt.json";rd=json.loads(rp.read_bytes());assert rd["source_sha256"]==c["encoded_sha"] and rd["source_unchanged"] is True
 plan=B/"paired-r5-rounded-root-matched-optical-source"/("ginkgo_cambial_close_review_plan_v51.json"if k=="ginkgo"else "cambial_close_review_plan_v2.json");shot=json.loads(plan.read_bytes())["species"][k]["shots"]["adult-root-front"]
 eye=np.array(rd["camera"]["location"]);target=np.asarray(shot["target"]);f=unit(target-eye);u=unit(np.cross(f,[0.,0.,1.]));v=np.cross(u,f);lens=rd["camera"]["lens_mm"];W,H=768,512;crop=(96,32,618,448) if k=="ginkgo"else(0,0,W,H)
 def xy(x):
  q=x-eye;dep=q@f;uv=np.column_stack((.5+(q@u)/(dep*(24/lens)*W/H),.5+(q@v)/(dep*(24/lens))))
  return (uv*np.asarray([W,H])-crop[:2]).tolist()
 j=[]
 for z in roots:
  ids=np.asarray(z["rings"],np.int32);cs=np.asarray(z["collars"],np.int32);phase=np.asarray(z["collar_to_first_ring"]);inv=np.argsort(phase)
  q=keys[19][np.concatenate((cs[:,inv],ids),axis=0)].astype(float);m=metrics(q)
  for ix,t in enumerate(m):t["original_ring_stage"]=ix-2;t["actual_ground_profile_xy"]=xy(q[ix][q[ix,:,2]>grade(q[ix,:,0],q[ix,:,1])+.004]);t["actual_center_m"]=q[ix].mean(0).tolist()
  j.append({"axis":z["axis"],"recorded_root_original_radius":z["radius_m"],"section_rows":m[:8]})
 p=P/f"{k}-R5-Actual-Collar-Grade-Matched-Projection.json";b={"schema":"anuxeve.rare-tree.r5-exact-collar-source-projection-scope.v1","species":k,"actual_r5_native_source":pr,"actual_r5_optical_receipt_sha":hashlib.sha256(rp.read_bytes()).hexdigest(),"original_lens":rd["camera"],"actual_roots":j,"scope":"Exact existing mature saved roots and original weld collars, same actual optical lens. Source-only projection omits native wind/shading, no manufactured pixels."}
 with p.open("x")as f:json.dump(b,f,sort_keys=True,indent=2);f.write("\n")
 for r in j:
  print(k,r["axis"],[(t["original_ring_stage"],round(t["top_m"],3),round(t["grade_width_m"],3),round(t["half_cap_over_grade_width"],2),np.round(np.min(t["actual_ground_profile_xy"],axis=0),0).tolist() if t["actual_ground_profile_xy"] else None,np.round(np.max(t["actual_ground_profile_xy"],axis=0),0).tolist()if t["actual_ground_profile_xy"]else None)for t in r["section_rows"][:6]])
 print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=="__main__":run(sys.argv[1])
