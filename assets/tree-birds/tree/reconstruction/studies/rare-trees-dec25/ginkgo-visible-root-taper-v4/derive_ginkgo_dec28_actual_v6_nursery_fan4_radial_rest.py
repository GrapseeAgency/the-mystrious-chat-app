"""Single actual held original nursery fan4, exact persistent V6 material seat/candidate body. Solve minimum source material-frame rotation toward true radial direction across seven actual age poses and both diagonals. Other actors unchanged; no full/continuous/native claim."""
import argparse,json,hashlib,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';sys.path[:0]=[str(P),str(S)]
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,wood_contacts,peer_contacts,rotate_between
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from botanical_geometry import lamina
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact prior source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh true single target correction')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');v6=pin(D/'Ginkgo-Dec28-Actual-Leader-Material-Internode-Development-V6-Source.json','35e71cc04ea478e27913da2a4ca58abd682d87c56bce42c4343c0615ff3fa6ac');old=pin(D/'Ginkgo-Dec28-Actual-V6-Nursery-Local-Material-Support.json','60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712')
 need(len(old['actual_local_nursery_held'])==8 and all(x['source_id']==4 and x['actual_local_wood_count']==2 and not x['actual_nursery_peer_count']for x in old['actual_local_nursery_held']),'actual only target4 source foot hold')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual source member');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 for n in ('botanical_geometry.py',):need(sha(S/n)==j['original_stock_source_sha256'][n],'actual source donor')
 md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');rmap={r['source_id']:r for r in v6['actual_source_original_nursery_lineage_remap']};src={r['index']:r for r in L if r['index']in rmap};q=md['axes'][0];ring=dense[:q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 faceid=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));near=ring[max(0,min(x['new_material_ring']for x in rmap.values())-3):min(len(ring),max(x['new_material_ring']for x in rmap.values())+4)].flatten();ids=np.unique(faceid[np.isin(flat,near[near>=0])]);need(dig(ids,'<i4')==old['actual_local_original_source_face_ids_sha256'] and len(ids)==713,'same original bounded local source scope');faces={int(i):flat[off[i]:off[i+1]].tolist()for i in ids};tri={diag:triangulate(list(faces.values()),list(faces),diag)for diag in (0,1)}
 donors={i:lamina('ginkgo',i)for i in range(4)};leaftri={i:{diag:triangulate(donors[i][1],range(len(donors[i][1])),diag)for diag in (0,1)}for i in range(4)}
 def basis(V,h):_,_,ax,rad,side=ring_basis(V,ring,h);return np.column_stack((side,rad,ax))
 def actor(V,i,h,w,M,diag):
  var=src[i]['variant'];v,ff,r=donors[var];X=np.asarray(v,float)*w@M.T+V[h];ss0,ff0,TT=valid(X,*leaftri[var][diag]);return {'t':TT,'f':ff0,'role':np.asarray(r)[ff0],'seat':V[h].astype(float),'host':h,'row':src[i]},X
 cases=[];relative=None
 for e in old['actual_source_epochs']:
  age=e['age'];q=next(x for x in v6['actual_source_mother_rows']if x['age']==age);p0=W/'ginkgo-dec28-actual-leader-material-internode-development-v6'/f'Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));need(sha(p0)==q['actual_candidate_geometry_sha256'],'exact actual target stage');V=np.fromfile(p0,'<f4').reshape(-1,3)
  for diag in (0,1):
   A={};targ=next(r for r in e['actual_local_source_checks']if r['source_id']==4 and r['diagonal']==diag)
   for r in e['actual_local_source_checks']:
    if r['diagonal']!=diag or r['source_id']==4:continue
    h,w,M=r['actual_source_host'],r['actual_attached_weight'],np.asarray(r['actual_rest_matrix']);x,X=actor(V,r['source_id'],h,w,M,diag);need(dig(X)==r['actual_world_sha256'],'same unchanged original nine nursery source context');A[r['source_id']]=x
   M=np.asarray(targ['actual_rest_matrix']);h=targ['actual_source_host'];B=basis(V,h);Mrel=B.T@M;relative=Mrel if relative is None else relative;need(np.max(np.abs(Mrel-relative))<1e-8,'same actual stable material-relative orientation across age');ss,ff,T=valid(V,*tri[diag]);cases.append((age,diag,V,B,h,targ['actual_attached_weight'],targ,A,ff,T))
 radial=np.array((0.,1.,0.));axis=relative[:,1];theta=math.acos(float(np.clip(axis@radial,-1,1)));need(theta>0,'actual measured nonradial target')
 def pose(f):
  # Exact shortest great-circle rotation toward material outward direction.
  target=(math.sin((1-f)*theta)*axis+math.sin(f*theta)*radial)/math.sin(theta);return rotate_between(axis,target)@relative
 def evaluate(frac):
  M=pose(frac);r=[]
  for age,diag,V,B,h,w,targ,A,ff,T in cases:
   mat=B@M;x,X=actor(V,4,h,w,mat,diag);l,u=X.min(0),X.max(0);cand=np.flatnonzero(np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1));bad,e=wood_contacts(x,T[cand],ff[cand],faces)if len(cand)else(set(),0);pe={k:sorted(peer_contacts(x,y))for k,y in A.items()};pe={k:v for k,v in pe.items()if v};r.append({'age':age,'diag':diag,'actual_new_world_sha256':dig(X),'actual_source_material_rest':mat.tolist(),'actual_same_host':h,'actual_same_size':w,'actual_held_local_wood_pairs':sorted(bad),'actual_held_nursery_peer_pairs':pe,'actual_intentional_local_seat_contacts':e})
  return {'actual_rotation_fraction':frac,'actual_rotation_angle_deg':math.degrees(theta*frac),'actual_source_material_rest_matrix':M.tolist(),'actual_checks':r,'actual_hold_count':sum(bool(x['actual_held_local_wood_pairs']or x['actual_held_nursery_peer_pairs'])for x in r)}
 oldres=evaluate(0.);need(oldres['actual_hold_count']==8,'exact reproduced prior target hold counts');full=evaluate(1.);attempts=[oldres,full]
 if full['actual_hold_count']==0:
  lo=0.;hi=1.;selected=full
  # Fixed source-solve resolution, exact both-diagonal actual geometry; not arbitrary new angle choices.
  for _ in range(10):
   v=(lo+hi)/2;res=evaluate(v);attempts.append(res)
   if res['actual_hold_count']==0:hi=v;selected=res
   else:lo=v
 else:selected=oldres
 result={'schema':'anuxeve.ginkgo.dec28.actual_v6_nursery_fan4_radial_material_rest','actual_original_local_source_receipt_sha256':'60598f2a8cf5b1ab3b5a1f58e4eb28e33bb46719fae0b11996e3a5583166c712','actual_only_source_id':4,'actual_original_source_rest_material_matrix':relative.tolist(),'actual_unchanged_other_source_nursery_ids':[0,1,2,3,5,6,7,8,9],'actual_old_source_hold_count':oldres['actual_hold_count'],'actual_selected_candidate':selected,'actual_solver_attempts':[{k:v for k,v in r.items()if k!='actual_checks'}for r in attempts],'actual_next_smaller_held_rotation_fraction':lo if full['actual_hold_count']==0 else None,'actual_still_held':bool(selected['actual_hold_count']),'scope':'Same exact V6 source material host, donor, birth and current size, one held fan rest direction minimally adjusted in actual material frame to true radial. Both diagonals and same ten nursery peers at all seven source ages. No other actor changed; full other wood/peer, V6 dormant orientation, release, continuous/wind/native remain held.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),selected['actual_rotation_angle_deg'],selected['actual_hold_count'],flush=True)
if __name__=='__main__':main()
