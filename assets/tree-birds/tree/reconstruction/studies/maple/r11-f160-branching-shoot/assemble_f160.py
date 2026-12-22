#!/usr/bin/env python3
"""Recombine only two same-source R11 f160 stored-geometry studies, not whole Maple."""
import argparse
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import numpy as np
from PIL import Image

PINS=((1361912,"e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7"),
      (54076,"746891df6c614126455353d94ace3fe790b3cdc11af04bfdf606dd7d79055fb6"))
MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
SOURCES=[("91fa3a12d62130d1ac85a4501bd77c1508c82182","Original-Palmate-Shoot/Maple-R11-f160-original-palmate-shoot.glb"),
         ("edd1f97ecfed4359f4a9a4da6c2f768628395076","Original-f160-Wood-Framework/Maple-f160-Seven-Shaft-Framework.glb")]
W,H=390,844

def sha(b): return hashlib.sha256(b).hexdigest()

def stable(d):return json.dumps(d,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf8")

def read(path,pin):
    with path.open("rb") as f: b=f.read(pin[0]+1)
    assert len(b)==pin[0] and sha(b)==pin[1]
    magic,v,n,j,t=struct.unpack_from("<4sIII4s",b)
    assert (magic,v,n,t)==(b"glTF",2,len(b),b"JSON")
    d=json.loads(b[20:20+j]); k,kind=struct.unpack_from("<I4s",b,20+j)
    assert kind==b"BIN\0" and 28+j+k==len(b)
    assert d["asset"]["extras"]["source_archive_sha256"]==MASTER
    assert d["scene"]==0 and d["scenes"][0]["nodes"]==list(range(len(d["nodes"])))
    return d,b[28+j:]

def acc(src,i):
    d,b=src
    a=d["accessors"][i]; v=d["bufferViews"][a["bufferView"]]
    t={(5126,"VEC3"):12,(5123,"SCALAR"):2}[(a["componentType"],a["type"])]
    off=v["byteOffset"]
    assert v["buffer"]==0 and not a.get("byteOffset",0) and not v.get("byteStride") and not a.get("sparse") and not a.get("normalized")
    assert v["byteLength"]==t*a["count"] and 0<=off<off+v["byteLength"]<=len(b)
    return a,b[off:off+v["byteLength"]]

def prim(src,i):
    d,_=src; n=d["nodes"][i]
    assert not {"matrix","translation","scale","rotation","children","skin","weights"}.intersection(n)
    return d["meshes"][n["mesh"]]["primitives"]

def tissue_input(src,i):
    ps=prim(src,i); x,n=[acc(src,ps[0]["attributes"][k])[1] for k in ("POSITION","NORMAL")]
    assert all(acc(src,p["attributes"]["POSITION"])[1]==x and acc(src,p["attributes"]["NORMAL"])[1]==n for p in ps)
    tris=[np.frombuffer(acc(src,p["indices"])[1],dtype="<u2").reshape(-1,3) for p in ps]
    return np.frombuffer(x,dtype="<f4").reshape(-1,3),np.frombuffer(n,dtype="<f4").reshape(-1,3),tris

def normalize(v):
    n=np.linalg.norm(v); assert n>0
    return v/n

def fit_camera(geom):
    # Keep Y up; score finite oblique views by actual projected leaf area, no geometry edits.
    P=np.concatenate([g[0] for g in geom]).astype("f8")
    L=np.concatenate([s[0][s[2][1]] for s in geom[-2:]]).astype("f8")
    A=np.cross(L[:,1]-L[:,0],L[:,2]-L[:,0])
    views=[]
    for h in range(0,360,15):
        for tilt in (10,20,30):
            r,t=math.radians(h),math.radians(tilt)
            Z=np.array([math.cos(t)*math.sin(r),math.sin(t),math.cos(t)*math.cos(r)])
            X=normalize(np.cross([0,1,0],Z));Y=np.cross(Z,X); V=np.array([X,Y,Z])
            xyz=P@V.T
            lo=xyz.min(0)-1e-8; hi=xyz.max(0)+1e-8
            width=max(hi[0]-lo[0],(hi[1]-lo[1])*W/H)/.87
            score=float(np.abs(A@Z).sum()*.5*(W/width)**2)
            views.append((score,h,tilt,V,(lo+hi)*.5,float(width)))
    _,h,tilt,V,center,width=max(views,key=lambda s:s[0])
    M=np.eye(4); M[:3,:3]=V.T; M[:3,3]=V.T@(center+np.array([0.,0.,2.]))
    C=np.linalg.inv(M); x=P@C[:3,:3].T+C[:3,3]
    mag=np.array([width/2,width*H/W/2])
    fit=x[:,:2]/mag
    assert np.abs(fit).max()<.871 and x[:,2].max()<-.01 and x[:,2].min()>-4
    return dict(name="Derived separate f160 shoot review, not original PO",azimuth_deg=h,elevation_deg=tilt,
                world_column_major=M.T.flatten().tolist(),xmag=mag[0],ymag=mag[1],znear=.01,zfar=4.,
                bounds_ndc=[fit.min(0).tolist(),fit.max(0).tolist()],raster=[W,H]),C

def model(inp,wood):
    d0,_=inp; d1,_=wood
    assert d1["asset"]["extras"]["lower_source_sha256"]==PINS[0][1] and d1["asset"]["extras"]["source_age_frame"]==160
    assert d0["scenes"][0]["extras"]["authored_frame"]==160
    assert len(d0["nodes"])==5 and len(d1["nodes"])==7
    for i in range(3):
        u,=prim(inp,i);v,=prim(wood,i)
        assert d0["nodes"][i]["name"]==d1["nodes"][i]["name"]
        assert acc(inp,u["attributes"]["POSITION"])[1]==acc(wood,v["attributes"]["POSITION"])[1]
        assert acc(inp,u["indices"])[1]==acc(wood,v["indices"])[1]
    plan=[(wood,i) for i in range(7)]+[(inp,i) for i in (3,4)]
    parts=[tissue_input(src,i) for src,i in plan]
    camera,C=fit_camera(parts)
    out={"asset":{"version":"2.0","generator":"Original f160 exact shoot recombination","extras":{
            "scope":"Nine original stored f160 actors, before modifiers, two leaves; not a whole plant or app asset.",
            "source_master_sha256":MASTER,"original_study_commit_paths":SOURCES,"original_study_glb_sha256":[h for _,h in PINS],
            "position_normal_index_source":"Exact source byte ranges; original GLB Y-up world coordinates in metres; no extra transform.",
            "custom_attribute_scope":"Leaf POINT fields remain in pinned original GLB; omitted here for this draw-only artifact."}},
         "scene":0,"scenes":[{"name":"R11 f160 branching shoot, independent review","nodes":list(range(10))}],
         "nodes":[],"meshes":[],"bufferViews":[],"accessors":[],"materials":[],"buffers":[{"byteLength":0}]}
    for material in d0["materials"]:
        q=deepcopy(material)
        q["pbrMetallicRoughness"]["baseColorFactor"]=[.55,.55,.55,1]
        q["doubleSided"]=True
        q.setdefault("extras",{})["swatch_scope"]="Neutral review only; not original shading."
        out["materials"].append(q)
    binary=bytearray();keys={}
    def add(src,k,target):
        ident=(id(src),k)
        if ident in keys:return keys[ident]
        a,b=acc(src,k);a=deepcopy(a)
        off=len(binary);binary.extend(b);binary.extend(b"\0"*(-len(binary)%4))
        a["bufferView"]=len(out["bufferViews"]); a.pop("byteOffset",None)
        out["bufferViews"].append(dict(buffer=0,byteOffset=off,byteLength=len(b),target=target))
        o=len(out["accessors"]);out["accessors"].append(a);keys[ident]=o
        assert bytes(binary[off:off+len(b)])==b
        return o
    for j,(src,i) in enumerate(plan):
        srcdoc,_=src;q=srcdoc["nodes"][i]
        node=deepcopy(q);node["mesh"]=j;out["nodes"].append(node)
        ps=[]
        for p in prim(src,i):
            assert p.get("mode",4)==4
            ps.append(dict(attributes={k:add(src,p["attributes"][k],34962) for k in ("POSITION","NORMAL")},
                           mode=4,material=p["material"] if src is inp else 0,indices=add(src,p["indices"],34963)))
        out["meshes"].append(dict(name=q["name"],primitives=ps))
    out["nodes"].append(dict(name=camera["name"],camera=0,matrix=camera["world_column_major"]))
    out["cameras"]=[dict(name=camera["name"],type="orthographic",orthographic={k:camera[k] for k in ("xmag","ymag","znear","zfar")})]
    out["buffers"][0]["byteLength"]=len(binary)
    jb=stable(out);jb+=b" "*(-len(jb)%4)
    glb=struct.pack("<4sIII4s",b"glTF",2,28+len(jb)+len(binary),len(jb),b"JSON")+jb+struct.pack("<I4s",len(binary),b"BIN\0")+binary
    info={"original_scope":"R11 origin f160, seven original stored wood shafts and two original contact-verified leaves only. No root, terrain or full crown/pose closure.",
          "actors":len(parts),"meshes":len(out["meshes"]),"draws":sum(len(m["primitives"]) for m in out["meshes"]),
          "vertices":sum(len(r[0]) for r in parts),"triangles":sum(len(t) for r in parts for t in r[2]),
          "exact_duplicate_lower_wood_positions_and_indices":3,"native_scene_evaluation":False,"camera":camera,
          "preserved_original_seats":d0["scenes"][0]["extras"]["original_edge_seats"][:2],
          "glb_bytes":len(glb),"glb_sha256":sha(glb)}
    return glb,parts,info,C

def raster(parts,cam,C):
    # Local orthographic software depth rendering, two-sided neutral flat review shade.
    w,h=2*W,2*H
    rgba=np.zeros((h,w,4),np.uint8); depth=np.zeros((h,w),np.float64)+1e60
    D=normalize(np.array([-.5,.7,.8]))
    for P,N,groups in parts:
        xyz=P.astype("f8")@C[:3,:3].T+C[:3,3]
        q=np.stack(((xyz[:,0]/cam["xmag"]+1)*w/2,(1-xyz[:,1]/cam["ymag"])*h/2,-xyz[:,2]),axis=1)
        for tri in groups:
            for ids in tri:
                a,b,c=q[ids];d=b-a;e=c-a
                det=d[0]*e[1]-d[1]*e[0]
                if abs(det)<1e-14:continue
                mn=np.floor(np.minimum(np.minimum(a,b),c)).astype(int);mx=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
                x0,y0=np.maximum(mn[:2],0);x1,y1=np.minimum(mx[:2]+1,[w,h])
                if x1<=x0 or y1<=y0:continue
                X=(np.arange(x0,x1)+.5-a[0])[None,:];Y=(np.arange(y0,y1)+.5-a[1])[:,None]
                s=(X*e[1]-Y*e[0])/det;t=(d[0]*Y-d[1]*X)/det
                z=a[2]+s*d[2]+t*e[2];tile=depth[y0:y1,x0:x1]
                mask=(s>=0)&(t>=0)&(s+t<=1)&(z<tile)
                if not mask.any():continue
                nr=N[ids].mean(0).astype("f8")@C[:3,:3].T
                if np.linalg.norm(nr)<1e-8:nr=np.array([0.,0.,1.])
                else:nr=normalize(nr)*(1 if nr[2]>=0 else -1)
                shade=.44+.45*max(float(nr@D),0.)
                rgba[y0:y1,x0:x1][mask]=[round(shade*255),round(shade*249),round(shade*229),255]
                tile[mask]=z[mask]
    im=Image.fromarray(rgba).resize((W,H),Image.Resampling.LANCZOS)
    assert im.getchannel("A").getbbox()
    return im

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("published_shoot","published_framework","existing_output_dir"):parser.add_argument(k,type=Path)
    a=parser.parse_args()
    out,parts,info,C=model(read(a.published_shoot,PINS[0]),read(a.published_framework,PINS[1]))
    assert info["actors"]==9 and info["draws"]==13 and info["triangles"]==16576
    assert len(out)<400000
    im=raster(parts,info["camera"],C)
    dst=a.existing_output_dir
    glb=dst/"Maple-R11-f160-Branching-Shoot.glb"
    png=dst/"Maple-R11-f160-Branching-Shoot-neutral-review.png"
    with glb.open("xb") as f:f.write(out)
    with png.open("xb") as f:im.save(f,"PNG",optimize=True)
    alpha=np.asarray(im)[:,:,3]
    info["raster"]={"bytes":png.stat().st_size,"sha256":sha(png.read_bytes()),"alpha_nonzero":int((alpha>0).sum()),
                    "alpha_half_coverage_pixels":int((alpha>=128).sum()),"alpha_bbox":im.getchannel("A").getbbox(),
                    "kind":"neutral software raster of original draw geometry, derived camera; no source shaders"}
    with (dst/"receipt.json").open("x",encoding="utf8") as f:json.dump(info,f,indent=2,ensure_ascii=False);f.write("\n")
