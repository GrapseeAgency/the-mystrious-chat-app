"""Static native-file manifest: two independent saved-cage scene graphs and scrubbed path arrays."""
import hashlib, importlib.util, json, re, struct, sys
from pathlib import Path

SDNA = "7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
PIN = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SPECS = {
    "01 · Young vine and first stake": (2,1472,2936,"d62ae5fb45da584fc139688627aac98ee8edb7ad228281d431cc5aa484c14a07"),
    "02 · Mature cedar and central braid": (35,12924,25708,"d8c6724f261f56ef753c5298222eb9464b8823bb26dc243b106e75d8f5e4e1f6"),
}
def sha(b):
    return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def read(p,D):
    raw=p.read_bytes()
    need(raw[:12]==b"BLENDER-v403" and 0 < len(raw) < 8_000_000,"unexpected file version/bounds")
    forbidden=re.compile(rb"(?:/home/|/tmp(?:/|\x00)|/workspace/|/root/|/mnt/|/Users/|[A-Za-z]:[\\/]|file://|github_pat_[A-Za-z0-9]+|ghp_[A-Za-z0-9]{15,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)",re.I)
    need(not forbidden.search(raw),"private path/credential pattern exists in native bytes")
    blocks={}; off=12; dna=None; glob=None
    while off+24<=len(raw):
        c,n,a,t,k=struct.unpack_from("<4sIQII",raw,off);off+=24
        if c==b"ENDB": break
        data=raw[off:off+n];off+=n
        need(len(data)==n,"incomplete native block")
        if c==b"DNA1": dna=data
        elif c==b"GLOB": glob=data
        else:
            need(a not in blocks,"duplicate native address")
            blocks[a]=(c,t,k,data)
    need(c==b"ENDB" and off==len(raw) and dna and glob,"invalid native block closure")
    types,l=D.parse_dna(dna)
    for t in ("Scene","Collection","CollectionObject","Object","Mesh","FileGlobal","FileSelectParams","RenderData"):
        need(l[t][0]==l[t][2],"unknown SDNA padding")
    g=lambda t,b,k,f:D.mp(l,t,b,k,f)
    sl=lambda t,b,k:D.slice_field(l,t,b,k)
    def as_type(addr,typ):
        _,t,n,buf=blocks[addr]
        need(types[t]==typ and n==1,"wrong native pointer type")
        return buf
    def neutral(field,count):
        need(len(field)==count and field[:3]==b"//\0" and set(field[3:])<={0,ord("m")},
             "path remained in neutralized SDNA array")
        return dict(bytes=count,sha256=sha(field),benign_tail_fill_bytes=field[3:].count(b"m"),prefix="//")
    all_types={types[t] for _,t,_,_ in blocks.values()}
    need(not all_types&{"Library","Image","Text","Camera","Light","bAction","World","MovieClip","Sound","Volume"},
         "unexpected external, script, camera, light, or animation ID")
    gf=sl("FileGlobal",glob,"filename")
    need(len(gf)==1024 and not any(gf),"nonempty FileGlobal filename")
    browser=[neutral(sl("FileSelectParams",b,"dir"),1090) for _,t,k,b in blocks.values() if types[t]=="FileSelectParams" and k==1]
    need(len(browser)==1,"unexpected native file-browser inventory")
    scenes={}; all_obj={a for a,(_,t,_,_) in blocks.items() if types[t]=="Object"}
    all_mesh={a for a,(_,t,_,_) in blocks.items() if types[t]=="Mesh"}
    obj_seen=set();mesh_seen=set()
    for a,(c,t,k,b) in blocks.items():
        if c!=b"SC\0\0": continue
        need(types[t]=="Scene" and k==1 and all(not g("Scene",b,k,"Q") for k in ("camera","world","adt")),
             "unexpected native scene extras")
        name=D.nname(l,"Scene",b)
        need(name in SPECS and name not in scenes,"wrong native scene identity")
        rf=neutral(sl("RenderData",sl("Scene",b,"r"),"pic"),1024)
        cb=as_type(g("Scene",b,"master_collection","Q"),"Collection")
        need(not any(g("Collection",cb,"children","Q")),"unexpected nested scene root")
        cur,last=g("Collection",cb,"gobject","Q"); seen=set(); tally=[0,0,0]; prev=0
        while cur:
            need(cur not in seen,"serialized collection cycle")
            link=as_type(cur,"CollectionObject")
            need(g("CollectionObject",link,"prev","Q")==prev,"incorrect scene-linked-list back reference")
            ap=g("CollectionObject",link,"ob","Q")
            need(ap not in obj_seen,"cross-scene object link")
            ob=as_type(ap,"Object")
            need(g("Object",ob,"type","h")==1 and not g("Object",ob,"parent","Q")
                 and not g("Object",ob,"adt","Q"),"unexpected native joint type")
            mp=g("Object",ob,"data","Q")
            need(mp not in mesh_seen,"cross-scene mesh link")
            mesh=as_type(mp,"Mesh")
            vs,fs,cs=[g("Mesh",mesh,k,"i") for k in ("totvert","totpoly","totloop")]
            need(vs>0 and fs>0 and cs==3*fs,"unexpected native mesh topology")
            tally[0]+=1;tally[1]+=vs;tally[2]+=fs
            seen.add(cur);obj_seen.add(ap);mesh_seen.add(mp)
            prev,cur=cur,g("CollectionObject",link,"next","Q")
        need(prev==last and tuple(tally)==SPECS[name][:3],"wrong scene totals")
        scenes[name]=dict(scene=name,objects=tally[0],vertices=tally[1],triangles=tally[2],
                          source_portable_sha256=SPECS[name][3],relative_render_path_field=rf)
    need(set(scenes)==set(SPECS) and obj_seen==all_obj and mesh_seen==all_mesh,"serialized scene graph not closed")
    return dict(blend_basename=p.name,blend_bytes=len(raw),blend_sha256=sha(raw),
                blender_author_executable_sha256=PIN, file_header="BLENDER-v403",
                file_global_filename_entirely_zero=True,file_browser_directory=browser[0],
                full_file_private_pattern_scan_passed=True,separately_owned_scene_graphs=list(scenes.values()),
                external_reference_ids=0, master_opened=False,rendered=False,cold_reopened=False)
if __name__=="__main__":
    sys.dont_write_bytecode=True
    p,h=map(Path,sys.argv[1:])
    need(sha(h.read_bytes())==SDNA,"wrong published SDNA helper")
    s=importlib.util.spec_from_file_location("sdna",h);D=importlib.util.module_from_spec(s);s.loader.exec_module(D)
    print(json.dumps(read(p,D),ensure_ascii=False,indent=2))
