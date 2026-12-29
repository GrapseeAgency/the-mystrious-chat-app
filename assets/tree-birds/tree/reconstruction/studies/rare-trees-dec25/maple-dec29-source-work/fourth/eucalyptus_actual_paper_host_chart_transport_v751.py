"""Exact physical transport of paired V7463/V748 paper source surface from
replayed source host chart into actual native same-date host chart. Each
row's literal four host IDs/bilinear weights retained. No artist-fit offset,
no contact-predicate change. Independent native check required.
"""
import hashlib,json
from pathlib import Path
import numpy as np
SRC='94141edfddaa200d1d5d7ff36fc4c6ee3aa43a7838405b1cd42c0b585368bff0'
NATIVE='a94ada5dda099cc4f866127f5dc662c93338d0800cb4df72055c6bcaf6fb40dc'
def H(v):return hashlib.sha256(np.asarray(v,'<f8').tobytes()).hexdigest()
def unit(a):
    n=np.linalg.norm(a,axis=-1,keepdims=True);assert np.all(n>1e-13);return a/n
def frame(host,I,wt):
    v=host[I];f=wt[:,2]+wt[:,3];g=wt[:,1]+wt[:,2];assert np.all((f>=0)&(f<=1))and np.all((g>=0)&(g<=1))
    du=(v[:,1]-v[:,0])*(1-f[:,None])+(v[:,2]-v[:,3])*f[:,None];ds=(v[:,3]-v[:,0])*(1-g[:,None])+(v[:,2]-v[:,1])*g[:,None];seat=np.einsum('ijk,ij->ik',v,wt)
    rings=host[:336*64].reshape(336,64,3);cent=rings.mean(1);c=np.einsum('ijk,ij->ik',cent[I//64],wt);rad=seat-c;n=unit(np.cross(du,ds));n*=np.where(np.einsum('ij,ij->i',n,rad)<0,-1.,1.)[:,None];u=unit(du);v=unit(np.cross(n,u));F=np.stack((u,v,n),axis=2);assert np.max(np.abs(np.einsum('nji,njk->nik',F,F)-np.eye(3)))<1e-12 and np.min(np.linalg.det(F))>.999999999
    return seat,F
def map_paper(row,source_host,actual_host,expect_native=True):
    assert H(source_host)==SRC
    if expect_native:assert H(actual_host)==NATIVE
    I=np.asarray(row['actual_host_vertex_indices'],'i4');wt=np.asarray(row['actual_host_vertex_weights'],'f8');V=np.asarray(row['actual_vertices'],'f8');M=len(I);assert M==275 and V.shape==(2*M,3) and np.max(np.abs(wt.sum(1)-1))<1e-12
    a,F=frame(source_host,I,wt);b,G=frame(actual_host,I,wt);R=G@np.swapaxes(F,1,2);assert np.min(np.linalg.det(R))>.999999999;U=np.concatenate((b+np.einsum('nij,nj->ni',R,V[:M]-a),b+np.einsum('nij,nj->ni',R,V[M:]-a)))
    thick0=np.linalg.norm(V[M:]-V[:M],axis=1);thick1=np.linalg.norm(U[M:]-U[:M],axis=1);assert np.max(np.abs(thick0-thick1))<1e-12
    T=np.asarray(row['faces'],'i4');assert T.shape[1]==3;edge=np.vstack((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]));d0=np.linalg.norm(V[edge[:,0]]-V[edge[:,1]],axis=1);d1=np.linalg.norm(U[edge[:,0]]-U[edge[:,1]],axis=1);assert np.min(d0)>1e-10;ratio=d1/d0
    # Real physical mapping must not excessively stretch or invert an
    # original strip. Same prior geometry limits, stronger check .80–1.20.
    assert ratio.min()>=.80 and ratio.max()<=1.20,(row['id'],float(ratio.min()),float(ratio.max()))
    old=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);cur=np.cross(U[T[:,1]]-U[T[:,0]],U[T[:,2]]-U[T[:,0]]);assert np.all(np.linalg.norm(old,axis=1)>1e-14)and np.all(np.linalg.norm(cur,axis=1)>1e-14)
    core=np.tile(np.arange(M),2);rot=R[core[T[:,0]]];expected=np.einsum('nij,nj->ni',rot,unit(old));dot=np.einsum('ij,ij->i',expected,unit(cur));assert np.min(dot)>0,(row['id'],float(np.min(dot)))
    q=dict(id=row['id'],actual_source_host_sha256=H(source_host),actual_native_host_sha256=H(actual_host),actual_original_host_chart_vertex_count=M,actual_max_chart_seat_discrepancy_m=float(np.max(np.linalg.norm(b-a,axis=1))),actual_max_paper_vertex_transport_m=float(np.max(np.linalg.norm(U-V,axis=1))),actual_paired_thickness_error_m=float(np.max(np.abs(thick0-thick1))),actual_edge_ratio=[float(ratio.min()),float(ratio.max())],actual_min_transported_triangle_dot=float(dot.min()),actual_mapped_f64_sha256=H(U),actual_mapped_f32_sha256=hashlib.sha256(U.astype('<f4').tobytes()).hexdigest())
    return U,q
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('living',type=Path);p.add_argument('prior',type=Path);p.add_argument('six',type=Path);p.add_argument('out',type=Path);a=p.parse_args();v=np.frombuffer(a.living.read_bytes(),'<f4').reshape(9,-1,3);u=23/45;src=v[4].astype('f8')*(1-u)+v[5].astype('f8')*u;assert H(src)==SRC;rows=json.loads(a.prior.read_bytes())+json.loads(a.six.read_bytes());assert len(rows)==7;report=[]
    for r in rows:
        mapped,q=map_paper(r,src,src,expect_native=False);original=np.asarray(r['actual_vertices'],'f8');err=float(np.max(np.abs(mapped-original)));assert err<1e-12;q['identical_host_identity_max_error_m']=err;report.append(q)
    a.out.write_text(json.dumps(dict(scope='Pure physical mapping identity check all seven source sheets; exact actual native host hash differs, local native coordinate values not available outside root; no new native contact claim.',native_host_prior_sha256=NATIVE,source_host_sha256=SRC,actual_source_identity_rows=report),sort_keys=True,indent=2)+'\n')
