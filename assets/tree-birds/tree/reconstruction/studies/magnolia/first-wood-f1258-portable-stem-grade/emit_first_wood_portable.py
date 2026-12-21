"""Read the existing First Wood detached capture as serialized data; emit stem and same-capture floor."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
from verify_orchard_station_ledger import Source

CAPTURE="a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6"
RECEIPT="ff3a2a5cc902a3bb543c4b35e8051b4ee1d19fd2a3adcd700461601f304393e2"
SCENE="Magnolia • First Wood | f1258"
AXIS=[1,0,0,0,0,0,-1,0,0,1,0,0,0,0,0,1]
IDS={"stem":("Captured | trunk","trunk","trunk • cambium",[5154,10304,20608,5152]),
     "grade":("Captured | Orchard floor • 01 only","Orchard floor • 01 only","Plane.001",[4,4,4,1])}

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def iarr(data):return [x for x, in struct.iter_unpack("<i",data)]
def packi(seq):return struct.pack("<"+"i"*len(seq),*seq)
def f32mat(r):return struct.pack("<16f",*(v for row in r for v in row))

def extract_capture(capture,path):
    need(capture.stat().st_size==14470074 and sha(capture.read_bytes())==CAPTURE,"pinned exact detached edited capture only")
    b=path.read_bytes();need(sha(b)==RECEIPT,"pinned original capture receipt")
    j=json.loads(b)
    need(j["edit_SHA256"]==CAPTURE and j["original_frame"]==1258 and
         j["original_scene"]=="01 • Magnolia | Orchard" and j["capture"]["from_actual_scene"]==2,
         "same original captured frame and scope")
    s=Source.__new__(Source);s.path=capture
    dna,=(b for _,_,_,_,b in s.blocks(lambda c,*_:c==b"DNA1"))
    s.layout=s.layouts(dna);types={r[0]:n for n,r in s.layout.items()}
    target={"Scene","Object","Mesh","Collection","CollectionObject","CollectionChild","CustomDataLayer"}
    s.raw={p:(types[t],b) for _,p,t,_,b in s.blocks(lambda c,z,p,t,n:types[t] in target)}
    named={(t,s.string(s.field(b,t,"id"),"ID","name")[2:]):p for p,(t,b) in s.raw.items() if t in ("Scene","Mesh","Object")}
    need([n for t,n in named if t=="Scene"]==[SCENE],"only the actual detached frame")
    sc=s.resolve(named["Scene",SCENE],"Scene");links=set();seen=set()
    def walk(p):
        if p in seen:return
        seen.add(p);g=s.resolve(p,"Collection")
        links.update(s.pointer(r,"CollectionObject","ob") for r in s.entries(g,"Collection","gobject","CollectionObject"))
        for r in s.entries(g,"Collection","children","CollectionChild"):walk(s.pointer(r,"CollectionChild","collection"))
    walk(s.pointer(sc,"Scene","master_collection"))
    def layer(m,dom,name,kind):
        cd=s.field(m,"Mesh",dom)
        ls=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer");w=s.layout["CustomDataLayer"][1]
        q,=[ls[i:i+w] for i in range(0,len(ls),w) if s.string(ls[i:i+w],"CustomDataLayer","name")==name]
        need(s.integer(q,"CustomDataLayer","type")==kind,"archived point/edge/corner layout")
        return s.pointer(q,"CustomDataLayer","data")
    req={}
    for key,(name,obj0,mesh0,counts) in IDS.items():
        p=named["Object",name];o=s.resolve(p,"Object");m=s.resolve(s.pointer(o,"Object","data"),"Mesh")
        r=j["objects"][name]
        need(p in links and s.pointer(o,"Object","parent")==0 and not any(s.field(o,"Object","modifiers"))
             and r["lineage"]=={"source_object":obj0,"source_mesh":mesh0} and r["mesh"]["counts"]==counts
             and [s.integer(m,"Mesh",k) for k in ("totvert","totedge","totloop","totpoly")]==counts,
             "actual frozen owner/mesh linkage and inventory")
        req[key]={"vertices":layer(m,"vdata","position",48),"edges":layer(m,"edata",".edge_verts",46),
                  "loops_verts":layer(m,"ldata",".corner_vert",11),"offsets":s.pointer(m,"Mesh","poly_offset_indices")}
    ptr={p for x in req.values() for p in x.values()}
    cache={p:b for _,p,_,_,b in s.blocks(lambda c,z,p,t,n:p in ptr)}
    need(ptr==cache.keys(),"complete exact saved mesh byte buffers")
    result={}
    for key,(name,obj,mesh,cnt) in IDS.items():
        r=j["objects"][name]; h=r["mesh"]["geometry_fields_sha256"]
        raw={k:cache[p] for k,p in req[key].items()};off=iarr(raw["offsets"])
        nv,ne,nl,nf=cnt
        need(len(raw["vertices"])==nv*12 and len(raw["edges"])==ne*8 and len(raw["loops_verts"])==nl*4
             and len(off)==nf+1 and off[0]==0 and off[-1]==nl,"saved mesh array sizes")
        sizes=[b-a for a,b in zip(off,off[1:])]
        records={**raw,"face_start":packi(off[:-1]),"face_count":packi(sizes)}
        need(all(sha(records[k])==h[k] for k in ("vertices","edges","loops_verts","face_start","face_count")),
             "source receipt differs from serialized mesh")
        W=r["world"]
        result[key]={"raw":raw,"matrix":W,"lineage":r["lineage"],"source_field_sha256":{k:sha(v) for k,v in records.items()},"counts":cnt}
    return result

def make_glb(records):
    data=bytearray();bviews=[];access=[];mesh=[];proof={}
    def view(raw,target=None):
        data.extend(b"\0"*(-len(data)%4))
        a={"buffer":0,"byteOffset":len(data),"byteLength":len(raw)}
        if target:a["target"]=target
        bviews.append(a);data.extend(raw);return len(bviews)-1
    for key,v in records.items():
        r=v["raw"];p=list(struct.iter_unpack("<3f",r["vertices"]))
        c=iarr(r["loops_verts"]);o=iarr(r["offsets"])
        need(all(math.isfinite(x) for q in p for x in q) and all(0<=x<len(p) for x in c),"faithful display conversion")
        I=[t for a,b in zip(o,o[1:]) for k in range(a+1,b-1) for t in (c[a],c[k],c[k+1])]
        v0=view(r["vertices"],34962);idx0=view(struct.pack("<"+"H"*len(I),*I),34963)
        pos=len(access);access.extend([{"bufferView":v0,"componentType":5126,"count":len(p),"type":"VEC3",
             "min":[min(q[k] for q in p) for k in range(3)],"max":[max(q[k] for q in p) for k in range(3)]},
            {"bufferView":idx0,"componentType":5123,"count":len(I),"type":"SCALAR"}])
        refs={name:view(r[name]) for name in ("edges","loops_verts","offsets")}
        mesh.append({"name":v["lineage"]["source_object"],"primitives":[{"attributes":{"POSITION":pos},"indices":pos+1,"mode":4}],
            "extras":{"lineage":v["lineage"],"display_triangulation":"ordered polygon fans; exact polygons/edges also included",
                      "source_archive_bufferViews":refs,"source_archive_encoding":"raw original little-endian signed int32, edge pairs and polygon CSR",
                      "source_matrix_f32_row_major":v["matrix"],"source_id_hashes":v["source_field_sha256"]}})
        proof[key]={"source_native_counts":v["counts"],"display_triangles":len(I)//3,"matrix_f32_sha256":sha(f32mat(v["matrix"])),
                    "source_geometry_sha256":v["source_field_sha256"],"original_topology_is_lossless":True}
    def affine(k):
        M=records[k]["matrix"]
        return [M[r][c] for c in range(4) for r in range(4)]
    def camera():
        # Newly authored comparison camera; looks slightly downward at the archived collar.
        a=-.25
        return {"camera":0,"name":"New close neutral review, not original camera",
                "rotation":[math.sin(a/2),0,0,math.cos(a/2)],
                "translation":[-.02,.135-1.2*math.sin(a),1.2*math.cos(a)]}
    nodes=[{"matrix":AXIS,"children":[1,2],"name":"Exact Orchard Z-up to glTF Y-up"},
           {"matrix":affine("stem"),"mesh":0,"name":"Captured original stem"},
           {"matrix":affine("grade"),"mesh":1,"name":"Captured full original grade | not cropped"},camera(),
           {"matrix":AXIS,"children":[5],"name":"Exact Orchard Z-up to glTF Y-up"},
           {"matrix":affine("stem"),"mesh":0,"name":"Captured original stem"},camera()]
    doc={"asset":{"version":"2.0","generator":"First Wood f1258 exact portable source excerpt"},"scene":0,
         "scenes":[{"name":"f1258 | Same-capture First Wood: stem and grade","nodes":[0,3]},
                   {"name":"f1258 | Stem only","nodes":[4,6]}],
         "nodes":nodes,"meshes":mesh,"accessors":access,"bufferViews":bviews,"buffers":[{"byteLength":len(data)}],
         "cameras":[{"type":"orthographic","orthographic":{"xmag":.22,"ymag":.22,"znear":.015,"zfar":4}}],
         "extras":{"source_detached_capture_sha256":CAPTURE,"narrative_frame":1258,"default_close_camera_is_new":True,
                   "scope":"Exact same-frame geometry/matrices, not native scene, original camera, live contact, material, foliage, or animation."}}
    data+=b"\0"*(-len(data)%4);doc["buffers"][0]["byteLength"]=len(data)
    txt=json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    txt+=b" "*(-len(txt)%4)
    glb=(struct.pack("<4sII",b"glTF",2,28+len(txt)+len(data))+struct.pack("<I4s",len(txt),b"JSON")+txt+
         struct.pack("<I4s",len(data),b"BIN\0")+data)
    return glb,{"partial_same_capture":"First Wood f1258","included":proof,"original_camera":False,
                "scope":"static stem/grade only; no grass, organ geometry, runtime contact, lighting, render or app.",
                "glb_bytes":len(glb),"glb_sha256":sha(glb)}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exact_detached_capture",type=Path)
    p.add_argument("capture_receipt",type=Path)
    p.add_argument("--receipt-only",action="store_true")
    a=p.parse_args()
    x,r=make_glb(extract_capture(a.exact_detached_capture,a.capture_receipt))
    if a.receipt_only: print(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True))
    else:sys.stdout.buffer.write(x)
