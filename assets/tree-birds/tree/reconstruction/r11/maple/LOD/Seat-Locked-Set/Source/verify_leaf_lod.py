"""Detached mesh mask/3D surface comparison; no beauty or Profile render claim."""
from hashlib import file_digest
import itertools
import json, math
from pathlib import Path
import sys

import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt

# Explicit art-review assumption, not a renderer triangle or visibility budget.
PANEL_PX=168
LEAF_CHORD_PX=12.0
SS=64
VIEWS=((0,0),(25,0),(-25,0),(0,25),(0,-25),(40,30),(-40,-30),(65,0),(0,65))

def geometry(path):
    with np.load(path,allow_pickle=False) as data:
        p,t,m=(data[k] for k in ("xyz","tri","mat"))
    assert p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all()
    assert t.ndim==2 and t.shape[1]==3 and t.min()>=0 and t.max()<len(p)
    assert m.shape==(len(t),)
    return p.astype(float),t,m

def mask(dots,tri,xy_scale,offset,res):
    image=Image.new("1",(res,res))
    draw=ImageDraw.Draw(image)
    p=np.rint(dots*xy_scale+offset).astype(int)
    for t in tri:
        draw.polygon([tuple(x) for x in p[t]], fill=1)
    return np.asarray(image,dtype=bool)

def metric(a,b):
    inter=int((a&b).sum()); union=int((a|b).sum())
    assert inter and union
    extras=distance_transform_edt(~a)[b&~a]/SS
    misses=distance_transform_edt(~b)[a&~b]/SS
    delta=np.r_[extras,misses]
    return dict(iou=inter/union,max_boundary_displacement_assumed_pixels=float(delta.max()) if len(delta) else 0.0,
               p95_boundary_displacement_assumed_pixels=float(np.quantile(delta,.95)) if len(delta) else 0.0,
               relative_area_change=float((int(b.sum())-int(a.sum()))/int(a.sum())))

def sha(path):
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def main(d):
    source,tris,sm=geometry(d/"exact-source-geometry.npz")
    native=json.loads((d/"native-source-and-candidate.json").read_text())
    assert native["source_triangles"]==len(tris)==7006 and len(source)==native["source_vertices"]
    mid=source.mean(axis=0)
    pr=source-mid
    _,basis=np.linalg.eigh(np.cov(pr.T))
    H,U=basis[:,2],basis[:,1]; N=np.cross(H,U)
    chord=float(np.ptp(pr@H))
    xy=LEAF_CHORD_PX*SS/chord; res=int((LEAF_CHORD_PX+10)*SS); offset=np.ones(2)*res*.5
    cams=[]
    for offh,offu in VIEWS:
        out=N+H*math.tan(math.radians(offh))+U*math.tan(math.radians(offu))
        out/=np.linalg.norm(out)
        right=H-out*np.dot(H,out);right/=np.linalg.norm(right)
        up=np.cross(out,right);cu=np.column_stack((right,up))
        dots=pr@cu
        assert np.abs(dots*xy).max()<res*.5-2
        cams.append(((offh,offu),cu,mask(dots,tris,xy,offset,res)))
    match={}
    for name,stats in native["candidates"].items():
        q,faces,m=geometry(d/(name+".npz"));shape=q-mid
        checks=[]
        for angle,cu,base in cams:
            b=mask(shape@cu,faces,xy,offset,res)
            checks.append(dict(view=list(angle),**metric(base,b)))
        substantive=checks[:7]
        # Hypothesis acceptance for a detached 12 px sample only, no app thresholds.
        max_surf=max(stats[x]["max_m"] for x in ("directed_source_to_candidate","directed_candidate_to_source"))
        max_spread=max(abs(x) for x in stats["material_area_relative_delta"] if x is not None)
        gate={"visual":min(x["iou"] for x in substantive)>=.975 and checks[0]["iou"]>=.99
                and max(x["max_boundary_displacement_assumed_pixels"] for x in checks)<=.25,
              "surface":max_surf*LEAF_CHORD_PX/chord<=.25,
              "area_by_material":max_spread<=.02,
              "open_boundary":stats["open_boundary_edges"]==native["source_open_boundary_edges"],
              "meaningful_reduction":len(faces)<=len(tris)*.5,
              "native_candidate_exists":(d/(name+".blend")).is_file()}
        match[name]=dict(triangles=len(faces),vertices=len(q),reduction=1-len(faces)/len(tris),
                          max_assumed_3d_displacement_px=max_surf*LEAF_CHORD_PX/chord,silhouette=checks,
                          max_material_area_relative_delta=max_spread,guard=gate,
                          accepted=all(gate.values()), geometry_sha256=sha(d/(name+".npz")))
    accepted=[x for x in match if match[x]["accepted"]]
    chosen=min(accepted,key=lambda x:match[x]["triangles"]) if accepted else None
    out=dict(schema="maple-r11-one-real-leaf-lod/1",input_master_sha256=native["input_sha256"],
             input_only_geometry_sha256=sha(d/"exact-source-geometry.npz"),panel_height_assumed_px=PANEL_PX,
             detached_major_chord_assumed_px=LEAF_CHORD_PX,source_major_pca_chord_m=chord,
             coverage="Unlit 12-px test, supersampled silhouettes at 9 directions, two-way source/candidate surface samples. Not adult whole-tree projection, material shading parity or app runtime.",
             stages=match,selected=chosen,selected_native_asset_sha256=sha(d/(chosen+".blend")) if chosen else None)
    f=d/"lod-comparison.receipt.json";assert not f.exists()
    f.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"selected":chosen,"candidates":{k:{x:v[x] for x in ("triangles","reduction","max_assumed_3d_displacement_px","guard")} for k,v in match.items()}},indent=2))

if __name__=="__main__":main(Path(sys.argv[1]))
