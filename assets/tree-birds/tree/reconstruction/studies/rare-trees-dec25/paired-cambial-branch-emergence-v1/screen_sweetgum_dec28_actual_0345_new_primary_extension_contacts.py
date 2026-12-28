"""Actual .345 Sweetgum distinct new primary extension leaf source comparison. Eleven actual before-missing direct extension organ rows on real later-born branch material sites, exact refined V6 adult donor anatomy. All twelve main leaves already qualified senesce at full biological size. Compare new direct target fans against all actual wood and all83 source peers. Only complete target AABB overlapping peer is narrow tested.
V6 four explicit mixed wood triangulations retained in both states.
No unqualified .404/.460, no mature legacy or native acceptance.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
from screen_sweetgum_dec28_actual_complete_established_v4_v5_refined_donors import source_rows,source_donor,dig
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import geom,wood_contacts,peer_contacts
TEMP='53d1bfcb75b997ea4ae26b81337dade3218c06a738bb5b5d195847c83d92e6b1';RET='99391635fe7d1b726caec68b1e824703ca14de73215b19b5c3959a85c3821504'
COLL='3fa08ed52f78d6cdd9d664b98a0c1b44c73aa644922418a23d686de6cd9c6292'
AGE=.345
MAIN='3537953bd2bd08b508a2ba7b78213f0491978c89c30060dc449a1100cb043c82'
def smooth(t):t=float(np.clip(t,0,1));return t*t*(3-2*t)
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','later-key','donordir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh actual target source')
 def proof(n,h):p=D/n;need(sha(p)==h,'exact source '+n);return json.loads(p.read_bytes())
 mainproof=proof('Sweetgum-Dec28-Actual-0345-Main-Retirement-Fullsize-Source-Clearance.json',MAIN);need(not mainproof['actual_fullsize_target_held'],'actual prior full-sized main source target');temp=proof('Sweetgum-Dec28-Actual-V6-Temporal-Primary-Leaf-Anatomy-Source.json',TEMP);ret=proof('Sweetgum-Dec28-Actual-V6-Main-Cohort-Age-Retirement-Source.json',RET);cl=proof('Sweetgum-Dec28-Actual-V6-Transported-0290-0345-Collar-Contacts-Source.json',COLL)
 c345=next(q for q in cl['actual_older_key_rows']if q['age']==AGE);need(all(not r['actual_new_crossing_pairs']for r in c345['checks']) and sha(a.later_key)==c345['checks'][0].get('actual_corrected_sha256',temp['actual_geometry_keys'][str(AGE)]),'actual prior scoped .345 collar and exact source key')
 _,o,f,expected,manifest,donors,lamina,ex=source_rows(a.cold,a.key,a.donordir);V=np.fromfile(a.later_key,'<f4').reshape(-1,3);orig={r['index']:r for r,_,_ in expected};targets={r['source_id']:r for r in ret['actual_individual_source_rows']};need(len(targets)==12,'actual 12 source retirement actors')
 L,_=json.loads((a.cold/'geometry'/'Original-Organ-Rows.json').read_bytes());rows={r['index']:r for r in L}
 # Later source actor rows authored at actual .345 material sites.
 extfile=D/'Sweetgum-Dec28-Actual-0345-0404-0460-Primary-Extension-Development-Source.json';need(sha(extfile)=='55df649db3a3ff79b0866d6a491a19faec2584465f111e411164d8ffa2342df8','actual earlier authored later direct sites')
 ext=json.loads(extfile.read_bytes());rows.update({r['actual_source_actor']['index']:r['actual_source_actor']for r in ext['actual_proposed_source_actor_rows']})
 rows.update(orig);A={};states={};newtargets=set()
 # Actual nonprimary original legacy peers at their original summer
 # source pose; no old physical acceptance implied.
 for r in L:
  if r['age']>AGE or r['branch']==0 or 8<=r['branch']<=14:continue
  w=r['scale']*smooth((AGE-r['age'])/.071)*smooth((V[r['host'],2]-.055)/.120)
  if w>.018:
   v,ff,mm=lamina('sweetgum',r['variant'],False);A[r['index']]=(r,float(w),euler(r['tilt'],r['roll'],r['spin']),np.asarray(v,float),ff,mm)
 for q in temp['actual_source_actor_rows']:
  i=q['source_id'];st=next(r for r in q['actual_source_states']if r['age']==AGE)
  if not st['visible_source']:continue
  r=rows[i];M=np.asarray(q['actual_stable_rest_matrix'])
  if i in orig:v,ff,mm=source_donor(r,manifest,donors,lamina)
  else:
   d=donors[(False,r['variant'])];v=np.asarray(d['vertices'],float);ff=d['faces'];mm=d['roles']
  need(dig(v)==q['actual_source_refined_donor_sha256'],'actual exact refined material donor per source site');A[i]=(r,st['actual_display_weight'],M,v,ff,mm)
  if q['source_origin']=='new later real first-order source candidate':newtargets.add(i)
  if i in targets:
   q0=targets[i];st0=next(r for r in q0['actual_source_age_states']if r['age']==AGE);need(st0['source_age_state']=='age_senescing','actual source senescing at fixed physical size');states[i]=st0
 need(len(A)==82 and len(states)==12 and len(newtargets)==11,'actual all visible peers, 12 fullsize main rows and 11 new actual extension targets')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);need(len(ids)<40000,'unchanged actual local younger face cap');faces={i:f[o[i]:o[i+1]]for i in ids};over={r['actual_original_source_face_id']:r['actual_explicit_native_triangles']for r in ex['actual_exact_four_source_quad_overrides']}
 boxes={}
 for i,(r,w,M,v,ff,mm)in A.items():
  for mode in (0,1)if i in states else (0,):
   w0=states[i]['source_physical_size']if mode else w;P=np.asarray(v)*w0@M.T+V[r['host']];boxes[(i,mode)]=(P.min(0),P.max(0))
   if mode:need(dig(P,'<f4')==states[i]['actual_attached_world_sha256'],'actual source full-size retirement world geometry exact')
 def overlaps(a,b):return not(np.any(a[1]<b[0])or np.any(b[1]<a[0]))
 checks=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);keep=~np.isin(F,np.asarray(list(over),np.int32));S=np.concatenate((S[keep],np.asarray([t for q in over.values()for t in q],np.int32)));F=np.r_[F[keep],np.repeat(np.asarray(list(over),np.int32),2)];S,F,T=valid(V,S,F);lo0=T.min(1);hi0=T.max(1)
  bank={}
  def actor(i,mode):
   mode=mode if i in states else 0;k=(i,mode)
   if k not in bank:
    r,w,M,v,ff,mm=A[i];w0=states[i]['source_physical_size']if mode else w
    def lam(kind,var,nursery):return v,ff,mm
    bank[k]=geom(r,w0,V,M,lam,diag)
   return bank[k]
  by=[]
  for mode in (1,):
   wood={};peers={};done=set();actual_narrow=0
   for i in sorted(newtargets):
    x=actor(i,mode);l,h=boxes[(i,0)];mask=np.all((lo0<=h+1e-9)&(hi0>=l-1e-9),axis=1);hh,e=wood_contacts(x,T[mask],F[mask],faces)if mask.any()else(set(),0)
    if hh:wood[i]=sorted(hh)
    for k in A:
     if k==i:continue
     pair=tuple(sorted((i,k)))
     if pair in done:continue
     done.add(pair);km=mode if k in states else 0
     if not overlaps(boxes[(i,0)],boxes[(k,km)]):continue
     actual_narrow+=1;pp=peer_contacts(x,actor(k,mode))
     if pp:peers[str(pair)]=sorted(pp)
   by.append({'mode':'actual_qualified_top_leaf_fullsize_and_new_extension_target','actual_wood_held':wood,'actual_peer_held':peers,'actual_target_peer_comparisons':len(done),'actual_nonseparated_peer_narrow_checks':actual_narrow})
  checks.append({'diag':diag,'actual_modes':by})
 held=any(c['actual_modes'][0]['actual_wood_held']or c['actual_modes'][0]['actual_peer_held']for c in checks)
 out={'schema':'anuxeve.sweetgum.dec28.actual_0345_new_extension_source_target_contacts','actual_retirement_source_sha256':RET,'actual_prior_temporal_source_sha256':TEMP,'actual_later_geometry_sha256':sha(a.later_key),'actual_visible_actor_count':len(A),'actual_target_actor_count':len(newtargets),'actual_fullsize_main_source_proof_sha256':MAIN,'actual_new_source_actor_ids':sorted(newtargets),'actual_source_checks':checks,'actual_new_extension_targets_held':held,'scope':'Actual .345 exact source 11 new real extension target actors against all active mixed explicit V6 wood and all82 source-visible peer actors, including 12 previously qualified full-size main leaves, both triangulations. Non-target legacy peers remain unqualified, later ages, physical flight/native/optical acceptance not claimed.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,[(x['diag'],[(len(q['actual_wood_held']),len(q['actual_peer_held']))for q in x['actual_modes']])for x in checks],flush=True)
if __name__=='__main__':main()
