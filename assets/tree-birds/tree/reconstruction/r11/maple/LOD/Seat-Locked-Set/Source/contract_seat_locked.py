"""Endpoint-only constrained Triangle LOD on one detached native Maple prototype."""
from collections import Counter,defaultdict
import heapq
import json
from pathlib import Path
import sys

import numpy as np
from guard import seat_guard

def make_edges(faces):
    c=defaultdict(set)
    for k,q in enumerate(faces):
        for a,b in ((q[0],q[1]),(q[1],q[2]),(q[0],q[2])):
            c[tuple(sorted((int(a),int(b))))].add(k)
    return c

def geometry(p,q):
    n=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]])
    return n,np.linalg.norm(n,axis=1)*.5

def solve(src,out):
    with np.load(src,allow_pickle=False) as f:
        xyz=f["xyz"].astype(np.float64);tri=f["tri"].copy();mat=f["mat"].copy()
    a0=tri.copy()
    m0=len(tri)
    area0=geometry(xyz,tri)[1]
    by_area=np.bincount(mat,weights=area0)
    now_area=by_area.copy()
    initial=make_edges(tri)
    boundary={edge for edge,q in initial.items() if len(q)==1}
    fixed={p for edge,q in initial.items() if len(q)!=2 or len({mat[f] for f in q})!=1 for p in edge}
    # Exact petiole/cuticle and hairs, plus proximity/incident lamina faces.
    assert set(np.unique(mat)) == {0,1,3}
    protect,guard_detail=seat_guard(xyz,tri,mat)
    fixed.update(int(x) for x in np.unique(tri[protect]))
    attached=defaultdict(set)
    for i,t in enumerate(tri):
        for p in t:attached[int(p)].add(i)
    for p,fs in attached.items():
        if len({mat[i] for i in fs})>1:fixed.add(p)
    live=np.ones(m0,dtype=bool)
    mesh_faces=m0;reason=Counter();snap={}
    ver=np.zeros(len(xyz),dtype=np.int32)
    def near(p):return {int(x) for q in attached[p] for x in tri[q]}-{int(p)}
    def put(heap,a,b):
        if a==b or a in fixed or b in fixed:return
        a,b=sorted((a,b));delta=xyz[a]-xyz[b];d=float(np.dot(delta,delta))
        heapq.heappush(heap,(d,a,b,int(ver[a]),int(ver[b])))
    heap=[]
    for a,b in initial:put(heap,a,b)
    visited=set()
    def opt(keep,kill,drop,common_material):
        other_ids=sorted(attached[kill]-drop)
        if not other_ids:return
        old=tri[other_ids];new=old.copy()
        new[new==kill]=keep
        # Existing triangles may be very thin, but a reduction may not create
        # new degenerate, inverted or greatly rotated surviving faces.
        if any(q[0]==q[1] or q[1]==q[2] or q[0]==q[2] for q in new): return
        nd,ar=geometry(xyz,new)
        od,oa=geometry(xyz,old)
        if np.min(ar)<=1e-14:return
        cosine=np.einsum("ij,ij->i",nd,od)/(4.0*ar*oa)
        if not np.isfinite(cosine).all() or min(cosine)<.8:return
        loss=np.zeros(len(by_area),dtype=float)
        for fi,newarea,oldarea in zip(other_ids,ar,oa):
            loss[mat[fi]]+=newarea-oldarea
        _,removed=geometry(xyz,tri[sorted(drop)])
        loss[common_material]-=sum(removed)
        active=by_area>0
        if np.any(np.abs((now_area[active]+loss[active])/by_area[active]-1)>.012):return
        # Avoid folding a substantial patch while keeping true boundary and
        # the exact position and signals of every retained source vertex.
        score=float(np.abs(ar-oa).sum()+.1*float((1.-cosine).sum())*oa.mean())
        return score,keep,kill,other_ids,new,loss
    targets=(.72,.58,.49,.40)
    def save(key):
        ff=tri[live]; mm=mat[live]; ids=np.unique(ff)
        conv=np.full(len(xyz),-1,dtype=np.int64)
        conv[ids]=np.arange(len(ids))
        loops=np.array([list(e) for e,q in make_edges(ff).items() if len(q)==1])
        expected=np.array(sorted(boundary));actual=np.array(sorted(map(tuple,loops.tolist())))
        assert np.array_equal(expected,actual), "open boundary source IDs changed"
        _,ar=geometry(xyz,ff)
        mat_area=np.bincount(mm,weights=ar,minlength=len(by_area))
        assert np.allclose(now_area,mat_area,rtol=1e-8,atol=1e-12)
        assert len({tuple(sorted(q)) for q in ff})==len(ff)
        assert np.all(live[protect]) and np.array_equal(tri[protect],a0[protect])
        assert np.array_equal(mat[live][np.isin(np.flatnonzero(live),np.flatnonzero(protect))],mat[protect])
        np.savez_compressed(out/(key+".npz"),xyz=xyz[ids].astype(np.float32),tri=conv[ff].astype(np.int32),mat=mm,
                            source_id=ids,source_face_id=np.flatnonzero(live),source_boundary_edges=expected)
        snap[key]=dict(triangles=len(ff),vertices=len(ids),open_boundary_exact=len(boundary),
                       relative_area=[float(b/a-1) if a else None for a,b in zip(by_area,mat_area)])
    todo=list(targets)
    while heap and mesh_faces>m0*targets[-1]:
        _,a,b,va,vb=heapq.heappop(heap)
        if va!=ver[a] or vb!=ver[b] or not attached[a] or not attached[b]:continue
        token=(a,b,va,vb)
        if token in visited:continue
        visited.add(token)
        drop=attached[a]&attached[b]
        if len(drop)!=2:continue
        if len({mat[x] for x in attached[a]|attached[b]})!=1:continue
        common=near(a)&near(b)
        opposite={int(j) for i in drop for j in tri[i]}-{a,b}
        if len(opposite)!=2 or common!=opposite:
            reason["topology_link_rejected"]+=1;continue
        cm=int(mat[next(iter(drop))])
        q=[r for r in (opt(a,b,drop,cm),opt(b,a,drop,cm)) if r]
        if not q:
            reason["area_or_normal_guard_rejected"]+=1;continue
        _,keep,kill,eids,floss,area_delta=min(q,key=lambda k:(k[0],k[1]))
        impacted=(near(keep)|near(kill)|{keep,kill})
        for i in drop:
            live[i]=False
            for j in tri[i]:attached[int(j)].remove(i)
        for i,new in zip(eids,floss):
            attached[kill].remove(i);attached[keep].add(i);tri[i]=new
        assert not attached[kill]
        mesh_faces-=len(drop);now_area+=area_delta
        for i in impacted:ver[i]+=1
        for i in impacted:
            for j in near(i):put(heap,i,j)
        while todo and mesh_faces<=m0*todo[0]:
            save("target-%03d"%round(todo.pop(0)*100))
    if not snap or mesh_faces!=next(reversed(snap.values()))["triangles"]:save("terminal")
    (out/"contraction.json").write_text(json.dumps(dict(source_triangles=m0,source_vertices=len(xyz),
          protected_boundary_edges=len(boundary),protected_vertices=len(fixed),
          seat_guard=guard_detail,locked_face_ids=np.flatnonzero(protect).tolist(),locked_stalk=int((mat==0).sum()),locked_hair=int((mat==3).sum()),locked_incident_lamina=int(((mat==1)&protect).sum()),accepted_contractions=(m0-mesh_faces)//2,
          rejection_counts=dict(reason),candidates=snap),indent=2)+"\n")
    print(json.dumps(snap,indent=2))

if __name__=="__main__":
    p=Path(sys.argv[2]);p.mkdir(exist_ok=False)
    solve(Path(sys.argv[1]),p)
