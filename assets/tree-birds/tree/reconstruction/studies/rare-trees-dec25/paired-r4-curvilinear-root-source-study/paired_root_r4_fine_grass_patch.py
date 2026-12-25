"""Additive irregular true fine grass tuft groundcover near the real root garden.
Existing r3 and r4-scheduled blades, donors, soil, root flare and far horizon
stay exact. New fine basal grass clusters are deterministic, variably dense,
unrelated to camera direction, with physical wind/root envelope proof across all
original native structural source ages. A bare irregular basal soil band stays.
No edits, artifact writes, or Blender launch on import.
"""
from __future__ import annotations
import math
from random import Random
import hashlib
from collections import defaultdict
import numpy as np
from grounded_root_relief import need
from grounded_tuft_field_r3 import exact_sites,tufts,final_mesh
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def patch_clusters(spec,old):
 # Existing accepted tuft points; protect actual old grass from a new generic
 # uniformly sprinkled lawn. Grid is a spatial occupancy check only, not
 # new site placement; jittered new centers follow a broad biological patch.
 centers=defaultdict(list)
 for row in old:
  if row[-1]:centers[row[0]].append((row[2],row[3]))
 grid=defaultdict(list);cs=.045
 def cell(x,y):return (math.floor(x/cs),math.floor(y/cs))
 def enter(x,y):
  u,v=cell(x,y);grid[u,v].append((x,y))
 for pts in centers.values():
  x,y=np.asarray(pts).mean(0);enter(float(x),float(y))
 rng=Random(spec["seed"]+448703117)
 rows=[];cluster=0;attempts=0
 while cluster<810:
  attempts+=1;need(attempts<=30000,"bounded deterministic true fine near grass site draws")
  a=rng.uniform(0.,math.tau);r=math.sqrt(rng.uniform(.49**2,2.33**2));x=r*math.cos(a);y=r*math.sin(a)
  # Natural wet/dry patch variability, and retain a real exposed soil collar
  # near the tree root. No camera-specific fading or root-covering screen.
  patch=.48+.20*math.sin(2.2*x-1.48*y)+.17*math.cos(1.18*x+2.09*y)+.095*math.sin(4.15*x+3.7*y)
  if rng.random()>max(.17,min(.94,patch)):continue
  u,v=cell(x,y);dist=.027+.013*(1.-patch)
  if any((x-p)**2+(y-q)**2<dist*dist for i in range(u-1,u+2) for j in range(v-1,v+2) for p,q in grid[i,j]):continue
  enter(x,y);j=10000+cluster;cluster+=1
  n=3+int(rng.random()<.91)+int(rng.random()<.67)+int(rng.random()<.34)
  pa=rng.uniform(0.,math.tau);h0=rng.uniform(.017,.058)
  for l in range(n):
   alpha=pa+l*2.399963229728653+rng.uniform(-.45,.45);rr=rng.uniform(.002,.021);xx=x+rr*math.cos(alpha);yy=y+rr*math.sin(alpha)
   if not .47**2<xx*xx+yy*yy<2.4**2:continue
   height=h0*rng.uniform(.72,1.23);lean=rng.uniform(.009,.036);half=rng.uniform(.0009,.00285)
   rows.append((j,l,xx,yy,alpha+rng.uniform(-.55,.55),height,lean,half,True))
 need(len(rows)>2800 and len(rows)<4500 and len({(r[0],r[1]) for r in old+rows})==len(old)+len(rows),"genuinely new distinct physical grass blades, retain existing row IDs")
 return old+rows,{"exact_existing_rows":len(old),"additional_near_tuft_centers":cluster,"additional_fine_blade_rows":len(rows),"near_positions_outer_radius_m":2.4,"bare_basal_new_blade_exclusion_m":.47,"new_blade_height_range_m":[min(q[5] for q in rows),max(q[5] for q in rows)],"native_blade_halfwidth_range_m":[min(q[7] for q in rows),max(q[7] for q in rows)],"new_source_positions_sha256":digest(np.asarray(rows,dtype=np.float64))}
def source_rows(spec):
 old,earlier=tufts(spec,exact_sites(spec));rows,patch=patch_clusters(spec,old)
 return old,rows,earlier,patch
def reconstruct(spec,root_r3_contact_records,root_r4_existing_updates,new_contact_records):
 old,rows,prior,patch=source_rows(spec)
 old_end=np.full(len(old),2.,np.float64);r3={(int(j),int(l)):float(a) for j,l,a in root_r3_contact_records};r4={(int(j),int(l)):float(v) for j,l,_,v in root_r4_existing_updates}
 for i,r in enumerate(old):old_end[i]=min(r3.get((r[0],r[1]),2.),r4.get((r[0],r[1]),2.))
 new_end=np.r_[old_end,np.full(len(rows)-len(old),2.,np.float64)]
 mapping={(int(j),int(l)):float(a) for j,l,a in new_contact_records}
 for i,r in enumerate(rows):
  if i>=len(old):new_end[i]=mapping.get((r[0],r[1]),2.)
 need(len(mapping)==sum(q<1.5 for q in new_end[len(old):]),"all distinct newly contacted true grass row outcomes")
 return old,rows,old_end,new_end,prior,patch
