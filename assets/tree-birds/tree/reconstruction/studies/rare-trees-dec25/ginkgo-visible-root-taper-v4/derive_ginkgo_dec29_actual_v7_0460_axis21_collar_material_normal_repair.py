"""Distinct analytic least-movement real living source collar1 repair.
Prior measured axial rebind removed one of two relative orientation holds,
retained one face and had no strict crossing. Repair only exact original
three collar vertices of those two faces by a bounded constrained same
material-ring correction, preserve original shaft, root, branch clock and
all other vertices. Both diagonal normals + strict local cross checks.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--out-key',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.out_key.exists(),'fresh distinct source')
 prior=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Axis21-Collar-Rebind-Source.json','c108effbd7dc55008dc7d64bff16b122bcb937d549a274781833cb9e74345c0a');need(prior['actual_held']and prior['actual_candidate_checks'][0]['actual_new_relative_normal_holds']==[12855]and not any(x['actual_candidate_crossings']for x in prior['actual_candidate_checks']),'actual prior one remaining local normal hold')
 ref=W/'ginkgo-dec28-continuous-correction-transport-to0460/Ginkgo-Dec28-Actual-Transport-Age-0p460.f32le';key=W/'Ginkgo-Dec29-Actual-V7-0460-Axis21-Collar-Rebind.f32le';need(sha(ref)=='8351662fd21e7d589953f009651227f7397c4df0b5745e4c0ff6cca75c380ea8'and sha(key)==prior['actual_candidate_key_sha256'],'actual previous held same-age source');V=np.fromfile(ref,'<f4').reshape(-1,3);Q=np.fromfile(key,'<f4').reshape(-1,3)
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 def read(n,t):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original source topology');return np.fromfile(p,t)
 o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');c=np.asarray(prior['actual_original_collar1_source_vertex_ids'],np.int32);ids=np.intersect1d(c,np.r_[f[o[12854]:o[12854+1]],f[o[12855]:o[12855+1]]]);need(ids.tolist()==[501671,501672,501673],'actual exact same original affected collar material vertices')
 target=np.maximum.reduceat(np.isin(f,ids),o[:-1]);Fids=np.flatnonzero(target);faces=[f[o[k]:o[k+1]]for k in Fids];T=[];N=[]
 for d in (0,1):
  S,F=triangulate(faces,Fids,d);X=V[S].astype(float);n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);keep=np.linalg.norm(n,axis=1)>1e-11;T.append(S[keep]);N.append(n[keep])
 S=np.vstack(T);N=np.vstack(N);oldarea=np.linalg.norm(N,axis=1)
 # Local analytic solve in millimeters, with exact original vertex source.
 # Preserve non-target material. Need positive same-reference normal
 # direction with margin; change only three collared points within 3mm.
 base=Q[ids].astype(float);index={int(k):i for i,k in enumerate(ids)};J=np.vectorize(lambda z:index.get(int(z),-1))(S);P=Q[S].astype(float)
 def vertices(x):
  Y=P.copy();mask=J>=0;Y[mask]=base[J[mask]]+np.asarray(x).reshape(-1,3)[J[mask]]*.001;return Y
 def constraint(x):
  Y=vertices(x);n=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);return np.sum(n*N,axis=1)/(oldarea**2)-.03
 # Keep actual neighboring ring edge lengths near prior measured geometry;
 # regularization reduces local crease, not invented extra material.
 neigh=np.asarray([((np.flatnonzero(c==k)[0]-1)%len(c),(np.flatnonzero(c==k)[0]+1)%len(c))for k in ids],np.int32);adj=Q[c[neigh]].astype(float)
 def loss(x):
  X=base+np.asarray(x).reshape(-1,3)*.001
  orig=np.linalg.norm(base[:,None]-adj,axis=2);new=np.linalg.norm(X[:,None]-adj,axis=2)
  return float(np.sum(x*x)+.2*np.sum(((new-orig)*1000)**2))
 z=minimize(loss,np.zeros(9),method='SLSQP',bounds=[(-3.,3.)]*9,constraints=[{'type':'ineq','fun':constraint}],options={'maxiter':100,'ftol':1e-10});X=Q.copy();X[ids]=(base+z.x.reshape(-1,3)*.001).astype('<f4');need(np.all(np.isfinite(X[ids])) and np.array_equal(X[~np.isin(np.arange(len(X)),ids)],Q[~np.isin(np.arange(len(X)),ids)]),'actual only three original collar vertices')
 # Strict local source geometry audit. Exact original thresholds retained.
 bounds=[]
 for G in (V,Q,X):
  lo=np.minimum.reduceat(G[f],o[:-1],axis=0);hi=np.maximum.reduceat(G[f],o[:-1],axis=0);bounds.append((lo,hi))
 active=np.logical_or.reduce([np.sum(h-l>1e-9,axis=1)>=2 for l,h in bounds]);bb0=np.min([l[target].min(0)for l,h in bounds],axis=0)-1e-8;bb1=np.max([h[target].max(0)for l,h in bounds],axis=0)+1e-8;local=target|(active&np.logical_or.reduce([np.all((l<=bb1)&(h>=bb0),axis=1)for l,h in bounds]));Fids=np.flatnonzero(local);need(len(Fids)<40000,'prior bounded actual local face cap');faces=[f[o[k]:o[k+1]]for k in Fids]
 def hits(G,S,F):
  S0,F0,T0=valid(G,S,F);ii=np.flatnonzero(target[F0]);P=broad(T0[ii],T0,idx(T0));u,v=ii[P[:,0]],P[:,1];keep=(u!=v)&(F0[u]!=F0[v])&~np.any(S0[u,:,None]==S0[v,None,:],axis=(1,2));pp=np.unique(np.sort(np.column_stack((u[keep],v[keep])),axis=1),axis=0);H,_=hit_pairs(T0,T0,pp,faceA=F0,faceB=F0);return {tuple(sorted(q))for q in H},len(pp)
 rows=[]
 for d in (0,1):
  S,F=triangulate(faces,Fids,d);h0,n0=hits(V,S,F);h1,n1=hits(Q,S,F);h2,n2=hits(X,S,F)
  S0=V[S].astype(float);S1=X[S].astype(float);N0=np.cross(S0[:,1]-S0[:,0],S0[:,2]-S0[:,0]);N1=np.cross(S1[:,1]-S1[:,0],S1[:,2]-S1[:,0]);a0=np.linalg.norm(N0,axis=1);bad=target[F]&(a0>1e-11)&((np.linalg.norm(N1,axis=1)<=1e-11)|(np.sum(N0*N1,axis=1)<0));rows.append({'diag':d,'actual_new_relative_normal_holds':np.unique(F[bad]).tolist(),'actual_original_crossings':sorted(h0),'actual_prior_held_source_crossings':sorted(h1),'actual_candidate_crossings':sorted(h2),'actual_new_vs_original':sorted(h2-h0),'actual_narrow_pairs':n2})
 held=not z.success or any(q['actual_new_relative_normal_holds']or q['actual_new_vs_original']for q in rows);X.tofile(a.out_key);result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0460_axis21_collar_material_normal_repair','actual_prior_held_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Axis21-Collar-Rebind-Source.json'),'actual_prior_geometry_sha256':sha(key),'actual_candidate_geometry_sha256':sha(a.out_key),'actual_changed_original_collar_vertices':ids.tolist(),'actual_optimizer_success':bool(z.success),'actual_optimizer_message':str(z.message),'actual_max_source_delta_m':float(np.max(np.linalg.norm(X[ids]-Q[ids],axis=1))),'actual_candidate_checks':rows,'actual_held':held,'scope':'Distinct original three material collar1 points least-motion positive-relative-normal constrained correction, actual both-diagonal normal and strict near-geometry crossings. Original source shaft/root/all other geometry/clocks unchanged; no full canopy/other-area/native optics claim.'};a.out.open('x').write(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.out_key),held,result['actual_max_source_delta_m'],flush=True)
if __name__=='__main__':main()
