"""Targeted fixed-petiole bending of actual juvenile foliage member blades.
No stem/host/branch/organ clock changes, no new actor. Actual local frames
of old and subordinate real leaves, and existing senescence fields retained.
"""
import math
from juvenile_arrangement import dot,smooth
def foliage_members(g,rho):
 # Real source local geometry and all subordinate Rhodo members, not
 # guessed leaves. Contiguous metric fields give exact original member end.
 pivots={lo:(lo,hi,base)for lo,hi,base in g.leaf_pivots}
 frames=g.rho_mature_leaf_frames if rho else g.cam_leaf_frames
 metric=g.rho_mature_leaf_metres if rho else g.cam_leaf_metres
 out=[]
 keys=sorted(frames)
 for j,lo in enumerate(keys):
  frame=frames[lo];limit=keys[j+1]if j+1<len(keys) else len(g.v)
  hi=lo
  while hi<limit and hi in metric:hi+=1
  assert hi>lo+18
  if lo in pivots:assert hi==pivots[lo][1]
  out.append((lo,hi,frame))
 assert len(out)==g.leaf_count
 return out
def flex_foliage_member(g,rho,member,pitch,roll):
 lo,hi,frame=foliage_members(g,rho)[member];X,Y,Z,L,W,*_=frame
 pivot=tuple(sum(g.v[i][j]for i in range(lo+12,lo+18))/6 for j in range(3))
 # Exact original longitudinal length; the first .12 lamina plus full
 # original 3-ring petiole are fixed. Deform old corolla-like senescence
 # target in the same fixed frame for coherent source even when unused
 # by the selected temporary juvenile foliage actor.
 def bend(p,t):
  if not t:return p
  q=tuple(p[j]-pivot[j]for j in range(3));x,y,z=dot(q,X),dot(q,Y),dot(q,Z)
  aa=pitch*t;bb=roll*t
  xx=x*math.cos(aa)-z*math.sin(aa);zz=x*math.sin(aa)+z*math.cos(aa)
  yy=y*math.cos(bb)-zz*math.sin(bb);zz=y*math.sin(bb)+zz*math.cos(bb)
  return tuple(pivot[j]+xx*X[j]+yy*Y[j]+zz*Z[j]for j in range(3))
 for i in range(lo+18,hi):
  p=g.v[i];t=smooth((dot(tuple(p[j]-pivot[j]for j in range(3)),X)/L-.12)/.88)
  if not t:continue
  g.v[i]=bend(p,t)
  if g.senescence_fields is not None:
   target,threshold,selected=g.senescence_fields[i];g.senescence_fields[i]=(bend(target,t),threshold,selected)
 return g
JUVENILE_FOLIAGE_SPACING={'camellia-japonica': {2159: ((3, -0.62, 0.0),), 2160: ((2, -0.5, 0.0),), 2161: ((7, -0.62, 0.0),)}, 'rhododendron-arboreum': {2287: ((24, -0.34, 0.0), (7, 0.18, 0.0))}}
# Actual modeled f115 inter-site primary/subordinate shell contacts: Cam
# residual 186; Rhodo 0, but intra-donor residual and native/full-life holds remain.
