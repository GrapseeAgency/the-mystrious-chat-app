"""Repair actual later Sweetgum axis16 collar1 fold induced by inherited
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
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
HOLD='3fa08ed52f78d6cdd9d664b98a0c1b44c73aa644922418a23d686de6cd9c6292'
V27='543789327a3d8931307a96ef13b206953a0173de6939171c2518d17349710bb0'
EXPLICIT='80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38'
KEY='7129ac6159489dcb88d4f14ba930d698e62fc58f98c59f442c63198185a671f4'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','v27','key','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';prior=D/'Sweetgum-Dec28-Actual-V6-Transported-0290-0345-Collar-Contacts-Source.json';need(not a.out.exists()and not a.out_key.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(prior)==HOLD,'actual exact prior hold');j=json.loads(mf.read_bytes());ph=json.loads(prior.read_bytes());need(ph['actual_held_new_crossings'],'actual held candidate state')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 vr=a.v27/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json';exp=D/'Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar-Explicit-Triangles-Source-Clearance.json';need(sha(vr)==V27 and sha(exp)==EXPLICIT,'exact actual V27 and V6 fixed topology');vr=json.loads(vr.read_bytes());er=json.loads(exp.read_bytes());overrides={r['actual_original_source_face_id']:r for r in er['actual_exact_four_source_quad_overrides']};oldmeta=next(r for r in vr['actual_regenerated_keys']if r['age']==.29);oldp=a.v27/oldmeta['path'];need(sha(oldp)==oldmeta['exact_v27_sha256'],'exact actual older V27 mother');V=np.fromfile(oldp,'<f4').reshape(-1,3);W=np.fromfile(a.key,'<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');q=md['axes'][16];need(q['parent']==0 and q['order']==1 and q['start']<.290,'actual source growing primary16')
 k=md['offset'][16];r=d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);cs=[d[k:k+q['sides']]for k in md['collar_offsets'][16]];c1=cs[1];need(len(c1)==20 and np.all(c1>=0),'actual original full collar ring')
 retained=r[0][r[0]>=0];shift=(W[retained].astype(float)-V[retained]).mean(0);need(np.max(np.abs((W[retained].astype(float)-V[retained])-shift))<2e-6,'actual rigid current primary shaft material displacement');goal=V[c1].astype(float)+shift
 need(np.max(np.abs(goal[:,:2]-W[c1,:2]))<1e-7,'source collar correction only inherited axial z')
 target=np.maximum.reduceat(np.isin(f,c1),o[:-1]);need(target[10242],'actual held target faces included')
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
  S0=[];F0=[]
  for face,i in zip(faces,ids):
   if int(i)in overrides:
    z=overrides[int(i)];need(face.tolist()==z['actual_original_source_vertices'],'actual exact V6 original face boundary');tt=z['actual_explicit_native_triangles']
   else:
    face=np.roll(face,-1)if diag and len(face)==4 else face;tt=[(face[0],face[k],face[k+1])for k in range(1,len(face)-1)]
   S0.extend(tt);F0.extend([i]*len(tt))
  S=np.asarray(S0,np.int32);F=np.asarray(F0,np.int32);orig=hits(V,S,F);old=hits(W,S,F);worlds.append((S,F,orig,old))
 candidates=[]
 for x in (.25,.5,.75,1.):
  X=W.copy();X[c1]=(W[c1].astype(float)+(goal-W[c1])*x).astype(np.float32)
  cc=[]
  for diag,(S,F,orig,old)in enumerate(worlds):
   h,n=hits(X,S,F);cc.append({'diag':diag,'actual_original_crossings':sorted(orig[0]),'actual_prior_transport_crossings':sorted(old[0]),'actual_candidate_crossings':sorted(h),'actual_new_vs_original':sorted(h-orig[0]),'actual_new_vs_previous_transport':sorted(h-old[0]),'actual_narrow_pairs':n})
  candidates.append((x,cc,X))
  if not any(c['actual_new_vs_original']for c in cc):break
 x,cc,X=min(candidates,key=lambda z:(sum(len(c['actual_new_vs_original'])for c in z[1]),z[0]));held=any(c['actual_new_vs_original']for c in cc);delta=np.any(W!=X,axis=1);need(set(np.flatnonzero(delta))<=set(c1),'only exact actual original collar1 rows changed')
 with a.out_key.open('xb')as fp:fp.write(X.tobytes())
 out={'schema':'anuxeve.sweetgum.dec28.actual_0290_axis16_collar1_material_rebind','actual_prior_hold_sha256':HOLD,'actual_v6_explicit_source_sha256':EXPLICIT,'actual_v27_original_mother_sha256':oldmeta['exact_v27_sha256'],'actual_input_key_sha256':KEY,'actual_candidate_key_sha256':sha(a.out_key),'actual_axis':16,'actual_source_birth':q['start'],'actual_shaft_source_displacement_m':shift.tolist(),'actual_original_collar1_source_vertex_ids':c1.tolist(),'actual_selected_fraction_of_original_shaft_rebind':x,'actual_changed_source_vertices':int(delta.sum()),'actual_max_source_delta_m':float(np.max(np.linalg.norm(X[c1].astype(float)-W[c1],axis=1))),'actual_candidate_checks':cc,'actual_local_possible_face_count':len(ids),'actual_held':held,'scope':'Actual branch16 collar1 existing ring rebind toward its own same-age original shaft material displacement; all other source vertices exact. Compare strict changed collar faces with all possible local peers, both diagonals. If held, no acceptance. Physical leaf/continuous age, full wood scope and native not claimed.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),out['actual_candidate_key_sha256'],held,x,flush=True)
if __name__=='__main__':main()
