"""Actual existing primary branch collar interior source rings, gently
redistribute real radial transition along existing centerline. Literal shared
trunk aperture, distal branch ring, every original leaf seat/other vertex
unchanged. Both fan exact local changed wood/self and current canopy checked."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(original,prior,payload,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 d=(original/'source-geometry-plan.json').read_bytes();assert H(d)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(d);p=(prior/'maple-actual-interstitial-secondary-renewal-v247-proof.json').read_bytes();P=json.loads(p);w=(prior/'maple-v247-wood.f64').read_bytes();f=(prior/'maple-v247-wood-faces.json').read_bytes();assert H(w)==P['actual_new_wood_sha256'] and H(f)==P['actual_new_faces_sha256'];O=np.frombuffer(w,'<f8').reshape(-1,3);V=O.copy();F=[tuple(x)for x in json.loads(f)]
 q=(payload/'maple-coherent-mature-payload-v245-proof.json').read_bytes();assert H(q)=='3def4f5408862c46ecddc0ac3738a6ecbcd787317429f3fb64eba5491e0fc081';Q=json.loads(q)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==Q['source_files'][k]['sha256'];return np.frombuffer(b,t)
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3).astype('f8');LI=ar('leaf-loops.i32','<i4');LS=ar('leaf-polygon-start.i32','<i4');LT=ar('leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n];faces=[tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']])];leaf.append((v,faces));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
 lo=np.asarray(lo);hi=np.asarray(hi);assert len(leaf)==4268;seats={r['actual_host_vertex']for r in rec};cache={};accepted=[];held=[];tests=0
 def localmesh(v,faces):
  ids=sorted(set(k for f in faces for k in f));ix={k:i for i,k in enumerate(ids)};return mesh(v[ids],[tuple(ix[k]for k in f)for f in faces])
 def hit(X,Y,common=False):
  n=0;bad=[]
  for d in(0,1):
   A=X['Q'][d];B=Y['Q'][d];u,v=query(A,B)
   if common:k=~np.any(np.all(A['T'][u,:,None,:]==B['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(A['T'][u],B['T'][v])
    if np.any(z):bad.append([d,int(z.sum())])
  return n,bad
 for a in D['axis_records']:
  if a['order']!=1:continue
  ids=np.asarray(a['collar_rows'],'i4');assert ids.shape==(5,8);mutable=ids[1:-1].ravel();assert not seats.intersection(mutable.tolist());old=V[ids];C=old.mean(1);length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=length/length[-1];rad=old-C[:,None];radius=np.linalg.norm(rad,axis=2);new=old.copy()
  # Interpolate true radial magnitude according to smooth axial fraction;
  # retain actual azimuth/radial directions and actual ring centers.
  tau=t*t*(3-2*t);goal=radius[0][None,:]*(1-tau[:,None])+radius[-1][None,:]*tau[:,None];mset=set(mutable);faces_idx=np.array([i for i,f in enumerate(F)if any(j in mset for j in f)]);assert len(faces_idx)==32;changed=[F[i]for i in faces_idx];changed_set=set(faces_idx);keep=[f for i,f in enumerate(F)if i not in changed_set];fixed_lo=np.asarray([V[list(f)].min(0)for f in keep]);fixed_hi=np.asarray([V[list(f)].max(0)for f in keep]);attempt=[];result=None
  for strength in (.48,.28,.14):
   new[1:-1]=C[1:-1,None,:]+rad[1:-1]*(1+strength*(goal[1:-1]/radius[1:-1]-1))[:,:,None];assert np.array_equal(new[[0,-1]],old[[0,-1]])
   W=V.copy();W[mutable]=new[1:-1].reshape(-1,3);local=localmesh(W,changed);sel=np.flatnonzero(np.all(fixed_hi>=local['lo']-1e-10,axis=1)&np.all(fixed_lo<=local['hi']+1e-10,axis=1));assert len(sel)>0;fixed=localmesh(V,[keep[i]for i in sel]);n,h=hit(local,fixed,True);tests+=n
   # Changed local self pairs, shared vertices excluded only.
   n,h2=hit(local,local,True);tests+=n
   bad=[]
   for k in np.flatnonzero(np.all(hi>=local['lo'],axis=1)&np.all(lo<=local['hi'],axis=1)):
    k=int(k)
    if k not in cache:cache[k]=mesh(*leaf[k])
    n,z=hit(local,cache[k]);tests+=n
    if z:bad.append([k,z])
   if h or h2 or bad:attempt.append([strength,h,h2,bad]);continue
   result=(strength,W);break
  if result is None:held.append(dict(actual_branch_id=a['id'],attempts=attempt));continue
  strength,W=result;V=W;accepted.append(dict(actual_branch_id=a['id'],actual_mutable_vertex_ids=mutable.tolist(),actual_fixed_shared_and_distal_ids=ids[[0,-1]].ravel().tolist(),actual_strength=strength,actual_old_radii_m=radius.tolist(),actual_new_radii_m=np.linalg.norm(V[ids]-V[ids].mean(1)[:,None],axis=2).tolist(),actual_new_positions=V[mutable].tolist(),actual_max_displacement_m=float(np.max(np.linalg.norm(V[mutable]-O[mutable],axis=1))))) 
  print('actual collar',a['id'],strength,flush=True)
 changed=np.flatnonzero(np.any(V!=O,axis=1));assert set(changed)=={k for r in accepted for k in r['actual_mutable_vertex_ids']};assert np.array_equal(V[list(seats)],O[list(seats)]);out.mkdir(exist_ok=False);b=raw(accepted);z=V.astype('<f8').tobytes();(out/'maple-actual-soft-cambial-collar-v2551-source.json').write_bytes(b);(out/'maple-v2551-wood.f64').write_bytes(z);R=dict(scope='Actual existing primary branch collar smooth cambial radial field with exact AABB local face partition and compact literal vertices; exact shared trunk aperture and distal branch ring, all original leaf seats and every other wood vertex unchanged. Current local wood/self and physical leaf checks only; no native/art claim.',actual_prior_V247_wood_sha256=H(w),actual_prior_V247_faces_sha256=H(f),actual_prior_V245_payload_sha256=H(q),actual_candidate_collars=10,actual_admitted_collars=len(accepted),actual_held_collars=held,actual_changed_vertices=len(changed),actual_current_narrow_candidates=tests,actual_source_sha256=H(b),actual_new_wood_sha256=H(z),actual_all_other_wood_vertices_exact=True,actual_original_faces_exact=True,actual_leaf_seats_exact=True);(out/'maple-actual-soft-cambial-collar-v2551-proof.json').write_bytes(raw(R));print(json.dumps(R,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('original','prior','payload','out')];a=p.parse_args();main(a.original,a.prior,a.payload,a.out)
