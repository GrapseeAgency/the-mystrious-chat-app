"""Static seven-shaft original Maple f160 source study; no native evaluation."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import numpy as np

PRODUCER="3922571a4317bacdc4b73fb98eb02674e798713f3a798c7303626e20e623665d"
LOWER="e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7"
UPPER="1248ccb3e5842591d09518a22859941f47ad4fc0efa496799be67e4c1e95e03f"
MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
IDS=("1c73bbb2b483902c68e1709e","7928c7472851f08047bb4eff","69992a4c7c551935773bc78c",
     "a6e2bf1a36d1bb3b1a094056","21eb96442b45c2013317a22b","2a5dfea0f101c753481dac3d","2e31c1cfebe2b7ef5cd29819")
NAMES=["Where the Wing Fell | Inherited shaft "+i for i in IDS]
PARENTS=(None,0,1,1,2,4,4)
SCOPE=("Static unshifted young Maple f160 wood framework, seven original shafts and both established lateral arms. "
       "Stored pose before modifiers; no leaves, terrain, motion, native visibility or attachment, render, or app.")

def sha(b): return hashlib.sha256(b).hexdigest()
def need(p):
    if not p:raise ValueError("source identity, topology, or stored wood joint gate failed")

def archive(producer,master):
    b=Path(producer).read_bytes();need(sha(b)==PRODUCER)
    s=b.decode()
    raw=s[:s.index('\nids=("69992')]
    a=raw.index("targets=set(");z=raw.index("\ndes=",a)
    raw=raw[:a]+"targets=set("+repr(NAMES+["Wood "+i for i in IDS])+")"+raw[z:]
    raw="\n".join(("names="+repr(NAMES)) if l.startswith("names=[") else l for l in raw.splitlines())+"\n"
    c={"__name__":"pinned_archive_reader"};u=sys.argv[:]
    try:
        sys.argv=[u[0],str(master)]
        exec(compile(raw,"pinned_original_upper_fork_reader.py","exec"),c)
    finally:sys.argv=u
    need(c["sha"].hexdigest()==MASTER)
    return c

def decode(p,want):
    b=Path(p).read_bytes();need(sha(b)==want)
    magic,ver,length,j,t=struct.unpack_from("<4sIII4s",b)
    need((magic,ver,length,t)==(b"glTF",2,len(b),b"JSON"))
    d=json.loads(b[20:20+j]); bin=b[28+j:]
    need(struct.unpack_from("<I4s",b,20+j)==(len(bin),b"BIN\0"))
    def read(i,C,T):
        a=d["accessors"][i];v=d["bufferViews"][a["bufferView"]]
        need(a["componentType"]==C and a["type"]==T and v["buffer"]==0 and "byteStride" not in v and "sparse" not in a)
        k={"VEC3":3,"SCALAR":1}[T]
        return np.frombuffer(bin,dtype={5123:"<u2",5126:"<f4"}[C],count=a["count"]*k,
                             offset=v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    def anch(scene):
        result={}
        for i in d["scenes"][scene]["nodes"]:
            n=d["nodes"][i];q=n["extras"].get("source_object")
            if not isinstance(q,str) or not q.startswith("Wood "):continue
            need(set(n)=={"name","mesh","extras"})
            p,=d["meshes"][n["mesh"]]["primitives"]
            need(q[5:] not in result)
            result[q[5:]]=(read(p["attributes"]["POSITION"],5126,"VEC3"),read(p["indices"],5123,"SCALAR"))
        return result
    return anch

def author(producer,master,lower,upper):
    L=decode(lower,LOWER)(0)
    U=decode(upper,UPPER)(1)
    need(set(L)==set(IDS[:3]) and set(U)=={IDS[i] for i in (2,4,5,6)} and set(L)&set(U)=={IDS[2]})
    c=archive(producer,master)
    get,props=c["get"],c["prop_arrays"]
    V=[];G=[];T=[]
    for i,(uid,n) in enumerate(zip(IDS,NAMES)):
        op=props("Wood "+uid)
        need(props(n)["source_object"]=="Wood "+uid)
        if PARENTS[i] is not None:need(op["source_parent_id"]==IDS[PARENTS[i]])
        _,_,ob=c["obs"][n]
        fields={"loc":(0.,0.,0.),"rot":(0.,0.,0.),"size":(1.,1.,1.),"dloc":(0.,0.,0.),
                "drot":(0.,0.,0.),"dscale":(1.,1.,1.),"parent":0,"constraints":(0,0)}
        need(all(get("Object",ob,k)==x for k,x in fields.items()))
        actions=c["action_curves"][n+" [object]"]
        need(set(actions)=={"hide_render","hide_viewport"} and all(c["val"](x,160)==0. for x in actions.values()))
        key="Visible phase · 160"
        need(c["world_shape"](n,160)[1]=={key:1.})
        v,=(x["ar"] for x in c["shape"][n].values() if x["name"]==key)
        need(v.shape==((144,3) if i==0 else (192,3)))
        _,kind,k=c["meshes"][n];g=c["attrs"](kind,k);t=c["tri_fan"](g)
        need(len(t)==(284 if i==0 else 380))
        V.append(v);G.append(g);T.append(t)
    def seats(i,j):
        e=G[i][".edge_verts"]
        h=c["intersections"](V[i][e[:,0]],V[i][e[:,1]],V[j][T[j]])
        return [sum(bool(row) for row in h),sum(any(1e-6<x<1-1e-6 for x in row) for row in h)]
    contacts=[]
    for i,j in enumerate(PARENTS):
        if j is None:continue
        f,r=seats(i,j),seats(j,i)
        need(f[1]>=2)
        contacts.append({"child":IDS[i],"parent":IDS[j],"child_edges_all_and_strict":f,"reverse_edges_all_and_strict":r})
    D={"asset":{"version":"2.0","generator":"Maple original complete seven-shaft young wood frame",
                "extras":{"scope":SCOPE,"source_archive_sha256":MASTER,"source_age_frame":160,
                          "lower_source_sha256":LOWER,"upper_source_sha256":UPPER}},
       "scene":0,"scenes":[{"name":"Original f160 seven-shaft framework","nodes":list(range(7))}],
       "meshes":[],"nodes":[],"bufferViews":[],"accessors":[],
       "materials":[{"name":"Neutral wood","pbrMetallicRoughness":{"baseColorFactor":[.22,.15,.09,1.],
                                                                  "metallicFactor":0.,"roughnessFactor":.89}}]}
    B=bytearray()
    def emit(a,ct,ty,tar,bounds=False):
        B.extend(bytes((-len(B))%4));at=len(B);raw=a.tobytes();B.extend(raw)
        i=len(D["bufferViews"]);D["bufferViews"].append({"buffer":0,"byteOffset":at,"byteLength":len(raw),"target":tar})
        j=len(D["accessors"]);x={"bufferView":i,"componentType":ct,"type":ty,"count":len(a)}
        if bounds:x.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        D["accessors"].append(x);return j
    info=[]
    for i,(uid,n,v,t) in enumerate(zip(IDS,NAMES,V,T)):
        p=np.ascontiguousarray(v[:,[0,2,1]],dtype="<f4"); p[:,2]*=-1
        q=np.ascontiguousarray(t,dtype="<u2"); need(int(q.max())<len(p))
        if uid in L:need(p.tobytes()==L[uid][0].tobytes() and q.tobytes()==L[uid][1].tobytes())
        if uid in U:need(q.tobytes()==U[uid][1].tobytes())
        v0=p[t].astype(float);C=np.cross(v0[:,1]-v0[:,0],v0[:,2]-v0[:,0])
        need((np.linalg.norm(C,axis=-1)>1e-17).all())
        A=np.zeros(p.shape,float)
        for k in range(3):np.add.at(A,t[:,k],C)
        N=np.linalg.norm(A,axis=1);need((N>1e-16).all())
        attr={"POSITION":emit(p,5126,"VEC3",34962,True),
              "NORMAL":emit(np.ascontiguousarray(A/N[:,None],dtype="<f4"),5126,"VEC3",34962)}
        index=emit(q.ravel(),5123,"SCALAR",34963)
        D["meshes"].append({"name":n,"primitives":[{"mode":4,"material":0,"indices":index,"attributes":attr}]})
        D["nodes"].append({"name":n,"mesh":i,"extras":{"source_object":"Wood "+uid,"source_key":"Visible phase · 160",
                              "stored_coefficient":1.,"source_parent_actor":None if PARENTS[i] is None else IDS[PARENTS[i]]}})
        info.append({"source_actor":uid,"vertices":len(p),"triangles":len(t),"position_sha256":sha(p.tobytes()),
                     "positions_exact_to_published_f160":uid in L,"topology_exact_to_published_f136":uid in U})
    B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
    j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    j+=b" "*((-len(j))%4)
    out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
    ext=np.vstack(V)
    return out,{"scope":SCOPE,"frame":160,"source_master_sha256":MASTER,
         "glb_bytes":len(out),"glb_sha256":sha(out),"source_extents_m":np.vstack((ext.min(0),ext.max(0))).tolist(),
         "actors":info,"original_edge_seats":contacts,"previous_wood_actor_overlap":sorted(set(L)&set(U))}
if __name__=="__main__":
    x,r=author(*sys.argv[1:])
    sys.stdout.buffer.write(x)
    print(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False),file=sys.stderr)
