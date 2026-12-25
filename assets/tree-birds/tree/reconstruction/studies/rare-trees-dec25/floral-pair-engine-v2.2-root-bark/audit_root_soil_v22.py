"""Actual pure source topology/root/soil evidence. No Blender, render or app claim."""
import sys,math,json,hashlib,collections,argparse,importlib.util
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from plant_graph import graph,norm,sub,cross,ArcPath
import prior_plant_graph as prev
from vascular_skin import Skin
from root_refinement import RootTerrain

def angle_delta(a,b):return abs((a-b+math.pi)%math.tau-math.pi)
def groups(s,v):
 d=collections.defaultdict(lambda:collections.defaultdict(list))
 for p,(i,k,j) in zip(v,s.descriptors):
  if s.axes[i].kind=='root':d[i][k].append(p)
 return d

def data(s,ground,frame):
 roots=groups(s,s.positions(frame));rows=[]
 for i,rings in sorted(roots.items()):
  a=s.axes[i];rs=[]
  for k,ps in sorted(rings.items()):
   clearance=[v[2]-ground(v[0],v[1]) for v in ps]
   rs.append(dict(ring=k,source_arc_station=s.plans[i]['us'][k],upper_clearance_m=max(clearance),lower_clearance_m=min(clearance),cleared_vertices=sum(c>.004 for c in clearance),radial_max_m=max(math.hypot(v[0],v[1]) for v in ps)))
  vis=[q for q in rs if q['upper_clearance_m']>.004];distal=[q for q in rs if q['source_arc_station']>=.75]
  rows.append(dict(axis=i,length_m=s.paths[i].length,azimuth_rad=math.atan2(a.points[-1][1]-a.points[0][1],a.points[-1][0]-a.points[0][0]),root_base_radius_m=a.radii[0],terminal_ring_upper_clearance_m=rs[-1]['upper_clearance_m'],all_distal_ring_max_clearance_m=max(q['upper_clearance_m'] for q in distal),visible_ring_count=len(vis),visible_root_outer_radius_m=max((q['radial_max_m'] for q in vis),default=0.),max_above_soil_m=max(q['upper_clearance_m'] for q in rs),contact_or_buried_rings=sum(q['lower_clearance_m']<=0 for q in rs),rings=rs))
 return rows

def run(slug,OldSkin):
 cfg,axes,sites=graph(slug);oc,oa,os=prev.graph(slug);assert cfg==oc and sites==os and len(axes)==len(oa)
 assert all((a==b if a.kind!='root' else (a.id,a.parent,a.order,a.kind,a.birth,a.end,a.terminal)==(b.id,b.parent,b.order,b.kind,b.birth,b.end,b.terminal)) for a,b in zip(axes,oa))
 s=Skin(cfg,axes,slug);old=OldSkin(oc,oa,slug);g=RootTerrain(cfg,axes);proof=s.proof
 assert proof['connected_components']==1 and proof['fallback_overlapping_collars']==0 and proof['boundary_edges']==proof['orientation_errors']==0
 assert proof['welded_child_junctions']==old.proof['welded_child_junctions'] and proof['integrated_roots']==old.proof['integrated_roots']
 states={str(f):data(s,g.height,f) for f in (1,85,365,720)};old365=data(old,lambda x,y:.004,365)
 for f in (365,720):
  rr=states[str(f)];assert all(x['terminal_ring_upper_clearance_m']<-.05*cfg['base_radius'] and x['all_distal_ring_max_clearance_m']<0 for x in rr)
  assert sum(x['visible_ring_count']>0 for x in rr)>=4 and all(x['contact_or_buried_rings']>0 for x in rr)
 # All adult tissue remains a genuine index-connected, nondegenerate surface.
 vv=s.positions(720);area=[]
 for f in s.faces:
  p=vv[f[0]];area.append(sum(norm(cross(sub(vv[f[j]],p),sub(vv[f[j+1]],p)))*.5 for j in range(1,len(f)-1)))
 assert min(area)>1e-12
 roots=[a for a in axes if a.kind=='root'];lens=[ArcPath(a.points).length for a in roots];angs=[math.atan2(a.points[-1][1]-a.points[0][1],a.points[-1][0]-a.points[0][0]) for a in roots]
 assert max(lens)>1.35*min(lens);assert min(angle_delta(a,b) for i,a in enumerate(angs) for b in angs[i+1:])>.30
 grid=g.grid();assert len(grid)==129 and all(y>x for x,y in zip(grid,grid[1:]))
 heights=[g.height(cfg['base_radius']*x/7,cfg['base_radius']*y/7) for x in range(-20,21) for y in range(-20,21)]
 assert max(heights)-min(heights)>cfg['base_radius']*.035
 return dict(species=slug,all_nonroot_axes_exact=True,all_existing_sites_exact=True,all_axis_birth_end_clock_exact=True,root_length_range_m=[min(lens),max(lens)],root_azimuth_min_separation_rad=min(angle_delta(a,b) for i,a in enumerate(angs) for b in angs[i+1:]),old_topology=old.proof,new_topology=proof,minimum_native_source_face_area_m2=min(area),old_root_plate_f365=old365,source_root_states=states,new_single_grid_nodes=len(grid)**2,new_ground_near_grade_range_m=[min(heights),max(heights)])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--prior-source',type=Path,required=True);a=p.parse_args();spec=importlib.util.spec_from_file_location('prior_skin',a.prior_source/'vascular_skin.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
 print(json.dumps(dict(scope='Actual pure geometry and contact evidence only; no stock Blender, no rendered visual claim',native_launched=False,source_pins={n:hashlib.sha256((H/n).read_bytes()).hexdigest() for n in ('prior_plant_graph.py','legacy_plant_graph.py','plant_graph.py','root_refinement.py','vascular_skin.py','audit_root_soil_v22.py')},species=[run(s,prior.Skin) for s in ('camellia-japonica','rhododendron-arboreum')]),indent=2))
