#!/usr/bin/env python3
"""Exact local source geometry from actual original/current wood() implementation.
Only eight original trunk/root axes are evaluated after the full authored
hierarchy/socket/phase setup. Full actual adult equivalence is checked first.
All twenty original shape key dates + nineteen actual linear interpolation
midpoints are then physically checked. This is not native/render or exhaustive
continuous collision acceptance."""
import argparse,copy,hashlib,json,time,sys
from pathlib import Path
import numpy as np
from audit_reconstructed_basal_roots import need,ground,sha
KEYS=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.)
def exact_local(p):
    """No substitute root evaluation: call the exact immutable source wood()
    method with terminal root-only domain, whose trunk/root states do not
    depend on subsequent axes. All original trunk-child data still present."""
    roots=[q for q in p.axes if q.order==-1]
    need(len(roots)==7 and [q.id for q in roots]==list(range(1,8)),"first seven actual root axes")
    need(all(q.parent==0 for q in roots),"actual roots directly stem-hosted")
    low=p.axes[0];num_ring=p.offset[7]+p.axes[7].rings*p.axes[7].sides
    group=np.zeros(p._all_vertices,dtype=np.int16)
    group[:13*low.sides]=1
    for b in roots:
        group[p.offset[b.id]:p.offset[b.id]+b.rings*b.sides]=b.id+1
        for lo in p.collar_offsets[b.id]:group[lo:lo+b.sides]=b.id+1
    raw=p._keep[group[p._keep]>0]
    local_dense=np.full(p._all_vertices,-1,dtype=np.int32);local_dense[raw]=np.arange(len(raw),dtype=np.int32)
    q=copy.copy(p);q.axes=p.axes[:8];q.ring_vertices=num_ring
    q._idx=p._idx[:num_ring];q._cos=p._cos[:num_ring];q._sin=p._sin[:num_ring];q._mod=p._mod[:num_ring]
    q._keep=raw;q._cached_age=None;q._cached_state=None
    full=p.wood(1.);test=q.wood(1.)
    need(np.array_equal(test,full[p._dense[raw]]),"exact all actual adult local source vertices")
    del full
    # Actual source faces mapped through the same real unchanged raw domain.
    triangles=[];roles=[];face_ids=[]
    for i,f in enumerate(p.faces):
        ids=p._keep[list(f)]
        if not np.all(group[ids]>0):continue
        ds=local_dense[ids];role=int(group[ids].max())
        for j in range(1,len(ds)-1):
            triangles.append([ds[0],ds[j],ds[j+1]]);roles.append(role);face_ids.append(i)
    ring={b.id:local_dense[np.arange(p.offset[b.id],p.offset[b.id]+b.rings*b.sides)].reshape(b.rings,b.sides) for b in roots}
    need(all(np.all(x>=0) for x in ring.values()),"all actual root tube ring vertices")
    return q,np.asarray(triangles,np.int32),np.asarray(roles,np.int16),np.asarray(face_ids,np.int32),ring,len(raw)
def broad_pairs(T,S,R,F):
    """Actual AABB overlap pairs, excluding shared source vertices and pairs
    exclusively on trunk skin. Strict positive crossing is tested next."""
    lo=T.min(1);hi=T.max(1);N=len(T);pairs=[]
    area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-11
    for i in range(0,N,128):
        j=min(i+128,N);r=np.arange(i,j)[:,None];c=np.arange(N)[None,:]
        ok=(r<c)&area[i:j,None]&area[None,:]&((R[i:j,None]>1)|(R[None,:]>1))&(F[i:j,None]!=F[None,:])
        for z in range(3):ok&=(lo[i:j,z,None]<hi[None,:,z]+1e-9)&(hi[i:j,z,None]>lo[None,:,z]-1e-9)
        a,b=np.nonzero(ok);a+=i
        if len(a)==0:continue
        shared=(S[a,:,None]==S[b,None,:]).any((1,2))
        if np.any(~shared):pairs.append(np.stack((a[~shared],b[~shared]),axis=1))
    return np.concatenate(pairs) if pairs else np.empty((0,2),np.int64)
def segtri(A,B,T):
    """Strict interior Moller-Trumbore transverse crossing for exact source
    segment vs triangle. Endpoint and coplanar tangency are not claimed."""
    d=B-A;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0]
    h=np.cross(d,e2);det=np.einsum("ij,ij->i",e1,h)
    scale=np.linalg.norm(d,axis=1)*np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1)
    ok=np.abs(det)>np.maximum(1e-15,1e-8*scale)
    inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=A-T[:,0]
    u=np.einsum("ij,ij->i",s,h)*inv;q=np.cross(s,e1)
    v=np.einsum("ij,ij->i",d,q)*inv;t=np.einsum("ij,ij->i",e2,q)*inv
    eps=1e-6
    return ok&(u>eps)&(v>eps)&(u+v<1.-eps)&(t>eps)&(t<1.-eps)
def intersections(V,S,R,F):
    t=V[S].astype(float);pairs=broad_pairs(t,S,R,F)
    if not len(pairs):return {"aabb_pairs":0,"transverse_triangle_pairs":0,"role_pairs":{},"witnesses":[]}
    a,b=pairs.T;A=t[a];B=t[b];cross=np.zeros(len(pairs),bool)
    for k in range(3):
        cross|=segtri(A[:,k],A[:,(k+1)%3],B)|segtri(B[:,k],B[:,(k+1)%3],A)
    hit=pairs[cross];roles={}
    for x,y in hit:
        z="%d:%d"%tuple(sorted((int(R[x]),int(R[y]))));roles[z]=roles.get(z,0)+1
    return {"aabb_pairs":len(pairs),"transverse_triangle_pairs":len(hit),"role_pairs":roles,
        "witnesses":[{"face_a":int(F[x]),"face_b":int(F[y]),"role_a":int(R[x]),"role_b":int(R[y])} for x,y in hit[:12]]}
def grades(V,rings):
    rows=[]
    for bid,idx in rings.items():
        q=V[idx].astype(float);h=q[...,2]-ground(q)
        d=2*np.max(np.linalg.norm(q-q.mean(1)[:,None,:],axis=2),axis=1)
        vis=(h.max(1)>.005)&(d>.001)
        floating=vis&(h.min(1)>.003)
        rows.append({"axis":bid,"visible":int(vis.sum()),"floating":int(floating.sum()),"max_float_m":float(h.min(1)[floating].max()) if floating.any() else 0.,"crest_m":float(h.max()),"tip_m":float(h[-1].max())})
    return {"floating":sum(r["floating"] for r in rows),"max_float_m":max(r["max_float_m"] for r in rows),"root_rows":rows}
def evaluate(p):
    q,S,R,F,ring,n=exact_local(p)
    keys=[q.wood(a) for a in KEYS]
    print("actual stock/candidate local key equality and 20 keys:",n,len(S),flush=True)
    samples=[]
    for i,a in enumerate(KEYS):
        samples.append((f"key-{i:02d}",a,keys[i]))
        if i+1<len(KEYS):samples.append((f"mid-{i:02d}",(a+KEYS[i+1])*.5,(keys[i]*.5+keys[i+1]*.5)))
    out=[]
    for name,age,V in samples:
        c=intersections(V,S,R,F);g=grades(V,ring)
        out.append({"sample":name,"age_parameter":age,"collision":c,"grades":g})
        print(name,age,c["transverse_triangle_pairs"],g["floating"],flush=True)
    return {"exact_adult_full_local_match":True,"local_vertices":n,"local_triangles":len(S),"samples":out}
def main():
    a=argparse.ArgumentParser();a.add_argument("--species",choices=("sweetgum","ginkgo"),required=True);a.add_argument("--stock",type=Path,required=True);a.add_argument("--out",type=Path,required=True);q=a.parse_args()
    need(not q.out.exists(),"fresh source-only immutable output")
    base=Path(__file__).resolve().parent;sys.path[:0]=[str(q.stock.resolve()),str(base)]
    from botanical_presets import SPEC
    from cambial_geometry import CambialPlant as Old
    from reconstructed_cambial_geometry import CambialPlant as New
    t=time.monotonic();old=Old(SPEC[q.species]);old_result=evaluate(old);del old
    new=New(SPEC[q.species]);new_result=evaluate(new);del new
    held=[]
    for o,n in zip(old_result["samples"],new_result["samples"]):
        if n["collision"]["transverse_triangle_pairs"]>o["collision"]["transverse_triangle_pairs"] or n["grades"]["floating"]>0:
            held.append({"sample":n["sample"],"age":n["age_parameter"],"old_crossing":o["collision"]["transverse_triangle_pairs"],"new_crossing":n["collision"]["transverse_triangle_pairs"],"old_floating":o["grades"]["floating"],"new_floating":n["grades"]["floating"]})
    out={"species":q.species,"scope":"Actual source key/linear midpoint transverse local triangle and grade tests; coplanar tangencies and other geometry not certified. No Blender or optical claim.","source_sha256":sha(base/"reconstructed_cambial_geometry.py"),"stock_source_sha256":sha(q.stock/"cambial_geometry.py"),"old":old_result,"candidate":new_result,"held_samples":held,"no_regression_and_no_floating":not held,"elapsed_s":time.monotonic()-t}
    with q.out.open("x") as f:json.dump(out,f,indent=2,sort_keys=True);f.write("\n")
    print("actual source lifecycle receipt",sha(q.out),"holds",len(held),flush=True)
    if held:sys.exit(3)
if __name__=="__main__":main()
