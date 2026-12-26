"""Real coarse physical cambial relief on exact original native lower trunk
vertices, not a duplicate sleeve or noise-only painted bark. Parent root rim
and exact all leaf/flower hosts excluded. Root shoulders remain original R6
candidate. Fine mm fissures belong to separate physical native shader chart.
"""
import numpy as np
from grounded_root_relief import grade,smooth,need
def real_layout(trunk,rids,hosts,off,flat):
 a=np.asarray(trunk,np.int32);need(a.ndim==2 and a.shape[1]==42,"same actual original lower trunk ring structure")
 # Exact actual root incident native face vertices, including unchanged
 # original root-parent edge and all original rooted attachment vertices.
 f=np.isin(flat,rids);has=np.add.reduceat(f.astype(np.int64),off[:-1])>0
 rim=np.unique(flat[np.repeat(has,np.diff(off))]);protected=np.unique(np.r_[rim,hosts])
 mask=(a>=0)&(~np.isin(a,protected));near=np.zeros(a.shape,dtype=float)
 for j in range(len(a)):
  for i in range(a.shape[1]):
   if not mask[j,i]:continue
   # Do not introduce a hard relief boundary at a root-parent welded rim.
   n=0
   for dy in (-1,0,1):
    for dx in (-1,0,1):
     yy=j+dy
     if 0<=yy<len(a) and mask[yy,(i+dx)%a.shape[1]]:n+=1
   near[j,i]=.34+.66*smooth(3.,9.,n)
 near[~mask]=0.
 return protected,near
def mantle(old,new,trunk,protected,near,age,species):
 need(old.shape==new.shape and old.dtype==new.dtype==np.float32,"same actual original native key")
 # No early trunk or cambial stem texture. Actual body becomes weathered
 # slowly with same source growth clock, no branch growth schedule change.
 aw=float(smooth(.56,.91,age));out=new.copy()
 if aw<=0:return out,np.empty(0,np.int32)
 amp=.0027 if species=="ginkgo"else .0038
 for j,ids in enumerate(trunk):
  z=ids>=0
  if not np.any(z):continue
  q=old[ids[z]].astype(float);c=q.mean(0);r=q[:,:2]-c[:2];L=np.linalg.norm(r,axis=1);n=r/np.maximum(1e-15,L[:,None]);h=q[:,2]-grade(q[:,0],q[:,1])
  theta=np.arange(len(ids))[z]*2*np.pi/len(ids)
  # A handful of true larger cambial undulations, not a regular fine
  # texture at physically unsupported vertex spacing. Physical 1–4mm
  # actual relief, varied phase/height/irregular ridge continuity.
  f=(.50*np.sin(9*theta+1.2*np.sin(h*2.31+.3))+.28*np.sin(13*theta+.75*np.sin(h*3.77+1.28)+.8)+.19*np.sin(17*theta-.49*np.sin(h*5.33+.77)+.42))
  modulation=.67+.33*np.sin(3*theta+2.0*h+.21)**2
  age_radius=smooth(.025,.145,L);zone=smooth(.22,.48,h)*(1.-smooth(1.08,1.68,h))
  d=amp*aw*zone*near[j,z]*age_radius*modulation*f
  use=(np.abs(d)>0)&(~np.isin(ids[z],protected))
  if np.any(use):
   zids=ids[z][use];pts=q[use].copy();pts[:,:2]+=d[use,None]*n[use];out[zids]=pts.astype(np.float32)
 changed=np.flatnonzero(np.any(out!=new,axis=1));need(np.array_equal(out[protected],new[protected]),"actual every root-parent weld or exact previous living organ address unchanged")
 return out,changed
