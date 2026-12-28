"""Actual physical young vegetative tip V2, separate from the earlier held
pose-only draft. A tiny rooted cambial neck follows measured source cap, a
closed living bud body expands by true prior ring calibre, and three compact
primordial leaves use original AP3 leaf equations. The output is a real
metric mesh; no mature leaf addition, camera-facing object or clock reset.
"""
import math,random
from floral_ap3_source_vector_double_dec28 import Vector as V
def build(pose,organ_api,M):
 cap=V(pose['cap_center']);z=V(pose['tangent']).normalized()
 x=V((0,0,1)).cross(z).normalized();y=z.cross(x).normalized()
 r=pose['live_radius_m'];rc=pose['cap_radius_m'];inset=pose['seat_inset_m']
 assert r>0 and rc>0 and inset>0
 L=4.8*r;nominal=max(.00001,.85*r)
 g=organ_api.Geo();rings=[];n=10
 # Exact terminal cap has tiny physical radius; preserve its true support
 # and avoid placing a large visual donor on a point. Continuous taper from
 # narrow immersed neck through the real living bud body.
 zs=(-.60*inset,0.,.10*L,.30*L,.52*L,.77*L,L)
 rs=(.42*rc,.48*rc,max(.48*rc,.20*r),.67*r,nominal,.53*r,.035*r)
 for j,(u,w)in enumerate(zip(zs,rs)):
  row=[]
  for k in range(n):
   a=math.tau*k/n;variation=1+.042*math.sin(3*a+j*.45)
   row.append(g.vertex((w*variation*math.cos(a),w*variation*math.sin(a),u)))
  rings.append(row)
 for a,b in zip(rings,rings[1:]):
  for k in range(n):
   m=(k+1)%n;g.quad(a[k],a[m],b[m],b[k],M['leaf_new'])
 g.face(tuple(reversed(rings[0])),M['leaf_new']);g.face(rings[-1],M['leaf_new'])
 core_vertices=len(g.v);core_faces=len(g.f)
 # Primordial geometry keeps old donor shell/vein curves and exact finite
 # petiole topology. No lower size clamp overrides actual cambial calibre.
 sc=min(pose['scale'],r/.0032)
 rng=random.Random(pose['donor_seed']);leaves=[]
 for k in range(3):
  az=k*2.399963;seat=(.52*r*math.cos(az),.52*r*math.sin(az),L*(.32+.075*k))
  # Build in native source leaf-local metric equations, then apply physical
  # size scaling solely to this new donor and move its exact old base
  # inside the real closed central bud.
  start=len(g.v);face_start=len(g.f)
  # V1 measured genuine lamina-core overlap. Preserve its supported
  # central neck and body, instead address true petiole anatomy: a short
  # narrower leaf stalk starts inside the outer bud, then projects the
  # lamina past the physical core. Young flexible tissue is thinner than
  # the prior scaled mature-like shell.
  organ_api.leaf(g,True,(0,0,0),az,.0105+.0014*k,.0036,.64*r/sc,
     rng.uniform(1.10,1.34),rng,M,True)
  for j in range(start,len(g.v)):
   g.v[j]=tuple(sc*q+seat[i]for i,q in enumerate(g.v[j]))
  for k0 in range(3):
   ids=range(start+6*k0,start+6*(k0+1))
   c=tuple(sum(g.v[j][i]for j in ids)/6 for i in range(3))
   old=max(math.dist(g.v[j],c)for j in ids);want=.075*r*(1-.28*k0/2)
   alpha=min(1.,want/old)
   for j in ids:g.v[j]=tuple(c[i]+alpha*(g.v[j][i]-c[i])for i in range(3))
  # Existing true shell midpoint geometry remains intact; only its local
  # paired physical thickness changes. 35×7 top/bottom source pairs, no
  # geometry removal or change to source face IDs.
  for j in range(start+18,start+508,2):
   u,v=g.v[j],g.v[j+1];c=tuple((x+y)*.5 for x,y in zip(u,v))
   thickness=math.dist(u,v);alpha=min(1.,.11*r/thickness)
   g.v[j]=tuple(c[i]+alpha*(u[i]-c[i])for i in range(3))
   g.v[j+1]=tuple(c[i]+alpha*(v[i]-c[i])for i in range(3))
  leaves.append(dict(start=start,end=len(g.v),face_start=face_start,face_end=len(g.f),seat=seat,petiole_source_prefix=list(range(start,start+18))))
 local=list(g.v);world=[tuple(cap+x*p[0]+y*p[1]+z*p[2])for p in local]
 return dict(points=world,local=local,faces=list(g.f),material_indices=list(g.mi),
    core_vertices=core_vertices,core_faces=core_faces,base_ring=rings[0],
    cap_ring=rings[1],leaves=leaves,actual_core_length_m=L,actual_max_core_radius_m=nominal,actual_primordial_scale=sc)
