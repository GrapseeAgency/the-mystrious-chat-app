"""Additive tiny root-crown correction on the literal V174 logical native
state (original325 V141 keys plus prior235 source sparse cambial keys).
Only truly biologically altered original root/collar vertices eligible."""
import argparse,hashlib,json,concurrent.futures,multiprocessing
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v172 import pose as old
from maple_source_age_pose_and_organ_clock_v175 import pose as new
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def init(D,ids):
 global G,I;G=D;I=ids
def one(a):
 v,_,_=new(G,a);o,_,_=old(G,a);return v[I].astype('f4'),o[I].astype('f4')
def interp(A,K,a):
 j=min(len(A)-2,max(0,int(np.searchsorted(A,a,'right')-1)));u=np.clip((a-A[j])/(A[j+1]-A[j]),0,1);return K[j].astype('f8')*(1-u)+K[j+1].astype('f8')*u
def main(cache,face,agecache,prior,proof,out):
 assert not out.exists();r=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(r);q=json.loads(proof.read_bytes());assert q['actual_candidate_ready'];p=json.loads((agecache/'source-proof.json').read_bytes());P=json.loads((prior/'source-proof.json').read_bytes());assert H(r)==p['actual_source_geometry_sha256']==P['actual_parent_original_geometry_sha256']
 n=len(D['wood_vertices']);kpath=agecache/'native-age-key-poses.f32';assert hashlib.file_digest(kpath.open('rb'),'sha256').hexdigest()==p['actual_key_data_sha256'];K=np.memmap(kpath,'<f4','r').reshape(-1,n,3);A=np.asarray([x['age']for x in p['actual_native_key_age_rows']]);pb=(prior/'early-basal-crown-sparse-targets.f32').read_bytes();pi=(prior/'actual_sparse_original_indices.json').read_bytes();assert H(pb)==P['actual_new_sparse_target_sha256']and H(pi)==P['actual_sparse_original_source_indices_sha256'];orig=np.asarray(json.loads(pi));PK=np.frombuffer(pb,'<f4').reshape(-1,len(orig),3);PA=np.asarray([x['age']for x in P['actual_key_age_rows']]);assert len(K)==325 and len(PK)==236 and 2.6 in PA
 f=json.loads((face/'temporal-face-schedule.json').read_bytes());vb=np.full(n,np.inf)
 for x in f:
  for i in x['face']:vb[i]=min(vb[i],x['start'])
 possible=np.flatnonzero(vb<2.6);strict={x['age']for x in q['actual_source_rows']if .55<=x['age']<=2.6}|{.55,.65,.73,.78,.80,.82,.8288214853744182,.85,.9,1.10,1.4,1.8,2.,2.2,2.4,2.6};ages=sorted(set(strict)|{x for x in PA if x<=2.6}|{x['age']for x in P['actual_source_combined_error_rows']if x['age']<=2.6});assert ages[0]==.55 and ages[-1]==2.6
 newp=[];oldp=[]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2,mp_context=multiprocessing.get_context('fork'),initializer=init,initargs=(D,possible))as pool:
  for j,(v,o)in enumerate(pool.map(one,ages,chunksize=2)):
   newp.append(v);oldp.append(o)
   if j%20==0:print('actual V175 low-root source pose',j,len(ages),flush=True)
 N=np.asarray(newp);O=np.asarray(oldp);changed=np.any(N!=O,axis=(0,2));eligible=possible[changed];assert len(eligible)>0 and len(eligible)<len(possible);N=N[:,changed].astype('f8');O=O[:,changed].astype('f8');b=K[0,eligible].astype('f8');ix=np.searchsorted(orig,eligible);assert np.array_equal(orig[ix],eligible);baseprior=K[0,orig[ix]].astype('f8');prior_native=[];delta=[];vis=[]
 for j,a in enumerate(ages):
  a0=interp(A,K[:,eligible,:],a);a1=interp(PA,PK[:,ix,:],a)-baseprior;v=a0+a1;prior_native.append(v);d=N[j]-v;bio=np.any(N[j]!=O[j],axis=1);
  # Correct actual prior raw native interpolation for every affected root
  # vertex, even at a newly sampled pose where the biological difference
  # is locally zero. Old 2.4-year interpolation was 1.914mm off.
  if a in (.55,2.6):d[:]=0.
  assert a!=2.6 or np.max(np.abs(d))==0.;target=(b+d).astype('f4');delta.append(target.astype('f8')-b);vis.append(np.flatnonzero(vb[eligible]<a))
 prior_native=np.asarray(prior_native);delta=np.asarray(delta);assert np.max(np.abs(delta[-1]))==0
 def err(i,j,k):
  u=0 if i==j else (ages[k]-ages[i])/(ages[j]-ages[i]);d=delta[i]*(1-u)+delta[j]*u;z=vis[k];return float(np.max(np.linalg.norm(prior_native[k,z]+d[z]-N[k,z],axis=1)))if len(z)else 0.
 keys={i for i,a in enumerate(ages)if a in strict};fixed=sorted(keys);todo=list(zip(fixed[:-1],fixed[1:]));limit=.00056
 for i in range(len(ages)):assert err(i,i,i)<=limit+1e-6,(ages[i],err(i,i,i))
 while todo:
  a,z=todo.pop()
  if z-a<2:continue
  e,k=max((err(a,z,j),j)for j in range(a+1,z))
  if e>limit:keys.add(k);todo.extend(((a,k),(k,z)))
 chosen=sorted(keys);rows=[];ma=0.
 for i,j in zip(chosen[:-1],chosen[1:]):
  for k in range(i,j):
   e=err(i,j,k);ma=max(ma,e);rows.append(dict(age=ages[k],actual_source_root_combined_native_geometry_error_m=e))
 assert ma<=limit+1e-6
 targets=(b[None,:,:]+delta[chosen]).astype('<f4');blob=targets.tobytes();idx=J(eligible.tolist());out.mkdir(mode=0o700);(out/'actual_sparse_original_indices.json').write_bytes(idx);(out/'early-basal-crown-sparse-targets.f32').write_bytes(blob)
 q=dict(scope='V1752 actual source lower crown sparse additive correction over full literal old325+235 V174 native-key source state. Only truly biologically changed original early root/collar vertices eligible, exact zero from2.6y, source sampled not native.',actual_candidate_ready=True,actual_parent_v174_native_sha256='cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e',actual_old325_original_source_sha256=p['actual_key_data_sha256'],actual_old235_sparse_source_sha256=P['actual_new_sparse_target_sha256'],actual_source_root_proof_sha256=H(proof.read_bytes()),actual_all_source_age_targets=len(ages),actual_sparse_eligible_vertex_count=len(eligible),actual_sparse_original_source_indices_sha256=H(idx),actual_new_sparse_key_count=len(chosen)-1,actual_key_age_rows=[dict(age=ages[i],actual_sparse_key_sha256=H(targets[j].tobytes()))for j,i in enumerate(chosen)],actual_new_sparse_target_sha256=H(blob),actual_new_sparse_target_bytes=len(blob),actual_worst_combined_sampled_geometry_error_m=ma,actual_source_combined_error_rows=rows,actual_sparse_interpolant_correction_exact_zero_from_age=2.6);(out/'source-proof.json').write_bytes(J(q));print({k:v for k,v in q.items()if k not in ('actual_key_age_rows','actual_source_combined_error_rows')},flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','face','agecache','prior','proof','out')];a=p.parse_args();main(a.cache,a.face,a.agecache,a.prior,a.proof,a.out)
