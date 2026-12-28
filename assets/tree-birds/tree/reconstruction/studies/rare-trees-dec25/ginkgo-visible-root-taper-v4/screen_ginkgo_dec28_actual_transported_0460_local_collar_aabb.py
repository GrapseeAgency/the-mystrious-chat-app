"""Distinct .460 actual source-local AABB proof, not a repeat of the
earlier 40k full-active screen. Read all original active material face
bounds once; select only old/new faces whose AABBs can intersect exact
target root/primary collar/proximal shaft groups. Triangulate only the
local union, bounded by the same <40,000 face and 2GiB/100s limits.
Old residual intersections retained; no whole-later wood/leaf/nativity.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
RECEIPT='9428d49fdaad4c5bae3c8514c7f299f3ef4bac1ec44ff40d536f93dcff5c459d'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','keys','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';pr=D/'Ginkgo-Dec28-Actual-Continuous-Material-Transport-To0460-Source.json';need(not a.out.exists()and sha(mf)==BASE and sha(pr)==RECEIPT,'exact actual source field');j=json.loads(mf.read_bytes());stock=json.loads(pr.read_bytes());need(stock['actual_scoped_growth_structure_qualified'],'actual structural progression')
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact source member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');d=read('Dense-Vertex-Map.i32le','<i4');md=read('Source-Geometry-Metadata.json');axes=md['axes']
 rec=next(r for r in stock['actual_source_rows']if r['age']==.46);path=a.keys/rec['actual_candidate_key'];need(sha(path)==rec['actual_candidate_key_sha256'],'exact actual later candidate key')
 V=read('Wood-Age-0p460.f32le','<f4').reshape(-1,3);W=np.fromfile(path,'<f4').reshape(-1,3)
 def rings(i):
  q=axes[i];k=md['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collars(i):
  q=axes[i];return [d[k:k+q['sides']]for k in md['collar_offsets'][i]]
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);nl=np.minimum.reduceat(W[f],o[:-1],axis=0);nh=np.maximum.reduceat(W[f],o[:-1],axis=0);active=(np.sum(hi-lo>1e-9,axis=1)>=2)|(np.sum(nh-nl>1e-9,axis=1)>=2);nall=int(active.sum());need(nall>=61276 and nall<70000,'actual full source bounds count, full geometry deliberately not triangulated')
 target=np.zeros(len(o)-1,bool);local=np.zeros_like(target);rows=[]
 for i,q in enumerate(axes):
  if q['order']==0:ii=rings(i)[:5].ravel()
  elif q['order']in(-1,1)and q['start']<.46:ii=np.r_[rings(i)[:5].ravel(),*collars(i)]
  else:continue
  ii=ii[ii>=0];hit=np.maximum.reduceat(np.isin(f,ii),o[:-1])&active
  if not np.any(hit):continue
  target|=hit
  # A face can only intersect a target within its source-state AABB.
  # Bounding by the complete group (not only collar ring vertices)
  # includes every actual target triangle; old/new states unioned.
  a0=lo[hit].min(0)-1e-9;b0=hi[hit].max(0)+1e-9;a1=nl[hit].min(0)-1e-9;b1=nh[hit].max(0)+1e-9
  possible=active&(np.all((lo<=b0)&(hi>=a0),axis=1)|np.all((nl<=b1)&(nh>=a1),axis=1));local|=possible|hit
  rows.append({'actual_axis':i,'actual_old_group_aabb_m':[a0.tolist(),b0.tolist()],'actual_new_group_aabb_m':[a1.tolist(),b1.tolist()],'actual_target_face_count':int(hit.sum()),'actual_state_union_potential_local_count':int(possible.sum())})
 ids=np.flatnonzero(local);need(len(ids)<40000 and np.all(local[target]),'unchanged actual local triangle material count cap')
 faces=[f[o[i]:o[i+1]]for i in ids];checks=[]
 for diag in (0,1):
  S,F=triangulate(faces,ids,diag);sets=[]
  for X in (V,W):
   S0,F0,T=valid(X,S,F);ii=np.flatnonzero(target[F0]);P=broad(T[ii],T,idx(T));u,v=ii[P[:,0]],P[:,1];keep=(u!=v)&(F0[u]!=F0[v])&~np.any(S0[u,:,None]==S0[v,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((u[keep],v[keep])),axis=1),axis=0);hh,_=hit_pairs(T,T,pp,faceA=F0,faceB=F0);sets.append(({tuple(sorted(q))for q in hh},len(ii),len(pp),len(T)))
  x,y=sets;checks.append({'diag':diag,'actual_original_target_triangle_count':x[1],'actual_corrected_target_triangle_count':y[1],'actual_original_local_triangle_count':x[3],'actual_corrected_local_triangle_count':y[3],'actual_old_narrow_pairs':x[2],'actual_new_narrow_pairs':y[2],'actual_original_crossing_pairs':sorted(x[0]),'actual_corrected_crossing_pairs':sorted(y[0]),'actual_new_crossing_pairs':sorted(y[0]-x[0]),'actual_removed_crossing_pairs':sorted(x[0]-y[0])})
 held=any(q['actual_new_crossing_pairs']for q in checks)
 out={'schema':'anuxeve.ginkgo.dec28.actual_0460_source_local_collar_aabb','actual_transport_source_sha256':RECEIPT,'actual_original_source_key_sha256':rec['actual_original_key_sha256'],'actual_corrected_source_key_sha256':rec['actual_candidate_key_sha256'],'actual_all_potential_face_bounds_inspected':nall,'actual_union_selected_local_faces':len(ids),'actual_outside_target_aabb_faces_not_triangulated':nall-len(ids),'actual_target_face_count':int(target.sum()),'actual_local_target_group_rows':rows,'actual_checks':checks,'actual_held_new_crossings':held,'scope':'Distinct exact .460 source root shoulder and active direct-primary collar/proximal five shaft rings. All potential original/corrected face AABBs considered; only possible local intersections triangulated under old <40k cap. Whole old/new source wood, root grade, foliage and unsampled contact/native remain unqualified.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),nall,len(ids),held,[(len(c['actual_original_crossing_pairs']),len(c['actual_corrected_crossing_pairs']),len(c['actual_new_crossing_pairs']))for c in checks],flush=True)
if __name__=='__main__':main()
