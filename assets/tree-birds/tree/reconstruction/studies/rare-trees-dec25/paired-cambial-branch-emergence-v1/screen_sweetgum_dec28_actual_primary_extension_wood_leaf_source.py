"""Changed-only primary architecture physical source screen after actual
V3 optics. All 30 existing qualified source leaves, exact source donor
including two measured narrow distal petiole feet, actual moved hosts.
Both source diagonals; no native/continuous growth claim."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs,leaf_actors,PROOF,BASE,STAGE,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import geom,wood_contacts,peer_contacts
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
OLD='b73f9eb09d3421bd87ed56ba8b375ce5a9cd1bcac8e9b6f77d9accebaba3ffe7'
NEW='b83000f478513076fe8dab42ecc8b40d9eeadff106cd5b7028583bff0ecca4f4'
EXT='5b6d9baeb67b3bc70b765c7eedd1e8d143cbe261accbdce916d4a51d5d08fcaa'
P9='85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9';P14='44b72917714509027f0d87bea425b109d86295c2593b0664ad3c281b3e1b337c';LAST='6d4af0cc6a6e3d442d45f336c5c3ec1c9382dfa136d71f22328062ba7fd1611e';DISTAL='7beeac1148b2d968fcea46dac49006f12f19465e185033f5dcf85f538613e30d'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';s=a.cold/'stage';D=Path(__file__).resolve().parent
 pins=[(D/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json',PROOF),(D/'Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json',P9),(D/'Sweetgum-Dec28-Remaining14-Actual-Radial-Rest-All28-Physical-Source-Candidate.json',P14),(D/'Sweetgum-Dec28-Residual50102-Actual-Petiole-Roll-Source-Candidate.json',LAST),(D/'Sweetgum-Dec28-Actual-Distal-Petiole-Foot-Source-Candidate.json',DISTAL),(D/'Sweetgum-Dec28-Actual-Juvenile-Primary-Shoot-Extension-Source-Candidate.json',EXT)]
 need(not a.out.exists() and sha(a.old)==OLD and sha(a.new)==NEW and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(s/'source-stage-manifest.json')==STAGE and all(sha(p)==h for p,h in pins),'exact V3 source anatomy, optical correction and previous qualified leaf states')
 crown,p9,p14,last,distal,ext=[json.loads(x.read_bytes())for x,h in pins];need(last['actual_final_all28_source_static_clearance_qualified'] and not distal['held_axes'] and distal['full_source_actor_count_if_qualified']==30,'actual source elder 30 qualification')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((s/'source-stage-manifest.json').read_bytes())
 def read(n,t=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'exact source geometry');return np.fromfile(p,dtype=t) if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(s/n)==ss['files'][n]['sha256'],'actual exact original Sweetgum source fan/clock')
 sys.path.insert(0,str(s));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(a.old,dtype='<f4').reshape(-1,3);W=np.fromfile(a.new,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');weights={r['id']:r['candidate_actual_weight']for r in crown['existing_leaf_only_expansion_rows']};records={r['actor']:r for r in p9['actual_rows']+p14['actual_rows']};records[50102]={**records[50102],'new_rest_matrix':last['actual_selected']['matrix']}
 rowmap={r['index']:r for r in L};delta=np.any(V!=W,axis=1);affected=np.maximum.reduceat(delta[f],o[:-1]);need(delta.sum()==ext['actual_changed_source_vertices'],'exact source moved coordinate count')
 oldlo=np.minimum.reduceat(V[f],o[:-1],axis=0);oldhi=np.maximum.reduceat(V[f],o[:-1],axis=0);newlo=np.minimum.reduceat(W[f],o[:-1],axis=0);newhi=np.maximum.reduceat(W[f],o[:-1],axis=0);active=(np.sum(oldhi-oldlo>1e-9,axis=1)>=2)|(np.sum(newhi-newlo>1e-9,axis=1)>=2);ids=np.flatnonzero(active);faces={i:f[o[i]:o[i+1]]for i in ids}
 def wood_pairs(S,F,T,aff):
  active=np.flatnonzero(aff[F]);P=broad(T[active],T,idx(T));a,b=active[P[:,0]],P[:,1];keep=(a!=b)&(F[a]!=F[b])&~np.any(S[a,:,None]==S[b,None,:],axis=(1,2));p=np.unique(np.sort(np.column_stack((a[keep],b[keep])),axis=1),axis=0);h,_=hit_pairs(T,T,p,faceA=F,faceB=F);return {tuple(sorted(x))for x in h}
 rows=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S0,F0,T0=valid(V,S,F);S1,F1,T1=valid(W,S,F)
  oldwood=wood_pairs(S0,F0,T0,affected);newwood=wood_pairs(S1,F1,T1,affected)
  actors=leaf_actors(W,L,weights,SPEC['sweetgum'],lamina,diag)
  for id,r in records.items():
   row=rowmap[id];need(row['host']==r['source_host'] and row['age']==r['birth_age']and row['phase']==r['phase']and row['scale']==r['source_scale'],'actual original clock/source identity');actors[id]=geom(row,actors[id]['weight'],W,np.asarray(r['new_rest_matrix']),lamina,diag)
  for r in distal['source_candidate_rows']:
   row=r['actual_source_new_actor'];indices=np.asarray(r['actual_source_foot_vertices'],np.int32);scale=r['actual_source_foot_scale']
   def dlam(kind,i,nur):
    v,f,m=lamina(kind,i,nur);v=np.asarray(v,float);v[indices[:,None],[0,2]]*=scale;return v.tolist(),f,m
   need(np.array_equal(V[row['host']],W[row['host']]),'actual prior distal source seat unchanged by lateral extension');actors[row['index']]=geom(row,row['scale'],W,np.asarray(r['actual_candidate_matrix']),dlam,diag)
  need(len(actors)==30,'actual all 30 prior V3 source actors present')
  hwood={};hpeer={};e0=0
  for id,x in actors.items():
   t=x['t'];l=t.min((0,1));u=t.max((0,1));mask=np.all((T1.min(1)<=u+1e-9)&(T1.max(1)>=l-1e-9),axis=1)
   h,e=wood_contacts(x,T1[mask],F1[mask],faces) if np.any(mask)else(set(),0);e0+=e
   if h:hwood[id]=sorted(h)
  ii=sorted(actors)
  for i,id in enumerate(ii):
   for other in ii[i+1:]:
    h=peer_contacts(actors[id],actors[other])
    if h:hpeer[f'{id}:{other}']=sorted(h)
  rows.append({'diag':diag,'actual_active_native_source_wood_triangles':len(T1),'actual_changed_active_wood_triangles':int(affected[F1].sum()),'actual_old_changed_local_wood_face_pairs':sorted(oldwood),'actual_new_changed_local_wood_face_pairs':sorted(newwood),'actual_new_wood_face_pairs':sorted(newwood-oldwood),'actual_all30_leaf_actor_ids':ii,'actual_held_leaf_wood_actors':hwood,'actual_held_leaf_peer_pairs':hpeer,'intentional_2mm_proximal_contact_pairs':e0})
  print(diag,'wood',len(oldwood),len(newwood),'leafwood',len(hwood),'peers',len(hpeer),flush=True)
 held=any(r['actual_new_wood_face_pairs']or r['actual_held_leaf_wood_actors']or r['actual_held_leaf_peer_pairs']for r in rows)
 proof={'schema':'anuxeve.sweetgum.dec28.actual_primary_extension_wood_leaf_static_source_clearance','actual_old_source_key_sha256':OLD,'actual_new_source_key_sha256':NEW,'actual_geometry_candidate_sha256':EXT,'rows':rows,'held':held,'scope':'Actual changed-only upper wood and all30 existing qualified source leaf actor contacts, both source diagonals. Original root/leader geometry untouched, clock/source hosts translocated physically with same axes. Strict transverse only, no native/wind/continuous/optic.'}
 with a.out.open('x')as fp:json.dump(proof,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
