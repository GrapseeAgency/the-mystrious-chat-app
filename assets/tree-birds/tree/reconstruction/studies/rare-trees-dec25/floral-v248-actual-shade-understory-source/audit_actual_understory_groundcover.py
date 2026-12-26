"""Read-only actual latest stock-ground receipt bound comparative physical
groundcover source proof. Replay exact existing native grass source RNG
and finite mesh, then real new shade foliage source projection at
consistent spatial scale. No native Blender or image claim.
"""
import ast,hashlib,json,math,struct,sys,types,argparse,pathlib,time,os,resource
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';FLOOR=ROOT/'floral-v243-branch-flush-bark-source';NEW=ROOT/'floral-v2441-runtime-metadata-candidate'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
p=JUV/'source_only_juvenile_audit.py';need(sha(p)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60','exact previous organ source adapter')
# Exact reviewed pure adapter, no bpy/native import.
a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mid=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mid);scope={'math':math};exec(compile(mid,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,FLOOR,NEW,D):sys.path.insert(0,str(p))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from shade_sedge_source_v248 import plan_shade_understory,blade_points,FACE_TEMPLATE,AGE_FRAMES,safe_foot,SPEC,age_fraction
import ground_blade_forward_v2441 as FW
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
class FVec:
 def __init__(self,v):self.v=tuple(f32(x)for x in v)
 def __iter__(self):return iter(self.v)
 def __getitem__(self,i):return self.v[i]
 x=property(lambda s:s.v[0]);y=property(lambda s:s.v[1]);z=property(lambda s:s.v[2])
 def __add__(self,b):return FVec(a+c for a,c in zip(self,b))
 def __sub__(self,b):return FVec(a-c for a,c in zip(self,b))
 def __mul__(self,k):return FVec(x*f32(k)for x in self)
 __rmul__=__mul__
 def __truediv__(self,k):return FVec(x/f32(k)for x in self)
 @property
 def length(self):return f32(math.sqrt(sum(x*x for x in self)))
FW.Vector=FVec
MAT=[types.SimpleNamespace(name=n)for n in ('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal','grass_shadow','grass_light','grass_dry')]
NATIVE={'camellia-japonica':('camellia-japonica/native-v246-cambial-union-growing-flower-clean-reopen/native-reopen-receipt.json','217f2b4e3bc23d4e4bcd388f5b9e9f0f71b3e285fa7cfc6dfce6da074a837988'),
'rhododendron-arboreum':('rhododendron-arboreum/native-v246-cambial-union-growing-flower-clean-reopen/native-reopen-receipt.json','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e')}
def xyz_hash(points):
 h=hashlib.sha256()
 for q in points:h.update(struct.pack('<3f',*q))
 return h.hexdigest()
def poly_area(points):
 return abs(sum(x[0]*y[1]-y[0]*x[1]for x,y in zip(points,points[1:]+points[:1])))*.5
def inpoly(x,y,p):
 inside=False
 for a,b in zip(p,p[1:]+p[:1]):
  if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
 return inside
def draw_cover(verts,faces,terrain,conf,grid_step=.014):
 # Rasterized XY plant footprint proxy, not optical color/area. Count
 # actual finite polygon projections rather than one artificial tuft dot.
 origin=.5*grid_step;R=terrain.H*conf['radius'];inner=max(conf['root_clear'],terrain.b*conf['root_multiplier'])
 out=set();area=0.;valid=0
 for f in faces:
  p=[tuple(verts[i])[:2]for i in f];lo=min(x for x,y in p);hi=max(x for x,y in p);ly=min(y for x,y in p);hy=max(y for x,y in p)
  if lo>R or hi<-R or ly>R or hy<-R:continue
  cx=sum(x for x,y in p)/len(p);cy=sum(y for x,y in p)/len(p)
  if safe_foot(terrain,conf,cx,cy):area+=poly_area(p);valid+=1
  for i in range(math.ceil((lo-origin)/grid_step),math.floor((hi-origin)/grid_step)+1):
   x=i*grid_step+origin
   for j in range(math.ceil((ly-origin)/grid_step),math.floor((hy-origin)/grid_step)+1):
    y=j*grid_step+origin
    if (i,j)not in out and safe_foot(terrain,conf,x,y)and inpoly(x,y,p):out.add((i,j))
 return out,area,valid
def run(slug):
 t=time.monotonic();rho=slug.startswith('rho')
 rel,pin=NATIVE[slug];r=ROOT/rel;need(sha(r)==pin,'actual latest stock physical ground receipt changed');native=json.loads(r.read_text());field=native['v243_native_local_material_ground_proof']
 need(native['editor_native'] and field['native_source_grass_float32_coordinates_exact']and field['max_native_grass_source_ground_insertion_error_m']<5e-6 and field['actual_same_original_field_blade_count']==(10702 if rho else 10663),'actual prior native ground source not fully physically verified')
 cfg,axes,sites=graph(slug);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);conf=SPEC[slug]
 prior,ids,meta,oldfield,oldnear,oldlocal=FW.forward_ground_source(cfg,slug,terrain,grid,MAT)
 need(oldfield+oldlocal==field['actual_total_source_population'] and oldnear==field['actual_same_existing_near_blades_converted'] and field['actual_same_old_local_curved_blades']==oldlocal,'exact actual source replay count differs')
 old_cover,old_area,old_polys=draw_cover(prior.v,prior.f,terrain,conf)
 plan=plan_shade_understory(cfg,axes,slug);records=plan['source_real_native_blade_records'];tufts=plan['source_real_native_tufts'];patch=plan['source_patch_ecology']
 need(len(records)>3000 and len(records)<=conf['blade_cap'] and len(tufts)>300,'new source natural real colony not substantive')
 grid_step=.014;R=plan['source_actual_local_cover_radius_m'];lim=math.ceil(R/grid_step);eligible=sum(safe_foot(terrain,conf,(i+.5)*grid_step,(j+.5)*grid_step)for i in range(-lim,lim+1)for j in range(-lim,lim+1))
 faces=[tuple(11*k+i for i in f)for k in range(len(records))for f in FACE_TEMPLATE]
 frames={};minroot=100.;maxbase=0.;maxheight=0.;prev_basis=None
 for f in AGE_FRAMES:
  coords=[];avgheights=[]
  for row in records:
   points=blade_points(terrain,grade,row,f);need(len(points)==11,'real source blade changed topology');basepoints=blade_points(terrain,grade,row,365)[:2]
   need(points[:2]==basepoints,'actual growing basal sheath moved from soil')
   need(all(safe_foot(terrain,conf,q[0],q[1])for q in points),'actual new source leaf would overlap exposed structural root')
   minroot=min(minroot,min(math.hypot(q[0],q[1])for q in points))
   for q in points[:2]:maxbase=max(maxbase,abs(q[2]-grade.low(q[0],q[1])+.00008))
   height=max(q[2]-grade.low(q[0],q[1])for q in points[2:]);avgheights.append(height);maxheight=max(maxheight,height)
   need(all(q[2]>=grade.low(q[0],q[1])+.00006-1e-12 for q in points[2:]),'new physical grass leaf above grade witness fails')
   coords.extend(points)
  if prev_basis is not None:
   # Actual linear native shape interpolation midpoint must retain original
   # phantom-root exclusion and stationary physical basal points.
   need(all(safe_foot(terrain,conf,(a[0]+b[0])*.5,(a[1]+b[1])*.5)for a,b in zip(prev_basis,coords)),'actual between-key source foliage overlapped root')
  prev_basis=coords
  if f in (1,180,365,648,720):
   footprint,area,eligible_faces=draw_cover(coords,faces,terrain,conf);combined=old_cover|footprint
   coverage=dict(actual_source_old_occupied_projected_cells=len(old_cover),actual_source_new_occupied_projected_cells=len(footprint),actual_combined_occupied_projected_cells=len(combined),old_projected_fraction=len(old_cover)/eligible,new_combined_projected_fraction=len(combined)/eligible,source_real_projection_polygon_sum_area_m2=area,source_real_projection_local_face_count=eligible_faces)
  else:coverage=None
  frames[str(f)]=dict(source_expected_full_native_float32_coordinate_sha256=xyz_hash(coords),real_source_new_blade_count=len(records),actual_original_fixed_ground_sheath_vertices=len(records)*2,source_average_true_leaf_height_m=sum(avgheights)/len(avgheights),source_max_leaf_height_m=max(avgheights),actual_projection_source_cover_proxy=coverage)
 need(frames['180']['actual_projection_source_cover_proxy']['new_combined_projected_fraction']>frames['180']['actual_projection_source_cover_proxy']['old_projected_fraction']*2.0,'actual source candidate does not materially improve bare prior ground')
 need(frames['1']['source_average_true_leaf_height_m']<frames['180']['source_average_true_leaf_height_m']<frames['365']['source_average_true_leaf_height_m'] and frames['648']['source_average_true_leaf_height_m']<frames['365']['source_average_true_leaf_height_m']and frames['720']['source_average_true_leaf_height_m']>frames['648']['source_average_true_leaf_height_m'],'actual physical individual growth/winter return source does not progress gradually')
 sourcecanon=json.dumps(records,sort_keys=True,separators=(',',':'));digest=hashlib.sha256(sourcecanon.encode()).hexdigest()
 return dict(species=slug,source_exact_actual_native_prior_stock_receipt_sha256=pin,source_prior_native_ground_coordinate_proof=True,source_previous_actual_native_field_blades=oldfield,source_previous_actual_native_total_grass=oldfield+oldlocal,source_old_local_projected_polygon_sum_area_m2=old_area,source_old_local_projected_face_count=old_polys,source_actual_seeded_new_blade_count=len(records),source_actual_real_tuft_count=len(tufts),source_irregular_colony_count=len({x['patch']for x in records}),source_genome_sha256=digest,source_new_control_vertices=len(records)*11,source_new_real_faces=len(faces),source_exact_root_clearance_radius_m=plan['source_real_root_exclusion_radius_m'],source_min_actual_projected_blade_radius_m=minroot,source_max_base_soil_bedding_error_m=maxbase,source_max_real_leaf_height_m=maxheight,source_eligible_ground_xy_sample_cells=eligible,source_ground_xy_sample_cell_m=grid_step,source_stages=frames,source_prior_root_soil_old_grass_objects_unchanged=True,source_actual_batched_grass_shape_key_frames=list(AGE_FRAMES),elapsed_seconds=round(time.monotonic()-t,3),scope='Actual prior stock ground receipt and deterministic pure candidate physical projected blade coverage proxy, not optical acceptance, no bpy/Blender or native claim')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(NATIVE),required=True);p.add_argument('--output',required=True);a=p.parse_args();q=pathlib.Path(a.output);need(not q.exists()and len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules,'fresh single CPU pure source only')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
 r=run(a.species);q.write_text(json.dumps(r,indent=2)+'\n');print(a.species,'new actual source groundcover',r['source_actual_seeded_new_blade_count'],r['source_stages']['180']['actual_projection_source_cover_proxy'],sha(q),flush=True)
