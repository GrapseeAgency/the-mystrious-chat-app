"""Repair actual later Ginkgo axis16 collar1 fold induced by inherited
dormant .236 transport field. Actual held pairs involve only collar1 and
proximal original shaft. Rebind existing collar1 to measured same-age
shaft material displacement, choosing the smallest qualifying correction
among bounded partial-to-full interpolation candidates. No other source
coordinate or age clock altered, no native or between-age acceptance.
"""
import argparse,sys,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
HOLD='a2a569b72e2b844ed5869caed3269023bbdb9d665bb7f4783531ff224a0b0f6d'
KEY='f83f3a61badb9201d0ed9dc7bbb9d3ecd4746aebdabd82742670984b7d587d3c'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','reference','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';prior=D/'Ginkgo-Dec29-Actual-Leader-Material-Internode-Development-V7-3D-Source.json';need(not a.out.exists()and not a.out_key.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(prior)==HOLD,'actual exact prior hold');j=json.loads(mf.read_bytes());ph=json.loads(prior.read_bytes());need(next(q for q in ph['actual_held_geometry_orientation_or_chronology']if q['age']==.46)['actual_held_face_ids']==[12854,12855],'actual held orientation candidate')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 need(sha(a.reference)=='8351662fd21e7d589953f009651227f7397c4df0b5745e4c0ff6cca75c380ea8','actual exact transported same-age V7 normal reference');V=np.fromfile(a.reference,'<f4').reshape(-1,3);W=np.fromfile(a.key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');q=md['axes'][21];need(q['parent']==0 and q['order']==1 and q['start']<.46,'actual source growing primary16')
 k=md['offset'][21];r=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);cs=[d[k:k+q['sides']]for k in md['collar_offsets'][21]];c1=cs[1];need(len(c1)==20 and np.all(c1>=0),'actual original full collar ring')
 shift=(W[r[0]].astype(float)-V[r[0]]).mean(0);need(np.max(np.abs((W[r[0]].astype(float)-V[r[0]])-shift))<2e-6,'actual rigid current primary shaft material displacement');goal=V[c1].astype(float)+shift
 need(np.max(np.abs(goal-W[c1]))<.015,'bounded actual inherited living material collar deviation')
 target=np.maximum.reduceat(np.isin(f,c1),o[:-1]);need(all(target[z]for z in (12854,12855)),'actual held target faces included')
 # Local AABB from all changed faces over both endpoints; all possible
 # original/candidate peers in actual active source considered within
 # prior bounded face count. Unchanged source interactions not repeated.
 Z=W.copy();Z[c1]=goal.astype(np.float32);bounds=[]
 for X in (V,W,Z):
  l=np.minimum.reduceat(X[f],o[:-1],axis=0);h=np.maximum.reduceat(X[f],o[:-1],axis=0);bounds.append((l,h))
 active=np.logical_or.reduce([np.sum(h-l>1e-9,axis=1)>=2 for l,h in bounds]);a0=np.min([l[target].min(0)for l,h in bounds],axis=0)-1e-8;b0=np.max([h[target].max(0)for l,h in bounds],axis=0)+1e-8
 local=target| (active&np.logical_or.reduce([np.all((l<=b0)&(h>=a0),axis=1)for l,h in bounds]));ids=np.flatnonzero(local);need(len(ids)<40000,'bounded actual local target face scope');faces=[f[o[i]:o[i+1]]for i in ids]
 def hits(X,S,F):
  S0,F0,T=valid(X,S,F);ii=np.flatnonzero(target[F0]);P=broad(T[ii],T,idx(T));u,v=ii[P[:,0]],P[:,1];keep=(u!=v)&(F0[u]!=F0[v])&~np.any(S0[u,:,None]==S0[v,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((u[keep],v[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=F0,faceB=F0);return {tuple(sorted(q))for q in hh},len(pp)
 worlds=[]
 for diag in (0,1):
  S,F=triangulate(faces,ids,diag);orig=hits(V,S,F);old=hits(W,S,F);worlds.append((S,F,orig,old))
 candidates=[]
 for x in (.25,.5,.75,1.):
  X=W.copy();X[c1]=(W[c1].astype(float)+(goal-W[c1])*x).astype(np.float32)
  cc=[]
  for diag,(S,F,orig,old)in enumerate(worlds):
   h,n=hits(X,S,F);X0=V[S].astype(float);X1=X[S].astype(float);n0=np.cross(X0[:,1]-X0[:,0],X0[:,2]-X0[:,0]);n1=np.cross(X1[:,1]-X1[:,0],X1[:,2]-X1[:,0]);a0=np.linalg.norm(n0,axis=1);a1=np.linalg.norm(n1,axis=1);bad=target[F]&(a0>1e-11)&((a1<=1e-11)|(np.sum(n0*n1,axis=1)<0));cc.append({'diag':diag,'actual_new_relative_normal_holds':np.unique(F[bad]).tolist(),'actual_original_crossings':sorted(orig[0]),'actual_prior_transport_crossings':sorted(old[0]),'actual_candidate_crossings':sorted(h),'actual_new_vs_original':sorted(h-orig[0]),'actual_new_vs_previous_transport':sorted(h-old[0]),'actual_narrow_pairs':n})
  candidates.append((x,cc,X))
  if not any(c['actual_new_vs_original']or c['actual_new_relative_normal_holds']for c in cc):break
 x,cc,X=min(candidates,key=lambda z:(sum(len(c['actual_new_vs_original'])+len(c['actual_new_relative_normal_holds'])for c in z[1]),z[0]));held=any(c['actual_new_vs_original']or c['actual_new_relative_normal_holds']for c in cc);delta=np.any(W!=X,axis=1);need(set(np.flatnonzero(delta))<=set(c1),'only exact actual original collar1 rows changed')
 with a.out_key.open('xb')as fp:fp.write(X.tobytes())
 out={'schema':'anuxeve.ginkgo.dec29.actual_v7_0460_axis21_collar1_material_rebind','actual_prior_hold_sha256':HOLD,'actual_input_key_sha256':KEY,'actual_candidate_key_sha256':sha(a.out_key),'actual_axis':21,'actual_source_birth':q['start'],'actual_shaft_source_displacement_m':shift.tolist(),'actual_original_collar1_source_vertex_ids':c1.tolist(),'actual_selected_fraction_of_original_shaft_rebind':x,'actual_changed_source_vertices':int(delta.sum()),'actual_max_source_delta_m':float(np.max(np.linalg.norm(X[c1].astype(float)-W[c1],axis=1))),'actual_candidate_checks':cc,'actual_local_possible_face_count':len(ids),'actual_held':held,'scope':'Actual V7 .460 branch21 collar1 existing ring rebind toward its own same-age original shaft material displacement; all other source vertices exact. Compare strict changed collar faces with all possible local peers, both diagonals. If held, no acceptance. Physical leaf/continuous age, full wood scope and native not claimed.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),out['actual_candidate_key_sha256'],held,x,flush=True)
if __name__=='__main__':main()
