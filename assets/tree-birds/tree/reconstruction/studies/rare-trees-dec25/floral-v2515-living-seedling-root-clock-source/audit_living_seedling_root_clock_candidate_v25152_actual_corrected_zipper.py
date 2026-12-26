"""Actual stored native physical V2515 seedling root–trunk coupling.
Exact V251.2 full adult topology/pairing and mature geometry. Distinct
real early root developmental ring domain and age-local true basal trunk
collar correction. Measure actual still-visible root/donor stencils and
folded physical area over ten original native shape dates; no native run.
"""
import sys,json,math,hashlib,os,resource,argparse
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for q in (ROOT/'floral-v2512-crest-preserving-root-shape-source',ROOT/'floral-v2514-seedling-aware-root-union-source',ROOT/'floral-v251-adaptive-root-collar-emergence-source',ROOT/'floral-v2502-welded-root-collar-shape-source',ROOT/'floral-v250-actual-root-collar-anatomy',D):sys.path.insert(0,str(q))
from audit_seedling_aware_root_union_candidate import MANIFEST,reader,graph,SealedSkinV246,RootTerrain,MeshGrade,build_geom,classmap,measure,prior_plan,map_root_opening,sha,PARAMS,exact_support_stencils,plan_leader_nodes,surface_plan,plan_surface_seats,folds,physical_edges
from adaptive_root_collar_emergence import source_root_ring_map,advance_root_ring_tissue
from true_root_crest_constraint import ring_crest_correction
from root_collar_welded_transition_v2502 import validate
from living_seedling_root_clock_v25151 import early_seedling_root_collar
from seedling_aware_root_union_zipper import plan as actual_multi_age_plan

def inspect():
 slug='camellia-japonica';oldp=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';prev=next(v['nodes']for v in json.loads(oldp.read_text())['species']if v['species']==slug)
 path,name,digest,size,rd,rhash,scope=MANIFEST[slug];reader.SPECS[slug]=(path,name,digest,size);rp=ROOT/slug/rd/'native-reopen-receipt.json';assert sha(rp)==rhash
 rr=json.loads(rp.read_text());native=reader.CambialKeys(slug);cfg,axes,sites=graph(slug);skin=SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces and skin.proof==rr['whole_connected_skin']
 prior=ROOT/'floral-v2511-multi-age-root-union-source/actual-multi-age-root-union-camellia-japonica-source-candidate.json';data=json.loads(prior.read_text());source=next(r for r in data['source_runs']if r['target']==[1,2,3,4,5,6]);assert source['combined_actual_hard_fold_count']==11 and source['source_grade_contact_regressions']==7
 accepted_mature=ROOT/'floral-v2512-crest-preserving-root-shape-source/actual-crest-preserving-camellia-candidate.json';assert sha(accepted_mature)=='f16a753c0a75e0689eda2dc1c5789c33a26ef779ea8c4b8efed0b90e73a2607e';mature=json.loads(accepted_mature.read_text());assert mature['source_candidate_no_old_grade_root_contact_regressions']and mature['source_actual_candidate_no_original_frame_fold_regressions']
 roots={a.id for a in axes if a.kind=='root'};base=prior_plan(skin,cfg,axes,sites,slug,prev);mapping=map_root_opening(skin,axes,sorted(roots),1,base['protected']);rootmap=source_root_ring_map(skin,mapping)
 root_v={i for r in rootmap.values()for row in r['all_original_root_rings']for i in row};parent={i for r in rootmap.values()for i in r['original_parent_opening_vertices']};assert not (root_v|parent)&set(base['protected'])
 groups={int(i):q for i,q in source['source_exact_new_actual_root_face_patches'].items()};mixed={i for q in groups.values()for i in q['original_face_indices']};faces=[f for i,f in enumerate(skin.faces)if i not in mixed];classes={}
 for aid,q in sorted(groups.items()):
  for f in q['new_actual_faces']:classes[len(faces)]=('mixed',aid);faces.append(tuple(f))
 topology=validate(faces,len(skin.descriptors));assert topology==source['whole_topology']
 lower=[dict(**p,id=30000+p['site_index'],actual_radial_direction=p['radial_direction'])for p in plan_surface_seats(skin,sites,slug)];pn,_=plan_leader_nodes(cfg,axes,sites,slug);main,_=surface_plan(skin,pn);nodes=main+prev+lower;npoints,nodes_count=exact_support_stencils(native.faces,faces,nodes)
 before=build_geom(native.faces,classmap(skin,native.faces,roots));current=build_geom(faces,classmap(skin,faces,roots,dict(new_mixed_face_class=classes)));needed=set(before[3])|set(current[3])|set(base['protected'])|root_v|parent
 needed.update(i for i,(a,k,j)in enumerate(skin.descriptors)if a==0 and skin.plans[0]['us'][k]<=.18)
 coords=native.subset(sorted(needed));keys=(1,9,17,25,49,65,85,180,365,720);assert all(f in coords for f in keys)
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);results=[]
 # Exact successful V25151 source mechanism (not accepted as native candidate),
 # recompute all actual early shape geometry before one static topology choice.
 prior_early=D/'actual-camellia-seedling-root-clock-v25151-candidate.json';pe=json.loads(prior_early.read_text());assert not pe['actual_source_candidate_selected']
 corrected_early={};reports={}
 for f in keys:
  old=coords[f];adapt,_=advance_root_ring_tissue(old,skin,rootmap,grade,PARAMS);corrected_early[f],reports[f]=early_seedling_root_collar(adapt,skin,rootmap,grade,base['protected'],f)
 source_model=actual_multi_age_plan(skin,sorted(roots),{f:corrected_early[f]for f in (1,9,17,25,85,180,365,720)})
 faces=source_model['faces'];classes=source_model['new_mixed_face_class'];topology=source_model['whole_closed_topology'];npoints,nodes_count=exact_support_stencils(native.faces,faces,nodes);current=build_geom(faces,classmap(skin,faces,roots,dict(new_mixed_face_class=classes)));assert current[3]<=needed
 for f in keys:
  old=coords[f];ob=measure(before,old,grade,roots);young=corrected_early[f];report=reports[f]
  fixed,crest=ring_crest_correction(native.faces,faces,before,current,old,young,skin,roots,grade)
  assert all(old[i]==fixed[i]for i in base['protected']) and all(old[i]==fixed[i]for r in rootmap.values()for i in r['all_original_root_rings'][-1]) and all(old[i]==fixed[i]for i in needed if i not in root_v and skin.descriptors[i][0]!=0)
  corrected=measure(current,fixed,grade,roots);errors=[]
  for a,b in zip(ob['contact'],corrected['contact']):
   assert a['root']==b['root'];ids=[i for vs in rootmap[a['root']]['all_original_root_rings']for i in vs];outer=max(math.hypot(old[i][0],old[i][1])for i in ids)
   if b['actual_visible_outer_radius_m']>outer+.003:errors.append(('actual_root_course_extent',a['root'],outer,b['actual_visible_outer_radius_m']))
   if a['actual_visible_outer_radius_m']>.025:
    if b['actual_visible_outer_radius_m']<.91*a['actual_visible_outer_radius_m']:errors.append(('actual_existing_root_hidden',a['root']))
    if a['actual_peak_surface_clearance_m']>.006 and b['actual_peak_surface_clearance_m']<.75*a['actual_peak_surface_clearance_m']:errors.append(('actual_root_crest_hidden',a['root']))
   elif b['actual_visible_outer_radius_m']>.04:errors.append(('actual_new_minor_root_tab',a['root']))
  # Once seedling establishment ends, body source geometry input is exactly
  # the old mature V2512 field. Seam pairing itself is deliberately revised.
  if f>=85:assert report['early_source_alpha']==0. and report['source_original_body_exact']
  oldphys=physical_edges(before,old,grade);newphys=physical_edges(current,fixed,grade)
  results.append(dict(frame=f,source_original_actual_native_limit=ob,source_new_native_actual_limit_geometry_candidate=corrected,source_original_and_candidate_actual_physical_fold_area_measurements=[oldphys,newphys],source_actual_grade_regressions=errors,source_early_actual_root_clock_geometry_report=report,source_original_root_crest_shape_constraints=crest,source_old_native_supports_and_unchanged_root_tips_exact=True))
  print(f,'folds',folds(ob),'->',folds(corrected),'true areas',round(oldphys['actual_severe_smaller_patch_area_total_m2']*1e6,4),'->',round(newphys['actual_severe_smaller_patch_area_total_m2']*1e6,4),'grade',errors,flush=True)
 oldtot=sum(folds(x['source_original_actual_native_limit'])for x in results);newtot=sum(folds(x['source_new_native_actual_limit_geometry_candidate'])for x in results);bad=sum(len(x['source_actual_grade_regressions'])for x in results);worse=sum(folds(x['source_new_native_actual_limit_geometry_candidate'])>folds(x['source_original_actual_native_limit'])for x in results)
 return dict(species=slug,scope='Actual stored native source geometry, age-resolved living seedling root collars and exact original upper source/donor data. Source trial only; no native or final art.',actual_original_native_source_sha256=digest,actual_prior_native_stock_sha256=rhash,exact_prior_mature_contact_crest_proof_sha256=sha(accepted_mature),exact_prior_original_root_seam_source_candidate_sha256=sha(prior),actual_original_true_support_stencil_count=npoints,actual_original_real_supported_node_count=nodes_count,actual_candidate_same_source_manifold=topology,source_exact_v25151_rejected_early_geometry_proof_sha256=sha(prior_early),source_exact_new_static_real_root_face_patches=source_model['source_actual_multi_age_root_patches'],actual_source_total_severe_visible_root_fold_count_before=oldtot,actual_source_total_severe_visible_root_fold_count_candidate=newtot,actual_candidate_grade_regressions=bad,actual_candidate_per_frame_severe_count_regression_count=worse,actual_candidate_same_grade_per_frame_physical_severe_area_regression_count=sum(q['source_original_and_candidate_actual_physical_fold_area_measurements'][1]['actual_severe_smaller_patch_area_total_m2']>q['source_original_and_candidate_actual_physical_fold_area_measurements'][0]['actual_severe_smaller_patch_area_total_m2']+1e-12 for q in results),actual_source_candidate_selected=(bad==0 and worse==0 and newtot<oldtot and all(q['source_original_and_candidate_actual_physical_fold_area_measurements'][1]['actual_severe_smaller_patch_area_total_m2']<=q['source_original_and_candidate_actual_physical_fold_area_measurements'][0]['actual_severe_smaller_patch_area_total_m2']+1e-12 for q in results)),source_frames=results)
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(230,230));resource.setrlimit(resource.RLIMIT_CORE,(0,0));out=D/'actual-camellia-seedling-root-clock-v25152-real-corrected-zipper-candidate.json';assert not out.exists();q=inspect();out.write_text(json.dumps(q,indent=2)+'\n');print('selected',q['actual_source_candidate_selected'],flush=True)
