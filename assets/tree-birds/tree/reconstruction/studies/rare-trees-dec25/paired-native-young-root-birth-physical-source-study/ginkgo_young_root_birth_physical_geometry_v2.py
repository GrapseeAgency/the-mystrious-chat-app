"""Ginkgo exact original R6 pre-existing young-root emergence correction.
The original root recipe can give an unestablished zero-horizontal-reach
body a vertical displacement to soil and a first active body wider than
its own advance or actual neighbor's angular sector. Correct that real
young anatomy on original native stable root body/collars only. All exact
parent trunk/hosts, old source later/adult keys, geometry, camera and
season clock preserved. No native launch or root replacement.
"""
import math
import numpy as np
from grounded_root_relief import grade,need,smooth
def unit(q,fallback):
 z=float(np.linalg.norm(q));return q/z if z>1e-14 else np.asarray(fallback,float)
def rotation(a,b,u):
 """Minimal actual cross-section transport, not arbitrary rephase."""
 a=unit(a,u);b=unit(b,u);v=np.cross(a,b);c=float(np.clip(a@b,-1.,1.));sn=float(np.linalg.norm(v))
 if sn<1e-12:
  if c>0:return np.eye(3)
  axis=unit(u-a*(u@a),np.array([0.,1.,0.]));return 2*np.outer(axis,axis)-np.eye(3)
 x,y,z=v/sn;K=np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
 return np.eye(3)+sn*K+(1.-c)*(K@K)
def reference_dirs(adult,roots):
 need(adult.dtype==np.float32,"actual original native adult source reference")
 dirs={}
 for r in roots:
  c=adult[np.asarray(r["rings"],np.int32)].astype(float).mean(1);D=unit(c[2]-c[0],np.r_[math.cos(float(r["angle"])),math.sin(float(r["angle"])),0.]);d=unit(D[:2],np.array([1.,0.]));dirs[r["axis"]]=(D,d)
 return dirs
def reshape(old,adult,roots,trunk,hosts,age):
 need(old.dtype==np.float32 and (isinstance(adult,dict)or adult.dtype==np.float32),"actual original native f32 shape and exact source reference")
 out=old.copy();rootids=[]
 if age>=.345:return out,[]
 dirs=reference_dirs(adult,roots)if not isinstance(adult,dict)else {int(i):(np.asarray(v[0],float),np.asarray(v[1],float))for i,v in adult.items()}
 need(set(dirs)=={q["axis"]for q in roots},"exact physical seven original mature root direction reference")
 center=old[trunk[0][trunk[0]>=0]].astype(float).mean(0);rec=[]
 for r in roots:
  ax=r["axis"];ids=np.asarray(r["rings"],np.int32);co=np.asarray(r["collars"],np.int32);q=old[ids].astype(float);C=q.mean(1);D,dh=dirs[ax];S=np.r_[-dh[1],dh[0],0.];path=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))];L=float(path[-1]);dz=C[:,2]-C[0,2]
  # The raw author had dz toward soil even if L==0. A living root with
  # no actual horizontal development cannot be a long vertical dagger.
  depth_cap=max(0.,1.10*L);lift_cap=.20*L;zs=np.clip(dz,-depth_cap,lift_cap)
  # Bound each growing station's centerline descent by its actual current
  # developmental advance; maintain root's genuinely existing curvature.
  zs=np.clip(zs,-1.10*path,.20*path);newC=C.copy();newC[:,2]=C[0,2]+zs
  R0=np.linalg.norm(q-C[:,None,:],axis=2);root_r=float(np.median(R0[0]));all_new=[];local_scales=[]
  # Birth scales from actual advancing root length, not a camera or
  # uniform absolute age. Genuine root develops length before woody girth.
  early=1.-float(smooth(.13,.29,age))
  for j,z in enumerate(q):
   o=C[min(j+1,len(C)-1)]-C[max(j-1,0)];n=newC[min(j+1,len(C)-1)]-newC[max(j-1,0)]
   off=(z-C[j])@rotation(o,n,D).T;radius=float(np.max(np.linalg.norm(off,axis=1)))
   # Actual source cross-section is never larger than a biologically
   # advancing root's very small available length at its birth.
   cap=.22*L*max(.12,1.-j/(len(C)-1))
   radial=min(1.,cap/max(radius,1e-15));radial=1.-early*(1.-radial);off*=radial
   # Actual juvenile roots 1 and 7 occupy neighboring angular sectors;
   # cap only lateral tissue with the real half gap. Keep full depth and
   # original axis/center/longitudinal distance, root directions unchanged.
   lat=1.
   if ax in (1,7):
    other=7 if ax==1 else 1;gap=math.acos(float(np.clip(dh@dirs[other][1],-1.,1.)));distance=max(0.,float((C[j,:2]-center[:2])@dh));limit=.93*distance*math.sin(.5*gap);w=float(np.max(np.abs(off@S)));strength=1.-float(smooth(.19,.345,age));lat=1.-strength*(1.-min(1.,limit/max(1e-15,w)));off-=np.outer(off@S,S)*(1.-lat)
   all_new.append(newC[j]+off);local_scales.append((radial,lat))
  proposal=np.asarray(all_new);delta=proposal[0]-q[0];phase=np.asarray(r["collar_to_first_ring"],np.int32)
  # Existing original welded parent rim remains byte exact. Transfer only
  # the child endpoint displacement through the original authored collar
  # blend weights (.16 and .64) for true shared vertex seat.
  out[ids]=proposal.astype(np.float32);out[co[0]]=(old[co[0]].astype(float)+.16*delta[phase]).astype(np.float32);out[co[1]]=(old[co[1]].astype(float)+.64*delta[phase]).astype(np.float32)
  rootids.extend(ids.reshape(-1).tolist());rootids.extend(co.reshape(-1).tolist())
  rec.append({"axis":ax,"actual_old_native_root_advance_m":L,"actual_old_native_root_baseline_girth_radius_m":root_r,"actual_old_dormant_vertical_drop_m":float(np.ptp(C[:,2])),"actual_new_physical_centreline_vertical_drop_m":float(np.ptp(newC[:,2])),"actual_root_body_source_max_adjustment_m":float(np.max(np.linalg.norm(proposal-q,axis=2))),"actual_radius_lateral_scale_min":np.min(local_scales,axis=0).tolist()})
 diff=np.flatnonzero(np.any(out!=old,axis=1));need(np.all(np.isin(diff,rootids))and not np.any(np.isin(diff,hosts))and np.array_equal(out[trunk[trunk>=0]],old[trunk[trunk>=0]]),"actual exact original trunk/organ addresses and unrelated tree geometry unchanged")
 return out,rec
