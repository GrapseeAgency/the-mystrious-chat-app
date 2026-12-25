"""Natural near-root meadow source: real curved blade tufts and root-safe contact.

Original site draws, original IDs and grades, exact prior far geometry never
change. Near clumps gain small varied basal blades (not a regular lawn).
Contact uses each true curved blade envelope plus its full source wind reach,
not just an anchor point. All proposed root keys and actual native-linear
midpoints are independently source-pinned before a future native author.
No bpy, no renders, no native writes.
"""
from __future__ import annotations
from math import sin,cos,tau,pi
from random import Random
import hashlib
import numpy as np
from grounded_root_relief import grade,need
from ground_cambial_detail import curved_ribbon
from grounded_meadow_contact import exact_sites,arrays,AGES
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def tufts(spec,old):
 # Append new short blades only beside original near tuft centers. Preserve
 # all existing random draws/IDs and the genuine distant horizon meadow.
 groups={}
 for row in old:
  if row[-1]:groups.setdefault(row[0],[]).append(row)
 fresh=[]
 for j,rows in sorted(groups.items()):
  if len(rows)<2:continue
  xx=float(np.mean([r[2] for r in rows]));yy=float(np.mean([r[3] for r in rows]))
  rho=xx*xx+yy*yy
  if rho<.018 or rho>2.34**2:continue
  rr=Random(spec["seed"]+7780523+j*97)
  wet=.48+.22*sin(3.4*xx-1.6*yy)+.13*cos(2.7*yy+1.1*xx)
  if rr.random()>np.clip(wet,.18,.78):continue
  n=1+int(rr.random()<.70)+int(rr.random()<.24)
  direction=rr.uniform(0.,tau)
  for h in range(n):
   a=direction+h*2.399963+rr.uniform(-.38,.38);r0=rr.uniform(.008,.024)
   x=xx+r0*cos(a);y=yy+r0*sin(a)
   if x*x+y*y>2.4**2 or x*x+y*y<.009:continue
   # Real secondary basal grass leaves, shorter and narrower than the
   # original taller blades. Species ground palette and soil are unchanged.
   ht=rr.uniform(.018,.064);lean=rr.uniform(.009,.036);half=rr.uniform(.00115,.0038)
   fresh.append((j,3+h,x,y,a+rr.uniform(-.60,.60),ht,lean,half,True))
 need(len({(r[0],r[1]) for r in old+fresh})==len(old)+len(fresh),"stable original and genuinely distinct near blade source IDs")
 return old+fresh,{"original_rows":len(old),"new_near_basal_leaves":len(fresh),"original_near_blades":sum(r[-1] for r in old),"final_near_blades":sum(r[-1] for r in old+fresh)}
def footprints(spec,rows):
 ids=[];lo=[];hi=[];anchor=[]
 for i,(j,l,x,y,az,h,d,s,near) in enumerate(rows):
  if not near:continue
  z=float(grade(np.asarray(x),np.asarray(y)));v,_=curved_ribbon(x,y,z,az,h,d,s,Random(spec["seed"]+802119+j*17+l));v=np.asarray(v,dtype=np.float64)
  H=max(0.,float(v[:,2].max()-z));bend=.15*H*min(1.,H/.08)
  # Existing exact native near grass wind amount, conservative full swaying
  # envelope in both directions, millimetrical tolerance for soil triangles.
  pad=np.array([bend+.001,.51*bend+.001])
  ids.append(i);lo.append(v[:,:2].min(axis=0)-pad);hi.append(v[:,:2].max(axis=0)+pad);anchor.append([x,y])
 return np.asarray(ids,dtype=np.int32),np.asarray(lo),np.asarray(hi),np.asarray(anchor)
def contacts(spec,rows,tri_indices,keys):
 # SciPy used only for this pure independent source replay; native author
 # consumes exact pinned contact outcomes and reconstructs identical mesh.
 from scipy.spatial import cKDTree
 import scipy
 need(scipy.__version__=="1.17.0","pinned source-only spatial tree")
 ids,blo,bhi,anchor=footprints(spec,rows);bc=(blo+bhi)*.5;bh=(bhi-blo)*.5;br=np.linalg.norm(bh,axis=1);tree=cKDTree(bc)
 first=np.full(len(ids),2.,dtype=np.float64);counts=[];before=None
 def hits(tr):
  # Project only exact actual triangles above actual source grade. The
  # original soil is the verified same analytic grid, <0.1mm discrepancy
  # around roots in prior genuine source ground triangle check.
  h=tr[:,:,2]-grade(tr[:,:,0],tr[:,:,1]);tri=tr[np.any(h>.0004,axis=1),:,:2]
  if not len(tri):return np.zeros(len(ids),dtype=bool)
  lo=tri.min(axis=1);hi=tri.max(axis=1);cent=(lo+hi)*.5;rad=np.linalg.norm((hi-lo)*.5,axis=1)
  near=tree.query_ball_point(cent,rad+float(br.max())+.0002,workers=1)
  found=np.zeros(len(ids),dtype=bool)
  for j,q in enumerate(near):
   c=np.asarray(q,dtype=np.int64)
   if not len(c):continue
   hit=np.all((blo[c]<=hi[j]+.0002)&(bhi[c]>=lo[j]-.0002),axis=1);c=c[hit]
   if not len(c):continue
   # Exact rectangle-vs-projected convex triangle separating-axis test.
   # This remains conservative, since actual blade envelope includes all
   # source wind reach and the whole above-grade source triangle footprint.
   T=tri[j];ed=np.roll(T,-1,axis=0)-T;axes=np.column_stack((-ed[:,1],ed[:,0]));norm=np.linalg.norm(axes,axis=1)
   axes=axes[norm>1e-12]
   if len(axes):
    t=T@axes.T;proj=bc[c]@axes.T;extent=bh[c]@np.abs(axes).T
    valid=np.all((proj-extent<=t.max(axis=0)+.0002*np.linalg.norm(axes,axis=1))&(proj+extent>=t.min(axis=0)-.0002*np.linalg.norm(axes,axis=1)),axis=1)
    c=c[valid]
   found[c]=True
  return found
 for i,(age,xyz) in enumerate(keys):
  need(age==AGES[i] and xyz.dtype==np.float32 and np.all(np.isfinite(xyz)),"actual pinned original or independently validated proposed root bank")
  tri=xyz[tri_indices].astype(np.float64)
  pairs=[(age,tri)] if before is None else [((AGES[i-1]+age)*.5,(before+tri)*.5),(age,tri)]
  for a,q in pairs:
   hit=hits(q);first=np.minimum(first,np.where(hit,a,2.))
   counts.append({"age":a,"covered_actual_curved_and_wind_envelopes":int(hit.sum())})
  before=tri
 need(len(counts)==39,"all 20 exact saved and 19 native linear midpoint root contacts")
 ends=np.full(len(rows),2.,dtype=np.float64)
 for i,v in zip(ids,first):
  if v<1.5:
   earlier=[q["age"] for q in counts if q["age"]<v];ends[i]=max(0.,earlier[-1] if earlier else 0.)
 witness={"near_blades":len(ids),"contacted_actual_curved_and_wind_envelopes":int(np.sum(first<1.5)),"covered_first_key":counts[0]["covered_actual_curved_and_wind_envelopes"],"covered_adult":counts[-1]["covered_actual_curved_and_wind_envelopes"],"source_contact_samples":counts,
          "source_envelope_sha256":digest(np.column_stack((blo,bhi))),"source_contact_ends_sha256":digest(ends),
          "withdraw_before_first_sampled_contact":True,"scope":"Conservative actual curved blade envelope plus full original source wind projected contact with real above-grade root triangles across all original structural source keys. Might suppress some blades that would not physically collide; not a continuous 3D swept-volume or native beauty guarantee."}
 return ends,witness
def final_mesh(spec,rows,ends):
 return arrays(spec,rows,ends)
