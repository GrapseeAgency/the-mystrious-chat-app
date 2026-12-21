"""Matched original live and dry slot-01 base geometry; no native evaluation."""
from pathlib import Path
import hashlib, json, struct, sys
import numpy as np

READER="3922571a4317bacdc4b73fb98eb02674e798713f3a798c7303626e20e623665d"
MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
LIVE="Leaf · seven lobes · 01"
DRY="Windrow · 01"
SCOPE=("Matched original adult-season Maple palette slot 01, live source shape-frame 2897 vs stored dry Windrow blade. "
       "Two separate normalized local prototype poses, identical indexed source topology, neutral untextured presentation. "
       "Before both original Geometry Nodes modifiers. No same-instance, fall, timing, render, native geometry or app claim.")
def sha(blob): return hashlib.sha256(blob).hexdigest()
def need(x):
    if not x:raise ValueError("pinned original topology, variant or source geometry gate failed")
def load_reader(producer,master):
    raw=Path(producer).read_bytes();need(sha(raw)==READER)
    s=raw.decode();script=s[:s.index('\nids=("69992')]
    a=script.index("targets=set("); b=script.index("\ndes=",a)
    script=script[:a]+"targets=set("+repr([LIVE,DRY])+")"+script[b:]
    script="\n".join(("names="+repr([LIVE])) if x.startswith("names=[") else x for x in script.splitlines())+"\n"
    state={"__name__":"pinned_reader"}; args=sys.argv[:]
    try:
        sys.argv=[args[0],str(master)]
        exec(compile(script,"pinned_raw_blender_reader.py","exec"),state)
    finally:sys.argv=args
    need(state["sha"].hexdigest()==MASTER)
    return state

def raw_text(c,master,name):
    order,get=c["order"],c["get"]
    doc=None; active=False; data={}
    for code,addr,j,n,b in c["blocks"](str(master)):
        k=order[j]
        if code!=b"DATA":
            active=code==b"TX" and get(k,b,"id.name")[2:]==name
            if active:need(doc is None);doc=b
        elif active:data[addr]=(k,b)
    need(doc is not None)
    a,last=get("Text",doc,"lines");prev=0;rows=[]
    while a:
        k,p=data[a];need(k=="TextLine" and get(k,p,"prev")==prev)
        blob=data[get(k,p,"line")][1]
        rows.append(blob[:get(k,p,"len")].decode())
        prev,a=a,get(k,p,"next")
    need(prev==last)
    raw="\n".join(rows).encode()
    return json.loads(raw),sha(raw)

def assemble(producer,master):
    c=load_reader(producer,master)
    get,props=c["get"],c["prop_arrays"]
    ledger,ledger_sha=raw_text(c,master,"Maple | Five and Seven reconstruction")
    need(ledger["five_lobed_indices"]==[1,4,7,11,14,17] and "1" in ledger["edit"])
    p=props(DRY)
    need((p["from_lamina"],p["variant_id"],p["fold_pose"])==(LIVE,1,2612))
    G=[]
    for name in (LIVE,DRY):
        _,_,ob=c["obs"][name]
        need(all(get("Object",ob,k)==x for k,x in {"loc":(0.,0.,0.),"rot":(0.,0.,0.),
             "size":(1.,1.,1.),"parent":0,"constraints":(0,0)}.items()))
        mod=list(c["walk_mod"]("Object",ob))
        need(len(mod)==2 and all(x[0]=="NodesModifierData" for x in mod))
        _,kind,d=c["meshes"][name]
        need(get(kind,d,"id.name")[2:]==("Editable prototype 1 area64.001" if name==LIVE else "After release · 01"))
        if name==DRY:need(get(kind,d,"key")==0)
        G.append(c["attrs"](kind,d))
    topology=("offsets",".edge_verts",".corner_vert",".corner_edge")
    need(all(G[0][k].tobytes()==G[1][k].tobytes() for k in topology))
    tri=c["tri_fan"](G[0])
    need(tri.shape==(1139,3) and np.array_equal(tri,c["tri_fan"](G[1])))
    need(G[0]["palmate_ray"].tobytes()==G[1]["palmate_ray"].tobytes())
    shapes=list(c["shape"][LIVE].values())
    need(shapes[0]["name"]=="Basis" and len(shapes)==13 and
         all(x["relative"]==0 and not x["vgroup"] and x["ar"].shape==(694,3) for x in shapes))
    base=shapes[0]["ar"]; live=base.copy();weights={}
    ac=c["action_curves"][LIVE+" [shape]"]
    for x in shapes[1:]:
        key='key_blocks["'+x["name"]+'"].value'
        w=float(c["val"](ac[key],2897)) if key in ac else float(x["curval"])
        need(np.isfinite(w) and 0<=w<=1)
        live+=np.float32(w)*(x["ar"]-base)
        weights[x["name"]]=w
    need(set(ac)<=set('key_blocks["'+x["name"]+'"].value' for x in shapes[1:]))
    dry=G[1]["position"]
    need(live.shape==dry.shape==(694,3))
    need(np.isfinite(live).all() and np.isfinite(dry).all())
    D={"asset":{"version":"2.0","generator":"Maple original late-season slot01 matched base shapes",
                "extras":{"scope":SCOPE,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c",
                          "original_master_sha256":MASTER,"five_lobe_palette_ledger_sha256":ledger_sha}},
       "scene":0,"scenes":[],"nodes":[],"meshes":[],"accessors":[],"bufferViews":[],
       "materials":[{"name":"Neutral blade","doubleSided":True,
                      "pbrMetallicRoughness":{"baseColorFactor":[.46,.46,.46,1.],"metallicFactor":0.,"roughnessFactor":.9}}]}
    B=bytearray()
    def add(a,ct,tag,target,bounds=False):
        B.extend(bytes((-len(B))%4));p=len(B);b=a.tobytes();B.extend(b)
        i=len(D["bufferViews"]);D["bufferViews"].append({"buffer":0,"byteOffset":p,"byteLength":len(b),"target":target})
        j=len(D["accessors"]);spec={"bufferView":i,"componentType":ct,"count":len(a),"type":tag}
        if bounds:spec.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        D["accessors"].append(spec);return j
    ray=G[0]["palmate_ray"]
    ray_port=np.ascontiguousarray(ray,dtype="<f4")
    need(np.array_equal(ray,ray_port))
    ir=add(ray_port,5126,"SCALAR",34962)
    it=add(np.ascontiguousarray(tri.ravel(),dtype="<u2"),5123,"SCALAR",34963)
    measures=[]
    for i,(name,v) in enumerate(((LIVE,live),(DRY,dry))):
        p=np.ascontiguousarray(v[:,[0,2,1]],dtype="<f4");p[:,2]*=-1
        np0=p[tri].astype(float)
        cross=np.cross(np0[:,1]-np0[:,0],np0[:,2]-np0[:,0])
        need((np.linalg.norm(cross,axis=1)>1e-15).all())
        nm=np.zeros(p.shape,float)
        for j in range(3):np.add.at(nm,tri[:,j],cross)
        n=np.linalg.norm(nm,axis=1)
        need((n>1e-15).all())
        a={"POSITION":add(p,5126,"VEC3",34962,True),
           "NORMAL":add(np.ascontiguousarray(nm/n[:,None],dtype="<f4"),5126,"VEC3",34962),
           "_PALMATE_RAY":ir}
        D["meshes"].append({"name":name,"primitives":[{"attributes":a,"indices":it,"mode":4,"material":0}]})
        d={"original_prototype":name,"source_frame":2897,"authored_relative_weights":weights} if i==0 else {
           "original_prototype":DRY,"from_lamina":LIVE,"fold_pose_metadata":2612,"geometry_role":"stored dry palette endpoint"}
        D["nodes"].append({"name":name,"mesh":i,"extras":d})
        D["scenes"].append({"name":("Live source f2897" if i==0 else "Stored dry Windrow counterpart"),"nodes":[i]})
        measures.append({"actor":name,"local_xyz_extent":np.ptp(v,axis=0).tolist(),
                         "local_surface_area":float(.5*np.linalg.norm(cross,axis=1).sum()),
                         "local_position_sha256":sha(v.tobytes())})
    d0=measures[0]["local_xyz_extent"];d1=measures[1]["local_xyz_extent"]
    displacement=np.linalg.norm(dry-live,axis=1)
    changed=int(np.count_nonzero(displacement>.02))
    # Natural-size metric in the shared local frame: the dry blade narrows
    # and shortens; do not assume a major increase in global depth.
    need(d0[0]-d1[0]>.04 and d0[1]-d1[1]>.05 and changed>64 and float(displacement.max())>.1)
    B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
    j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode();j+=b" "*((-len(j))%4)
    result=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
    return result,{"scope":SCOPE,"master_sha256":MASTER,"palette_ledger_sha256":ledger_sha,
       "live_sample_frame":2897,"dry_fold_pose_metadata":2612,"live_source_weights":weights,
       "shared_raw_topology_sha256":{k:sha(G[0][k].tobytes())for k in topology},
       "shared_palmate_ray_sha256":sha(ray.tobytes()),"vertices_per_pose":694,"triangles_per_pose":1139,
       "measurements":measures,"max_local_vertex_displacement":float(displacement.max()),"vertices_displaced_over_0p02_local_units":changed,
       "glb_bytes":len(result),"glb_sha256":sha(result)}
if __name__=="__main__":
    shape,report=assemble(*sys.argv[1:])
    sys.stdout.buffer.write(shape)
    print(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),file=sys.stderr)
