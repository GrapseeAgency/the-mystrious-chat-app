"""Distinct V6 .345 static source composition: same exact previous 99 actor roster and previous 43 scoped target IDs only. Ten original nursery rebinds to true persistent material; actor4 physically minimized local rest. All 89 peer IDs/clock/rest/donor unchanged; new geometry can change their world pose. New actual local AABB contacts for previous 43 scoped targets (not full all-stage screen)."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(P),str(S)]
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import wood_contacts,peer_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from botanical_geometry import lamina
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact prior source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh V6 .345 fan source')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v6=pin(D/'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json','35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac')
 old=pin(D/'Ginkgo-Dec28-Actual-0345-Larger-Retirement-Native-Source-Composition.json','963fbdee4934af14005994cd2ab087176488142b2a761ca2b4da80af8645f234');loc=pin(D/'Ginkgo-Dec28-Actual-V6-Nursery-Local-Material-Support.json','60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712');fan4=pin(D/'Ginkgo-Dec28-Actual-V6-Nursery-Fan4-Radial-Material-Rest.json','056193c3fbb2ca924dd787bea23363118720f37bb187dc27817bd882e3e7e0a2');foot=pin(D/'Ginkgo-Dec28-Actual-Fan59662-Growth-Bound-Foot-Source.json','9a5d4645dd3bfc9dea4fc4392ceb1e53026ea4bd1c9d40959e437537f4ff96e2')
 need(not fan4['actual_still_held'] and all(x['source_id']==4 for x in loc['actual_local_nursery_held']),'actual qualified local persistent nursery')
 age=.345;r6=next(r for r in v6['actual_source_mother_rows']if r['age']==age);need(not r6['actual_new_degenerate_triangle_count'] and not r6['actual_relative_reversed_triangle_count'],'actual current stage zero relative normal/area holds, other-age V6 holds preserved')
 p0=W/'ginkgo-dec28-actual-leader-material-internode-development-v6/Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-0p345.f32le';p1=W/'ginkgo-dec28-continuous-young-correction-transport/Ginkgo-Dec28-Actual-Transport-Age-0p345.f32le';need(sha(p0)==r6['actual_candidate_geometry_sha256']and sha(p1)==r6['actual_old_source_sha256'],'actual exact old and new stage source geometry');V=np.fromfile(p0,'<f4').reshape(-1,3);V0=np.fromfile(p1,'<f4').reshape(-1,3)
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual source topology');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py',):need(sha(S/n)==j['original_stock_source_sha256'][n],'actual original donor')
 off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');roles=read('Face-Material-Roles.i32le','<i4')
 rmap={r['source_id']:r for r in v6['actual_source_original_nursery_lineage_remap']};src={r['source_id']:r for r in old['actual_leaf_actor_rows']};need(len(src)==99 and sum(r['actual_scoped_physical_target']for r in src.values())==43,'actual old exact scoped roster')
 now=next(r for r in loc['actual_source_epochs']if r['age']==age);nurse={r['source_id']:r for r in now['actual_local_source_checks']if r['diagonal']==0};f4=next(r for r in fan4['actual_selected_candidate']['actual_checks']if r['age']==age and r['diag']==0)
 data={};bound=[];donors={i:lamina('ginkgo',i)for i in range(4)}
 for i,r in src.items():
  n=dict(r);h=r['source_host'];w=float(r['actual_display']);M=np.asarray(r['actual_source_rest']);var=r['source_variant'];v,ff,rm=donors[var];v=np.asarray(v,float).copy()
  if i==59662:v[[265,266,267,268,269]]=np.asarray(next(q for q in foot['actual_three_mother_rows']if q['age']==age)['actual_foot_local_rows'])
  need(dig(v,'<f8')==r['actual_source_donor_sha256']and dig(v*w@M.T+V0[h])==r['actual_source_world_sha256'],'exact prior source body and world for '+str(i))
  if i in rmap:
   q=nurse[i];need(q['actual_display_weight']if 'actual_display_weight'in q else q['actual_attached_weight']==w,'actual same source leaf size');h=q['actual_source_host'];M=np.asarray(q['actual_rest_matrix'])
   if i==4:need(f4['actual_same_host']==h and f4['actual_same_size']==w,'actual exact local-only fan4 physical correction identity');M=np.asarray(f4['actual_source_material_rest'])
   need(h==rmap[i]['new_material_host']and abs(np.linalg.det(M)-1)<1e-8,'actual remapped material point and proper rest')
  X=v*w@M.T+V[h];p=np.asarray(X,'<f4');n.update(actual_previous_source_world_sha256=r['actual_source_world_sha256'],actual_source_world_sha256=dig(X),actual_world_exact_float32_bounds_m=[p.min(0).tolist(),p.max(0).tolist()],actual_source_rest=M.tolist(),source_host=h,actual_previous_source_host=r['source_host'],actual_v6_persistent_nursery_target=i in rmap)
  if i in rmap:need(n['actual_source_world_sha256']==(f4['actual_new_world_sha256'] if i==4 else nurse[i]['actual_world_sha256']),'exact already scoped local body world')
  else:need(all(n[k]==r[k]for k in ('source_id','source_host','source_birth','source_branch','source_variant','source_phase','source_scale','source_spur','actual_display','actual_source_rest','actual_source_donor_sha256')),'all 89 non-target controls unchanged')
  data[i]=(n,X,ff,rm);bound.append(n)
 # Whole original face index bounds are used only to select possible intersecting source faces for each scoped target. No global existing wood self/peer acceptance.
 lo=np.minimum.reduceat(V[flat],off[:-1],axis=0);hi=np.maximum.reduceat(V[flat],off[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 targets=[i for i,r in src.items()if r['actual_scoped_physical_target']];reports=[]
 for diag in (0,1):
  A={}
  for i,(n,X,ff,rm) in data.items():
   ss,f0=triangulate(ff,range(len(ff)),diag);ss,f0,T=valid(X,ss,f0);A[i]={'t':T,'f':f0,'role':np.asarray(rm)[f0],'host':n['source_host'],'seat':V[n['source_host']].astype(float),'bounds':[X.min(0),X.max(0)],'row':n}
  for i in targets:
   x=A[i];l,u=x['bounds'];ids=np.flatnonzero(active&np.all((lo<=u+1e-9)&(hi>=l-1e-9),axis=1));need(len(ids)<=40000,'actual local target AABB candidate face cap');wf={int(k):flat[off[k]:off[k+1]].tolist()for k in ids};ss,ff=triangulate(list(wf.values()),list(wf),diag);ss,ff,T=valid(V,ss,ff);bad,e=wood_contacts(x,T,ff,wf) if len(T)else(set(),0)
   pe={k:sorted(peer_contacts(x,y))for k,y in A.items()if k!=i and not(np.any(x['bounds'][1]<y['bounds'][0])or np.any(y['bounds'][1]<x['bounds'][0]))};pe={k:v for k,v in pe.items()if v}
   reports.append({'diag':diag,'source_id':i,'actual_local_candidate_source_face_count':len(ids),'actual_local_candidate_source_triangle_count':len(T),'actual_held_wood_pairs':sorted(bad),'actual_held_peer_pairs':pe,'actual_intentional_material_seat_pairs':e})
 held=[r for r in reports if r['actual_held_wood_pairs']or r['actual_held_peer_pairs']]
 z={'schema':'anuxeve.ginkgo.dec28.actual_v6_0345_retirement_fan_source','actual_previous_99_source_sha256':'963fbdee4934af14005994cd2ab087176488142b2a761ca2b4da80af8645f234','actual_v6_candidate_geometry_sha256':sha(p0),'actual_original_source_topology_sha256s':{'offset':dig(off,'<i4'),'flat':dig(flat,'<i4'),'roles':dig(roles,'<i4')},'actual_v6_nursery_local_source_sha256':'60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712','actual_v6_single_fan4_local_rest_sha256':'056193c3fbb2ca924dd787bea23363118720f37bb187dc27817bd882e3e7e0a2','actual_exact_source_visible_count':len(bound),'actual_same_scope_target_count':len(targets),'actual_source_other_56_peers_not_globally_certified':56,'actual_source_leaf_rows':bound,'actual_source_scoped_physical_rows':reports,'actual_scoped_held':held,'scope':'Distinct actual V6 .345 stage, not rerun previous multi-age held source. Same99 original source identities, prior43 target source checks using exact current local AABB source candidates and all99 source peers; ten remapped nursery seats, single actual local fan4 rest correction. Global wood/contact, later dormant holds, unqualified other56 peer, continuous/nativity/visual claims excluded.'};a.out.open('x').write(json.dumps(z,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(held),[(r['diag'],r['source_id'],len(r['actual_held_wood_pairs']),len(r['actual_held_peer_pairs']))for r in held],flush=True)
if __name__=='__main__':main()
