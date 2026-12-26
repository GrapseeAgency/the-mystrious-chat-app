"""Actual accepted stored shape root collar source V251. No native.
Adaptive actual near-root throat advances along its own old source course
only where physically measured adult parent loop has overtaken it. Every
control vertex grade clearance, original trunk/other actors and fixed
distal roots remain. True actual native one-level limit surface geometry
and visible grade contact measured, no test-threshold weakening.
"""
import sys,json,math,hashlib,os,resource,argparse
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;BASE=ROOT/'floral-v250-actual-root-collar-anatomy';P=ROOT/'floral-v2502-welded-root-collar-shape-source'
sys.path.insert(0,str(BASE));sys.path.insert(0,str(P));sys.path.insert(0,str(D))
from audit_welded_root_collar_geometry_candidate import MANIFEST,reader,graph,SealedSkinV246,RootTerrain,MeshGrade,build_geom,classmap,measure,prior_plan,CENSUS,sha
from root_collar_welded_transition_v2502 import plan as map_root_opening
from adaptive_root_collar_emergence import source_root_ring_map,advance_root_ring_tissue
PARAMS=(dict(name='gentle local actual root-course throat advance',max_existing_course_fraction=.42,minimum_monotone_fade_ratio=2.35),dict(name='longer gently reparameterized actual root shoulder',max_existing_course_fraction=.45,minimum_monotone_fade_ratio=2.85))
def inspect(slug):
 original_census=next(x for x in json.loads(CENSUS.read_text())['species']if x['species']==slug)
 oldp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';prev=next(v['nodes']for v in json.loads(oldp.read_text())['species']if v['species']==slug)
 path,name,digest,size,rd,rhash,scope=MANIFEST[slug];reader.SPECS[slug]=(path,name,digest,size);rp=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(rp)==rhash
 rr=json.loads(rp.read_text());native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 roots={a.id for a in axes if a.kind=='root'};pl=prior_plan(skin,cfg,axes,sites,slug,prev);mapping=map_root_opening(skin,axes,sorted(roots),1,pl['protected']);rootmap=source_root_ring_map(skin,mapping)
 old=build_geom(native.faces,classmap(skin,native.faces,roots));needed=set(old[3]);needed.update(pl['protected'])
 for aid,r in rootmap.items():
  needed.update(r['original_parent_opening_vertices']);needed.update(i for vs in r['all_original_root_rings']for i in vs)
 root_v={i for d in rootmap.values()for vs in d['all_original_root_rings']for i in vs};assert not set(root_v)&set(pl['protected'])
 co=native.subset(sorted(needed));keys=(85,180,365,720);assert all(f in co for f in keys)
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
 oldgeom={f:measure(old,co[f],grade,roots)for f in keys}
 for f in keys:
  baseline=next(q for q in original_census['source_measurements']if q['frame']==f)['actual_root_and_lower_trunk_one_level_limit_visible_normal_turns'];got=oldgeom[f]['normals'];assert all(v['over_75deg']==got[k]['over_75deg']and abs(v['max_deg']-got[k]['max_deg'])<1e-9 for k,v in baseline.items())
 runs=[]
 for params in PARAMS:
  data=[];allrows=[];no_feasible_visible=[]
  # All original source body keys, exact old existing tissue/ground/crown
  # identity and shape clock. Full actual surface witness at four exact keys.
  candidate={}
  for f,src in sorted(co.items()):
   values,rows=advance_root_ring_tissue(src,skin,rootmap,grade,params)
   assert all(src[i]==v for i,v in values.items()if i not in root_v)and all(src[i]==values[i]for i in pl['protected'])
   assert all(r['source_actual_grade_clearance_max_error_m']<1e-10 and r['source_original_terminal_coordinates_exact']for r in rows)
   for r in rows:
    if r.get('source_actual_no_feasible_sufficient_existing_near_root_course'):
     aid=r['root'];rr0=rootmap[aid]['all_original_root_rings'][0]
     max_old=max(src[i][2]-grade.low(src[i][0],src[i][1])for i in rr0)
     if max_old>.002:no_feasible_visible.append((f,aid,max_old))
   allrows.append(dict(frame=f,source_root_actual_throat_advance=rows))
   if f in keys:candidate[f]=values
  for f in keys:
   new=measure(old,candidate[f],grade,roots);before=oldgeom[f];err=[]
   for a,b in zip(before['contact'],new['contact']):
    assert a['root']==b['root'];ids=[i for vs in rootmap[a['root']]['all_original_root_rings']for i in vs];outer=max(math.hypot(co[f][i][0],co[f][i][1])for i in ids)
    # The actual original root tips remain fixed, so legitimately emerged
    # shallow collar may move outward WITHIN the real old root course;
    # do not hide an original visible rib or create a new spike outside
    # exact real old root extents.
    if b['actual_visible_outer_radius_m']>outer+.003:err.append(('outside_actual_existing_root_extent',a['root'],outer,b['actual_visible_outer_radius_m']))
    if a['actual_visible_outer_radius_m']>.025:
     if b['actual_visible_outer_radius_m']<.91*a['actual_visible_outer_radius_m']:err.append(('old_visible_root_hidden',a['root'],a['actual_visible_outer_radius_m'],b['actual_visible_outer_radius_m']))
     if a['actual_peak_surface_clearance_m']>.006 and b['actual_peak_surface_clearance_m']<.75*a['actual_peak_surface_clearance_m']:err.append(('old_root_crest_hidden',a['root']))
    elif b['actual_visible_outer_radius_m']>.04:err.append(('old_submerged_root_new_surface_tab',a['root']))
   data.append(dict(frame=f,source_before=before,source_candidate_actual_limit=new,source_actual_visible_ground_contact_failures=err,source_original_nonroot_and_real_support_control_coordinates_preserved_exact=True))
  base=sum(q['source_before']['normals']['actual_root_mixed_trunk_junction']['over_100deg']for q in data);after=sum(q['source_candidate_actual_limit']['normals']['actual_root_mixed_trunk_junction']['over_100deg']for q in data);worse=sum(q['source_candidate_actual_limit']['normals']['actual_root_mixed_trunk_junction']['over_100deg']>q['source_before']['normals']['actual_root_mixed_trunk_junction']['over_100deg']for q in data);bad=sum(len(q['source_actual_visible_ground_contact_failures'])for q in data)
  rec=dict(params=params,source_all_56_exact_original_body_key_root_remap_evidence=allrows,source_visible_original_root_no_feasible_full_course_count=len(no_feasible_visible),source_visible_original_root_no_feasible_full_course=no_feasible_visible,source_actual_old_hard_folds_over100=base,source_actual_candidate_hard_folds_over100=after,source_actual_frame_seam_regression_count=worse,source_actual_visible_ground_contact_regression_count=bad,source_candidate_real_surface_measurement=data)
  runs.append(rec);print(slug,params['name'],base,'->',after,'contact regressions',bad,'worse frames',worse,'visible unresolved root keys',len(no_feasible_visible),flush=True)
 good=[r for r in runs if r['source_actual_visible_ground_contact_regression_count']==0 and r['source_actual_frame_seam_regression_count']==0 and r['source_actual_candidate_hard_folds_over100']<r['source_actual_old_hard_folds_over100']and r['source_visible_original_root_no_feasible_full_course_count']==0]
 best=min(good,key=lambda r:r['source_actual_candidate_hard_folds_over100'])if good else None
 return dict(species=slug,actual_original_local_native_source_sha256=digest,actual_native_prior_stock_receipt_sha256=rhash,source_scope=scope,source_actual_root_ids=sorted(roots),source_original_all_real_leaf_support_stencil_count=len(pl['protected']),source_root_control_overlap_with_old_real_leaf_support_stencils=0,source_original_body_topology_and_crown_and_axes_unchanged=True,source_original_terrain_grid_unchanged=True,source_selected_candidate_params=best['params']if best else None,source_actual_acceptable_geometry_candidate_exists=bool(best),source_candidates=runs,scope='Pure actual stored source root-course geometry diagnostic/candidate, no changed native master, no optical acceptance. Exact root physical grade clearance per original control vertex and original native lower support untouched.')
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(CENSUS)=='0a4404467de941b4ddbee11833304c4cfca6fd18493c4ec8cf1ece76f4b89802'
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(145,145));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(MANIFEST),required=True);a=p.parse_args();out=D/('actual-adaptive-root-emergence-'+a.species+'-candidate.json');assert not out.exists();q=inspect(a.species);out.write_text(json.dumps(q,indent=2)+'\n');print('selected',q['source_selected_candidate_params'],flush=True)
