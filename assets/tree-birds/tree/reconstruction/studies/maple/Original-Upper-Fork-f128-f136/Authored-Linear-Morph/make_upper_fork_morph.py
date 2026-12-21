"""Portable exact-authored pre-modifier f128→136 wood morph; no Blender import."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import numpy as np

PAIR_PRODUCER="3922571a4317bacdc4b73fb98eb02674e798713f3a798c7303626e20e623665d"
MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
PAIR="1248ccb3e5842591d09518a22859941f47ad4fc0efa496799be67e4c1e95e03f"
MID="2c8d7dfa110f73b1ccf1878e60ee866364f1245d25b7ef078c19124d77c59af2"
SCOPE=("Four original Maple upper-fork wood actors, published f128-to-f136 pre-modifier shape keys. "
       "Original scene clock and saved LINEAR relative-key curves. No foliage, terrain, native modifier "
       "replay, evaluated contact, camera visibility, rendering, or application claim.")

def sha(b):
    return hashlib.sha256(b).hexdigest()
def need(ok):
    if not ok: raise ValueError("source pin, authored clock, or geometry gate did not close")
def authored_clock(producer,master):
    src=Path(producer).read_bytes()
    need(sha(src)==PAIR_PRODUCER)
    source=src.decode()
    # Exact audited source reader: authenticates the archive and exposes SDNA,
    # object shape keys and raw FCurves without invoking its output-producing section.
    before=source.index('\nids=("69992')
    ns={"__name__":"raw_origin_reader"}
    args=sys.argv[:]
    try:
        sys.argv=[args[0],str(master)]
        exec(compile(source[:before],"pinned_raw_origin_reader.py","exec"),ns)
    finally:
        sys.argv=args
    get=ns["get"]
    origin=[]
    for c,a,j,num,b in ns["blocks"](str(master)):
        if c==b"SC" and get("Scene",b,"id.name")[2:]=="Maple | Where the Wing Fell · origin":
            origin.append(tuple(get("Scene",b,"r."+f) for f in ("frs_sec","frs_sec_base","sfra","efra","framelen")))
    need(origin==[(18,1.,1,168,1.)])
    originals=list(ns["names"])
    need(len(originals)==4)
    for n in originals:
        cur=ns["action_curves"][n+" [shape]"]
        for label,lo,hi in (("Visible phase · 128",1.,0.),("Visible phase · 136",0.,1.)):
            actual=[(float(v[1][0]),float(v[1][1]),int(i)) for v,i in cur['key_blocks["'+label+'"].value'] if 128<=v[1][0]<=136]
            need(actual==[(128.,lo,1),(136.,hi,1)])
        # Prove every exported channel remains sourced only by these relative keys.
        for frame in range(128,137):
            _,w=ns["world_shape"](n,frame)
            expected={k:v for k,v in (("Visible phase · 128",(136-frame)/8.),
                                      ("Visible phase · 136",(frame-128)/8.)) if v}
            need(w==expected)
    return 18,originals

def decode(path,want):
    raw=Path(path).read_bytes()
    need(sha(raw)==want)
    magic,version,length,jlen,typ=struct.unpack_from("<4sIII4s",raw)
    need((magic,version,length,typ)==(b"glTF",2,len(raw),b"JSON"))
    data=json.loads(raw[20:20+jlen])
    n,t=struct.unpack_from("<I4s",raw,20+jlen)
    b=raw[28+jlen:];need(n==len(b) and t==b"BIN\0" and "animations" not in data)
    def arr(i,ct,ty):
        a=data["accessors"][i];v=data["bufferViews"][a["bufferView"]]
        need((a["componentType"],a["type"],v["buffer"])==(ct,ty,0) and "byteStride" not in v and "sparse" not in a)
        k={"VEC3":3,"SCALAR":1}[ty]
        return np.frombuffer(b,dtype={5126:"<f4",5123:"<u2"}[ct],count=a["count"]*k,
                             offset=v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    def mesh(i):
        n=data["nodes"][i];p,=data["meshes"][n["mesh"]]["primitives"]
        need(set(n)=={"name","mesh","extras"} and set(p["attributes"])=={"POSITION","NORMAL"})
        return n,arr(p["attributes"]["POSITION"],5126,"VEC3"),arr(p["attributes"]["NORMAL"],5126,"VEC3"),arr(p["indices"],5123,"SCALAR")
    return data,mesh

def assemble(producer,master,pair,mid):
    fps,names=authored_clock(producer,master)
    a,mesh=decode(pair,PAIR);m,midmesh=decode(mid,MID)
    start_nodes,end_nodes=(s["nodes"] for s in a["scenes"])
    mid_nodes,=(s["nodes"] for s in m["scenes"])
    need(len(start_nodes)==len(end_nodes)==len(mid_nodes)==4)
    duration=np.float32(8./fps)
    need(abs(float(duration)-8./fps)<3e-8)
    D={"asset":{"version":"2.0","generator":"Maple f128–136 authored relative-key morph",
                "extras":{"scope":SCOPE,"master_sha256":MASTER,"source_pair_sha256":PAIR,
                          "source_midpoint_sha256":MID,"authored_fps":fps}},
        "scene":0,"scenes":[{"name":"Original Maple upper fork f128→f136 (wood only)","nodes":[0,1,2,3]}],
        "nodes":[],"meshes":[],"accessors":[],"bufferViews":[],"materials":a["materials"]}
    B=bytearray()
    def push(x,ct,typ,target=None,bounds=False):
        raw=x.tobytes()
        B.extend(bytes((-len(B))%4)); start=len(B); B.extend(raw)
        i=len(D["bufferViews"]);v={"buffer":0,"byteOffset":start,"byteLength":len(raw)}
        if target is not None:v["target"]=target
        D["bufferViews"].append(v)
        j=len(D["accessors"]);r={"bufferView":i,"componentType":ct,"count":len(x),"type":typ}
        if bounds:
            r["min"]=np.atleast_1d(np.min(x,axis=0)).tolist()
            r["max"]=np.atleast_1d(np.max(x,axis=0)).tolist()
        D["accessors"].append(r);return j
    outcome=[]
    for i,(x,y,z,label) in enumerate(zip(start_nodes,end_nodes,mid_nodes,names)):
        n,p,N,t=mesh(x); e,q,M,u=mesh(y); h,r,_,v=midmesh(z)
        need(n["name"]==e["name"]==h["name"]==label)
        need(n["extras"]["source_object"]==e["extras"]["source_object"]==h["extras"]["source_object"])
        need(p.shape==q.shape==r.shape==N.shape==M.shape==(192,3))
        need(t.shape==u.shape==v.shape==(1140,1) and t.tobytes()==u.tobytes()==v.tobytes())
        dp=np.ascontiguousarray(q.astype(float)-p,dtype="<f4")
        dn=np.ascontiguousarray(M.astype(float)-N,dtype="<f4")
        finish=(p+dp).astype(float)
        middle=(p+np.float32(.5)*dp).astype(float)
        err=lambda x,y:float(np.linalg.norm(x.astype(float)-y.astype(float),axis=1).max()*1e6)
        ea,eb=err(finish,q),err(middle,r)
        # Float32 morph math and the separate archived relative-key emission can differ by rounding.
        need(ea<.12 and eb<.12)
        A={"POSITION":push(p,5126,"VEC3",34962,True),"NORMAL":push(N,5126,"VEC3",34962)}
        P={"POSITION":push(dp,5126,"VEC3",34962,True),"NORMAL":push(dn,5126,"VEC3",34962)}
        I=push(t.ravel(),5123,"SCALAR",34963)
        D["meshes"].append({"name":label,"weights":[0.],
                            "primitives":[{"mode":4,"material":0,"attributes":A,"indices":I,"targets":[P]}]})
        D["nodes"].append({"name":label,"mesh":i,"extras":{"source_object":n["extras"]["source_object"]}})
        outcome.append({"actor":label,"vertices":192,"triangles":380,
                        "endpoint_max_positional_rounding_um":ea,"midpoint_max_positional_rounding_um":eb})
    ti=push(np.array([0.,duration],dtype="<f4"),5126,"SCALAR",bounds=True)
    wi=push(np.array([0.,1.],dtype="<f4"),5126,"SCALAR")
    D["animations"]=[{"name":"Original shape keys 128–136, LINEAR at 18 fps",
       "samplers":[{"input":ti,"output":wi,"interpolation":"LINEAR"}],
       "channels":[{"sampler":0,"target":{"node":i,"path":"weights"}} for i in range(4)]}]
    B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
    j=json.dumps(D,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
    j+=b" "*((-len(j))%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
    return out,{"scope":SCOPE,"master_sha256":MASTER,"pair_sha256":PAIR,"f132_sha256":MID,"fps":fps,
                 "frame_range":[128,136],"duration_exact_rational_s":"4/9","duration_glb_f32_s":float(duration),
                 "actors":outcome,"glb_bytes":len(out),"glb_sha256":sha(out)}
if __name__=="__main__":
    asset,receipt=assemble(*sys.argv[1:])
    sys.stdout.buffer.write(asset)
    print(json.dumps(receipt,indent=2,ensure_ascii=False,allow_nan=False),file=sys.stderr)
