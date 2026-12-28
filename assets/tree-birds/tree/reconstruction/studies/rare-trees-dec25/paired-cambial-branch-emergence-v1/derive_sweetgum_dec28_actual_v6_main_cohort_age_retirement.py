"""Distinct biological age-retirement candidate for the twelve actual
early Sweetgum main stem source leaves. Retain actual source-refined
adult/nursery donor shapes, exact material sites, stem growth and birth
clocks. Replace the original .30–.50 developmental shrink-out with
senescence then same-organ release at captured mature physical size.

Map each existing source annual pigment/release schedule affinely into
the existing original .30–.50 retirement window. No new random phases,
extra foliage or invented measured calendar age. Source-only descriptor
and exact attached source geometry at actual sampled mother ages.
Flight positions/native/physical later contacts remain unqualified.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
from screen_sweetgum_dec28_actual_complete_established_v4_v5_refined_donors import source_rows,source_donor,dig
TEMP='53d1bfcb75b997ea4ae26b81337dade3218c06a738bb5b5d195847c83d92e6b1'
JUV='a08d41658349de62b411347b93ece03f5a576d7a36bd31ce4b596db33c72bfce'
TRANS='136adb7b77d83fbfcad125218ef9e537f88640b94090697f307da878a5c62b31'
REB='c1d16d1098345433f0ca0e8c9e3be383a998f46a315f5c10a92409ff06623e80'
AGES=(.236,.290,.345,.404,.460)
MAIN=set(range(10))|{50133,50134}
def smooth(x,a,b):
 need(b>a,'actual nonempty source clock interval')
 t=float(np.clip((x-a)/(b-a),0,1));return t*t*(3.-2.*t)
def mix(a,b,t):return ((1-t)*np.asarray(a)+t*np.asarray(b)).tolist()
def age_schedule(src,annual_start,annual_finish):
 """Same source clock ordering and phase, affinely mapped into original
 .30–.50 age-retirement window. Dry litter pigment may continue after
 .50, but all attached organs detach by .50."""
 names=('autumn_start','chlorophyll_loss_finish','autumn_secondary_pigment_start','autumn_finish','release_start','visual_release_finish','dry_litter_finish')
 return {k:.30+.20*(src[k]-annual_start)/(annual_finish-annual_start)for k in names}
def retirement_state(age,schedule,roles,captured_size):
 need(captured_size>0,'actual prior mature source physical capture')
 a=schedule;release=smooth(age,a['release_start'],a['visual_release_finish'])
 pigment=[]
 for r in roles:
  chl=smooth(age,a['autumn_start'],a['chlorophyll_loss_finish']);gold=mix(r['summer_linear_rgb'],r['carotenoid_linear_rgb'],chl)
  secondary=smooth(age,a['autumn_secondary_pigment_start'],a['autumn_finish']);fall=mix(gold,r['actual_original_autumn_linear_rgb'],secondary)
  dry=smooth(age,a['visual_release_finish'],a['dry_litter_finish']);pigment.append(mix(fall,r['dry_litter_linear_rgb'],dry))
 st='detached'if release>=1 else 'age_releasing'if age>=a['release_start']else 'age_senescing'if age>=a['autumn_start']else 'retained'
 return {'source_physical_size':captured_size,'source_age_release_progress':release,'source_age_state':st,'source_pigment_linear_by_role':pigment}
def resolve_single_release_driver(age,relative_season,schedule,annual_schedule,previous_driver=None):
 """One biological actor chooses its first release event. An actual
 chronological evaluator retains the selected driver. If both triggers
 are already active and a prior driver was not captured, hold rather than
 infer event order. Never instantiate an extra age-release leaf."""
 need(previous_driver in (None,'age','annual'),'valid persistent source cohort release identity')
 age_started=age>=schedule['release_start'];annual_started=relative_season>=annual_schedule['release_start']
 if previous_driver is not None:return {'held_missing_release_order':False,'driver':previous_driver,'same_single_actor':True}
 if age_started and annual_started:return {'held_missing_release_order':True,'driver':None,'same_single_actor':True}
 return {'held_missing_release_order':False,'driver':'age'if age_started else 'annual'if annual_started else None,'same_single_actor':True}
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','keys','rebound','donordir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source receipt')
 def proof(n,h):p=D/n;need(sha(p)==h,'exact prior source '+n);return json.loads(p.read_bytes())
 temp=proof('Sweetgum-Dec28-Actual-V6-Temporal-Primary-Leaf-Anatomy-Source.json',TEMP);juv=proof('Sweetgum-Dec28-Actual-Juvenile30-Season-Phenology-Source-v2-Manifest.json',JUV);tr=proof('Sweetgum-Dec28-Actual-Continuous-V6-Material-Transport-To0460-Source.json',TRANS);rb=proof('Sweetgum-Dec28-Actual-0290-Axis16-Collar-Rebound-Source.json',REB)
 need(temp['actual_earlier_30_donor_clock_and_rest_unchanged'] and sha(a.rebound)==rb['actual_candidate_key_sha256'],'actual earlier donor and source fields; no later general contact claim')
 X,o,f,expected,manifest,donors,lamina,ex=source_rows(a.cold,a.key,a.donordir)
 trows={r['source_id']:r for r in temp['actual_source_actor_rows']if r['source_id']in MAIN};jrows={r['source_id']:r for r in juv['actual_individual_source_rows']if r['source_id']in MAIN};need(set(trows)==set(jrows)==MAIN,'exact twelve real earlier source main leaf cohort sites')
 start=min(r['schedule']['autumn_start']for r in jrows.values());finish=max(r['schedule']['visual_release_finish']for r in jrows.values());need(finish>start,'actual original 12-site annual pigment and release interval')
 # Original source gate is 1-smooth(age, .30, .50). New source behavior
 # uses that exact age window for a single-sized physical organ.
 sources={}
 for age in AGES:
  q=next(r for r in tr['actual_source_rows']if r['age']==age);p0=a.keys/q['actual_candidate_key'];need(sha(p0)==q['actual_candidate_key_sha256'],'exact actual transported source mother')
  if age==.290:p0=a.rebound
  sources[age]=np.fromfile(p0,'<f4').reshape(-1,3)
 out=[];counts={str(age):{'retained':0,'age_senescing':0,'age_releasing':0,'detached':0}for age in AGES};oldsum={str(age):0. for age in AGES};sizes={}
 for r,anchor_w,M in expected:
  i=r['index']
  if i not in MAIN:continue
  tr0=trows[i];jr=jrows[i];v,ff,rr=source_donor(r,manifest,donors,lamina);v=np.asarray(v,float)
  need(dig(v)==tr0['actual_source_refined_donor_sha256'] and r['branch']==0 and r['host']==tr0['actual_source_host'] and r['age']==tr0['source_birth'] and r['phase']==tr0['source_phase'] and np.array_equal(M,np.asarray(tr0['actual_stable_rest_matrix'])),'actual exact old donor body/site/clock/rest')
  earlier=next(x for x in tr0['actual_source_states']if x['age']==.290);original=float(r['scale']);cap=float(earlier['actual_display_weight'])
  need(abs(cap-original)<1e-10 and abs(anchor_w-cap)<1e-10,'actual mature physical leaf size fully captured before original retirement window')
  schedule=age_schedule(jr['schedule'],start,finish);need(.30-1e-12<=schedule['autumn_start']<schedule['autumn_finish']<=schedule['release_start']<schedule['visual_release_finish']<=.50+1e-12,'actual ordered source senescence and release within exact existing age interval')
  # Exact functional boundary checks: no change in physical organ size,
  # smooth pigment/release on both sides of every source age boundary.
  checks=[]
  for k in ('autumn_start','chlorophyll_loss_finish','autumn_secondary_pigment_start','autumn_finish','release_start','visual_release_finish','dry_litter_finish'):
   age=schedule[k];eps=1e-7;a0=retirement_state(age-eps,schedule,jr['roles'],cap);a1=retirement_state(age+eps,schedule,jr['roles'],cap)
   dp=float(np.max(np.abs(np.asarray(a0['source_pigment_linear_by_role'])-np.asarray(a1['source_pigment_linear_by_role']))));ds=abs(a1['source_age_release_progress']-a0['source_age_release_progress'])
   need(dp<1e-4 and ds<1e-4 and a0['source_physical_size']==a1['source_physical_size']==cap,'actual source boundary color/release continuity without size shrink');checks.append({'source_clock':k,'actual_mapped_age':age,'actual_size_delta':0.,'actual_max_pigment_delta':dp,'actual_release_progress_delta':ds})
  age0=retirement_state(.30,schedule,jr['roles'],cap);age1=retirement_state(.50,schedule,jr['roles'],cap);need(age0['source_age_release_progress']==0 and age1['source_age_release_progress']>=1-1e-12,'actual original full retirement window respected')
  states=[]
  for age,V in sources.items():
   st=retirement_state(age,schedule,jr['roles'],cap);state=st['source_age_state'];counts[str(age)][state]+=1;old=next(x for x in tr0['actual_source_states']if x['age']==age);oldsum[str(age)]+=old['actual_display_weight']
   # Summer has no annual source release yet. Age and season can never
   # create two versions of the same physical source cohort.
   resolved=resolve_single_release_driver(age,.5,schedule,jr['schedule']);need(not resolved['held_missing_release_order'],'actual summer age-release source owner')
   st.update({'age':age,'source_season_reference':.5,'actual_previous_shrink_display_weight':old['actual_display_weight'],'actual_source_release_driver':resolved['driver'],'actual_same_leaf_cohort':True,'actual_source_material_host_m':V[r['host']].tolist()})
   if state in ('retained','age_senescing'):
    pos=v*cap@M.T+V[r['host']];st['actual_attached_world_sha256']=dig(pos,'<f4');st['actual_attached_world_bounds_m']=[pos.min(0).tolist(),pos.max(0).tolist()]
    if age<=.29:need(st['actual_attached_world_sha256']==old['actual_world_vertex_sha256'],'actual prior early physical geometry byte-identical before retirement window')
   else:st['actual_detachment_position_held_for_physical_trajectory']=True
   states.append(st)
  # Actual conflicting clock detection: no chronology/same organ proof
  # is manufactured, and a captured first driver cannot be overwritten.
  both=resolve_single_release_driver(.50,1.,schedule,jr['schedule']);agefirst=resolve_single_release_driver(.50,1.,schedule,jr['schedule'],'age');annualfirst=resolve_single_release_driver(.50,1.,schedule,jr['schedule'],'annual')
  need(both['held_missing_release_order']and agefirst['driver']=='age'and annualfirst['driver']=='annual','actual single cohort first release event rules')
  sizes[i]=cap;out.append({'source_id':i,'actual_source_host':r['host'],'actual_source_birth':r['age'],'actual_source_phase':r['phase'],'actual_refined_donor_coords_sha256':dig(v),'actual_stable_source_rest_matrix':M.tolist(),'actual_mature_source_size_captured_at_age':.290,'actual_mature_source_size':cap,'actual_original_annual_schedule':jr['schedule'],'actual_mapped_age_retirement_schedule':schedule,'actual_functional_boundary_checks':checks,'actual_source_age_states':states,'actual_missing_age_or_annual_release_order_holds':both['held_missing_release_order']})
 need(len(out)==len(sizes)==12 and counts['0.236']['retained']==counts['0.29']['retained']==12,'actual exact main cohort before retirement')
 endcount=sum(retirement_state(.50,r['actual_mapped_age_retirement_schedule'],jrows[r['source_id']]['roles'],r['actual_mature_source_size'])['source_age_release_progress']>=1-1e-12 for r in out);need(endcount==12,'actual all main leaves fully retire by existing .50 endpoint')
 out0={'schema':'anuxeve.sweetgum.dec28.actual_v6_same_organ_main_age_retirement_source','actual_previous_temporal_shrink_source_sha256':TEMP,'actual_previous_juvenile_season_source_sha256':JUV,'actual_original_age_retention_window':[.30,.50],'actual_original_12_site_annual_mapping_window':[start,finish],'actual_same_mature_source_size_capture_age':.290,'actual_same_mature_source_organ_count':12,'actual_source_age_state_counts':counts,'actual_prior_shrink_scale_sums':oldsum,'actual_mature_size_sum_preserved_for_same_cohorts':sum(sizes.values()),'actual_retired_count_at_original_end_age':endcount,'actual_original_prior_anchor_and_donor_geometry_preserved':True,'actual_same_source_age_or_annual_duplicate_actor_count':0,'actual_individual_source_rows':out,'actual_later_physical_clearance_and_flight_positions_held':True,'scope':'Distinct source age-retirement candidate using original developmental retention window and actual each source leaf annual pigment/release schedule. Same actual mature donor size captured at exact .290 after full growth; original donor/rest/seat/clock maintained. Actual attached world coordinates at five sampled ages, detachment physical positions held, age or annual first release chronology held if missing. No native, later physical contact, full lifecycle or artistic acceptance.'}
 with a.out.open('x')as fp:json.dump(out0,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),counts,endcount,flush=True)
if __name__=='__main__':main()
