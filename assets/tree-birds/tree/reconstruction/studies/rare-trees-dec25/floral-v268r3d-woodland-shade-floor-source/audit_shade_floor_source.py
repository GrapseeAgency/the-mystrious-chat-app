"""Independent exact source geometry coverage/contact evidence. PNG raster
is a planimetric mask (not a render); no native Blender or acceptance claim."""
import argparse,sys,json,math,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--mask',type=Path,required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads(a.manifest.read_text());assert all(sha(a.engine/n)==h for n,h in manifest['prepared_source_sha256'].items())
sys.path.insert(0,str(a.engine.resolve()))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade,shade_blade_rows,root_cylinders,root_corridor_distance,grass_vertices
from PIL import Image,ImageDraw
cfg,axes,_=graph(a.species);rho=a.species.startswith('rho');b=cfg['base_radius'];soil=RootTerrain(cfg,axes);g=soil.grid();grade=MeshGrade(g,[(x,y,soil.height(x,y))for x in g for y in g]);cylinders=root_cylinders(axes)
rows=shade_blade_rows(cfg,axes,grade,rho);assert len(rows)>1500
print('blade rows',len(rows),'tufts',len({r[0] for r in rows}),flush=True)
res=768;bounds=11.3*b;im=Image.new('1',(res,res));draw=ImageDraw.Draw(im)
def xy(v):return ((v[0]+bounds)/(2*bounds)*(res-1),(v[1]+bounds)/(2*bounds)*(res-1))
min_clear=1e9;min_base=1e9;max_base=-1e9;min_tip=1e9;area=0.;radii=[];ranges=[]
for tuft,x,y,z,phi,L,w,mat in rows:
 v,tip=grass_vertices(x,y,z,phi,L,w);pts=[p for pp in v for p in pp]+[tip]
 actual=min(root_corridor_distance(q[0],q[1],cylinders) for q in pts);min_clear=min(min_clear,actual);assert actual>=.002-1e-12
 # Blade centre at true authored soil; slight intentional 80µm bedding.
 q0=tuple((v[0][0][k]+v[0][1][k])*.5 for k in range(3));base=z-grade.low(x,y);min_base=min(min_base,base);max_base=max(max_base,base)
 assert math.dist(q0,(x,y,z))<1e-12 and abs(base+.00008)<1e-12
 min_tip=min(min_tip,tip[2]-grade.pair(tip[0],tip[1])[1])
 radii.append(math.hypot(x,y));ranges.append(L)
 for aa,bb in zip(v,v[1:]):draw.polygon([xy(x)for x in (aa[0],aa[1],bb[1],bb[0])],fill=1)
 draw.polygon([xy(x)for x in (v[-1][0],v[-1][1],tip)],fill=1)
assert min_tip>0
im.save(a.mask)
coverage=sum(im.getdata())/(res*res)
report=dict(species=a.species,actual_new_blades=len(rows),actual_tufts=len({r[0]for r in rows}),material_counts={n:sum(x[-1]==n for x in rows)for n in set(x[-1]for x in rows)},actual_minimum_root_corridor_clearance_m=min_clear,
  exact_base_center_under_original_grade_m=[min_base,max_base],actual_minimum_tip_above_grade_m=min_tip,root_range_m=[min(radii),max(radii)],blade_length_range_m=[min(ranges),max(ranges)],planimetric_mask_resolution=res,planimetric_square_width_m=bounds*2,actual_new_blade_planimetric_mask_fraction=coverage,mask_sha256=sha(a.mask),scope='Additional actual curved blade polygons rasterized top-down in exact root garden square; mask is not native render. Original floor/soil/grass actors unchanged. Native optics pending.')
a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(report,flush=True)
