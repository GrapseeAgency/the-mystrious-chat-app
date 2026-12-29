"""Replay actual later .404/.460 original living fan rows onto V6 material leader.
No new actor, donor, clock, scaling, pregnancy or late material substitution. .460
wood holds remain. Use exact nursery re-seats and exact prior local radial-rest.
Chronology discriminates impossible old axillary records from merely held contacts.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from compose_ginkgo_dec28_actual_0404_0460_later_fan_source import compose,manifest,exact,sha,need,dig
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh later material source')
 v6=exact(D/'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json','35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac')
 prev=exact(D/'Ginkgo-Dec28-Actual-0404-0460-Later-Fan-Source-Composition.json','d2e1af45abeb1a68af5f3e47624325c5ce6335ab050ea291b22a8ad43fe715e0')
 axial=exact(D/'Ginkgo-Dec28-Actual-V6-Axillary-Material-Availability-Source.json','9fd57d5d231dfbc3da749d01410fe1e74b359f29f449ae0f66e542bd846ac6d8')
 local=exact(D/'Ginkgo-Dec28-Actual-V6-Nursery-Local-Material-Support.json','60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712')
 f4=exact(D/'Ginkgo-Dec28-Actual-V6-Nursery-Fan4-Radial-Material-Rest.json','056193c3fbb2ca924dd787bea23363118720f37bb187dc27817bd882e3e7e0a2')
 cache=W/'ginkgo-dec28-v3-cache-cold';nr={x['source_id']:x for x in v6['actual_source_original_nursery_lineage_remap']};ax={x['original_source_id']:x for x in axial['actual_four_existing_axillary_actor_chronologies']}
 reports=[]
 for age,key in ((.404,W/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound.f32le'),(.46,W/'ginkgo-dec28-continuous-correction-transport-to0460/Ginkgo-Dec28-Actual-Transport-Age-0p460.f32le')):
  V0,off,flat,A,targets,flight=compose(cache,key,age)
  m0=manifest(V0,off,flat,A,targets,flight,age,key);old=next(q for q in prev['actual_later_source_rows']if q['age']==age);need(m0==old,'exact previous later source composition')
  n=next(x for x in v6['actual_source_mother_rows']if x['age']==age)
  pk=W/'ginkgo-dec28-actual-leader-material-internode-development-v6'/('Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-'+f'{age:.3f}'.replace('.','p')+'.f32le');need(sha(pk)==n['actual_candidate_geometry_sha256'],'exact V6 later material key')
  V=np.fromfile(pk,'<f4').reshape(-1,3);need(V.shape==V0.shape,'original topology')
  lc=next(x for x in local['actual_source_epochs']if x['age']==age);nur={x['source_id']:x for x in lc['actual_local_source_checks']if x['diagonal']==0}
  fourth=next(q for q in f4['actual_selected_candidate']['actual_checks']if q['age']==age and q['diag']==0)
  rows=[];held=[];oldids=set(A)
  for i,(r,w,M,v,ff,rm,origin,pigment) in sorted(A.items()):
   oldrow=next(x for x in old['actual_actual_source_actor_rows']if x['source_id']==i);h=r['host'];status='existing_source_actor_new_world_contact_unqualified'
   if i in ax:
    event=ax[i];phase=next(q['actual_material_condition']for q in event['actual_stage_source_rows']if q['age']==age)
    if phase!='material_available_source_pose_only':
     held.append({'actual_immutable_original_actor':oldrow,'actual_material_condition':phase,'actual_original_source_material_schedule':event});continue
   if i in nr:
    q=nur[i];need(q['actual_attached_weight']==w,'actual original full-sized nursery')
    h=q['actual_source_host'];M=np.asarray(q['actual_rest_matrix'])
    if i==4:
     need(fourth['actual_same_host']==h and fourth['actual_same_size']==w,'exact prior corrected donor');M=np.asarray(fourth['actual_source_material_rest'])
    need(h==nr[i]['new_material_host'],'persistent actual basal node')
    status='prior_scoped_local_nursery_only'
   new=np.asarray(v*w@M.T+V[h],'<f4')
   if i in nr:need(dig(new)==(fourth['actual_new_world_sha256']if i==4 else q['actual_world_sha256']),'same exact physically screened local material position')
   row=dict(oldrow);row.update(source_host=h,actual_source_rest_matrix=M.tolist(),actual_source_world_sha256=dig(new),actual_source_world_float32_bounds_m=[new.min(0).tolist(),new.max(0).tolist()],actual_prior_source_host=oldrow['source_host'],actual_prior_source_world_sha256=oldrow['actual_source_world_sha256'],actual_current_scoped_availability=status)
   need(all(row[k]==oldrow[k] for k in ('source_id','source_branch','source_birth','source_phase','source_spur','source_variant','source_display_weight','actual_source_donor_sha256','source_pigment')),'original identity, shape, birth, pigment preserved')
   rows.append(row)
  need(oldids=={q['source_id']for q in rows}|{q['actual_immutable_original_actor']['source_id']for q in held},'exact no dropped original record')
  reports.append({'actual_age':age,'actual_v6_geometry_sha256':sha(pk),'actual_old_attached_roster_count':len(A),'actual_material_available_source_count':len(rows),'actual_original_held_unavailable_records':held,'actual_original_release_position_held':flight,'actual_local_nursery_count':sum(q['actual_current_scoped_availability']=='prior_scoped_local_nursery_only'for q in rows),'actual_wood_relative_orientation_holds':n['actual_relative_reversed_triangle_count'],'actual_main_height_m':n['actual_new_main_top_m'],'actual_old_main_height_m':n['actual_source_old_main_top_m'],'actual_current_source_rows':rows})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v6_later_material_crown','actual_v6_source_manifest_sha256':sha(D/'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json'),'actual_source_later_prior_composition_sha256':sha(D/'Ginkgo-Dec28-Actual-0404-0460-Later-Fan-Source-Composition.json'),'actual_later_age_rows':reports,'scope':'Exact original actor rosters, source timing, shape, pigmentation, old retirement and flight holds. Only true previously requalified nursery host/rest and genuine V6 geometry transport; unavailable source axillary cohorts held explicitly. Source compositional qualification only, existing .460 orientation, wood, leaf peer and broad continuous contacts remain held. No native/artistry acceptance.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),[(q['actual_age'],q['actual_old_attached_roster_count'],q['actual_material_available_source_count'],q['actual_local_nursery_count'],q['actual_wood_relative_orientation_holds'])for q in reports],flush=True)
if __name__=='__main__':main()
