"""Actual two held source face pairs after young leader compression are
both on original dormant axis29 first collar. Its tiny nonzero cambial
lofts must share local parent monotonic Z map before birth, not rigid
subtree mean. Rebind only that exact source dormant tree, keep all others."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_age0236_taper_and_root_grade import pairs
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
from derive_ginkgo_dec28_actual_young236_established_leader_growth_scale import center
OLD='6f3e254e19b357d1648191dead91f62d3cb005dee89bd0fe71dc22cea05fbc0b';HELD='8025daa39baea55312af6b0a329790c31f33375bf71416b0f4d6734a738294e3';PROOF='be58d9b964f5a62c8f77d50ccb5fbe1237e20fd49678d6de74b206a4ac87d7bf'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','held','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';hp=D/'Ginkgo-Dec28-Actual-Young236-Established-Leader-And-Fan-Source-Clearance.json';need(not a.out.exists()and not a.out_key.exists()and sha(mf)==BASE and sha(a.old)==OLD and sha(a.held)==HELD and sha(hp)==PROOF,'actual held geometry')
 j=json.loads(mf.read_bytes());h=json.loads(hp.read_bytes());need(h['rows'][0]['actual_new_changed_wood_pairs']==[[17353,17372],[17353,17373]] and not h['rows'][1]['actual_new_changed_wood_pairs'],'exact original two true held collar faces')
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual exact source data');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 V=np.fromfile(a.old,'<f4').reshape(-1,3);W=np.fromfile(a.held,'<f4').reshape(-1,3);X=W.copy();m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json')
 def rr(q):
  k=m['offset'][q['id']];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def cs(q):return [d[k:k+q['sides']]for k in m['collar_offsets'][q['id']]]
 q=m['axes'][29];need(q['parent']==0 and q['start']>.236,'actual original dormant first order axis29')
 main=rr(m['axes'][0]);cc=np.asarray([center(V,x)for x in main]);wc=np.asarray([center(W,x)for x in main]);shift=wc[:,2]-cc[:,2]
 subset={29};domain=[]
 for q in m['axes'][1:]:
  i=q['id']
  if i not in subset and q['parent'] not in subset:continue
  subset.add(i);need(q['start']>.236,'actual entire dormant branch subtree not living')
  ix=np.r_[rr(q).ravel(),*cs(q)];ix=ix[ix>=0];domain.extend(map(int,ix))
 ids=np.asarray(sorted(set(domain)),np.int32);need(not set(ids).intersection({r['host']for r in L if r['age']<=.236}),'no actual living foliage hosts at dormant axis29')
 X[ids,2]=(V[ids,2].astype(float)+np.interp(V[ids,2].astype(float),cc[:,2],shift)).astype(np.float32)
 delta=np.any(X!=W,axis=1);need(np.array_equal(X[:,:2],W[:,:2]) and set(map(int,np.flatnonzero(delta)))<=set(ids),'only actual dormant source subtree local z correction')
 fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));aff=np.unique(fi[delta[f]]);local=aff
 for _ in range(2):
  v=np.unique(np.concatenate([f[o[i]:o[i+1]]for i in local]));local=np.unique(fi[np.isin(f,v)])
 # Filter collapsed faces; include noncollapsed local parent/neighbor
 # material faces on both pre/post candidates.
 local=np.asarray([i for i in local if np.any(np.ptp(W[f[o[i]:o[i+1]]],axis=0)>1e-9)or np.any(np.ptp(X[f[o[i]:o[i+1]]],axis=0)>1e-9)],np.int32)
 checks=[]
 for diag in (0,1):
  tri=[];role=[];face=[]
  for i in local:
   v=f[o[i]:o[i+1]]
   if diag and len(v)==4:v=np.roll(v,-1)
   for k in range(1,len(v)-1):tri.append(v[[0,k,k+1]]);role.append(2 if i in aff else 1);face.append(i)
  T=np.asarray(tri);R=np.asarray(role);F=np.asarray(face);old=pairs(W,T,R,F);new=pairs(X,T,R,F);checks.append({'diag':diag,'actual_changed_local_triangles':len(T),'actual_old_strict_pairs':sorted(old),'actual_new_strict_pairs':sorted(new),'actual_introduced_pairs':sorted(new-old)})
 held=any(r['actual_new_strict_pairs']for r in checks)
 result={'schema':'anuxeve.ginkgo.dec28.actual_young236_leader_dormant29_collar_repair','actual_prior_wider_key_sha256':OLD,'actual_held_leader_key_sha256':HELD,'actual_held_clearance_sha256':PROOF,'actual_candidate_key_sha256':hashlib.sha256(np.ascontiguousarray(X,dtype='<f4').tobytes()).hexdigest(),'actual_dormant_axes':len(subset),'actual_changed_original_coordinate_rows':int(delta.sum()),'actual_max_local_vertical_rebind_m':float(np.max(np.abs(X[:,2]-W[:,2]))),'actual_local_checks':checks,'held':held,'scope':'Actual dormant axis29 material z rebind through exact parent monotonic centerline map. Original two local pairs tested across both diagonals; all other coordinates and living leaf hosts exact. Native absent; all-source changed wood qualification still separate.'}
 with a.out.open('x')as fp:json.dump(result,fp,indent=2,sort_keys=True);fp.write('\n')
 if not held:
  with a.out_key.open('xb')as fp:fp.write(np.ascontiguousarray(X,dtype='<f4').tobytes())
 print(sha(a.out),result['actual_candidate_key_sha256'],held,flush=True)
if __name__=='__main__':main()
