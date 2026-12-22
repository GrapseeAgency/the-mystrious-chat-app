"""Join the two exact published f1258 portable assets without touching an original scene."""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import struct

import numpy as np

GRADE="7b6a2b3bd4127d9c0a8f940064773062ca905f04715cb29f8dd559e99d50059a"
STIPULE="8a89f2fb74dced9d088942ed6a4acc402b944eafc74a73e6051933d37b9b60b5"
CAPTURE="a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6"
AXIS=[1,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,1]

def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def ints(b):return [i for i, in struct.iter_unpack("<i",b)]
def unpack(b):
    need(len(b)>=28 and struct.unpack_from("<4sII",b)==(b"glTF",2,len(b)),"complete GLB2 header")
    size,k=struct.unpack_from("<I4s",b,12)
    end=20+size
    n,k2=struct.unpack_from("<I4s",b,end)
    need(k==b"JSON" and k2==b"BIN\0" and end+8+n==len(b) and size%4==n%4==0,"exact GLB chunk bounds")
    j=json.loads(b[20:end])
    need(j["buffers"]==[{"byteLength":n}],"exact embedded BIN")
    return j,b[end+8:]

def read(path,digest):
    b=path.read_bytes();need(sha(b)==digest,"exact published bytes")
    j,c=unpack(b)
    e=j["extras"]
    need(e["source_detached_capture_sha256"]==CAPTURE and e["narrative_frame"]==1258
         and j["nodes"][0]["matrix"]==AXIS
         and not any(j.get(k) for k in ("animations","materials","images","skins")),"same exact source capture and neutral scope")
    return j,c

def part(obj,node_idx):
    j,b=obj
    node=j["nodes"][node_idx];m=j["meshes"][node["mesh"]];p,=m["primitives"]
    def view(i):
        v=j["bufferViews"][i];o=v["byteOffset"];z=v["byteLength"]
        need(v["buffer"]==0 and o%4==0 and o+z<=len(b),"bounded original byte view")
        return b[o:o+z]
    def acc(i,comp,kind,sz):
        a=deepcopy(j["accessors"][i])
        need((a["componentType"],a["type"])==(comp,kind) and not a.get("sparse") and not a.get("byteOffset",0),"strict source accessor")
        v=view(a.pop("bufferView"));need(len(v)==sz*a["count"],"full source accessor span")
        return a,v
    need(p["mode"]==4 and set(p["attributes"])=={"POSITION"} and not p.get("targets") and not p.get("material"),"no altered display attributes")
    ext=deepcopy(m["extras"])
    raw={k:view(v) for k,v in ext.pop("source_archive_bufferViews").items()}
    need(set(raw) in ({"edges","loops_verts","offsets"},{"edges","loops_verts","offsets","face_material"}),"complete original native topology/roles")
    M=ext["source_matrix_f32_row_major"]
    need(node["matrix"]==[M[r][c] for c in range(4) for r in range(4)],"exact source affine in node and sidecar")
    a,xyz=acc(p["attributes"]["POSITION"],5126,"VEC3",12)
    ia,indices=acc(p["indices"],5123,"SCALAR",2)
    return {"matrix":node["matrix"],"extra":ext,"topology":raw,"pos":xyz,"index":indices,"pacc":a,"iacc":ia,"name":m["name"]}

def combine(a,b):
    ga,gb=a[0],b[0]
    need(ga["nodes"][0]["children"]==[1,2] and gb["nodes"][0]["children"]==[1,2,3]
         and len(ga["meshes"])==2 and len(gb["meshes"])==3,"exact two sibling input releases")
    stem_grade,stem_stip=part(a,1),part(b,1)
    keys=("matrix","topology","pos","index","pacc","iacc")
    extras=("lineage","source_id_hashes","source_matrix_f32_row_major")
    need(all(stem_grade[k]==stem_stip[k] for k in keys) and
         all(stem_grade["extra"][k]==stem_stip["extra"][k] for k in extras),"same exact stem, not aligned or substituted")
    out={"stem":stem_stip,"half_a":part(b,2),"half_b":part(b,3),"grade":part(a,2)}
    for (role,wid,nv,nf) in (("stem",None,5154,5152),("half_a",[0,11],14021,7206),("half_b",[0,1],14301,7318),("grade",None,4,1)):
        p=out[role]
        need(p["pacc"]["count"]==nv and len(p["topology"]["offsets"])==(nf+1)*4,"original component count")
        e=p["extra"]["lineage"]
        if wid:
            need(e["persistent_id"][:2]==wid and e["source_object"]==e["emitter"]=="Field / Nursery flush"
                 and p["extra"]["archived_material_slots_only"][0]=="Velvet / tawny stipule","original emitted same-capture role")
    need(out["half_a"]["matrix"][12:15]==out["half_b"]["matrix"][12:15],"exact shared site origin")
    return out

def serialize(parts):
    views=[];access=[];mesh=[];raw=bytearray()
    def view(data,target=None):
        raw.extend(b"\0"*(-len(raw)%4))
        v={"buffer":0,"byteOffset":len(raw),"byteLength":len(data)}
        if target:v["target"]=target
        views.append(v);raw.extend(data);return len(views)-1
    nodes=[{"matrix":AXIS,"children":[1,2,3,4],"name":"Exact original Orchard axes to glTF Y-up"}]
    for role,p in parts.items():
        pos,len0=len(access),len(mesh)
        access.extend([{**p["pacc"],"bufferView":view(p["pos"],34962)},{**p["iacc"],"bufferView":view(p["index"],34963)}])
        extra=deepcopy(p["extra"])
        extra["source_archive_bufferViews"]={k:view(v) for k,v in p["topology"].items()}
        mesh.append({"name":p["name"],"primitives":[{"attributes":{"POSITION":pos},"indices":pos+1,"mode":4}],"extras":extra})
        nodes.append({"name":role+" | Original f1258","mesh":len0,"matrix":p["matrix"]})
    a=-.25
    nodes.append({"name":"New neutral inspection camera | not original","camera":0,
                  "rotation":[math.sin(a/2),0,0,math.cos(a/2)],
                  "translation":[-.02,.145-1.2*math.sin(a),.025+1.2*math.cos(a)]})
    raw.extend(b"\0"*(-len(raw)%4))
    j={"asset":{"version":"2.0","generator":"Exact f1258 same-capture portable assembly"},"scene":0,
       "scenes":[{"name":"Original f1258 stem, stipule pair and grade","nodes":[0,5]}],
       "nodes":nodes,"meshes":mesh,"accessors":access,"bufferViews":views,"buffers":[{"byteLength":len(raw)}],
       "cameras":[{"name":"New neutral inspection camera","type":"orthographic",
                   "orthographic":{"xmag":.22,"ymag":.22,"znear":.015,"zfar":4}}],
       "extras":{"source_detached_capture_sha256":CAPTURE,"narrative_frame":1258,"review_camera_is_new":True,
                 "published_grade_glb_sha256":GRADE,"published_stipule_glb_sha256":STIPULE,
                 "scope":"Exact static geometry only; one stem, one paired young stipule, and actual full grade. No bloom, animation, runtime, render or app."}}
    b=json.dumps(j,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":")).encode()
    b+=b" "*(-len(b)%4)
    return struct.pack("<4sII",b"glTF",2,28+len(b)+len(raw))+struct.pack("<I4s",len(b),b"JSON")+b+struct.pack("<I4s",len(raw),b"BIN\0")+raw

def positions(a):
    p=np.frombuffer(a["pos"],"<f4").reshape(-1,3).astype(float)
    M=np.asarray(a["matrix"]).reshape(4,4).T
    return p,p@M[:3,:3].T+M[:3,3]
def polygons(a):
    off=ints(a["topology"]["offsets"]);c=ints(a["topology"]["loops_verts"])
    return [c[x:y] for x,y in zip(off,off[1:])]
def crossing_ids(segments,vertices,triangles):
    lo=triangles.min(axis=1);hi=triangles.max(axis=1);out=set()
    for k,(a,b) in segments:
        s=vertices[a];d=vertices[b]-s;e=s+d
        ix=np.where(np.all(hi>=np.minimum(s,e)-1e-10,axis=1)&np.all(lo<=np.maximum(s,e)+1e-10,axis=1))[0]
        T=triangles[ix];u=T[:,1]-T[:,0];v=T[:,2]-T[:,0]
        h=np.cross(d,v);det=np.einsum('ij,ij->i',u,h)
        keep=np.abs(det)>1e-16
        T,u,v,h,det=T[keep],u[keep],v[keep],h[keep],det[keep]
        r=s-T[:,0];bu=np.einsum('ij,ij->i',r,h)/det;q=np.cross(r,u)
        bv=q@d/det;t=np.einsum('ij,ij->i',v,q)/det
        if np.any((bu>1e-7)&(bv>1e-7)&(bu+bv<1-1e-7)&(t>1e-7)&(t<1-1e-7)):out.add(k)
    return out

def inspect(b,original):
    doc,buf=unpack(b)
    need(len(doc["scenes"])==1 and len(doc["meshes"])==4 and len(doc["cameras"])==1
         and doc["scenes"][0]["nodes"]==[0,5] and doc["nodes"][0]["children"]==[1,2,3,4]
         and doc["nodes"][0]["matrix"]==AXIS and doc["nodes"][5]["camera"]==0
         and doc["extras"]["review_camera_is_new"],"one exact assembly and only one new camera")
    out={k:part((doc,buf),i+1) for i,k in enumerate(original)}
    need(out==original,"all independently decoded views, coordinates, topology, roles and affines equal published inputs")
    _,T=positions(out["stem"]);_,G=positions(out["grade"])
    z=G[0,2]
    need(np.all(G[:,2]==z) and {tuple(v[:2]) for v in G}=={(-900,-900),(900,-900),(-900,900),(900,900)},"full original grade")
    E=np.frombuffer(out["stem"]["topology"]["edges"],"<i4").reshape(-1,2)
    d=T[:,2]-z;cross=int(np.sum(d[E[:,0]]*d[E[:,1]]<0))
    need(cross==112 and np.max(np.abs(T[:,:2]))<900,"exact archival stem/grade crossings")
    F=polygons(out["stem"])
    need(all(len(f)==4 for f in F),"original stem quad topology")
    tri=lambda pairs:T[np.asarray([[f[i] for i in t] for f in F for t in pairs])]
    A=tri(((0,1,2),(0,2,3)));B=tri(((0,1,3),(1,2,3)))
    skin={}
    for k,want in (("half_a",17),("half_b",29)):
        p=out[k];loc,V=positions(p);m=ints(p["topology"]["face_material"])
        P=polygons(p)
        allow={tuple(sorted((x,y))) for f,j in zip(P,m) if j==0 for x,y in zip(f,f[1:]+f[:1])}
        E=[(i,(a,b)) for i,(a,b) in enumerate(struct.iter_unpack("<2i",p["topology"]["edges"]))
           if tuple(sorted((a,b))) in allow and max(loc[a,0],loc[b,0])<=.003]
        common=sorted(crossing_ids(E,V,A)&crossing_ids(E,V,B))
        need(len(common)==want,"actual archived stipule skin contact under both wood quad diagonals")
        skin[k]=common
    return {"glb_bytes":len(b),"glb_sha256":sha(b),"publishable_original_input_sha256":{"grade":GRADE,"stipule":STIPULE},
            "unique_mesh_counts":{k:{"vertices":p["pacc"]["count"],"polygons":len(p["topology"]["offsets"])//4-1,
                                    "position_sha256":sha(p["pos"]),"exact_world_matrix_float32_sha256":sha(struct.pack("<16f",*p["matrix"]))}
                                   for k,p in out.items()},
            "exact_same_stem_across_published_sources":True,"no_geometry_copied_twice":True,
            "full_original_grade_static_crossings":cross,"original_skin_edges_crossing_under_both_quad_diagonals":skin,
            "review_camera_new":True,"live_contact_render_or_app_verified":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("published_grade_glb",type=Path);p.add_argument("published_stipule_glb",type=Path);p.add_argument("new_glb",type=Path)
    a=p.parse_args()
    src=combine(read(a.published_grade_glb,GRADE),read(a.published_stipule_glb,STIPULE))
    blob=serialize(src)
    # Prove serialized bytes before writing, then assert exact write readback.
    receipt=inspect(blob,src)
    with a.new_glb.open("xb") as f:f.write(blob)
    need(a.new_glb.read_bytes()==blob,"exact emitted file")
    print(json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2))
