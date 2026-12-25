"""Rooted meadow geometry for grounded Cambial trees, spatially bounded source candidate only.

The exact original site draws, grade, dimensions and far-blade geometry are
retained. Near blades are curved and terminate at the same metre-scale sizes.
Contact times derive from the actual byte-verified grounded wood key positions,
not old raised root centreline estimates. No bpy, no file writes on import.
"""
from __future__ import annotations
from math import sin,cos,tau
from random import Random
import numpy as np
from grounded_root_relief import grade
from ground_cambial_detail import curved_ribbon

AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def exact_sites(spec):
 rng=Random(spec["seed"]+555);rows=[]
 # Original yard() draw schedule: all accepted and rejected random draws retained.
 for j in range(6300):
  small=j<1400;rg=2.65 if small else 13.
  x,y=rng.uniform(-rg,rg),rng.uniform(-rg,rg);rr=x*x+y*y
  prob=.71+.17*sin(2.2*x+1.43*y)+.11*sin(.91*x-2.73*y)
  if rr<.025 or rng.random()>prob*(.82 if not small else .92):continue
  for l in range(3):
   xx=x+rng.uniform(-.024,.025);yy=y+rng.uniform(-.024,.025);az=rng.uniform(0,tau)
   h=rng.uniform(.025,.087);d=rng.uniform(.011,.052);s=rng.uniform(.0018,.0065)
   rows.append((j,l,xx,yy,az,h,d,s,xx*xx+yy*yy<2.4**2))
 return rows
def local_triangles(roots,trunk,offsets,flat):
 a=np.unique(np.r_[[i for root in roots for kind in ("rings","collars") for row in root[kind] for i in row],trunk[:10][trunk[:10]>=0]])
 mark=np.isin(flat,a);fs=np.flatnonzero(np.add.reduceat(mark.astype(np.int8),offsets[:-1])>0)
 f=[]
 for i in fs:
  q=flat[offsets[i]:offsets[i+1]]
  f.extend((q[0],q[k],q[k+1]) for k in range(1,len(q)-1))
 t=np.asarray(f,dtype=np.int32)
 need(0<len(t)<12000,"bounded exact basal/root source faces")
 return t
def top_height(xy,tri):
 """Max actual root/trunk triangle height at exact blade origin; not per-pixel proof."""
 h=np.full(len(xy),-np.inf)
 # Batch bounded; no all-scene face expansion or geometry modification.
 for i in range(0,len(tri),64):
  p=tri[i:i+64];a,b,c=p[:,0],p[:,1],p[:,2]
  u=b-a;v=c-a
  den=u[:,0]*v[:,1]-u[:,1]*v[:,0]
  safe=np.abs(den)>1.e-12
  if not safe.any():continue
  a=a[safe];u=u[safe];v=v[safe];den=den[safe]
  # Spatial rejection only for well-conditioned batches, with conservative
  # centimetrical margin. All near-degenerate projected triangles retain the
  # original full evaluation. Accepted barycentric points must lie within
  # the convex triangle span up to the original 1e-8 tolerance. Exact
  # authentic source contact-age replay remains a mandatory separate gate.
  b=a+u;c=a+v
  if min(np.abs(den))>=1.e-7 and np.max(np.abs(np.r_[a[:,:2],b[:,:2],c[:,:2]]))<=10. and np.max(np.abs(xy))<=4.:
   lo=np.minimum(np.minimum(a[:,:2],b[:,:2]),c[:,:2]).min(axis=0)-.01
   hi=np.maximum(np.maximum(a[:,:2],b[:,:2]),c[:,:2]).max(axis=0)+.01
   active=np.flatnonzero(np.all((xy>=lo)&(xy<=hi),axis=1))
   if not len(active):continue
  else:active=np.arange(len(xy))
  q=xy[active,None,:]-a[None,:,:2]
  s=(q[:,:,0]*v[None,:,1]-q[:,:,1]*v[None,:,0])/den[None,:]
  t=(u[None,:,0]*q[:,:,1]-u[None,:,1]*q[:,:,0])/den[None,:]
  inside=(s>=-1.e-8)&(t>=-1.e-8)&(s+t<=1.+1.e-8)
  z=a[None,:,2]+s*u[None,:,2]+t*v[None,:,2]
  h[active]=np.maximum(h[active],np.where(inside,z,-np.inf).max(axis=1))
 return h
def contacts(rows,tri_indices,key_positions):
 ids=np.asarray([i for i,r in enumerate(rows) if r[-1]],dtype=np.int32)
 xy=np.asarray([[rows[i][2],rows[i][3]] for i in ids]);g=grade(xy[:,0],xy[:,1])
 first=np.full(len(ids),2.,dtype=np.float64);counts=[];before=None
 # All 20 exact native shape keys and their 19 linear midpoints; positions streamed.
 for i,(age,xyz) in enumerate(key_positions):
  need(i<20 and age==AGES[i] and xyz.dtype==np.float32 and np.isfinite(xyz).all(),"exact verified shape-key source")
  tri=xyz[tri_indices].astype(np.float64)
  probes=[(age,tri)] if before is None else [((AGES[i-1]+age)/2.,(before+tri)*.5),(age,tri)]
  for t,q in probes:
   hit=top_height(xy,q)>g+.003
   first=np.minimum(first,np.where(hit,t,2.))
   counts.append({"age":t,"source_covered_blade_origins":int(hit.sum())})
  before=tri
 need(len(counts)==39,"all key and half-step sampled grounded wood")
 # Finish withdrawal before the earliest observed contact with an additional
 # half-interval lead. This is conservative sampled evidence, not a continuous
 # swept-volume guarantee. Keep site rooted during the whole transition.
 ends=np.full(len(rows),2.,dtype=np.float64)
 for i,v in zip(ids,first):
  if v<1.5:
   earlier=[q["age"] for q in counts if q["age"]<v]
   ends[i]=max(0.,earlier[-1] if earlier else 0.)
 return ends,{"near_blades":len(ids),"sampled_origin_contact_count":int(np.sum(first<1.5)),"covered_at_first_key":int(counts[0]["source_covered_blade_origins"]),"contact_samples":counts}
def arrays(spec,rows,ends):
 need(len(ends)==len(rows),"one rooted contact age per original blade")
 V=[];F=[];C=[];smooth=[];orig=[];fade=[];far=[]
 for i,(j,l,x,y,az,h,d,s,near) in enumerate(rows):
  # scalar grade is exact old land_z formula, use standard scalar trig so all
  # old far vertices reproduce the original source floating point sequence.
  z=.008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-__import__("math").exp(-.22*(x*x+y*y)))
  if near:
   v,f=curved_ribbon(x,y,z,az,h,d,s,Random(spec["seed"]+802119+j*17+l))
  else:
   dx,dy=cos(az),sin(az);gx,gy=-dy*s,dx*s
   v=[(x+gx,y+gy,z),(x-gx,y-gy,z),(x-gx*.5+dx*d*.32,y-gy*.5+dy*d*.32,z+h*.62),(x+gx*.5+dx*d*.32,y+gy*.5+dy*d*.32,z+h*.62),(x+dx*d,y+dy*d,z+h)]
   f=[(0,1,2,3),(2,4,3)];far.extend(v)
  o=len(V);V.extend(v);F.extend(tuple(o+j for j in q) for q in f);C.extend([j%5]*len(f))
  smooth.extend([bool(near)]*len(f));orig.extend([(x,y,z)]*len(v));fade.extend([float(ends[i])]*len(v))
 need(len(V)<220000 and len(F)<150000,"bounded exact meadow geometry")
 return V,F,C,smooth,orig,fade,far
