"""Bind exact f1258 archived surface roles to neutral glTF primitives, no shader reconstruction."""
import argparse
import collections
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import struct

BASE_SHA="88b2478237be08421d35c5c3021205138ff30141470729c1395f4f468d74c342"
SLOTS=("Velvet / tawny stipule","Velvet / honey","Velvet / silver","Velvet / dusk")
STEM="Silver Skin • living bark"
SOURCE={
 "half_a":(1,"2416218f5a0607250e35f70af169f10e8e3089c1d9af9435aa1ef35b01ad4fb5",[2664,1884,1758,900]),
 "half_b":(2,"8892d2b515705d9052f672b25b8f81d968bfbbc66ba0714f29268e058df5b228",[2664,1914,1820,920]),
}

def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack(b):
    need(struct.unpack_from("<4sII",b)==(b"glTF",2,len(b)),"exact GLB binary header")
    n,k=struct.unpack_from("<I4s",b,12);off=20+n
    z,x=struct.unpack_from("<I4s",b,off)
    need(k==b"JSON" and x==b"BIN\0" and off+8+z==len(b) and n%4==z%4==0,"exact JSON/BIN framing")
    j=json.loads(b[20:off]);need(j["buffers"]==[{"byteLength":z}],"only one exact embedded buffer")
    return j,b[off+8:]
def pack(j,bin):
    s=json.dumps(j,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":")).encode()
    s+=b" "*(-len(s)%4)
    return (struct.pack("<4sII",b"glTF",2,28+len(s)+len(bin))+struct.pack("<I4s",len(s),b"JSON")+s+
            struct.pack("<I4s",len(bin),b"BIN\0")+bin)

def bview(j,i):
    v=j["bufferViews"][i]
    need(v["buffer"]==0 and v["byteOffset"]%4==0 and not v.get("byteStride"),"uninterleaved source view")
    a=v["byteOffset"];return a,a+v["byteLength"]
def ar(j,bin,accessor_id,comp,kind,item_size):
    v=j["accessors"][accessor_id]
    need(v["componentType"]==comp and v["type"]==kind and not v.get("normalized") and not v.get("sparse"),"exact accessor type")
    a,b=bview(j,v["bufferView"]);a+=v.get("byteOffset",0)
    z=a+v["count"]*item_size
    need(a%item_size==0 or comp==5126,"expected component alignment")
    need(z<=b<=len(bin),"exact accessor bounds")
    return bin[a:z]
def i32(b):return [i for i, in struct.iter_unpack("<i",b)]
def idx16(l):return struct.pack("<"+"H"*len(l),*l)

def source_roles(j,bin,i,digest,expected):
    m=j["meshes"][i];p,=m["primitives"];e=m["extras"]
    need(tuple(e["archived_material_slots_only"])==SLOTS and "material" not in p and p["mode"]==4,"exact archived role bank")
    refs=e["source_archive_bufferViews"]
    def raw(name):
        a,b=bview(j,refs[name]);return bin[a:b]
    I=raw("face_material")
    need(sha(I)==digest==e["source_id_hashes"]["face_material"],"actual archived FACE slot bytes")
    s=i32(I);o=i32(raw("offsets"));c=i32(raw("loops_verts"))
    need(len(o)==len(s)+1 and o[0]==0 and o[-1]==len(c) and [s.count(k) for k in range(4)]==expected
         and all(0<=k<4 for k in s),"exact owner FACE index/root topology")
    roles=[[] for _ in range(4)];source=[]
    for a,b,k in zip(o,o[1:],s):
        poly=c[a:b]
        need(len(poly)>=3 and all(0<=x<j["accessors"][p["attributes"]["POSITION"]]["count"] for x in poly),"original source face")
        fan=[u for i in range(1,len(poly)-1) for u in (poly[0],poly[i],poly[i+1])]
        source.extend(fan);roles[k].extend(fan)
    need(idx16(source)==ar(j,bin,p["indices"],5123,"SCALAR",2),"exact original display face order and winding")
    return roles,p

def build(base):
    need(sha(base)==BASE_SHA,"original integrated f1258 GLB only")
    j,bin=unpack(base)
    need(len(j["meshes"])==4 and len(j["scenes"])==1 and j["extras"]["narrative_frame"]==1258
         and not j.get("materials") and j["scenes"][0]["nodes"]==[0,5],"integrated neutral source scope")
    out=deepcopy(j);data=bytearray(bin)
    need(j["meshes"][0]["extras"]["archived_material_slots_only"]==[STEM] and
         "face_material" not in j["meshes"][0]["extras"]["source_archive_bufferViews"],"only archived stem role, no arbitrary face scope")
    out["meshes"][0]["primitives"][0]["material"]=0
    out["materials"]=[{"name":n,"pbrMetallicRoughness":{"baseColorFactor":[.5,.5,.5,1],"metallicFactor":0,"roughnessFactor":1},
                       "extras":{"archived_role":n,"shade_scope":"Identical neutral gray slot only, not original shader or color"}}
                      for n in (STEM,*SLOTS)]
    changed=[];counts={};groups={}
    for label,(i,pin,expect) in SOURCE.items():
        roles,p=source_roles(j,bin,i,pin,expect)
        start=p["indices"];a=j["accessors"][start];vi=a["bufferView"]
        x,y=bview(j,vi);need(not a.get("byteOffset"),"one original index buffer per stipule")
        packed=idx16([v for g in roles for v in g])
        need(len(packed)==y-x,"regrouping must not add binary bytes")
        data[x:y]=packed;changed.append((x,y));prim=[];at=0;offsets=[]
        for k,q in enumerate(roles):
            idx={"bufferView":vi,"byteOffset":at,"componentType":5123,"count":len(q),
                 "type":"SCALAR","min":[min(q)],"max":[max(q)]}
            if k==0:idxid=start;out["accessors"][start]=idx
            else:idxid=len(out["accessors"]);out["accessors"].append(idx)
            prim.append({**p,"indices":idxid,"material":k+1})
            offsets.append(at);at+=len(q)*2
        out["meshes"][i]["primitives"]=prim
        counts[label]={"native_role_faces":expect,"portable_role_triangles":[len(q)//3 for q in roles],
                       "primitive_source_roles":list(SLOTS),"source_role_sha256":pin,"index_role_offsets_bytes":offsets}
        groups[label]=roles
    out["extras"]["stipule_display_binding"]="Exact four archived face roles per half expressed as actual glTF primitive material bindings. Uniform neutral placeholders only."
    b=pack(out,data)
    r,x=unpack(b)
    for k in ("scenes","nodes","cameras","buffers","bufferViews"):
        need(r[k]==j[k],"scene/camera geometry placement changed")
    need(len(x)==len(bin) and all(a==b or any(lo<=i<hi for lo,hi in changed) for i,(a,b) in enumerate(zip(x,bin))),
         "no source data changed outside the two original display index spans")
    for i,(old,new) in enumerate(zip(j["meshes"],r["meshes"])):
        need(old["extras"]==new["extras"],"source archive geometry or roles lost")
        v=old["primitives"][0]["attributes"]["POSITION"]
        need(all(p["attributes"]["POSITION"]==v for p in new["primitives"])
             and ar(j,bin,v,5126,"VEC3",12)==ar(r,x,v,5126,"VEC3",12),"exact original XYZ retained once")
    for label,(i,_,_) in SOURCE.items():
        for k,p in enumerate(r["meshes"][i]["primitives"]):
            need(p["material"]==k+1 and r["materials"][k+1]["extras"]["archived_role"]==SLOTS[k]
                 and ar(r,x,p["indices"],5123,"SCALAR",2)==idx16(groups[label][k]),
                 "serialized role-faithful primitive indices")
    need(r["meshes"][3]==j["meshes"][3] and r["meshes"][0]["primitives"][0]["material"]==0,
         "original grade unchanged and single stem slot only")
    return b,{"source_integrated_glb_sha256":BASE_SHA,"derived_glb_sha256":sha(b),"derived_glb_bytes":len(b),
              "source_binary_buffer_and_derivative_bytes":len(bin),"new_vertex_count":0,
              "primitive_counts_stem_halfA_halfB_grade":[len(m["primitives"]) for m in r["meshes"]],
              "original_face_roles":counts,"synthetic_color_claim":False,"native_shader_transferred":False,
              "scope":"Uniform neutral placeholder materials; actual archived role mapping. No viewer, render, runtime or framing changes."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exact_integrated_glb",type=Path)
    p.add_argument("--new-neutral-role-glb",type=Path)
    a=p.parse_args()
    b,r=build(a.exact_integrated_glb.read_bytes())
    if a.new_neutral_role_glb:
        with a.new_neutral_role_glb.open("xb") as f:f.write(b)
        need(a.new_neutral_role_glb.read_bytes()==b,"exact optional derivative bytes")
    print(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True))
