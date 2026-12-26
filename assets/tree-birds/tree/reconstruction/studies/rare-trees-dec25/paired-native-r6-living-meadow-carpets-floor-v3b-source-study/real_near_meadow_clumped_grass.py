"""Additive real curved folded grass carpet in interrupted ecological
patches outside true rooted anatomy. Old exact native R6 grass, root
position and soil floor retained. No camera-driven screen, stones, fake
terrain or new source native launch. Root-contact outcomes are independent.
"""
import math
from random import Random
from collections import defaultdict
import numpy as np
from grounded_root_relief import grade,need
from r6_living_side_root_body_v2 import soil_floor_bounds
def digest(x):
 import hashlib
 return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def centers(spec,old,ends):
 # Old actually adult-persistent tufts establish occupied rooted clusters.
 # Sample new moist patch gaps outside source root collar; no global lawn.
 groups=defaultdict(list)
 for q,e in zip(old,ends):
  if q[-1]and e>1.:groups[q[0]].append((q[2],q[3]))
 cell=.052;grid=defaultdict(list)
 def ij(x,y):return (math.floor(x/cell),math.floor(y/cell))
 def add(x,y):
  u,v=ij(x,y);grid[u,v].append((float(x),float(y)))
 for q in groups.values():
  x,y=np.mean(q,axis=0);add(x,y)
 rng=Random(spec["seed"]+284277031);patches=[]
 for j in range(9):
  a=rng.uniform(0.,math.tau);r=rng.uniform(.88,2.35);patches.append((math.cos(a)*r,math.sin(a)*r,rng.uniform(.19,.54),rng.uniform(.62,1.)))
 fresh=[];sites=[];attempt=0
 while len(sites)<760:
  attempt+=1;need(attempt<60000,"bounded true patch meadow source")
  a=rng.uniform(0,math.tau);r=math.sqrt(rng.uniform(.72**2,2.30**2));x=r*math.cos(a);y=r*math.sin(a)
  field=min(1.,sum(h*math.exp(-((x-p)**2+(y-q)**2)/(2*s*s))for p,q,s,h in patches))
  if rng.random()>.12+.78*field:continue
  # Real interrupted fine grasses establish in patches. Avoid crowding
  # actual old live clump centres without stripping any old adult vegetation.
  d=.037+.023*(1-field);u,v=ij(x,y)
  if any((x-p)**2+(y-q)**2<d*d for i in range(u-2,u+3)for j in range(v-2,v+3)for p,q in grid[i,j]):continue
  add(x,y);j=20000+len(sites);sites.append((j,x,y,field))
  n=4+int(rng.random()<.92)+int(rng.random()<.66)+int(rng.random()<.34);angle=rng.uniform(0,math.tau);h0=rng.uniform(.041,.085)
  for l in range(n):
   aa=angle+l*2.399963+rng.uniform(-.36,.36);rr=rng.uniform(.002,.023);xx=x+rr*math.cos(aa);yy=y+rr*math.sin(aa)
   if not .70**2<xx*xx+yy*yy<2.35**2:continue
   # True narrow-to-broad natural meadow leaves, with a folded midrib and
   # spatially variable inward/outward spring curvature. Stable source ID.
   h=h0*rng.uniform(.66,1.24);width=rng.uniform(.0018,.00425);lean=rng.uniform(.015,.049);curl=rng.uniform(.10,.46);bend=rng.uniform(-.45,.45)
   fresh.append((j,l,xx,yy,aa+rng.uniform(-.50,.50),h,width,lean,curl,bend))
 need(3500<len(fresh)<6000 and len({(q[0],q[1])for q in fresh})==len(fresh),"bounded real unique new established grass blade actors")
 return fresh,sites,patches
def blade(row):
 j,l,x,y,az,h,w,lean,curl,bend=row;lo,hi=soil_floor_bounds(np.asarray([x]),np.asarray([y]));z=float(lo[0])-.00055
 u=np.array([math.cos(az),math.sin(az)]);v=np.array([-u[1],u[0]]);V=[];F=[]
 # Nine folded transverse stations, actual midrib crown and thin lateral
 # shoulders; smoothly curved blade not a flat paper triangle.
 for i in range(9):
  t=i/9;uv=u*(lean*(t*t*(.58+.42*t)))+v*(bend*lean*math.sin(math.pi*t)*t)
  height=h*(t*(1.03-.09*t)-curl*.24*t**3)
  a=w*(.40+.78*math.sin(math.pi*min(.999,t+.11))**.84)*(1.-t)**.53
  pitch=.24+.16*math.sin(t*math.pi)
  for side in (-1,0,1):
   q=np.array([x,y])+uv+side*a*v
   elevation=height+(1.-abs(side))*a*pitch
   V.append((float(q[0]),float(q[1]),float(z+elevation)))
 tip=np.array([x,y])+u*lean
 V.append((float(tip[0]),float(tip[1]),float(z+h*(.94-curl*.24))))
 for i in range(8):
  for s in range(2):F.append((3*i+s,3*i+s+1,3*(i+1)+s+1,3*(i+1)+s))
 F.extend(((24,25,27),(25,26,27)))
 return np.asarray(V,np.float32),F,(x,y,z)
def footprint(rows):
 lows=[];highs=[]
 for q in rows:
  V,F,root=blade(q);h=max(0.,float(V[:,2].max()-root[2]));bend=.15*h*min(1.,h/.08);p=np.asarray([bend+.001,.51*bend+.001]);lows.append(V[:,:2].astype(float).min(0)-p);highs.append(V[:,:2].astype(float).max(0)+p)
 return np.asarray(lows),np.asarray(highs)
def mesh(spec,rows,ends):
 V=[];F=[];C=[];SM=[];OR=[];E=[];NEAR=[]
 for q,end in zip(rows,ends):
  x,ff,o=blade(q);n=len(V);V.extend(x.tolist());F.extend(tuple(n+j for j in f)for f in ff)
  # Same native old meadow pigment roles. Living patch variations use
  # the original palette and natural a few dried blades, not glossy lawn.
  rr=Random(spec["seed"]+q[0]*79+q[1]*11);role=rr.choices((0,1,2,3,4),(32,25,17,12,14))[0]
  C.extend([role]*len(ff));SM.extend([True]*len(ff));OR.extend([o]*len(x));E.extend([float(end)]*len(x));NEAR.extend([1.]*len(x))
 return np.asarray(V,np.float32),F,np.asarray(C,np.int32),np.asarray(SM,np.bool_),np.asarray(OR,np.float32),np.asarray(E,np.float32),np.asarray(NEAR,np.float32)
def witness(spec,rows,ends):
 V,F,C,SM,OR,E,NEAR=mesh(spec,rows,ends)
 return {"vertices":len(V),"faces":len(F),"vertices_sha256":digest(V),"face_sizes_sha256":digest(np.asarray([len(z)for z in F],np.int32)),"faces_flat_sha256":digest(np.asarray([i for z in F for i in z],np.int32)),"roles_sha256":digest(C),"smooth_sha256":digest(SM),"origin_sha256":digest(OR),"fade_sha256":digest(E),"near_sha256":digest(NEAR)}
