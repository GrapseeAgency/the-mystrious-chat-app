"""Independent silhouette / source-value comparison for endpoint-only native LOD."""
import hashlib
import json,math
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
from verify_leaf_lod import geometry, mask, metric, sha, VIEWS, LEAF_CHORD_PX, PANEL_PX, SS

def samples(p,t,n=10):
    v=p[t]
    weights=np.array([[i/n,j/n,(n-i-j)/n] for i in range(n+1) for j in range(n+1-i)])
    return np.unique(np.einsum("wc,fcq->fwq",weights,v).reshape(-1,3),axis=0)

def edges(t):
    u=np.sort(np.vstack((t[:,[0,1]],t[:,[0,2]],t[:,[1,2]])),axis=1)
    q,n=np.unique(u,axis=0,return_counts=True)
    return q[n==1]

def main(s,out):
    xyz,tri,mat=geometry(s)
    reference=samples(xyz,tri)
    rt=cKDTree(reference)
    center=xyz.mean(axis=0);c=xyz-center
    _,b=np.linalg.eigh(np.cov(c.T));h,u=b[:,2],b[:,1];n=np.cross(h,u)
    chord=float(np.ptp(c@h)); pxscale=LEAF_CHORD_PX/chord
    scale=pxscale*SS;res=int((LEAF_CHORD_PX+10)*SS);off=np.ones(2)*res*.5
    frames=[]
    for a,v in VIEWS:
        w=n+h*math.tan(math.radians(a))+u*math.tan(math.radians(v));w/=np.linalg.norm(w)
        r=h-w*np.dot(h,w);r/=np.linalg.norm(r);uu=np.cross(w,r);cu=np.column_stack((r,uu))
        frame=mask(c@cu,tri,scale,off,res)
        frames.append(([a,v],cu,frame))
    src_edge=edges(tri)
    result={}
    for f in sorted(out.glob("*.npz")):
        p,t,m=geometry(f)
        with np.load(f,allow_pickle=False) as d:keep,face_id=d["source_id"],d["source_face_id"]
        boundary=edges(keep[t])
        assert np.array_equal(src_edge,boundary)
        assert np.array_equal(xyz[keep],p) and np.array_equal(mat[face_id],m)
        pts=samples(p,t)
        forward=cKDTree(pts).query(reference,workers=2)[0]*pxscale
        reverse=rt.query(pts,workers=2)[0]*pxscale
        shape=[dict(view=angles,**metric(before,mask((p-center)@cu,t,scale,off,res)))
               for angles,cu,before in frames]
        def stat(x):return dict(max_px=float(x.max()),p95_px=float(np.quantile(x,.95)),p99_px=float(np.quantile(x,.99)),samples=len(x))
        calibrated_guard=dict(
            minimum_non_edge_view_iou=min(x["iou"] for x in shape[:7])>=.975,
            face_on_iou=shape[0]["iou"]>=.99,
            maximum_mask_delta_px=max(x["max_boundary_displacement_assumed_pixels"] for x in shape)<=.25,
            both_surface_sample_nearest_px=bool(max(forward.max(),reverse.max())<=.25),
            reduction_at_least_half=len(t)*2 <= len(tri))
        result[f.stem]=dict(triangles=len(t),vertices=len(p),digest=sha(f),boundary_exact=len(boundary),
           all_retained_vertices_exact=True,face_material_assignment_from_original_exact=True,
           views=shape,forward=stat(forward),reverse=stat(reverse),diagnostic_guard=calibrated_guard)
        print(f.stem,len(t),min(x["iou"] for x in shape),max(forward.max(),reverse.max()),calibrated_guard)
    accepted=[k for k,v in result.items() if all(v["diagnostic_guard"].values())]
    chosen=min(accepted,key=lambda x:result[x]["triangles"]) if accepted else None
    receipt=dict(geometry_source_sha256=sha(s),detached_leaf_chord_assumed_px=LEAF_CHORD_PX,
        assumed_panel_height_px=PANEL_PX,source_triangles=len(tri),projection_views=VIEWS,selected=chosen,
        sampling_description="Nearest sampled point on triangulated surfaces (66 barycentric samples/triangle before dedup), not a certified full continuous Hausdorff bound.",
        stages=result)
    target=out/"comparison.json";assert not target.exists()
    target.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
    print("MAPLE_CONTRACTION_SELECTED",chosen)
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
