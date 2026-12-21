"""Independent check of f420 loose wrap geometry, not the Blender fit routine."""
from collections import Counter
from pathlib import Path
import hashlib,json,sys
import numpy as np
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tris(q):
    return np.array(q["xyz"],dtype=np.float64)[np.array([(f[0],f[i],f[i+1]) for f in q["faces"] for i in range(1,len(f)-1)])]
def hit(P,Q,Tr):
    A,B,C=Tr.transpose(1,0,2)
    d=Q-P;u=B-A;v=C-A;w=P-A;e=np.cross(d,v);r=np.cross(w,u)
    dot=lambda a,b:(a*b).sum(axis=-1)
    det=dot(u,e);ok=np.abs(det)>1.e-15
    z=np.where(ok,det,1.);s=dot(w,e)/z;t=dot(d,r)/z;k=dot(v,r)/z
    return bool(np.any(ok&(s>=-1e-10)&(t>=-1e-10)&(s+t<=1+1e-10)&(k>=-1e-10)&(k<=1+1e-10)))
def audit(path,route_path):
    require(sha(path)=="b99ca74039c4c80266dafe51e8a7a697c5fea2c75d66f713f51d9090d700574a","wrong f420 source")
    require(sha(route_path)=="3bb0b80520741b24456366dd6bbf25be82e1359bd0612000d473505e2ec47737","wrong final collision-free route")
    a=json.loads(Path(path).read_bytes());r=json.loads(Path(route_path).read_bytes())
    idx={x["name"]:x for x in a["native_actors"]};m=r["mesh"];tt=tris(m)
    edges=Counter(tuple(sorted((i,j))) for p in m["faces"] for i,j in zip(p,p[1:]+p[:1]))
    require(set(edges.values())=={2},"non-manifold wrap mesh")
    vol=np.einsum("ij,ij->i",tt[:,0],np.cross(tt[:,1],tt[:,2])).sum()*1.e9/6
    require(vol>0,"wrong orientation or zero signed volume")
    coll={}
    for n in [r["wood"],r["rail"],*r["additional_native_neighbor_candidates"]]:
        native=tris(idx[n]);lo=native.min(axis=1);hi=native.max(axis=1);pairs=0;hits=0
        for t in tt:
            near=native[np.all(lo<=t.max(axis=0)+1.e-9,axis=1)&np.all(hi>=t.min(axis=0)-1.e-9,axis=1)]
            pairs+=len(near)
            if len(near) and (any(hit(t[i],t[(i+1)%3],near) for i in range(3)) or any(any(hit(k[i],k[(i+1)%3],t[None,:]) for i in range(3)) for k in near)):
                hits+=1
        coll[n]={"candidate_aabb_triangle_pairs":int(pairs),"proper_intersection_strap_triangles":hits}
        require(hits==0,"wrap faces cross an original actor: "+n)
    return {"method":"Independent AABB-filtered triangle edge intersection (non-coplanar exact arithmetic thresholds), with directed test in both directions. Not a substitute for clearance proof or Blender BVH comparison.",
            "vertices":len(m["xyz"]),"quad_faces":len(m["faces"]),"closed_manifold_edges":len(edges),"signed_volume_mm3":float(vol),"scoped_collision_counts":coll}
if __name__=="__main__":
    require(len(sys.argv)==3,"pass exact f420 geometry extraction and exact verified loose wrap")
    print(json.dumps(audit(*sys.argv[1:]),ensure_ascii=False,indent=2))
