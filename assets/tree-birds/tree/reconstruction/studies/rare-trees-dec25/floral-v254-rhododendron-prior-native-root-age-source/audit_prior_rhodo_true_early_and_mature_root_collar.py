"""Actual *prior accepted Rhododendron V246* source-only root collar age
mechanism. Current V24731 native readback not yet available; never label
this old actual prior as a new actual master. Real existing graph, actual
root body shape keys/terrain, early true collar-root age tangent correction
and same actual grade adult root-course advancement, one static physical
seam pairing over actual ages. All previous protected support stencils,
exact other nonbasal tissues and source root tips unchanged. No native.
"""
import sys,json,math,os,resource
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for p in ('floral-v2515-living-seedling-root-clock-source','floral-v2514-seedling-aware-root-union-source','floral-v2512-crest-preserving-root-shape-source','floral-v251-adaptive-root-collar-emergence-source','floral-v2502-welded-root-collar-shape-source','floral-v250-actual-root-collar-anatomy'):sys.path.insert(0,str(ROOT/p))
from audit_seedling_aware_root_union_candidate import MANIFEST,reader,graph,SealedSkinV246,RootTerrain,MeshGrade,build_geom,classmap,measure,prior_plan,map_root_opening,sha,PARAMS,exact_support_stencils,plan_leader_nodes,surface_plan,plan_surface_seats,folds,physical_edges
from adaptive_root_collar_emergence import source_root_ring_map,advance_root_ring_tissue
from true_root_crest_constraint import ring_crest_correction
from seedling_aware_root_union_zipper import plan as pair
from living_seedling_root_clock_v25153_true_throat_tangent import early_seedling_root_collar

def main():
 slug='rhododendron-arboreum';path,name,digest,size,rd,rhash,scope=MANIFEST[slug];assert digest=='3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf'and rhash=='4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e';rp=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(rp)==rhash;reader.SPECS[slug]=(path,name,digest,size);rr=json.loads(rp.read_text());native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 oldp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';prev=next(v['nodes']for v in json.loads(oldp.read_text())['species']if v['species']==slug);roots={a.id for a in axes if a.kind=='root'};base=prior_plan(skin,cfg,axes,sites,slug,prev);mapping=map_root_opening(skin,axes,sorted(roots),1,base['protected']);rm=source_root_ring_map(skin,mapping);rv={i for d in rm.values()for row in d['all_original_root_rings']for i in row};parents={i for d in rm.values()for i in d['original_parent_opening_vertices']};assert not (rv|parents)&set(base['protected']) and len(roots)==7
 original=build_geom(native.faces,classmap(skin,native.faces,roots));needed=set(original[3])|rv|parents|set(base['protected']);needed.update(i for i,(a,k,j)in enumerate(skin.descriptors)if a==0 and skin.plans[0]['us'][k]<=.18);co=native.subset(sorted(needed));keys=(1,9,17,25,49,65,85,180,365,720);assert all(k in co for k in keys)
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);corr={};reports={};advances={}
 for f in keys:
  v,adv=advance_root_ring_tissue(co[f],skin,rm,grade,PARAMS);corr[f],reports[f]=early_seedling_root_collar(v,skin,rm,grade,base['protected'],f);advances[f]=adv
  assert all(corr[f][i]==co[f][i]for i in base['protected']) and all(corr[f][i]==co[f][i]for d in rm.values()for i in d['all_original_root_rings'][-1])
 model=pair(skin,sorted(roots),{f:corr[f]for f in (1,9,17,25,85,180,365,720)});faces=model['faces'];shape=build_geom(faces,classmap(skin,faces,roots,model));assert shape[3]<=needed
 lower=[dict(**p,id=30000+p['site_index'],actual_radial_direction=p['radial_direction'])for p in plan_surface_seats(skin,sites,slug)];pn,_=plan_leader_nodes(cfg,axes,sites,slug);main,_=surface_plan(skin,pn);nodes=main+prev+lower;npoints,nodescount=exact_support_stencils(native.faces,faces,nodes)
 result=[]
 for f in keys:
  old=co[f];v=corr[f];base_measure=measure(original,old,grade,roots);new,crest=ring_crest_correction(native.faces,faces,original,shape,old,v,skin,roots,grade);got=measure(shape,new,grade,roots)
  assert all(new[i]==old[i]for i in base['protected'])and all(new[i]==old[i]for d in rm.values()for i in d['all_original_root_rings'][-1])and all(new[i]==old[i]for i in needed if i not in rv and skin.descriptors[i][0]!=0)
  bad=[]
  for a,b in zip(base_measure['contact'],got['contact']):
   assert a['root']==b['root'];ids=[i for vs in rm[a['root']]['all_original_root_rings']for i in vs];outer=max(math.hypot(old[i][0],old[i][1])for i in ids)
   if b['actual_visible_outer_radius_m']>outer+.003:bad.append(('actual_existing_root_course_extent',a['root']))
   if a['actual_visible_outer_radius_m']>.025:
    if b['actual_visible_outer_radius_m']<.91*a['actual_visible_outer_radius_m']:bad.append(('actual_existing_root_hidden',a['root']))
    if a['actual_peak_surface_clearance_m']>.006 and b['actual_peak_surface_clearance_m']<.75*a['actual_peak_surface_clearance_m']:bad.append(('actual_root_crest_hidden',a['root']))
   elif b['actual_visible_outer_radius_m']>.04:bad.append(('actual_new_minor_root_tab',a['root']))
  x=physical_edges(original,old,grade);y=physical_edges(shape,new,grade);result.append(dict(frame=f,actual_original_prior_native_limit=base_measure,source_actual_candidate_limit=got,actual_prior_and_candidate_physical_fold_area_measures=[x,y],source_actual_grade_contact_regressions=bad,actual_source_early_root_age_model=reports[f],actual_source_adult_root_course_geometry_advance=advances[f],actual_source_crest_constraint=crest));print(f,'folds',folds(base_measure),'->',folds(got),'true area',round(x['actual_severe_smaller_patch_area_total_m2']*1e6,3),'->',round(y['actual_severe_smaller_patch_area_total_m2']*1e6,3),'grade',bad,flush=True)
 bad=sum(len(x['source_actual_grade_contact_regressions'])for x in result);worse=sum(folds(x['source_actual_candidate_limit'])>folds(x['actual_original_prior_native_limit'])for x in result);areas=sum(x['actual_prior_and_candidate_physical_fold_area_measures'][1]['actual_severe_smaller_patch_area_total_m2']>x['actual_prior_and_candidate_physical_fold_area_measures'][0]['actual_severe_smaller_patch_area_total_m2']+1e-12 for x in result);oldtot=sum(folds(x['actual_original_prior_native_limit'])for x in result);newtot=sum(folds(x['source_actual_candidate_limit'])for x in result)
 out=D/'actual-prior-rhodo-v246-root-age-collar-source-candidate.json';assert not out.exists();r=dict(scope='Actual earlier accepted Rhododendron V246 native source root collar physical diagnostic/candidate, not actual new V24731 native. All old protected real source supports preserved and same actual soil/grade. No native art, binary transfer or final claim.',species=slug,actual_prior_v246_local_native_master_sha256=digest,actual_prior_v246_local_native_full_stock_sha256=rhash,source_candidate_root_true_source_face_patches=model['source_actual_multi_age_root_patches'],exact_original_source_old_body_topology_and_stencils_match=True,actual_original_prior_source_protected_support_stencils=npoints,actual_original_prior_source_protected_support_nodes=nodescount,source_whole_manifold_candidate=model['whole_closed_topology'],candidate_actual_original_root_fold_count_total=oldtot,candidate_actual_new_root_fold_count_total=newtot,candidate_source_actual_root_grade_regression_count=bad,candidate_source_actual_per_frame_hard_fold_count_regression_count=worse,candidate_source_actual_per_frame_physical_fold_area_regression_count=areas,source_candidate_selected=(bad==0 and worse==0 and areas==0 and newtot<oldtot),source_frames=result);out.write_text(json.dumps(r,indent=2)+'\n');print('candidate',r['source_candidate_selected'],'source old prior',rhash,flush=True)
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
 resource.setrlimit(resource.RLIMIT_AS,(1024*1024**2,1024*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(245,245));resource.setrlimit(resource.RLIMIT_CORE,(0,0));main()
