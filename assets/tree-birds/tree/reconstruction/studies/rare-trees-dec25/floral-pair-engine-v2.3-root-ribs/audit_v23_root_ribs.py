"""Actual pure source comparison to inspected native V2.2 Camellia evidence.
No stock Blender process, no render, no master change. Roots hierarchical;
nonroot source axes, sites, organ and developmental clock retained exactly.
"""
import sys,json,hashlib,math,collections,ast,importlib.util,argparse,random
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from plant_graph import graph,ArcPath,norm,cross,sub
import prior_plant_graph as baseline
from root_refinement import RootTerrain
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from graph_text_codec import encode_graph,check_stored_graph
from surface_floor import MeshGrade,litter_profile,litter_world,LITTER_THICKNESS

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,name):spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def root_data(s,g,f):
 d=collections.defaultdict(lambda:collections.defaultdict(list));v=s.positions(f)
 for p,(i,k,j) in zip(v,s.descriptors):
  if s.axes[i].kind=='root':d[i][k].append(p)
 rows=[]
 for i,rings in sorted(d.items()):
  ring=[]
  for j,pts in sorted(rings.items()):
   h=[p[2]-g.height(p[0],p[1]) for p in pts];ring.append(dict(arc_station=s.plans[i]['us'][j],upper_clearance_m=max(h),lower_clearance_m=min(h),visible_radial_max_m=max((math.hypot(p[0],p[1]) for p,z in zip(pts,h) if z>.004),default=0.)))
  vis=[r for r in ring if r['upper_clearance_m']>.004];distal=[r for r in ring if r['arc_station']>=.75];assert distal
  crossing=[]
  for x,y in zip(ring,ring[1:]):
   if x['upper_clearance_m']>0>=y['upper_clearance_m']:crossing.append(dict(last_positive_m=x['upper_clearance_m'],next_negative_m=y['upper_clearance_m'],arc_station_start=x['arc_station'],arc_station_end=y['arc_station']))
  rows.append(dict(axis=i,root_base_radius_m=s.axes[i].radii[0],length_m=s.paths[i].length,visible_ring_count=len(vis),visible_outer_radius_m=max((r['visible_radial_max_m'] for r in vis),default=0.),terminal_ring_clearance_m=ring[-1]['upper_clearance_m'],distal_max_clearance_m=max(r['upper_clearance_m'] for r in distal),soil_crossing=crossing,max_above_soil_m=max(r['upper_clearance_m'] for r in ring)))
 return rows

def collar_shape(s,f):
 v=s.positions(f);d=collections.defaultdict(list)
 for p,(i,k,j) in zip(v,s.descriptors):
  if i==0:d[k].append(p)
 result=[]
 for k,ps in d.items():
  u=s.plans[0]['us'][k];center=s.paths[0].at(u)[0]
  if not .005<center[2]<s.cfg['base_radius']*2.3:continue
  radii=[math.hypot(p[0]-center[0],p[1]-center[1]) for p in ps]
  result.append(dict(station=u,center_height_m=center[2],section_radial_min_m=min(radii),section_radial_max_m=max(radii),asymmetric_section_ratio=max(radii)/min(radii)))
 return result

def contact_fixture(cfg,soil):
 grid=soil.grid();g=MeshGrade(grid,[(x,y,soil.height(x,y)) for x in grid for y in grid]);rand=random.Random(cfg['seed']+991);rho=cfg['taxon'].startswith('Rhododendron');out=[]
 for j in range(15):
  ang=rand.random()*math.tau;r=cfg['base_radius']*rand.uniform(1.75,4.9);x=r*math.cos(ang);y=r*math.sin(ang);th=rand.random()*math.tau;L=rand.uniform(cfg['leaf_min']*.6,cfg['leaf_max']*.92);W=L*(.31 if rho else .50);curl=rand.uniform(.15,.4)*L
  hits=0
  for k in (3,4,5,6,7):
   p=litter_profile(L,W,curl,th,k/12,0);q=litter_world(g,x,y,th,(p[0],p[1],p[2]-LITTER_THICKNESS/2));lo,hi=g.pair(q[0],q[1]);hits+=int(q[2]<=lo+1e-6 and q[2]<=hi+1e-6)
  assert hits>=3;out.append(hits)
 return out

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--v22',type=Path,required=True);p.add_argument('--actual-camellia-root-png',type=Path,required=True);p.add_argument('--actual-camellia-frame-receipt',type=Path,required=True);a=p.parse_args()
 oldroot=load(a.v22/'root_refinement.py','older_root');oldskin=load(a.v22/'vascular_skin_final.py','older_skin');frec=json.loads(a.actual_camellia_frame_receipt.read_text());assert frec['source_frame']==365 and frec['shot']=='root-contact' and frec['outputs'][0]['sha256']==sha(a.actual_camellia_root_png) and a.actual_camellia_root_png.stat().st_size==398573
 proof=[]
 for slug in ('camellia-japonica','rhododendron-arboreum'):
  cfg,axes,sites=graph(slug);oc,oa,os=baseline.graph(slug);old_axes=oldroot.refine_roots(oc,oa,slug);assert cfg==oc and sites==os
  assert all(x==y if x.kind!='root' else (x.id,x.parent,x.order,x.kind,x.birth,x.end,x.terminal)==(y.id,y.parent,y.order,y.kind,y.birth,y.end,y.terminal) for x,y in zip(axes,old_axes))
  s=Skin(cfg,axes,slug);older=oldskin.Skin(cfg,old_axes,slug);g=RootTerrain(cfg,axes);og=oldroot.RootTerrain(cfg,old_axes);assert s.proof['fallback_overlapping_collars']==0 and s.proof['connected_components']==1 and s.proof['boundary_edges']==s.proof['orientation_errors']==0 and s.proof['welded_child_junctions']==older.proof['welded_child_junctions']
  old= root_data(older,og,365);new=root_data(s,g,365);visible=[x for x in new if x['visible_ring_count']>0];embedded=[x for x in new if x['visible_ring_count']==0];assert len(embedded)>=2
  assert (len(visible)==3 if slug=='camellia-japonica' else len(visible)==4)
  assert max(x['visible_outer_radius_m'] for x in visible)>(1.3 if slug=='camellia-japonica' else 1.10)*max(x['visible_outer_radius_m'] for x in old) and max(x['visible_outer_radius_m'] for x in visible)>1.6*min(x['visible_outer_radius_m'] for x in visible)
  assert all(x['distal_max_clearance_m']<0 and x['terminal_ring_clearance_m']<0 and x['soil_crossing'] for x in visible)
  stages=[]
  for f in tuple(x for x in shape_frames() if x<90)+(365,720):
   rows=root_data(s,g,f);assert all(x['distal_max_clearance_m']<0 and x['terminal_ring_clearance_m']<0 for x in rows);stages.append(dict(frame=f,distal_max_clearance_m=max(x['distal_max_clearance_m'] for x in rows),terminal_max_clearance_m=max(x['terminal_ring_clearance_m'] for x in rows)))
  v=s.positions(720);area=[]
  for f in s.faces:
   q=v[f[0]];area.append(sum(norm(cross(sub(v[f[i]],q),sub(v[f[i+1]],q)))*.5 for i in range(1,len(f)-1)))
  assert min(area)>1e-12
  doc,codec=encode_graph(cfg,axes,sites);assert check_stored_graph(doc,codec)==codec['canonical_graph_sha256']
  proof.append(dict(species=slug,all_nonroot_source_axes_and_sites_exact=True,all_root_ids_birth_end_exact=True,prior_v22_root_profiles=old,new_v23_root_profiles=new,new_visible_surface_ribs=len(visible),embedded_structural_roots=len(embedded),actual_pure_contact_stages=stages,old_root_collar_sections=collar_shape(older,365),new_root_collar_sections=collar_shape(s,365),prior_topology=older.proof,new_topology=s.proof,minimum_adult_face_area_m2=min(area),bounded_graph_codec=codec,local_grounded_litter_contact_fixture_counts=contact_fixture(cfg,g)))
 old=ast.parse((a.v22/'guard_native_author.py').read_text());new=ast.parse((H/'guard_native_author.py').read_text());funcs=lambda t:{f.name:ast.dump(f,include_attributes=False) for f in t.body if isinstance(f,ast.FunctionDef)};assert all(funcs(old)[n]==funcs(new)[n] for n in ('run','worker','no_net','stop','host','rss_kb','pins'))
 for x in H.glob('*.py'):ast.parse(x.read_text())
 print(json.dumps(dict(scope='Pure V2.3 root hierarchy, complete source geometry/clock, actual prior native f365 evidence source hash, floor contact fixture. No native launch, no V2.3 pixels.',actual_prior_root_png_sha256=sha(a.actual_camellia_root_png),actual_prior_root_frame_receipt_sha256=sha(a.actual_camellia_frame_receipt),actual_prior_root_composition=frec['composition']['root_ground_witnesses'],native_guard_helpers_unchanged=True,native_launched=False,source_pins={x.name:sha(x) for x in H.glob('*.py')},species=proof),indent=2))
