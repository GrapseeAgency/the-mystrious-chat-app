"""Actual R5 side root morphology: transport intact native round body loops
up or laterally a small physically justified amount where the existing side
crest is disproportionately shallow/long. Keep individual true deep root
body/parent rim, all clocks/organ hosts. No hiding by soil or fake split root.
Actual floor piecewise planar interval from unchanged original authored grid.
"""
import math
import numpy as np
from grounded_root_relief import grade,smooth,need
from r5_root_section_support import physical_frame
def soil_grid():
 # Exact original author_rare_tree.yard() grid for both species.
 return np.asarray([-220,-150,-98,-65,-43,-29,-19,-12,-9,-7,*np.linspace(-5.5,5.5,96),7,9,12,19,29,43,65,98,150,220],float)
def soil_floor_bounds(x,y):
 # Both possible triangle diagonals bound the authored nonplanar native quad.
 u=soil_grid();ix=np.searchsorted(u,x,side="right")-1;iy=np.searchsorted(u,y,side="right")-1
 need(np.all((ix>=0)&(ix<len(u)-1)&(iy>=0)&(iy<len(u)-1)),"inside exact source native soil grid")
 x0,x1=u[ix],u[ix+1];y0,y1=u[iy],u[iy+1];p=(x-x0)/(x1-x0);q=(y-y0)/(y1-y0);a,b,c,d=grade(x0,y0),grade(x1,y0),grade(x1,y1),grade(x0,y1)
 ac=np.where(p>=q,(1-p)*a+(p-q)*b+q*c,(1-q)*a+p*c+(q-p)*d)
 bd=np.where(p+q<=1,(1-p-q)*a+p*b+q*d,(1-q)*b+(p+q-1)*c+(1-p)*d)
 return np.minimum(ac,bd),np.maximum(ac,bd)
def tops_bounds(q):
 lo,hi=soil_floor_bounds(q[:,:,0],q[:,:,1]);return q[:,:,2]-hi,q[:,:,2]-lo
def unit(x):return x/max(np.linalg.norm(x),1e-14)
def profile(q,axis,species):
 C,st,D,S,L,H=physical_frame(q);lower,upper=tops_bounds(q);top=lower.max(1);bt=upper.min(1);W=np.ptp(L,axis=1)
 if top[0]<=.0008 or np.any(np.diff(st)<=1e-8):return q.copy(),{"eligible":False}
 # Actual original visible radius / actual crest height ratio, not camera
 # direction. Long shallow source side roots receive the fuller real body.
 positive=np.flatnonzero(top>.002)
 if not len(positive):return q.copy(),{"eligible":False}
 last=int(positive[-1]);end=st[last]
 if last<len(st)-1 and top[last+1]<0:end+=st[last+1]-st[last] if abs(top[last+1]-top[last])<1e-8 else (st[last+1]-st[last])*top[last]/(top[last]-top[last+1])
 ratio=float(end/max(.003,top[0]));long=float(smooth(2.05,4.15,ratio));full=float(smooth(.11,.26,end)*smooth(1.65,3.1,ratio))
 # Different natural source roots have different depth and body length.
 # No common star outline or raised endpoint: shape targets depend on the
 # actual native cross section width and inherited true old crest heights.
 coeff=np.asarray((.48+.09*long,.34+.14*long,.20+.14*long,.073+.060*long))
 if species=="sweetgum":coeff*=1.025
 want=top.copy();delt=np.zeros(len(q));candidate=q.copy()
 for j in range(min(4,len(q))):
  if top[j]<=.0025:continue
  raw=max(top[j],W[j]*coeff[j]);small_limit=(.012,.009,.006,.0035)[j];maxshift=min(small_limit+full*(.040+W[j]*.04-small_limit),-bt[j]-.011)
  if maxshift<=0:continue
  want[j]=min(raw,top[j]+maxshift)
  if j>0:want[j]=max(top[j],min(want[j],want[j-1]-min(.006,.24*want[j-1])))
  delt[j]=max(0.,want[j]-top[j])
 # Retain genuinely buried deeper original root, slight source-specific
 # curvature rather than same straight radial fin. Use measured existing
 # direction of the source continuation, not lens or arbitrary angle.
 side0=S[0];actual_bend=float((C[min(5,len(C)-1),:2]-C[0,:2])@side0)
 sign=math.copysign(1.,actual_bend if abs(actual_bend)>.003 else math.sin(float(axis["phase"])+.7))
 amp=(.0025+.017*long*full)*min(1.,W[0]/.14);curve=np.asarray([0.,.34,.82,1.,.76,.32,0.,0.,0.,0.,0.,0.,0.])*sign*amp
 for j in range(6):
  candidate[j,:,:2]+=curve[j]*S[j]
  g0=grade(q[j,:,0],q[j,:,1]);g1=grade(candidate[j,:,0],candidate[j,:,1])
  candidate[j,:,2]+=delt[j]+g1-g0
 # No outer body raise or shape flattening: each existing whole physical
 # cross-section is essentially translated, and actual unchanged grade
 # source still cuts real body; every deepest loop stays byte exact.
 h1,l1=tops_bounds(candidate)
 need(np.all(l1.min(1)[1:]<0.) and np.array_equal(candidate[6:],q[6:]),"true buried lower body and exact older deep root")
 need(np.all(h1.max(1)[1:5]<=h1.max(1)[:4]+.0025),"real descending rounded crest, no lifted side point")
 return candidate,{"eligible":True,"actual_original_visible_station_m":float(end),"actual_source_length_height_ratio":ratio,"selected_natural_body_longness":long,"actual_existing_root_fullness_factor":full,"actual_ring_translation_m":delt.tolist(),"actual_continuation_lateral_curvature_m":curve.tolist(),"old_true_lower_bound_tops_m":top.tolist(),"new_true_lower_bound_tops_m":h1.max(1).tolist(),"new_true_guaranteed_buried_bottom_m":l1.min(1).tolist()}
def reshape(current,roots,meta,age,species):
 need(current.dtype==np.float32,"original exact native f32 source key")
 weight=float(smooth(.67,.95,age));out=current.copy();proof=[]
 if weight<=0:return out,proof
 for r in roots:
  i=r["axis"];ids=np.asarray(r["rings"],np.int32);co=np.asarray(r["collars"],np.int32);q=current[ids].astype(float)
  z,p=profile(q,r,species);new=q+weight*(z-q);out[ids]=new.astype(np.float32)
  # Exact old root-rim to second collar and collar-to-first ring edges
  # retain their original vertex pairing. Parent ring and trunk unchanged.
  delta=new[0]-q[0];phase=np.asarray(r["collar_to_first_ring"],np.int32)
  out[co[0]]=(current[co[0]].astype(float)+.14*delta[phase]).astype(np.float32)
  out[co[1]]=(current[co[1]].astype(float)+.61*delta[phase]).astype(np.float32)
  need(np.array_equal(out[ids[6:]],current[ids[6:]]),"exact existing older deep root stations and tip")
  p["axis"]=i;proof.append(p)
 return out,proof
