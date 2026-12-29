"""Actual Cam young main trunk free internodes after lower established
canopy. Source ring geometry, never compress across a welded living
collar; whole existing child subtree translated by its same parent
collar displacement. Dormant future section rigid. Current f115
candidate only, temporal growth and actor contacts distinct.
"""
import numpy as np
from collections import defaultdict
from plant_graph import length_fraction
def source(skin,raw,frame,lower_factor):
 assert 0<=lower_factor<=.24
 assert skin.slug=='camellia-japonica' and frame==115
 P=np.asarray(raw);Q=P.copy();rr=defaultdict(list)
 for j,(a,k,col)in enumerate(skin.descriptors):rr[a,k].append(j)
 plan=skin.plans[0];us=plan['us'];n=plan['n'];C=np.array([P[rr[0,k]].mean(0)for k in range(len(us))]);front=length_fraction(skin.axes[0],frame);cap=next(k for k,u in enumerate(us)if u>=front)
 # Protect old lower stem and every real original collar interval.
 # Shorten only physically complete freely exposed internodes above the
 # lower established shoot (source .085), using their existing directions.
 d=np.zeros_like(C);segments=[];holes=plan['holes'];start=next(k for k,u in enumerate(us)if u>=.085)
 for k in range(1,cap+1):
  d[k]=d[k-1];lo,hi=us[k-1],us[k];length=float(np.linalg.norm(C[k]-C[k-1]))
  crossing=[h['child']for h in holes if min(hi,h['hi'])>max(lo,h['lo'])+1e-12]
  # True free internode threshold, no shrink across incomplete cross sections.
  if k<=start or crossing or len(rr[0,k])!=n or len(rr[0,k-1])!=n or length<.035:continue
  fraction=.32 if lo>=.161 else lower_factor
  if fraction==0:continue
  delta=-(C[k]-C[k-1])*fraction;d[k]+=delta
  segments.append(dict(bracket=[k-1,k],source_u=[lo,hi],actual_original_length_m=length,actual_new_length_m=length*(1-fraction),actual_difference=delta.tolist()))
 d[cap+1:]=d[cap]
 for k in range(len(us)):Q[rr[0,k]]+=d[k]
 # Every welded parent aperture must see exactly one rigid displacement.
 shifts={0:np.zeros(3)};collars=[]
 for h in holes:
  ids=[k for k,u in enumerate(us)if h['lo']-1e-10<=u<=h['hi']+1e-10];assert ids
  disp=d[ids[0]];err=float(np.max(np.linalg.norm(d[ids]-disp,axis=1)));assert err<1e-12
  shifts[h['child']]=disp;collars.append(dict(child=h['child'],ring_ids=ids,actual_shift_m=disp.tolist(),actual_rigid_collar_error_m=err))
 # Every descendant of that real primary branch retains all local rings
 # and original attachment geometry exactly; no new branch body.
 def displacement(a):
  if a in shifts:return shifts[a]
  x=skin.axes[a];assert x.parent>=0
  shifts[a]=displacement(x.parent);return shifts[a]
 for (a,k),ids in rr.items():
  if a:Q[ids]+=displacement(a)
 def mount(a,point):
  if a:return displacement(a)
  p=np.asarray(point);best=None
  for k in range(cap):
   v=C[k+1]-C[k];n=float(v@v)
   if n<1e-18:continue
   t=np.clip(float((p-C[k])@v/n),0,1);g=float(np.linalg.norm(p-C[k]-t*v));key=(g,k)
   if best is None or key<best[0]:best=(key,k,t)
  _,k,t=best;return (1-t)*d[k]+t*d[k+1]
 return Q,mount,d[cap],dict(segments=segments,collars=collars,protected_lower_ring=start,cap=cap,actual_cap_shift_m=d[cap].tolist(),actual_dormant_max_error_m=float(np.max(np.linalg.norm(d[cap:]-d[cap],axis=1))))
