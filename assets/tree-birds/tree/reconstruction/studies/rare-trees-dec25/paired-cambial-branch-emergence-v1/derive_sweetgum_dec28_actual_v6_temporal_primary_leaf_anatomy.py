"""Actual V6 Sweetgum material donor continuity across exact five source
mother ages. Preserve every physically qualified earlier donor body,
rest, host and birth (including old nursery foot on the three true
later adult blades, and two real distal narrowed feet). Heteroblasty
means consecutive leaves differ at birth, not individual leaves
morphing later. New distal main sites share actual source nursery
retention envelope. Existing 35 original direct branch leaves and
later real 36 authored extension candidates join by exact source clock.
No later physical qualification or whole canopy/native assertion.
"""
import argparse,json,sys,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
from screen_sweetgum_dec28_actual_complete_established_v4_v5_refined_donors import source_rows,source_donor,dig
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
COMBINED='ff155aa9b480885c9d244cab41799327718c9b156a988b3593831621d915d2cd'
TRANS='136adb7b77d83fbfcad125218ef9e537f88640b94090697f307da878a5c62b31'
REBOUND='c1d16d1098345433f0ca0e8c9e3be383a998f46a315f5c10a92409ff06623e80'
NEW='55df649db3a3ff79b0866d6a491a19faec2584465f111e411164d8ffa2342df8'
JUV='a08d41658349de62b411347b93ece03f5a576d7a36bd31ce4b596db33c72bfce'
def smooth(x,a,b):
 t=float(np.clip((x-a)/(b-a),0,1));return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','keys','rebound','donordir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh actual source proof')
 def proof(n,h):p=D/n;need(sha(p)==h,'exact prior source '+n);return json.loads(p.read_bytes())
 co=proof('Sweetgum-Dec28-Actual-Complete-Established-Young-Refined-Donor-Source-Clearance.json',COMBINED);tr=proof('Sweetgum-Dec28-Actual-Continuous-V6-Material-Transport-To0460-Source.json',TRANS);rb=proof('Sweetgum-Dec28-Actual-0290-Axis16-Collar-Rebound-Source.json',REBOUND);new=proof('Sweetgum-Dec28-Actual-0345-0404-0460-Primary-Extension-Development-Source.json',NEW);juv=proof('Sweetgum-Dec28-Actual-Juvenile30-Season-Phenology-Source-v2-Manifest.json',JUV)
 need(not co['held']and tr['actual_scoped_growth_structure_qualified']and not rb['actual_held']and sha(a.rebound)==rb['actual_candidate_key_sha256'],'actual anchor and later local collar source; no other stage clearance implied')
 V,o,f,expected,manifest,donors,lamina,ex=source_rows(a.cold,a.key,a.donordir);need(len(expected)==30,'actual exact source donor roster')
 oldp={r['source_id']:r for r in co['actual_all30_existing_source_actor_rows']};jrows={r['source_id']:r for r in juv['actual_individual_source_rows']}
 L,_=json.loads((a.cold/'geometry'/'Original-Organ-Rows.json').read_bytes());rows={r['index']:r for r in L}
 sources={};keys={}
 for age in (.236,.290,.345,.404,.460):
  r=next(r for r in tr['actual_source_rows']if r['age']==age);p0=a.keys/r['actual_candidate_key'];need(sha(p0)==r['actual_candidate_key_sha256'],'exact transported mother age');p0=a.rebound if age==.290 else p0;sources[age]=np.fromfile(p0,'<f4').reshape(-1,3);keys[age]=sha(p0)
 roster={}
 for r,w,M in expected:
  i=r['index'];v,ff,rr=source_donor(r,manifest,donors,lamina);v=np.asarray(v,float);rec=oldp[i];j0=jrows[i];need(dig(v)==rec['actual_refined_donor_coords_sha256'] and r['host']==rec['actual_source_host']and r['age']==rec['actual_source_birth'] and r['phase']==rec['actual_source_phase'],'actual unchanged original donor body and source seat')
  roster[i]=(dict(r),np.asarray(M),v,len(ff),j0['source_leaf_expansion_duration'],'earlier physically qualified V6 donor, no morph',w)
 # Actual original 35 first-order leaf rows on branches8–14. Future
 # original rows not previously visible use same known normal adult V6
 # donor and original source orientation, not a new early density.
 direct=[r for r in L if 8<=r['branch']<=14];need(len(direct)==35,'exact original direct early source row roster')
 for r in direct:
  i=r['index']
  if i in roster:continue
  q=donors[(False,r['variant'])];v=np.asarray(q['vertices'],float);roster[i]=(dict(r),euler(r['tilt'],r['roll'],r['spin']),v,len(q['faces']),.017110000000000007,'original later-born first-order donor',None)
 # Distinct authored real later primary sites, no overlapping stable IDs.
 for n in new['actual_proposed_source_actor_rows']:
  r=n['actual_source_actor'];i=r['index'];need(i not in roster,'new later anatomical source actor identity');q=donors[(False,r['variant'])];v=np.asarray(q['vertices'],float)
  roster[i]=(r,np.asarray(n['actual_fixed_source_rest_matrix']),v,len(q['faces']),.017110000000000007,'new later real first-order source candidate',None)
 def weight(r,age,z,duration):
  if r['age']>=age:return 0.
  w=r['scale']*smooth(age,r['age'],r['age']+duration)*smooth(z,.055,.175)
  # New true early leader leaves are anatomically a nursery main-stem
  # cohort even though mature palmate donor shape. Use the same existing
  # original main nursery retention envelope, full at .236, decline .30-.50.
  if r['branch']==0:w*=1-smooth(age,.30,.50)
  return w
 allrows=[];active={str(a):0 for a in sources}
 for i,(r,M,v,facecount,duration,origin,anchor_w) in sorted(roster.items()):
  states=[]
  for age,X in sources.items():
   w=weight(r,age,float(X[r['host'],2]),duration)
   if age==.236 and anchor_w is not None:need(abs(w-anchor_w)<1e-9,'actual exact original V6 summer growth weight')
   if age==.236 and anchor_w is None:need(w<=.018,'no later newly born actor enters original exact V6 anchor')
   if w>.018:
    pos=v*w@M.T+X[r['host']];need(np.isfinite(pos).all(),'actual refined donor world coordinates');active[str(age)]+=1
    states.append({'age':age,'actual_display_weight':w,'actual_source_host_m':X[r['host']].tolist(),'actual_world_vertex_sha256':dig(pos,'<f4'),'actual_world_aabb_m':[pos.min(0).tolist(),pos.max(0).tolist()],'visible_source':True})
   else:states.append({'age':age,'actual_display_weight':w,'visible_source':False})
  allrows.append({'source_id':i,'source_branch':r['branch'],'actual_source_host':r['host'],'source_birth':r['age'],'source_phase':r['phase'],'source_scale':r['scale'],'source_variant':r['variant'],'actual_source_refined_donor_sha256':dig(v),'actual_refined_donor_vertices':len(v),'actual_refined_donor_faces':facecount,'actual_stable_rest_matrix':M.tolist(),'actual_source_expansion_duration':duration,'actual_same_donor_all_source_ages':True,'source_origin':origin,'actual_source_states':states})
 need(active['0.236']==30,'actual exact V6 anchor roster maintained')
 out={'schema':'anuxeve.sweetgum.dec28.actual_v6_temporal_primary_source_anatomy','actual_previous_v6_source_sha256':COMBINED,'actual_transport_source_sha256':TRANS,'actual_0290_collar_rebound_source_sha256':REBOUND,'actual_later_direct_extension_source_sha256':NEW,'actual_prior_juvenile_source_phenology_sha256':JUV,'actual_geometry_keys':keys,'actual_source_primary_and_main_actor_count':len(roster),'actual_visible_primary_and_main_source_count_by_age':active,'actual_earlier_30_donor_clock_and_rest_unchanged':True,'actual_mature_donor_never_morphs_to_or_from_nursery':True,'actual_new_distal_main_nursery_retention_clock':'.30 to .50 (same actual source main trunk cohort)','actual_source_actor_rows':allrows,'actual_later_physical_source_contacts_held':True,'scope':'Real original V6 refined donor anatomy stable at birth, actual source main/direct first-order organ identities, existing original later born and distinct newly authored later real source sites. Source world coordinates at exact mother ages, no mature canopy omission fabricated, no later physical clearance or native acceptance.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),active,len(roster),flush=True)
if __name__=='__main__':main()
