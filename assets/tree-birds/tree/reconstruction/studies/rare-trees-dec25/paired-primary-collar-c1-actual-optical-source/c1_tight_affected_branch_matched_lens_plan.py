"""Exact actual affected original primary collar macro. Same camera
derived only from the unchanged real parent patch and fixed child anchor,
not from changed collar geometry or per-edition crop. Pure source preflight.
"""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
from c1_actual_native_local_read import B,P,CFG,pin
sys.path[:0]=[str(B/"paired-r5-rounded-buttress-source-study")]
from r5_exact_native_inputs import read_inputs,R3
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def info(p):b=p.read_bytes();return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def unit(x):
 n=np.linalg.norm(x);assert n>1e-8;return x/n
def projection(x,eye,target,lens,W,H):
 f=unit(target-eye);r=unit(np.cross(f,np.array([0.,0.,1.])));u=unit(np.cross(r,f));v=x-eye;z=v@f;assert np.min(z)>0
 uv=np.column_stack((.5+(v@r)/(z*(24/lens)*W/H),.5+(v@u)/(z*(24/lens))))
 mn=uv.min(0);mx=uv.max(0);return {"samples":len(x),"uv_min":mn.tolist(),"uv_max":mx.tolist(),"minimum_margin":float(np.min(np.r_[mn,1-mx])),"inside_fraction":float(np.mean(np.all((uv>=0)&(uv<=1),axis=1)))}
def main(k):
 oldm,oldrb,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 sys.path.insert(0,str(B/"paired-primary-collar-birth-seat-c1-source-study"))
 import paired_primary_collar_curved_mantle as collar
 from selective_native_key_read import extract_keys
 newm,newrb,_,newp=pin(k)
 before,bor=extract_keys(oldm,oldrb,R3[k],[19]);after,aor=extract_keys(newm,newrb,newp,[19]);old=before[19];new=after[19]
 layout,_=collar.layout(meta,dense,off,flat,hosts,k);q=next(q for q in layout if q["axis"]==CFG[k]["axis"])
 r=q["rings"];co=q["collars"];rim=q["parent_boundary_vertices"];ka,j,a,w=q["original_parent_patch"]
 trunk=q["parent_ring_map"][max(0,ka-1):min(len(q["parent_ring_map"]),ka+a+2)].reshape(-1);trunk=np.unique(trunk[trunk>=0]);fixed=r[q["free_prefix_rings"]];fixed=fixed[fixed>=0]
 assert np.array_equal(old[rim],new[rim]) and np.array_equal(old[trunk],new[trunk]) and np.array_equal(old[fixed],new[fixed])
 subject=np.unique(np.r_[rim,co.reshape(-1),r[:2].reshape(-1)]);subject=subject[subject>=0]
 rc=old[rim].astype(np.float64).mean(0);tc=old[trunk].astype(np.float64).mean(0);fc=old[fixed].astype(np.float64).mean(0)
 outward=unit(np.r_[(rc-tc)[:2],0.]);d=unit(fc-rc);lead=min(.09 if k=="ginkgo" else .065,.32*np.linalg.norm(fc-rc));target=rc+lead*d
 lens=52.;W,H=640,512
 trials=[]
 for sign in (-1,1):
  angle=math.radians(sign*49.);x,y=outward[:2];v=np.array([math.cos(angle)*x-math.sin(angle)*y,math.sin(angle)*x+math.cos(angle)*y,0.])
  dist=.55 if k=="sweetgum" else .75
  while dist<3.:
   eye=target+dist*v+np.array([0.,0.,dist*.16])
   b=projection(old[subject].astype(np.float64),eye,target,lens,W,H);a=projection(new[subject].astype(np.float64),eye,target,lens,W,H)
   if min(b["minimum_margin"],a["minimum_margin"])>.13:break
   dist+=.045
  # Prefer a real side angle showing more branch neck length, not a hide.
  f=unit(target-eye);projected=abs(np.dot(d,unit(np.cross(f,np.array([0.,0.,1.])))))
  trials.append((projected,sign,dist,eye,b,a))
 best=max(trials,key=lambda a:(a[0],a[4]["minimum_margin"]+a[5]["minimum_margin"]))
 _,sign,dist,eye,b,a=best;assert min(b["minimum_margin"],a["minimum_margin"])>.13
 j={"schema":"anuxeve.rare-tree.c1-exact-affected-primary-matched-lens-plan.v1","species":k,"axis":q["axis"],"parent":0,"same_actual_source_frame":615,"same_lens_mm":lens,"same_sensor_height_mm":24.,"same_resolution":[W,H],"same_samples":16,"same_denoiser":"OPENIMAGEDENOISE","camera_rule":{"unchanged_parent_rim_ids":rim.tolist(),"unchanged_parent_trunk_reference_ids":trunk.tolist(),"unchanged_fixed_child_ring_ids":fixed.tolist(),"local_actual_projection_subject_ids":subject.tolist(),"horizontal_oblique_angle_degrees":sign*49.,"distance_m":dist,"elevation_to_distance_ratio":.16,"lead_m":float(lead),"same_original_parent_rim_source_sha256":digest(old[rim]),"same_original_fixed_child_source_sha256":digest(old[fixed]),"same_original_parent_trunk_reference_source_sha256":digest(old[trunk]),"scope":"Use actual evaluated unchanged parent and fixed child source positions at native f615. Camera computed identically, actual prior and new native camera receipts must match exactly."},"before":{"master":info(oldm),"readback":info(oldrb),"actual_source_adult_sha256":digest(old),"source_projection":b},"after":{"master":info(newm),"readback":info(newrb),"actual_source_adult_sha256":digest(new),"source_projection":a},"source_static_camera":{"eye":eye.tolist(),"target":target.tolist()},"actual_original_primary_diameter_m":float(2*np.sqrt(np.mean(np.sum((old[r[0]].astype(float)-old[r[0]].astype(float).mean(0))**2,axis=1)))),"source_host_preservation_scope":"Exact selected true older original primary branch collar and parent rim. No native launch, no shaded proof, no visual acceptance. Existing original C1 material graph and original annual clock unchanged."}
 p=P/f"{k}-C1-Tight-Matched-Affected-Primary-Lens-Plan.json"
 with p.open("x") as f:json.dump(j,f,sort_keys=True,indent=2)
 print(k,"axis",q["axis"],"distance",dist,"margins",b["minimum_margin"],a["minimum_margin"],info(p))
if __name__=="__main__":main(sys.argv[1])
