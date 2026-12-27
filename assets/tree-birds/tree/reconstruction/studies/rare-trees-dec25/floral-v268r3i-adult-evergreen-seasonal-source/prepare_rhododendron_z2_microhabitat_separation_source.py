"""Additive true floor pocket separation; no root/contact geometry change."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
o=a.output/'rhododendron_forest_floor.py';s=o.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('''def rho_forest_floor_plan(cfg,axes,grade):''','''def rho_litter_footprint(x,y,theta,L,W):
 # Conservative full leaf footprint of real source litter profile,
 # including asymmetric edge factor and a tiny physical guard margin.
 return (x+L*.5*math.cos(theta),y+L*.5*math.sin(theta),math.hypot(L*.5,W*.58)+.0006)
def rho_moss_footprint(row):
 x,y,_=row['apex'];r=max(math.hypot(q[0]-x,q[1]-y)for q in row['top'])
 return x,y,r+.0006
def rho_footprints_clear(q,others):
 x,y,r=q
 return all(math.hypot(x-a,y-b)>=r+c for a,b,c in others)

def rho_forest_floor_plan(cfg,axes,grade,existing_litter=()):''')
replace(''' moss=[];litter=[];patches=[]''',''' moss=[];litter=[];patches=[];moss_footprints=[];existing_litter=list(existing_litter)''')
replace('''    moss.append(dict(patch=n,bottom=bottom,top=top,apex=apex,height_m=h,material=mat))''','''    row=dict(patch=n,bottom=bottom,top=top,apex=apex,height_m=h,material=mat)
    footprint=rho_moss_footprint(row)
    if not rho_footprints_clear(footprint,existing_litter+moss_footprints):continue
    moss.append(row);moss_footprints.append(footprint)''')
replace(''' return moss,litter
def add_rho_moss_cushion''',''' # Keep actual new litter and moss as distinct ground pockets. When an
 # actual litter candidate overlaps a complete cushion or old litter
 # footprint, move it only locally within its original patch using
 # deterministic alternatives; retain physical size and actual curvature.
 occupied=existing_litter+moss_footprints;separated=[]
 for row in litter:
  x0=row['x'];y0=row['y'];theta=row['theta']
  for k in range(25):
   if k==0:x,y=x0,y0
   else:
    radius=.023*(1+(k-1)//8);a=theta+k*2.399963
    x,y=x0+radius*math.cos(a),y0+radius*math.sin(a)
   if not b*1.18<=math.hypot(x,y)<=b*6.6:continue
   q=rho_litter_footprint(x,y,theta,row['L'],row['W'])
   if not rho_footprints_clear(q,occupied):continue
   if not rho_floor_litter_clear(cfg,cyl,grade,x,y,theta,row['L'],row['W'],row['curl']):continue
   moved=dict(row,x=x,y=y,source_x=x0,source_y=y0,local_reseat_m=math.hypot(x-x0,y-y0))
   occupied.append(q);separated.append(moved);break
 return moss,separated

def add_rho_moss_cushion''')
o.write_text(s)
o=a.output/'author.py';s=o.read_text()
replace('from rhododendron_forest_floor import rho_floor_blade_dimensions,rho_floor_blade_clear,adjust_rho_shade_rows,rho_floor_litter_clear,rho_forest_floor_plan,add_rho_moss_cushion,refine_rhododendron_forest_floor','from rhododendron_forest_floor import rho_floor_blade_dimensions,rho_floor_blade_clear,adjust_rho_shade_rows,rho_floor_litter_clear,rho_litter_footprint,rho_forest_floor_plan,add_rho_moss_cushion,refine_rhododendron_forest_floor')
replace('''litter=Geo()
for j in range(255):''','''litter=Geo();rho_existing_litter_footprints=[]
for j in range(255):''')
replace(''' if terrain_model.root_influence(x,y)[0]<.46 and (not rho or rho_floor_litter_clear(cfg,rho_floor_cylinders,mesh_grade,x,y,th,L,W,curl)):
  shell_grid(litter,blade,12,4,m,m,LITTER_THICKNESS,tx)''',''' if terrain_model.root_influence(x,y)[0]<.46 and (not rho or rho_floor_litter_clear(cfg,rho_floor_cylinders,mesh_grade,x,y,th,L,W,curl)):
  shell_grid(litter,blade,12,4,m,m,LITTER_THICKNESS,tx)
  if rho:rho_existing_litter_footprints.append(rho_litter_footprint(x,y,th,L,W))''')
replace('moss_rows,new_litter_rows=rho_forest_floor_plan(cfg,axes,mesh_grade)','moss_rows,new_litter_rows=rho_forest_floor_plan(cfg,axes,mesh_grade,rho_existing_litter_footprints)')
o.write_text(s)
