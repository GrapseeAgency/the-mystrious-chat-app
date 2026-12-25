"""Independent exact forward source reconstruction for the established
V243/V244 physical same-population ground field.

Inferring the heading from two very close float32 base vertices of distant
4mm-wide grass amplifies storage quantization, as the actual RNG source
replay proved (19 Rhodo far blades predicted past 8um). Reconstruct the
same exact source random draws with the same native Vector and real source
construction instead. Compare actual stored native coordinates, topology,
materials, source blade identities, eligibility and real base grade. No
geometry or RNG changes in the author, no tolerance/cap relaxation.
"""
import math,random
from mathutils import Vector
from organs_traced import Geo,tube,ellipsoid,leaf
from surface_floor import MeshGrade,add_curved_local_grass
from floor_continuation import add_existing_near_floor_blade
def forward_ground_source(cfg,slug,terrain,grid,materials):
 rho=slug.startswith('rho');H=cfg['adult_height_m'];bb=cfg['base_radius'];M={m.name:i for i,m in enumerate(materials)}
 assert len(M)==len(materials)
 rng=random.Random(cfg['seed']+503);TAU=math.tau
 # Exact old source RNG progression before ground draws (real initial and
 # original discarded meristem donor). Their geometry is not inserted again.
 g=Geo();S0=.026
 tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'if rho else'twig_cam'],7)
 for k in range(3):
  leaf(g,rho,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012 if rho else .022,.006,.05+.10*k,rng,M,True)
 old=Geo();ellipsoid(old,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):
  leaf(old,rho,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045 if rho else .007,.002,rng.uniform(.8,1.1),rng,M,True)
 del g,old
 grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
 grass=Geo();ident=[];rows={};field=0;converted=0;local_count=0
 patches=[(rng.uniform(-H,H),rng.uniform(-H*.88,H*.75),rng.uniform(.12,.33)*H)for _ in range(42)]
 for i in range(2400):
  a=rng.random()*TAU
  if i<1900:
   cx,cy,pr=patches[i%len(patches)];r=pr*math.sqrt(rng.random());x=cx+r*math.cos(a);y=cy+r*math.sin(a)
  else:
   r=(.10+rng.random()**.66*1.33)*H;x=r*math.cos(a);y=r*math.sin(a)
  if math.hypot(x,y)<max(.30,bb*1.8):continue
  for k in range(rng.randint(3,6)):
   phi=rng.random()*TAU;L=rng.uniform(.055,.138)*(1 if rho else .80);w=rng.uniform(.004,.010)
   px=x+rng.uniform(-.026,.026);py=y+rng.uniform(-.026,.026);mat=M[rng.choice(('grass_shadow','grass_shadow','grass_light','grass_dry'))]
   start=len(grass.v);field+=1
   near=add_existing_near_floor_blade(grass,Vector,terrain,grade,H,bb,px,py,phi,L,w,mat)
   added=len(grass.v)-start;assert added==(11 if near else 5)
   converted+=near;ident.extend([field]*added);rows[field]=dict(first=start,count=added,near=near,source_base=(px,py),source_phi=phi,source_length=L,source_width=w,material_index=mat)
 local=random.Random(cfg['seed']+39471)
 for i in range(130):
  phi=local.random()*TAU;r=bb*local.uniform(2.0,5.4);x=r*math.cos(phi);y=r*math.sin(phi)
  if not terrain.undergrowth_mask(x,y):continue
  amount=local.randint(2,4)
  for k in range(amount):
   theta=local.random()*TAU;L=bb*local.uniform(.13,.44);w=bb*local.uniform(.012,.036);px=x+local.uniform(-.018,.018);py=y+local.uniform(-.018,.018)
   mat=M[local.choice(('grass_shadow','grass_shadow','grass_dry','grass_light'))]
   if terrain.undergrowth_mask(px,py):
    start=len(grass.v);add_curved_local_grass(grass,px,py,grade.low(px,py)-.00008,theta,L,w,mat);local_count+=1
    assert len(grass.v)-start==11
    ident.extend([-local_count]*11);rows[-local_count]=dict(first=start,count=11,near=True,source_base=(px,py),source_phi=theta,source_length=L,source_width=w,material_index=mat)
 assert field==(10702 if rho else 10663)and local_count==(228 if rho else 255)
 assert len(ident)==len(grass.v) and len(rows)==field+local_count
 return grass,ident,rows,field,converted,local_count
