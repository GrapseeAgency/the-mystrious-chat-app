"""Separate exact larger .345 Ginkgo source composition: qualified 14 same-cohort full-size senescing leaf donors on immutable original 99-actor source. No native."""
import argparse,json
from pathlib import Path
import numpy as np
from compose_ginkgo_dec28_actual_0345_larger_native_source import compose,manifest,exact,need,sha,dig,KEY,STOCK
D=Path(__file__).resolve().parent
BASE='279de7185bea3748117a7a25cb40fc5c18e71809e1357ac0e43ad5bd7c414a70';RET='3f7d1740869053cc329fed38a2fb27183c1c29ce7f0937804ae8483cb9691731';CLEAR='7ffd0e81c80ca681cc73532d97479dc090c2f76835e0d0e5638eedf7087de2ff'
def source(cache,key,bark):
 x=compose(cache,key,bark);old=manifest(*x);need(old==exact(D/'Ginkgo-Dec28-Actual-0345-Larger-Native-Source-Composition.json',BASE),'actual original 99-actor source exact')
 V,off,flat,roles,bfields,bm,grass,leaves=x;ret=exact(D/'Ginkgo-Dec28-Actual-Main-Cohort-Age-Retirement-Source.json',RET);cl=exact(D/'Ginkgo-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json',CLEAR)
 need(cl['actual_prior_native_ready_source_sha256']==BASE and cl['actual_age_retirement_source_sha256']==RET and cl['actual_geometry_sha256']==KEY and not cl['actual_fullsize_held'],'actual full-size target 14 source clearance')
 rows={r['source_id']:r for r in ret['actual_individual_source_rows']};need(set(rows)==set(cl['actual_target_ids']),'same exact target source sites')
 new=[];color={}
 for r,w,M,v,ff,rm,qualified in leaves:
  i=r['index']
  if i in rows:
   rr=rows[i];st=next(q for q in rr['actual_age_source_samples']if q['age']==.345);need(st['source_state']=='age_senescing' and qualified and r['host']==rr['source_host']and r['age']==rr['source_birth']and r['phase']==rr['source_phase']and dig(v,'<f8')==rr['actual_original_donor_sha256']and np.array_equal(M,np.asarray(rr['actual_original_stable_rest'])),'same source body, phase, clock, seat and rest')
   w=st['source_same_full_physical_size'];need(dig(v*w@M.T+V[r['host']])==st['actual_attached_world_sha256'],'actual exact full-size source candidate world bytes');color[i]=st['source_pigment_linear_by_role']
  new.append((r,w,M,v,ff,rm,qualified))
 need(len(new)==99 and len(color)==14,'actual source roster with 14 same full-size source bodies');j=manifest(V,off,flat,roles,bfields,bm,grass,new)
 for n,o in zip(j['actual_leaf_actor_rows'],old['actual_leaf_actor_rows'],strict=True):
  i=n['source_id'];need(i==o['source_id'],'same ordered actor source IDs')
  if i in color:
   keys={'actual_display','actual_source_world_sha256','actual_world_exact_float32_bounds_m'};need(all(n[k]==o[k] for k in n if k not in keys),'exact other same-body attributes');n['actual_fullsize_retirement_pigment_linear_by_role']=color[i]
  else:need(n==o,'all other 85 source actors exactly unchanged')
 need(all(j[k]==old[k]for k in j if k!='actual_leaf_actor_rows'),'all other stage source data exactly unchanged')
 j['schema']='anuxeve.ginkgo.dec28.actual_0345_larger_retirement_native_source_composition';j['actual_previous_native_ready_source_sha256']=BASE;j['actual_same_fullsize_retirement_source_sha256']=RET;j['actual_14_source_physical_clearance_sha256']=CLEAR;j['actual_fullsize_retirement_target_count']=14;j['scope']='Actual .345 larger Ginkgo source; 14 same full-sized senescing source fans, current exact 99 source-visible fan roster, 43 original scoped target clearance (14 separately rechecked) and 56 remaining peers not globally certified. Old .345 source composition remains exact. No native, flight or full lifecycle claim.'
 return (V,off,flat,roles,bfields,bm,grass,new),j,color

def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','bark','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh distinct composition');_,j,_=source(a.cache,a.key,a.bark);a.out.open('x').write(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),j['actual_fullsize_retirement_target_count'],flush=True)
if __name__=='__main__':main()
