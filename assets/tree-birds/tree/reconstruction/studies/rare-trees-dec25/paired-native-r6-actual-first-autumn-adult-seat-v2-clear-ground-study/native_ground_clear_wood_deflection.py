"""Exact source physical wood-deflection search for real donor ground contact.
Find a nearby root/trunk-clear original soil point using actual projected
above-ground native root triangles over the entire requested persistence,
including source wind margin. Never lift a leaf over a tall trunk bbox."""
from __future__ import annotations
import math
import numpy as np
from first_cycle_native_true_ground_contact import cell_bound,root_contact
def clear_site(src,relative_xy,travel,u,grid,root,start,end,maxshift=1.25):
 src=np.asarray(src,float);D=np.asarray(travel,float);D/=max(np.linalg.norm(D),1e-12);rel=np.asarray(relative_xy,float)
 relevant=[q for q in root if start-.04<=q[0]<=end+.04 and len(q[1])]
 if relevant:
  mn=np.min(np.stack([q[2].min(0)for q in relevant]),axis=0)-.003;mx=np.max(np.stack([q[3].max(0)for q in relevant]),axis=0)+.003
 else:mn=np.array([2.,2.]);mx=np.array([-2.,-2.])
 cand=[]
 def try_xy(z,reason):
  C=rel+z;bd=(C.min(0)-.00025,C.max(0)+.00025)
  bound_clear=not relevant or np.any(bd[1]<mn)or np.any(bd[0]>mx)
  top=-1. if bound_clear else root_contact(bd,root,u,grid,start,end)
  floor=float(cell_bound(u,grid,np.asarray([bd[0]]),np.asarray([bd[1]]),"max")[0]);ok=top<=floor+.0003
  row=(ok,float(np.linalg.norm(z-src)),z,C,top,floor,reason);cand.append(row);return ok
 safe=False
 for step in (0.,.025,.05,.075,.10,.125,.15,.20,.25):
  if try_xy(src+step*D,"original intended fall drift"):safe=True;break
 if not safe:
  outward=src-(mn+mx)*.5;outward/=max(np.linalg.norm(outward),1e-12)
  if np.linalg.norm(outward)<.5:outward=D
  dirs=[outward]
  for a in (.55,-.55,1.05,-1.05,1.55,-1.55,math.pi):
   cs,sn=math.cos(a),math.sin(a);dirs.append(np.asarray([cs*outward[0]-sn*outward[1],sn*outward[0]+cs*outward[1]]))
  for step in (.08,.13,.19,.26,.34,.43,.55,.68,.82):
   if step>maxshift:continue
   for dd in dirs:
    if try_xy(src+step*dd,"nearest nearby physical wood deflection"):safe=True;break
   if safe:break
 if not safe:
  l=rel.min(0);h=rel.max(0);choices=[np.asarray([mn[0]-(src[0]+h[0])-.012,0.]),np.asarray([mx[0]-(src[0]+l[0])+.012,0.]),np.asarray([0.,mn[1]-(src[1]+h[1])-.012]),np.asarray([0.,mx[1]-(src[1]+l[1])+.012])]
  delta=min(choices,key=lambda v:np.linalg.norm(v));assert np.linalg.norm(delta)<=maxshift and try_xy(src+delta,"minimum true donor wood-envelope bounding exit")
  safe=True
 row=next(q for q in cand if q[0]);assert row[0]and row[1]<=maxshift and safe
 return row
