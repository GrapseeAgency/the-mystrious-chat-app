"""Targeted actual source radial rest correction after held expanded crown.
Only 14 remaining old baseline wood-contact actors, retaining the nine qualified earlier radial actors exactly.
Existing birth, phase, scale, physical source seat and donor remain exact.
Rigid rotations are measured from actual opposed ring pairs, not camera.
Both source diagonals targeted strict cross checks; no native/continuous claim."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs,leaf_actors,euler,KEY,NEW,PROOF,BASE,STAGE
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
HELD='6a848dcb606e6fb88baf3b703297f6069144a9a727982e0f93537e8d7d34207f'
TARGET=(0,1,2,3,4,5,6,7,8,9,50102,50103,50109,50114)
PRIOR_TARGET=(50104,50105,50106,50107,50110,50111,50112,50113,50115)
PRIOR="85ab5df83aa144f3a4add505dceb036b0a4ff847887e0d9ef9bb8f2ac64f81f9"
def unit(x):
 n=np.linalg.norm(x);need(n>1e-12,'measured nondegenerate radial direction');return x/n
def angle(a,b):
 return math.degrees(math.acos(np.clip((np.trace(a@b.T)-1)*.5,-1.,1.)))
def rotate_between(a,b):
 a=unit(a);b=unit(b);c=np.cross(a,b);s=np.linalg.norm(c);d=float(np.dot(a,b))
 if s<1e-10:
  if d>0:return np.eye(3)
  v=unit(np.cross(a,np.array([1.,0.,0.]) if abs(a[0])<.8 else np.array([0.,1.,0.])))
  return Rotation.from_rotvec(math.pi*v).as_matrix()
 return Rotation.from_rotvec(unit(c)*math.atan2(s,d)).as_matrix()
def ring_basis(V,ring,host):
 k,j=np.argwhere(ring==host)[0];row=ring[k];n=len(row);need(n%2==0,'actual opposed original material cross-section')
 def center(r):
  p=[(V[int(r[i])].astype(float)+V[int(r[i+n//2])].astype(float))*.5 for i in range(n//2) if r[i]>=0 and r[i+n//2]>=0]
  need(len(p)>=2,'actual surviving opposed ring vertices');return np.mean(p,axis=0)
 c=center(row);ax=unit(center(ring[min(k+1,len(ring)-1)])-center(ring[max(0,k-1)]));rad0=V[host].astype(float)-c;rad=unit(rad0-np.dot(rad0,ax)*ax);side=unit(np.cross(ax,rad));return int(k),int(j),ax,rad,side
def geom(row,weight,V,M,lamina,diag):
 v,f,r=lamina('sweetgum',row['variant'],row['spur']==-1);coords=np.asarray(v,dtype=float)*weight@M.T+V[row['host']]
 S,F=triangulate(f,range(len(f)),diag);S,F,T=valid(coords,S,F)
 return {'t':T,'f':F,'role':np.asarray(r)[F],'host':row['host'],'seat':V[row['host']].astype(float),'weight':weight,'row':row}
def wood_contacts(x,T,F,woodfaces):
 p=broad(x['t'],T,idx(T));q,e=hit_pairs(x['t'],T,p,prox=x['seat'],faceA=x['f'],faceB=F,roleA=x['role'],host=x['host'],woodfaces=woodfaces);return q,e
def peer_contacts(x,y):
 a=x['t'];b=y['t']
 if np.any(a.max((0,1))<b.min((0,1))) or np.any(b.max((0,1))<a.min((0,1))):return set()
 p=broad(a,b,idx(b));h,_=hit_pairs(a,b,p,faceA=x['f'],faceB=y['f']);return h
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';st=a.cold/'stage';D=Path(__file__).resolve().parent;pr=D/'Sweetgum-Dec28-Actual-Established-Shoot-And-Root-Grade-Source-Candidate.json';he=D/'Sweetgum-Dec28-Actual-Established-Crown-Physical-Source-Clearance.json'
 need(not a.out.exists() and sha(a.key)==NEW and sha(pr)==PROOF and sha(he)==HELD and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(st/'source-stage-manifest.json')==STAGE,'exact held candidate lineage')
 prior=D/'Sweetgum-Dec28-Targeted-Actual-Radial-Rest-Source-Candidate.json';need(sha(prior)==PRIOR,'exact earlier qualified 9 physical source rest transforms');prior_rows=json.loads(prior.read_bytes())['actual_rows'];need(tuple(r['actor']for r in prior_rows)==PRIOR_TARGET,'exact previously qualified actor IDs')
 j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());ss=json.loads((st/'source-stage-manifest.json').read_bytes())
 def read(n,d=None):
  p=g/n;need(sha(p)==j['members'][n]['sha256'],'exact cache source member');return np.fromfile(p,dtype=d) if d else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(st/n)==ss['files'][n]['sha256'],'exact original donor species source')
 sys.path.insert(0,str(st));from botanical_geometry import lamina;from botanical_presets import SPEC
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');q=json.loads(pr.read_bytes());weights={r['id']:r['candidate_actual_weight']for r in q['existing_leaf_only_expansion_rows']}
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]] for i in ids}
 original=[];local=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S,F,T=valid(V,S,F);original.append(leaf_actors(V,L,weights,SPEC['sweetgum'],lamina,diag));local.append((T,F))
 allrows={r['index']:r for r in L if r['index'] in TARGET or r['index'] in PRIOR_TARGET};rows={i:allrows[i]for i in TARGET};need(set(rows)==set(TARGET),'actual exact held actor source rows')
 # Prior 9 exact selected poses replace only their original actor geometry,
 # remain immutable during this distinct correction.
 for r in prior_rows:
  id=r['actor'];row=allrows[id];need(row['host']==r['source_host'] and row['age']==r['birth_age'] and row['phase']==r['phase'] and row['scale']==r['source_scale'],'actual previous source seat and clocks unchanged');M=np.asarray(r['new_rest_matrix']);need(abs(np.linalg.det(M)-1.)<1e-8,'exact valid prior rigid source orientation')
  for diag in (0,1):original[diag][id]=geom(row,original[diag][id]['weight'],V,M,lamina,diag)
 banks={};meta={}
 for id in TARGET:
  row=rows[id];q=md['axes'][row['branch']];start=md['offset'][row['branch']];ring=dense[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);k,j,ax,rad,side=ring_basis(V,ring,row['host'])
  old=euler(row['tilt'],row['roll'],row['spin']);d0=old[:,1];weight=original[0][id]['weight']
  # Original rest orientation plus a compact deterministic physically radial
  # set, closest legal directions toward original axis and +/- real shoot
  # direction. Rotation about insertion is rigid and leaves original foot.
  tangent=d0-np.dot(d0,rad)*rad
  if np.linalg.norm(tangent)<1e-10:tangent=ax
  tangent=unit(tangent)
  directions=[rad,unit(rad+.45*tangent),unit(rad+.65*tangent),unit(rad+.45*ax),unit(rad-.45*ax),unit(rad+.50*side),unit(rad-.50*side)]
  candidates=[old]+[rotate_between(d0,d)@old for d in directions]
  # Native donor blade roll can move around its already radial petiole.
  candidates.extend([Rotation.from_rotvec(rad*math.radians(a0)).as_matrix()@candidates[1] for a0 in (-24.,24.)])
  bank=[]
  for c,M in enumerate(candidates):
   actors=[];contacts=[];exempt=[]
   for diag in (0,1):
    l=geom(row,weight,V,M,lamina,diag);T,F=local[diag];t0=l['t'];lo0=t0.min((0,1));hi0=t0.max((0,1));mask=np.all((T.min(1)<=hi0+1e-9)&(T.max(1)>=lo0-1e-9),axis=1);T0=T[mask];F0=F[mask]
    h,e=wood_contacts(l,T0,F0,faces) if len(T0) else (set(),0)
    actors.append(l);contacts.append(h);exempt.append(e)
   bank.append({'index':c,'M':M,'actors':actors,'wood':contacts,'prox':exempt,'delta':angle(M,old),'dot':float(np.dot(M[:,1],rad))})
  banks[id]=bank;meta[id]={'source_axis':row['branch'],'source_host':row['host'],'actual_ring':k,'actual_ring_side':j,'actual_radial':rad.tolist(),'actual_axis_tangent':ax.tolist(),'original_petiole_radial_dot':float(np.dot(d0,rad)),'original_source_rest_xyz':[row['tilt'],row['roll'],row['spin']],'birth_age':row['age'],'phase':row['phase'],'source_scale':row['scale'],'actual_display_scale':weight}
  print('actual actor',id,'baseline contacts',[len(x)for x in bank[0]['wood']],'best radial contacts',min(sum(len(x)for x in b['wood']) for b in bank[1:]),flush=True)
 # Choose closest radial correction that minimises actual wood contacts;
 # then compare only peer pairs involving targeted actors using both
 # diagonals. Untargeted actor poses remain exact.
 chosen={id:min(banks[id][1:],key=lambda b:(sum(len(x)for x in b['wood']),b['delta'])) for id in TARGET}
 def pick_peers(id,b):
  hits=[]
  for diag in (0,1):
   peers={}
   for other,l in original[diag].items():
    if other==id:continue
    y=chosen[other]['actors'][diag] if other in chosen else l
    h=peer_contacts(b['actors'][diag],y)
    if h:peers[other]=h
   hits.append(peers)
  return hits
 # Single deterministic coordinate-descent pass through the exact actors
 # only. Compare to existing fixed unaffected neighbors, not full depth.
 for id in TARGET:
  def objective(b):
   h=pick_peers(id,b);return (sum(len(x)for x in b['wood']),sum(len(q)for x in h for q in x.values()),b['delta'])
  chosen[id]=min(banks[id][1:],key=objective)
 out=[];peers=[set(),set()]
 for id in TARGET:
  b=chosen[id];old=banks[id][0];hh=pick_peers(id,b)
  for diag in (0,1):
   for other,h in hh[diag].items():peers[diag].add(tuple(sorted((id,other))))
  x=meta[id];x.update({'actor':id,'selected_physical_candidate':b['index'],'actual_rigid_rotation_degrees':b['delta'],'new_petiole_radial_dot':b['dot'],'new_rest_matrix':b['M'].tolist(),'new_rest_xyz':Rotation.from_matrix(b['M']).as_euler('xyz').tolist(),'old_actual_wood_pair_counts':[len(h)for h in old['wood']],'new_actual_wood_pair_counts':[len(h)for h in b['wood']],'new_held_wood_face_ids':[sorted(h)for h in b['wood']],'new_held_peer_actor_ids':[sorted(h)for h in hh],'source_seat_clock_donor_preserved':True});out.append(x)
 held=any(any(x['new_actual_wood_pair_counts'])for x in out) or any(peers)
 # Recheck each of all 28 actual actors against exact active wood, and
 # every overlapping actual peer in final composition: one focused static
 # screen only. Previously corrected 9 cannot change; unaffected 5 exact.
 all_checks=[]
 for diag in (0,1):
  final={id:(chosen[id]['actors'][diag] if id in chosen else x) for id,x in original[diag].items()};need(len(final)==28,'all 28 actual displayed source leaves')
  T,F=local[diag];hwood={};hpeer={};exempts=0
  for id,l in final.items():
   t0=l['t'];lo0=t0.min((0,1));hi0=t0.max((0,1));mask=np.all((T.min(1)<=hi0+1e-9)&(T.max(1)>=lo0-1e-9),axis=1);T0=T[mask];F0=F[mask]
   h,e=wood_contacts(l,T0,F0,faces) if len(T0) else (set(),0);exempts+=e
   if h:hwood[id]=sorted(h)
  ids=sorted(final)
  for i,id in enumerate(ids):
   for other in ids[i+1:]:
    hh=peer_contacts(final[id],final[other])
    if hh:hpeer[f'{id}:{other}']=sorted(hh)
  all_checks.append({'diag':diag,'actual_actor_ids':ids,'actual_active_wood_triangles':len(T),'actual_held_wood_actors':hwood,'actual_held_peer_pairs':hpeer,'intentional_2mm_proximal_hits':exempts})
 held=bool(held or any(x['actual_held_wood_actors'] or x['actual_held_peer_pairs']for x in all_checks))
 result={'schema':'anuxeve.sweetgum.dec28.actual_remaining14_radial_rest_source_candidate','held_previous_full_witness_sha256':HELD,'actual_candidate_wood_key_sha256':NEW,'exact_prior_nine_radial_rest_source_sha256':PRIOR,'actual_prior_rest_actor_ids':list(PRIOR_TARGET),'actual_target_actor_ids':list(TARGET),'actual_rows':out,'actual_remaining_target_peer_pairs_by_diagonal':[sorted(x)for x in peers],'actual_all28_both_diagonal_final_source_clearance':all_checks,'held':held,'scope':'Actual 14 original baseline held actor correction, exact nine previously corrected poses retained, all 28 source actors independently checked in final static summer composition; no full growth/wind/native or artistic acceptance. Stable insertion, birth/phase/donor/scale unchanged.'}
 with a.out.open('x')as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
