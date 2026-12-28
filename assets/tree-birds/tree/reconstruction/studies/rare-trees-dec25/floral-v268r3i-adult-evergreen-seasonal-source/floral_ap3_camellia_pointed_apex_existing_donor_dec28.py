"""Existing Camellia main vegetative meristem donor anatomy only.
Small pointed angular bud, finite seated neck using actual current cap
and live calibre. Three existing primary leaf primordia retain original
source topology, material roles and RNG; compact folded forms, not new
leaf actors or flowering buds. Original scene actor clock retained.
"""
import math
from floral_ap3_source_vector_double_dec28 import Vector as V
def center(points,ids):return tuple(sum(points[j][k]for j in ids)/len(ids)for k in range(3))
def pose(skin,raw,frame):
 from plant_graph import length_fraction
 assert skin.slug=='camellia-japonica'
 rows={}
 for j,(i,k,col)in enumerate(skin.descriptors):
  if i==0:rows.setdefault(k,[]).append(j)
 n=skin.plans[0]['n'];full={k:q for k,q in rows.items()if len(q)==n};cap=full[max(full)]
 front=length_fraction(skin.axes[0],frame);live=max(k for k in full if skin.plans[0]['us'][k]<=front)
 q=center(raw,cap);p=center(raw,full[live]);t=V(q)-V(p);assert t.length>1e-6
 r=sum(math.dist(raw[j],p)for j in full[live])/len(full[live]);rc=sum(math.dist(raw[j],q)for j in cap)/len(cap)
 assert r>0 and rc>0
 return dict(center=q,tangent=tuple(t.normalized()),live_radius_m=r,cap_radius_m=rc,actual_growth_front=front)
def reshape(g,p):
 # Original ellipsoid(10 sectors,7 rows) has 62 core vertices;
 # retain every face/material and existing 3 leaf donor face ranges.
 assert len(g.v)>62 and len(g.leaf_pivots)==3 and g.leaf_pivots[0][0]==62
 r=p['live_radius_m'];rc=p['cap_radius_m'];L=min(.010,max(.006,4.5*r));rad=min(.0028,.84*r)
 # Native source actor originally scales 1 at this current frame.
 # Existing tip cap measures tiny physical radius; finite neck stays
 # within cap and enters terminal host before pointed bud expands.
 inset=min(.00022,max(.00006,rc*1.4))
 zs=(-1.25*inset,-.75*inset,.10*L,.30*L,.54*L,.77*L,.94*L,L)
 rs=(0.,.42*rc,.15*rad,.72*rad,rad,.64*rad,.20*rad,0.)
 g.v[0]=(0.,0.,zs[0]);g.v[61]=(0.,0.,L)
 for k in range(1,7):
  for j in range(10):
   a=math.tau*j/10;shape=1.+.042*math.cos(5*a+.2*k)
   g.v[1+(k-1)*10+j]=(rs[k]*shape*math.cos(a),rs[k]*shape*math.sin(a),zs[k])
 core_faces=tuple(g.f[:70]);leaves=[]
 for k,(lo,hi,base) in enumerate(g.leaf_pivots):
  # Actual old donor base, same phyllotaxis, leaf count and geometry.
  az=k*2.399963;X=V((math.cos(az),math.sin(az),0.));Y=V((-X[1],X[0],0.));Z=V((0,0,1))
  base=V(base);seat=X*(.47*rad)+Z*(L*(.28+.075*k))
  scale=min(.39,L/.025)
  for j in range(lo,hi):
   v=V(g.v[j])-base
   # Fold the actual leaf tissue toward terminal axis in its original
   # sector, keeping paired physical shell/vein shapes together.
   x=v.dot(X);y=v.dot(Y);z=v.dot(Z)
   g.v[j]=tuple(seat+X*(scale*(.80*x+.18*z))+Y*(scale*.56*y)+Z*(scale*(.67*z+.22*x)))
  # Physically narrow the preformed donor petiole ring at its true seat,
  # not a broad mature-like cylinder on a tiny apex.
  for j0 in range(3):
   ids=list(range(lo+6*j0,lo+6*(j0+1)));c=V(center(g.v,ids));old=max((V(g.v[j])-c).length for j in ids);want=.075*rad*(1-.2*j0/2)
   a=min(1.,want/max(old,1e-12))
   for j in ids:g.v[j]=tuple(c+(V(g.v[j])-c)*a)
  leaves.append(dict(lo=lo,hi=hi,base=list(range(lo,lo+6))))
 return dict(core_vertices=62,core_face_count=len(core_faces),neck_ring=list(range(1,11)),leaves=leaves,actual_core_length_m=L,actual_core_radius_m=rad,actual_seat_inset_m=inset)
