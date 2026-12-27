"""Add real, deterministic woodland sedge and narrow evergreen understory to
the exact previous author, preserving historical RNG and existing soil/wood."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);arg=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=json.loads(arg.previous_manifest.read_text())
assert all(sha(arg.previous/n)==h for n,h in M['prepared_source_sha256'].items())
arg.output.mkdir(exist_ok=False)
for n in M['prepared_source_sha256']:shutil.copyfile(arg.previous/n,arg.output/n)
f=arg.output/'surface_floor.py';s=f.read_text()
s+='''
def root_cylinders(axes):
 # Exact original stable world atlas, conservative projected root corridors.
 # Along the source path radial width can be broad near grade. Protect the
 # full projected root corridor including buried terminal positions.
 out=[]
 for a in axes:
  if a.kind!='root':continue
  for p,q,r0,r1 in zip(a.points,a.points[1:],a.radii,a.radii[1:]):
   out.append((p[:2],q[:2],max(r0,r1)*1.35))
 return out

def root_corridor_distance(x,y,cylinders):
 d=float('inf')
 for (px,py),(qx,qy),r in cylinders:
  dx,dy=qx-px,qy-py;den=dx*dx+dy*dy
  t=max(0.,min(1.,((x-px)*dx+(y-py)*dy)/max(1e-12,den)))
  d=min(d,math.hypot(x-px-t*dx,y-py-t*dy)-r)
 return d

def shade_blade_rows(cfg,axes,grade,rho):
 # Additional short ecological patches in the true root surround. Structured
 # clustered falloff, separated gaps, no circular lawn or repeated tiny hair.
 # Each real blade has a protected root-footprint clearance including its
 # complete horizontal projected bend/width, not just its attachment point.
 import random
 b=cfg['base_radius'];H=cfg['adult_height_m'];rng=random.Random(cfg['seed']+402261)
 cylinders=root_cylinders(axes);patches=[]
 # Concentrate around the visible tree garden floor, with uneven groundcover
 # clusters rather than a uniform distribution.
 for i in range(34 if rho else 41):
  phi=rng.random()*math.tau
  d=b*rng.uniform(2.3,9.7)
  patches.append((d*math.cos(phi),d*math.sin(phi),b*rng.uniform(.65,2.1)))
 out=[];tuft=0
 for attempt in range(1550 if rho else 1800):
  cx,cy,radius=patches[attempt%len(patches)];phi=rng.random()*math.tau;dist=radius*math.sqrt(rng.random())
  x=cx+dist*math.cos(phi);y=cy+dist*math.sin(phi);d=math.hypot(x,y)
  if d<b*1.75 or d>b*11.2:continue
  field=.52+.23*math.sin(x/b*1.3+y/b*.8)+.21*math.cos(y/b*2.1-x/b*.55)
  if rng.random()>field:continue
  if root_corridor_distance(x,y,cylinders)<b*.11:continue
  tuft+=1;amount=rng.randint(5,9)
  # Slanted leaves vary by local clump rather than independent needle spikes.
  wind=rng.random()*math.tau;L0=rng.uniform(.065,.135)*(1. if rho else .83);w0=rng.uniform(.005,.011)
  for j in range(amount):
   phi=(wind+j*2.399963+rng.uniform(-.72,.72))%math.tau
   px=x+rng.uniform(-.024,.024);py=y+rng.uniform(-.024,.024)
   L=L0*rng.uniform(.65,1.32);w=w0*rng.uniform(.65,1.35)
   z=grade.low(px,py)-.00008
   rows,tip=grass_vertices(px,py,z,phi,L,w)
   pp=[v for row in rows for v in row]+[tip]
   # Conservative full blade footprint clearance margin; locally no vegetation
   # hides the new root-emergence shape or original root top.
   if min(root_corridor_distance(v[0],v[1],cylinders) for v in pp)<.002:continue
   mat=('grass_shadow','grass_shadow','grass_shadow','grass_light','grass_dry')[rng.randrange(5)]
   out.append((tuft,px,py,z,phi,L,w,mat))
 return out
'''
ast.parse(s);f.write_text(s)
f=arg.output/'author.py';s=f.read_text()
s=s.replace('LITTER_THICKNESS,add_curved_local_grass','LITTER_THICKNESS,add_curved_local_grass,shade_blade_rows',1)
old='''gobj=obj("Sedge and grass • real blades",grass.mesh(bpy,"Understory blade mesh",materials),environment);gobj["v23_curved_local_grass_blades"]=curved_local_blades
obj("Weathered small stones"'''
new='''gobj=obj("Sedge and grass • real blades",grass.mesh(bpy,"Understory blade mesh",materials),environment);gobj["v23_curved_local_grass_blades"]=curved_local_blades
# True woodland shade understory: independent RNG and separate editable mesh,
# original terrain/old grass/litter placements and age clock remain exact.
shade=Geo();shade_rows=shade_blade_rows(cfg,axes,mesh_grade,rho)
for tuft,x,y,z,phi,L,w,material_name in shade_rows:
 add_curved_local_grass(shade,x,y,z,phi,L,w,M[material_name])
shade_object=obj("Woodland shade sedge • organic irregular living blades",shade.mesh(bpy,"Species garden shade sedge actual geometry",materials),environment)
shade_object["original_groundcover_preserved"]=True;shade_object["new_shade_real_blades"]=len(shade_rows);shade_object["root_corridor_clearance_m"]=.002
stage("root_surround_shade_sedge_ready",actual_new_blades=len(shade_rows),actual_new_tufts=len({r[0] for r in shade_rows}))
obj("Weathered small stones"'''
assert old in s;s=s.replace(old,new,1)
s=s.replace('V268R3c soil-seated','V268R3d woodland understory and soil-seated').replace('Young-V268R3c.blend','Young-V268R3d.blend').replace('grounded_litter_shells=len(litter.v)//130,v23','grounded_litter_shells=len(litter.v)//130,new_shade_real_blades=len(shade_rows),new_shade_real_tufts=len({r[0] for r in shade_rows}),v23',1)
ast.parse(s);f.write_text(s)
manifest={'previous_source_sha256':M['prepared_source_sha256'],'previous_manifest_sha256':sha(arg.previous_manifest),'prepared_source_sha256':{n:sha(arg.output/n)for n in M['prepared_source_sha256']},'scope':'Source only, shade garden groundcover with original root corridor protection. Native actual optics pending.'}
arg.manifest.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
