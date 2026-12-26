"""V251.4 actual seedling-inclusive source multi-age root collar tissue proof. Apply exact
bounded V251 physical age-progressive root-course remap first. Then
choose one static, true oriented root seam pairing based on actual new
f85/f180/f365/f720 root coordinates, not prior crossed adult-only
geometry. Preserve all old true physical leaf limit stencils and same
root grade. Native-free, no previous source edit.
"""
import sys,json,math,hashlib,os,resource,argparse
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for q in (ROOT/'floral-v251-adaptive-root-collar-emergence-source',ROOT/'floral-v2502-welded-root-collar-shape-source',ROOT/'floral-v250-actual-root-collar-anatomy',ROOT/'floral-v2512-crest-preserving-root-shape-source',D):sys.path.insert(0,str(q))
from audit_adaptive_root_emergence_candidate import MANIFEST,reader,graph,SealedSkinV246,RootTerrain,MeshGrade,build_geom,classmap,measure,prior_plan,map_root_opening,CENSUS,sha
from adaptive_root_collar_emergence import source_root_ring_map,advance_root_ring_tissue
from audit_welded_root_collar_geometry_candidate import exact_support_stencils
from apical_node_plan import plan_leader_nodes,surface_plan
from surface_seats import plan_surface_seats
from seedling_aware_root_union_zipper import plan
from true_root_crest_constraint import ring_crest_correction
from audit_actual_root_collar_surfaces import face_n
import math
PARAMS=dict(name='gentle local actual root-course throat advance',max_existing_course_fraction=.42,minimum_monotone_fade_ratio=2.35)
def folds(e):return e['normals'].get('actual_root_mixed_trunk_junction',{}).get('over_100deg',0)
def physical_edges(state,values,grade):
 unique,quads,edges,needed,kind=state
 co={k:tuple(sum(w*values[i][j]for i,w in st.items())for j in range(3))for k,st in unique.items()}
 q={k:tuple(co[i]for i in v)for k,v in quads.items()}
 normals={k:face_n(v)for k,v in q.items()if max(p[2]-grade.low(p[0],p[1])for p in v)>1e-5}
 def area(v):
  def tri(a,b,c):
   x=tuple(i-j for i,j in zip(b,a));y=tuple(i-j for i,j in zip(c,a));z=(x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]);return math.sqrt(sum(t*t for t in z))*.5
  return tri(v[0],v[1],v[2])+tri(v[0],v[2],v[3])
 severe=[]
 for e,sides in edges.items():
  if len(sides)!=2:continue
  a,b=sides
  if not any(kind[k][0]=='actual_root_mixed_trunk_junction'for k in sides):continue
  u=normals.get(a);v=normals.get(b)
  if u is None or v is None:continue
  ang=math.degrees(math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(u,v))))))
  if ang>100:
   l=math.dist(co[e[0]],co[e[1]]);a0=min(area(q[a]),area(q[b]));severe.append((l,a0))
 return dict(all_actual_visible_severe_count=len(severe),actual_severe_edge_length_max_m=max((l for l,a in severe),default=0.),actual_severe_smaller_patch_area_total_m2=sum(a for l,a in severe),actual_edges_over_point2mm_count=sum(l>=.0002 for l,a in severe),actual_severe_patches_over_point01mm2_count=sum(a>=1e-8 for l,a in severe))

def inspect(slug):
 oldp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';prev=next(v['nodes']for v in json.loads(oldp.read_text())['species']if v['species']==slug)
 proofp=ROOT/'floral-v251-adaptive-root-collar-emergence-source'/('actual-adaptive-root-emergence-'+slug+'-candidate.json');proof=json.loads(proofp.read_text());old=next(x for x in proof['source_candidates']if x['params']==PARAMS)
 path,name,digest,size,rd,rhash,scope=MANIFEST[slug];reader.SPECS[slug]=(path,name,digest,size);rp=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(rp)==rhash
 rr=json.loads(rp.read_text());native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 roots={a.id for a in axes if a.kind=='root'};base=prior_plan(skin,cfg,axes,sites,slug,prev);mapping=map_root_opening(skin,axes,sorted(roots),1,base['protected']);rootmap=source_root_ring_map(skin,mapping)
 oldgeo=build_geom(native.faces,classmap(skin,native.faces,roots));needed=set(oldgeo[3]);needed.update(base['protected'])
 for r in rootmap.values():needed.update(r['original_parent_opening_vertices']);needed.update(i for vs in r['all_original_root_rings']for i in vs)
 oldcoords=native.subset(sorted(needed));keys=(1,9,17,25,85,180,365,720);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);rootcoords={};records={}
 for f in keys:
  rootcoords[f],records[f]=advance_root_ring_tissue(oldcoords[f],skin,rootmap,grade,PARAMS)
  assert all(rootcoords[f][i]==oldcoords[f][i]for i in base['protected'])
 before={f:measure(oldgeo,oldcoords[f],grade,roots)for f in keys};adaptive={f:measure(oldgeo,rootcoords[f],grade,roots)for f in keys}
 for f in keys:
  if f in (85,180,365,720):
   known=next(q for q in old['source_candidate_real_surface_measurement']if q['frame']==f)
   assert adaptive[f]['normals']['actual_root_mixed_trunk_junction']['over_100deg']==known['source_candidate_actual_limit']['normals']['actual_root_mixed_trunk_junction']['over_100deg']
 lower=[dict(**p,id=30000+p['site_index'],actual_radial_direction=p['radial_direction'])for p in plan_surface_seats(skin,sites,slug)];pn,_=plan_leader_nodes(cfg,axes,sites,slug);main,_=surface_plan(skin,pn);nodes=main+prev+lower
 full=plan(skin,sorted(roots),rootcoords)
 # Test full coherent actual root union first. Secondary selective model
 # uses the same computed per-root topology wherever present, not a second
 # expensive optimizer. Minor buried root contact remains exact source.
 chosen=[tuple(sorted(roots))]
 chosen.append((3,4,6)if slug.startswith('cam')else(2,3,5))
 from root_collar_welded_transition_v2502 import validate
 runs=[]
 for target in chosen:
  groups={i:q for i,q in full['source_actual_multi_age_root_patches'].items()if i in target}
  mixed={i for q in groups.values()for i in q['original_face_indices']};faces=[f for i,f in enumerate(skin.faces)if i not in mixed];newclasses={}
  for aid,r in sorted(groups.items()):
   for f in r['new_actual_faces']:newclasses[len(faces)]=('mixed',aid);faces.append(f)
  model=dict(new_mixed_face_class=newclasses);topology=validate(faces,len(skin.descriptors));ns,np=exact_support_stencils(native.faces,faces,nodes);geom=build_geom(faces,classmap(skin,faces,roots,model));assert geom[3]<=needed,'new topology refers to unknown actual original root source points'
  results=[]
  for f in keys:
   fixed,crest=ring_crest_correction(native.faces,faces,oldgeo,geom,oldcoords[f],rootcoords[f],skin,roots,grade);new=measure(geom,fixed,grade,roots);a0=before[f];b0=adaptive[f];errors=[]
   for a,b in zip(a0['contact'],new['contact']):
    assert a['root']==b['root'];ids=[i for vs in rootmap[a['root']]['all_original_root_rings']for i in vs];outer=max(math.hypot(oldcoords[f][i][0],oldcoords[f][i][1])for i in ids)
    if b['actual_visible_outer_radius_m']>outer+.003:errors.append(('actual_root_course_extent',a['root']))
    if a['actual_visible_outer_radius_m']>.025:
     if b['actual_visible_outer_radius_m']<.91*a['actual_visible_outer_radius_m']:errors.append(('actual_existing_root_hidden',a['root']))
     if a['actual_peak_surface_clearance_m']>.006 and b['actual_peak_surface_clearance_m']<.75*a['actual_peak_surface_clearance_m']:errors.append(('actual_root_crest_hidden',a['root']))
    elif b['actual_visible_outer_radius_m']>.04:errors.append(('actual_new_minor_root_tab',a['root']))
   results.append(dict(frame=f,source_original=a0,source_real_adaptive_geometry=b0,source_combined_geometry_and_new_multi_age_pairing=new,actual_same_source_grade_regressions=errors,source_crest_correction=crest,source_original_and_candidate_physical_early_fold_measurements=(physical_edges(oldgeo,oldcoords[f],grade),physical_edges(geom,fixed,grade))if f in (1,9,17,25)else None))
  original=sum(folds(r['source_original'])for r in results);adapt=sum(folds(r['source_real_adaptive_geometry'])for r in results);new=sum(folds(r['source_combined_geometry_and_new_multi_age_pairing'])for r in results);bad=sum(len(r['actual_same_source_grade_regressions'])for r in results);worse=sum(folds(r['source_combined_geometry_and_new_multi_age_pairing'])>folds(r['source_original'])for r in results)
  run=dict(target=target,original_actual_hard_fold_count=original,adaptive_actual_hard_fold_count=adapt,combined_actual_hard_fold_count=new,source_grade_contact_regressions=bad,source_actual_worse_frame_count=worse,combined_original_true_support_stencil_count=ns,combined_all_prior_true_support_count=np,source_no_new_root_points=True,whole_topology=topology,source_exact_new_actual_root_face_patches=groups,source_measurements=results)
  runs.append(run);print(slug,target,original,'->',adapt,'->',new,'grade',bad,'worse frames',worse,flush=True)
 good=[r for r in runs if r['source_grade_contact_regressions']==0 and r['source_actual_worse_frame_count']==0 and r['combined_actual_hard_fold_count']<r['original_actual_hard_fold_count']]
 best=min(good,key=lambda r:r['combined_actual_hard_fold_count'])if good else None
 return dict(species=slug,actual_original_local_native_source_sha256=digest,source_actual_previous_stock_sha256=rhash,source_actual_adaptive_root_geometry_proof_sha256=sha(proofp),source_geometry_params=PARAMS,combined_actual_geometry_candidate_selected=bool(best),combined_selected_root_ids=list(best['target'])if best else None,source_actual_original_body_coordinates_except_real_adaptive_root_collar_unchanged=True,source_runs=runs,scope='Actual stored native source root-collar geometry and all-age static actual seam source trial, no new native art, app or remote completion.')
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(220,220));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(MANIFEST),required=True);a=p.parse_args();out=D/('actual-seedling-aware-root-union-'+a.species+'-source-candidate.json');assert not out.exists()
 x=inspect(a.species);out.write_text(json.dumps(x,indent=2)+'\n');print('selected',x['combined_selected_root_ids'],flush=True)
