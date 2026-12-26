"""Strict mature-source triangle screen on fresh independent Maple graph.
Actual triangle intersections only; shared welded vertices excluded.
No native/growth or visual claim. Candidate pairs by bounding boxes and tree.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def intersections(P,Q):
    # Vectorized segment–triangle crossing. Strict interior barycentric
    # bounds avoid coincident shared boundaries; tangent contacts held apart.
    eps=1e-9;q0,q1,q2=Q[:,0],Q[:,1],Q[:,2];e1=q1-q0;e2=q2-q0;out=np.zeros(len(P),bool)
    for k in range(3):
        a=P[:,k];d=P[:,(k+1)%3]-a;h=np.cross(d,e2);det=np.sum(e1*h,axis=1);ok=np.abs(det)>1e-15;iv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=a-q0;u=np.sum(s*h,axis=1)*iv;r=np.cross(s,e1);v=np.sum(d*r,axis=1)*iv;t=np.sum(e2*r,axis=1)*iv
        out|=ok&(u>eps)&(v>eps)&(u+v<1-eps)&(t>eps)&(t<1-eps)
    return out

def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();r=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==r['actual_local_source_geometry_sha256'];X=json.loads(raw);V=np.array(X['wood_vertices'],'f8');T=[];owner=[]
    for f,o in zip(X['wood_faces'],X['wood_face_owner']):
        for j in range(1,len(f)-1):T.append([f[0],f[j],f[j+1]]);owner.append(o)
    T=np.array(T,dtype=np.int32);owner=np.array(owner,dtype=np.int32);P=V[T];c=P.mean(1);bb0=P.min(1);bb1=P.max(1);rad=np.linalg.norm(P-c[:,None,:],axis=2).max(1);tree=cKDTree(c);rmax=rad.max();hit=[];count=0;tested=0;shared=0
    # Query each actual triangle against bounding sphere of neighbor;
    # filter exact AABBs and owner pairs, then actual strict crossings.
    for lo in range(0,len(P),1024):
        hi=min(len(P),lo+1024);cands=tree.query_ball_point(c[lo:hi],rad[lo:hi]+rmax)
        I=[];J=[]
        for a,ls in enumerate(cands,lo):
            for b in ls:
                if b<=a or owner[a]==owner[b]:continue
                I.append(a);J.append(b)
        if not I:continue
        I=np.asarray(I,dtype=np.int32);J=np.asarray(J,dtype=np.int32);ok=(np.sqrt(np.sum((c[I]-c[J])**2,axis=1))<=rad[I]+rad[J]);ok&=np.all(bb1[I]>=bb0[J],axis=1)&np.all(bb1[J]>=bb0[I],axis=1);I=I[ok];J=J[ok];count+=len(I)
        share=np.any(T[I,:,None]==T[J,None,:],axis=(1,2));shared+=int(share.sum());I=I[~share];J=J[~share];tested+=len(I)
        if not len(I):continue
        c0=intersections(P[I],P[J])|intersections(P[J],P[I]);hit.extend((int(a),int(b),int(owner[a]),int(owner[b]))for a,b in zip(I[c0],J[c0]))
    pair={}
    for i,j,a,b in hit:pair.setdefault(tuple(sorted((a,b))),[]).append([i,j])
    records=[dict(axis_pair=list(k),strict_source_triangle_crossings=len(v),first_tri_indices=v[0])for k,v in pair.items()];out.mkdir(mode=0o700);proof=dict(scope='Strict mature wood source triangle intersections across distinct axes; actual shared vertices excluded. Output held if any crossing. No native, growth, coplanar/tangent or visually accepted claim.',source_geometry_sha256=H(raw),actual_source_triangles=len(T),actual_bounding_aabb_pairs=count,actual_shared_vertex_pairs_excluded=shared,actual_distinct_axis_triangle_pairs_tested=tested,actual_source_strict_crossing_count=len(hit),actual_axis_pair_count=len(pair),actual_intersecting_axis_pairs=records,actual_candidate_ready=len(hit)==0);(out/('source-proof.json'if not hit else 'held-proof.json')).write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_intersecting_axis_pairs'},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.out)
