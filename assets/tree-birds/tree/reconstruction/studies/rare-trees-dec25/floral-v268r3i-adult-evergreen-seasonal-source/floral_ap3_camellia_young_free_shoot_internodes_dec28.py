"""Camellia juvenile two long free lateral shafts, actual physical
internode correction. Unlike generic whole-branch scale, retain existing
welded collars and first five support rings (including original early
pioneer site bracket). Preserve original site clocks and ring identities;
source owner moves from measured actual physical mount projection.
"""
import math
from collections import defaultdict
import numpy as np
from plant_graph import length_fraction
TARGETS={2608:.28,2609:.36}
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def source(skin,raw,frame):
 assert skin.slug=='camellia-japonica';p=np.asarray(raw);out=p.copy();r=defaultdict(list)
 for j,(a,k,c)in enumerate(skin.descriptors):
  if a in TARGETS:r[a,k].append(j)
 rows={};meta=[]
 for a,factor in TARGETS.items():
  axis=skin.axes[a];assert axis.parent==0 and not skin.plans[a]['holes'] and not any(x.parent==a and x.id in skin.plans for x in skin.axes)
  us=skin.plans[a]['us'];n=skin.plans[a]['n'];C=np.array([p[r[a,k]].mean(0)for k in range(len(us))]);assert all(len(r[a,k])==n for k in range(len(us)))
  protected=4;front=length_fraction(axis,frame);cap=next(k for k,u in enumerate(us)if u>=front)
  age=smooth((frame-axis.birth)/max(1.,axis.end-axis.birth))*(1-smooth((frame-115)/72))
  d=np.zeros_like(C)
  if cap>protected:
   for k in range(protected+1,cap+1):
    w=smooth((min(us[k],front)-us[protected])/max(1e-10,min(.105,front-us[protected])))
    d[k]=-(C[k]-C[protected])*factor*age*w
   d[cap+1:]=d[cap]
  for k in range(len(us)):out[r[a,k]]+=d[k]
  rows[a]=(C,d,cap);meta.append(dict(axis=a,old_source_birth=axis.birth,old_source_end=axis.end,protected_rings=list(range(protected+1)),actual_current_front=front,shortening_factor=factor,source_age_weight=age))
 def mount_shift(a,point):
  if a not in rows:return np.zeros(3),None
  C,d,cap=rows[a];p=np.asarray(point);poss=[]
  for k in range(cap):
   v=C[k+1]-C[k];n=float(v@v)
   if n<1e-18:continue
   t=max(0.,min(1.,float((p-C[k])@v/n)));q=C[k]+v*t
   poss.append((float(np.linalg.norm(p-q)),k,t,q))
  gap,k,t,q=min(poss,key=lambda z:(z[0],z[1]));move=(1-t)*d[k]+t*d[k+1]
  return move,dict(actual_ring_bracket=[k,k+1],actual_axial_fraction=t,actual_old_centerline_distance_m=gap,actual_original_physical_mount_projection=q.tolist())
 return out,mount_shift,rows,meta
