"""Rounded actual existing root cap using monotone section-space map.
Preserve original ring angular ordering, original longitudinal offsets and
deep existing root body, unlike the rejected fully reparameterized pilot.
The measured full buried width sets a realistic round emerging crescent,
not the R4 upper-width pinch. Same original native roots, no new topology.
"""
import numpy as np
from grounded_root_relief import grade,smooth,need
from rounded_buttress_geometry import PROFILES,physical_frame
def cross_width(l,h,level=0.):
 h=h-level;h2=np.roll(h,-1);l2=np.roll(l,-1);mask=h>0;q=list(l[mask])
 for j in range(len(l)):
  if mask[j]!=(h2[j]>0):q.append(l[j]+(-h[j])*(l2[j]-l[j])/(h2[j]-h[j]))
 return float(np.ptp(q)) if len(q)>1 else 0.
def cap_width(radius,upper_radius,top):
 if top<=0:return 0.
 k=np.clip((upper_radius-top)/upper_radius,0.,1.)
 return 2.*radius*np.sqrt(max(0.,1.-k*k))
def reshape_ring(q,old,profile,species,weight,first_blend=.35,cap_gain=.87,factor_max=4.2):
 C,station,D,S,L,H=physical_frame(q)
 OC,ost,od,os,OL,OH=physical_frame(old)
 top=H.max(1);bottom=H.min(1);W=np.ptp(L,axis=1);oldW=np.ptp(OL,axis=1);n,m=L.shape
 need(n==13 and m==14 and np.min(W)>1e-6,"same original actual native root sections")
 h0=float(top[0]);need(h0>1e-6,"actual original root shoulder before rounded cap")
 T=top.copy();e=len(profile)
 for j,v in enumerate(profile):
  z=h0*v
  if z>=0:T[j]=min(top[j],z)
  else:T[j]=min(top[j],z)
 for j in range(e,e+2):T[j]=min(top[j],top[j]+(T[e-1]-top[e-1])*(.18 if j==e else .045))
 result=q.copy().astype(np.float64);witness=[]
 # Actual buried body width, not a root-specific invented broad plate.
 # Grow to that radius only at the visible cap; older deeper body stays.
 for j in range(e+2):
  mix=first_blend if j==0 else .88 if j==1 else 1.
  if j>=e:mix=.30 if j==e else .08
  w=weight*mix
  if w<=0 or top[j]<=-max(.024,.19*W[j]):continue
  t=float(top[j]+w*(T[j]-top[j]))
  # Monotone vertical map, exact old deep coordinates below transition.
  deep=max(.024,.30*W[j],-t+.004);deep=min(deep,max(.002,-bottom[j]*.80)) if bottom[j]<0 else deep
  if deep<=-t+1e-6:deep=-t+.003
  u=np.clip((H[j]+deep)/max(top[j]+deep,1e-12),0.,1.)
  hn=H[j]+(t-top[j])*u
  if t<=0:
   result[j,:,2]=hn+grade(result[j,:,0],result[j,:,1]);continue
  radius=.5*min(max(W[j],oldW[j]),1.035*max(W[j],oldW[j]))
  # Curvature radius about the true horizontal buried body. The exposed
  # crescent is lower and rounder, while full width remains underground.
  Hu=radius*(.92 if species=="ginkgo" else 1.02)
  desired=cap_width(radius,Hu,t)*cap_gain
  base=cross_width(L[j],hn)
  # Preserve the source's physical upper arc order; no ring angle
  # substitution, no root axis shift, no new longitudinal fin vertex.
  if base>1e-8 and desired>base:
   band=smooth(-max(.018,.22*W[j]),.001,hn)
   # At the rounded apex the lateral expansion smoothly attenuates.
   band*=1.-.18*smooth(max(.002,.6*t),max(.004,t),hn)
   def broaden(f):
    z=L[j]*(1.+(f-1.)*band)
    # Keep relative lateral ordering and use actual real below-grade body
    # extent. Near the grade crossing, that extent is the rounded cap.
    lim=radius*.99
    return np.clip(z,-lim,lim)
   lo,hi=1.,factor_max
   target=base+w*(min(desired,cross_width(broaden(hi),hn))-base)
   for _ in range(26):
    md=(lo+hi)*.5
    if cross_width(broaden(md),hn)<target:lo=md
    else:hi=md
   f=(lo+hi)*.5;lat=broaden(f)
  else:f=1.;lat=L[j]
  # Preserve actual original longitudinal position of every physical
  # vertex, and exactly unchanged deeply buried root support.
  result[j,:,:2]+=(lat-L[j])[:,None]*S[j]
  result[j,:,2]=hn+grade(result[j,:,0],result[j,:,1])
  witness.append({"ring":j,"actual_body_width_m":float(W[j]),"actual_top_before_m":float(top[j]),"new_top_m":t,"actual_old_grade_width_m":base,"target_rounded_grade_width_m":float(desired),"transverse_expansion":float(f),"actual_new_grade_width_m":cross_width(lat,hn)})
 result[e+2:]=q[e+2:]
 return result,witness
def reshape(current,older,roots,meta,age,species,first_blend=.35,start=.62,end=.92,cap_gain=.87,factor_max=4.2):
 need(current.shape==older.shape and current.dtype==older.dtype==np.float32 and species in PROFILES,"actual native paired original age key")
 w=float(smooth(start,end,age));out=current.copy();wit=[]
 if w<=0:return out,wit
 for root in roots:
  i=root["axis"];r=np.asarray(root["rings"],np.int32);c=np.asarray(root["collars"],np.int32)
  q=current[r].astype(np.float64);old=older[r].astype(np.float64);_,_,_,_,lat,h=physical_frame(q)
  if h[0].max()<=1e-6 or np.min(np.ptp(lat,axis=1))<=1e-6:continue
  z,v=reshape_ring(q,old,PROFILES[species][i],species,w,first_blend,cap_gain,factor_max);out[r]=z.astype(np.float32)
  d=z[0]-q[0];phase=np.asarray(root["collar_to_first_ring"],np.int32)
  need(len(phase)==14 and len(np.unique(phase))==14,"same real original welded collar orientation")
  out[c[0]]=(current[c[0]].astype(np.float64)+.20*d[phase]).astype(np.float32);out[c[1]]=(current[c[1]].astype(np.float64)+.58*d[phase]).astype(np.float32)
  need(np.array_equal(out[r[-2:]],current[r[-2:]]),"exact original deepest distal root body")
  _,_,_,_,_,hn=physical_frame(out[r]);need(not np.any((hn.max(1)[1:]>.004)&(hn.min(1)[1:]>0.)),"no suspended visible root ring")
  wit.append({"axis":i,"true_root_source_radius":meta["axes"][i]["radius"],"true_root_source_length":meta["axes"][i]["l"],"physical_cap_sections":v})
 allowed=np.unique(np.asarray([j for r in roots for nm in ("rings","collars") for row in r[nm] for j in row],np.int32));diff=np.flatnonzero(np.any(out!=current,axis=1))
 need(np.all(np.isin(diff,allowed)),"same original root only; no trunk, branch or organ source displacement")
 return out,wit
