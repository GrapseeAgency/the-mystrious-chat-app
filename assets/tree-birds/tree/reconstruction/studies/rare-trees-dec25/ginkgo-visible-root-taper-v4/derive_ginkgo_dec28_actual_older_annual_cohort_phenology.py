"""Older Ginkgo annual phenology from exact original actor IDs/clocks and verified cold source geometry keys. Distinguish true short-shoot fans, late extension single fans, and original juvenile nursery foliage. Retain source old age growth
envelopes; no new anatomy or fabricated prior litter. Actual adult years
1/2 lie on original constant-age-1 authored segment, so freeze actual
release size by (source leaf ID, cohort year). Older growing cohorts use
a required release snapshot, not today's actor size as prior history.
Source only; no native animation or old master recovery."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
PRESET='5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74'
AXIL='d1c1560a003b7134978929575fb54bb4cbf6a90aa028e8461ee76205b5f149d2'
AGES=(.345,.460,.691,1.)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def digest(a,dtype):
 return hashlib.sha256(np.ascontiguousarray(a,dtype=dtype).tobytes()).hexdigest()
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
def source_release_snapshot(ids,weights,year):
 """Explicit cohort release history; do not synthesize earlier individuals
 from a later growing canopy. Rows carry exact stable source leaf IDs."""
 ids=np.asarray(ids,dtype=np.int32);w=np.asarray(weights,dtype=np.float64);need(ids.ndim==w.ndim==1 and len(ids)==len(w) and len(np.unique(ids))==len(ids),'actual unique prior source actors');need(np.all(w>=0),'nonnegative source release scale')
 keep=w>0;return ids[keep],w[keep],np.full(int(keep.sum()),int(year),np.int32)
def carryover(ids,year,elapsed_annual_clock,snapshot):
 """Return frozen prior release scales + opacity, explicit missing history.
 Same stable anatomical source site in a new annual cohort gets a distinct
 year-tag; no duplicate representation of the same cohort. Growing old
 source release sizes must be supplied, never inferred from present age."""
 if snapshot is None:return {'held_missing_release_history':True,'actual_prior_litter_actor_count':0}
 old,w,generation=snapshot;need(np.all(generation==year-1),'actual prior annual cohort identity')
 op=1.-float(smooth(elapsed_annual_clock,.135,.32))
 need(np.all(np.isin(old,ids)),'actual prior source actor IDs still retained')
 return {'held_missing_release_history':False,'actual_prior_litter_actor_count':len(old)if op>0 else 0,'actual_prior_leaf_size_sha256':digest(w,'<f8'),'actual_prior_leaf_ids_sha256':digest(old,'<i4'),'actual_prior_cohort_year':int(year-1),'actual_prior_opacity':op}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cache;mf=g/'Reconstructed-Cambial-Source-Cache.json';axil=D/'Ginkgo-Dec28-Actual-Young236-Real-Axillary-Fan-Nodes-Source-v2.json'
 need(not a.out.exists() and sha(mf)==BASE and sha(axil)==AXIL,'exact real restored geometry and earlier distinct juvenile source')
 j=json.loads(mf.read_bytes());pp=D.parent/'autumn-gold-ginkgo-v51-cambial-crown'/'botanical_presets.py';need(sha(pp)==PRESET,'exact original authored Ginkgo biological clocks')
 sys.path.insert(0,str(pp.parent));from botanical_presets import SPEC,AGE_KEYS,YEAR_KEYS
 c=SPEC['ginkgo'];q=g/'Original-Organ-Rows.json';mp=g/'Source-Geometry-Metadata.json';need(sha(q)==j['members'][q.name]['sha256'] and sha(mp)==j['members'][mp.name]['sha256'],'exact source original organ rows and topology');L,R=json.loads(q.read_bytes());L=sorted(L,key=lambda r:r['index']);md=json.loads(mp.read_bytes())
 ids=np.asarray([r['index']for r in L],np.int32);host=np.asarray([r['host']for r in L],np.int32);birth=np.asarray([r['age']for r in L],float);phase=np.asarray([r['phase']for r in L],float);scale=np.asarray([r['scale']for r in L],float);variant=np.asarray([r['variant']for r in L],np.int32);nur=np.asarray([r['spur']==-1 for r in L],bool)
 need(len(ids)==len(set(ids))==82374 and int(nur.sum())==10,'actual original leaf source actor identity')
 order=np.asarray([md['axes'][r['branch']]['order']for r in L],np.int32);spur=np.asarray([r['spur']for r in L],np.int32);need(all(r['kind']=='pollen'for r in R) and len(R)==754,'actual Autumn Gold male reproductive source; no fruit claim')
 bud=c['flush']+phase*c['flush_spread'];drop=c['fall_base']+phase*c['fall_spread'];dt=c['fall_time']*(.76+.24*phase);land=drop+dt;dry=land+.056;col0=c['autumn_start']+.013*variant+.013*(phase-.5);col1=col0+c['colour_span']
 need(np.all(col1<drop)and np.all(land<1.)and np.all(dry<1.135),'actual adult source autumn colour before release and real winter litter')
 # Independent original authored timeline clock knots. Actual Blender
 # curve evaluation in a native stock isn't claimed here. Adult constant
 # age segment begins before the actual year-1 and year-2 releases.
 af=np.asarray([k[0]for k in AGE_KEYS],float);aa=np.asarray([k[1]for k in AGE_KEYS],float);yf=np.asarray([k[0]for k in YEAR_KEYS],float);yy=np.asarray([k[1]for k in YEAR_KEYS],float)
 need(np.all(np.diff(aa)>=0)and np.all(np.diff(yy)>0)and aa[-2]==aa[-1]==1.,'actual authored monotonic source age and seasonal clock key values')
 def source_bracket(absolute_year):
  i=np.searchsorted(yy,absolute_year,side='right')-1;need(0<=i<len(yy)-1,'actual source clock bracket')
  f0,f1=yf[i],yf[i+1];lo=aa[np.searchsorted(af,f0,side='right')-1];hi=aa[min(len(aa)-1,np.searchsorted(af,f1,side='left'))];return [int(f0),int(f1)],[float(lo),float(hi)]
 br0min=source_bracket(float(drop.min()));br0max=source_bracket(float(drop.max()))
 br1min=source_bracket(float(1.+drop.min()));br1max=source_bracket(float(1.+drop.max()));br2min=source_bracket(float(2.+drop.min()));br2max=source_bracket(float(2.+drop.max()))
 need(all(x[1]==[1.,1.]for x in (br1min,br1max,br2min,br2max)),'actual source older adult year1/2 releases on intended constant age1 segment')
 sampled=[];weights={};early_primary=[r for r in L if md['axes'][r['branch']]['order']==1]
 # Exact source clock and age key roster; original mature expansion duration
 # remains .071. Nursery now obeys its true source birth, fully irrelevant
 # at these older age snapshots (all ten born much earlier).
 for age in AGES:
  tag={.345:'0p345',.460:'0p460',.691:'0p691',1.:'1p000'}[age];path=g/f'Wood-Age-{tag}.f32le';rec=j['members'][path.name];need(sha(path)==rec['sha256'],'actual original exact geometry key');V=np.fromfile(path,'<f4').reshape(-1,3);z=V[host,2].astype(float)
  normally=scale*smooth(age,birth,birth+.071)*smooth(z,.055,.175)
  oldnur=scale*(1.-smooth(age,.30,.50));old=np.where(nur,oldnur,normally)
  new=np.where(nur,oldnur*smooth(age,birth,birth+.071),normally);need(np.array_equal(old,new),'actual older original growth envelope unchanged')
  active=new>0;published=new>.018;weights[age]=new
  row={'age':age,'actual_wood_key_sha256':rec['sha256'],'actual_original_actor_count':len(ids),'actual_original_source_birth_by_age':int((birth<=age).sum()),'actual_positive_source_scale_count':int(active.sum()),'actual_old_visible_threshold_source_count':int(published.sum()),'actual_early_nursery_visible_source_count':int((published&nur).sum()),'actual_source_actor_ids_sha256':digest(ids[active],'<i4'),'actual_source_actor_host_ids_sha256':digest(host[active],'<i4'),'actual_source_scale_sha256':digest(new[active],'<f8'),'actual_source_per_actor_release_clock_sha256':digest(drop[active],'<f8'),'actual_source_variant_counts':{str(i):int((active&(variant==i)).sum())for i in range(4)},'actual_older_birth_and_geometry_preserved':True}
  # This is a deliberately conditional diagnosis, not a claim about
  # evaluated native time. Current positive actor born after max age
  # bracket of the previous first autumn cannot have prior litter if
  # older current age falls in early next spring.
  bound=br0max[1][1];late=active&(birth>bound);latevis=published&(birth>bound)
  row['conditional_prior_year0_litter_never_born_at_release_count']=int(late.sum());row['conditional_prior_year0_old_visible_ghost_count']=int(latevis.sum());row['conditional_prior_year0_ghost_actor_ids_sha256']=digest(ids[latevis],'<i4')
  row['actual_anatomical_visible_actor_counts_by_order']={str(i):int((published&(order==i)).sum())for i in range(7)}
  row['actual_preformed_spur_cluster_fan_count']=int((published&(spur>0)).sum())
  row['actual_extension_single_fan_count']=int((published&(spur==0)).sum())
  row['actual_late_extension_deeper_variant3_count']=int((published&(spur==0)&(variant==3)).sum())
  row['actual_primary_born_axis_ids_without_direct_source_leaf_rows']=[i for i,b in enumerate(md['axes'])if b['order']==1 and b['start']<age and not any(r['branch']==i for r in early_primary)]
  sampled.append(row)
 # Exact age1 canopy uses actual original source full leaf donor weights;
 # adult year1/2 release identities and size remain independent.
 adult=weights[1.];adult_active=adult>0;prior1=source_release_snapshot(ids,adult,1);prior2=source_release_snapshot(ids,adult,2)
 need(np.array_equal(prior1[0],prior2[0])and np.array_equal(prior1[1],prior2[1])and not np.array_equal(prior1[2],prior2[2]),'actual same stable leaf site, separate annual cohort identities')
 snapshots=[]
 for year,prior in ((2,prior1),(3,prior2)):
  for current_p in (.05,.133,.221,.29,.32,.333,.5):
   old0=carryover(ids,year,current_p,prior);current=adult*smooth(current_p,bud,bud+.068);count=int((current>0).sum())
   if current_p<bud.min():need(count==0,'actual no new annual cohort before its own bud clock')
   if current_p>=.32:need(old0['actual_prior_litter_actor_count']==0,'original prior litter decomposition completed')
   snapshots.append({'actual_current_cohort_year':year,'relative_annual_clock':current_p,**old0,'actual_current_new_leaf_count':count,'actual_current_new_leaf_scale_sha256':digest(current[current>0],'<f8'),'actual_current_new_leaf_ids_sha256':digest(ids[current>0],'<i4'),'absolute_cohort_site_identity_distinct':True})
 need(carryover(ids,1,.29,None)['held_missing_release_history'],'growing previous-year source history missing: do not fabricate litter')
 audit={'actual_adult_actor_count':int(adult_active.sum()),'actual_source_roster_size':len(ids),'actual_distinct_annual_release_cohorts':2,'actual_equal_adult_leaf_size_sha256':digest(prior1[1],'<f8'),'actual_adult_cohort1_id_pair_sha256':digest(np.column_stack((prior1[0],prior1[2])),'<i4'),'actual_adult_cohort2_id_pair_sha256':digest(np.column_stack((prior2[0],prior2[2])),'<i4'),'actual_older_missing_release_history_holds':True,'actual_older_current_weight_not_used_for_prior_litter':True,'actual_source_age_phase_geometry_keys_verified':len(sampled),'actual_year_wrap_cohort_snapshot_checks':len(snapshots)}
 out={'schema':'anuxeve.ginkgo.dec28.actual_older_source_age_annual_cohort_phenology','actual_original_cache_manifest_sha256':BASE,'actual_prior_distinct_juvenile_axillary_source_sha256':AXIL,'actual_original_source_organ_rows_sha256':sha(q),'actual_original_species_clocks_sha256':sha(pp),'actual_original_author_age_keys':list(AGE_KEYS),'actual_original_author_year_keys':list(YEAR_KEYS),'actual_annual_release_bracket_bounds':{'year0_earliest':br0min,'year0_latest':br0max,'year1_earliest':br1min,'year1_latest':br1max,'year2_earliest':br2min,'year2_latest':br2max},'actual_older_source_rows':sampled,'actual_adult_carryover_source_rows':snapshots,'actual_audit':audit,'scope':'Actual exact original older cold mother age snapshots and original leaf source actors; juvenile V4 added actors are intentionally not propagated into older native geometry without continuous source clearance. True original short-shoot and late-extension counts distinguished, original older age weights preserved. Adult years1/2 on intended constant age1 authored key interval preserve captured release scale and separate annual site identities; growing prior release age/geometry remains explicitly held until actual native timeline evaluation or approved authored source trajectory. Conditional ghost counts not actual native observations. No native, flight/wood contact, full color/optical/lifecycle acceptance.'}
 with a.out.open('x')as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),[(r['age'],r['actual_positive_source_scale_count'],r['actual_old_visible_threshold_source_count'],r['conditional_prior_year0_old_visible_ghost_count'])for r in sampled],audit,flush=True)
if __name__=='__main__':main()
