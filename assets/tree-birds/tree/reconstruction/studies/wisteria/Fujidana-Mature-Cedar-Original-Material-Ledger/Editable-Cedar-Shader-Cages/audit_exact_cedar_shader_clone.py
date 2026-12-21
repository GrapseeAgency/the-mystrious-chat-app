"""Verify the exact saved cedar clone cages, native shader graph controls and path arrays."""
import collections,hashlib,importlib.util,json,math,re,struct,sys
from pathlib import Path
PINS=("7c1077cabcae32fb372da82148f39ffa2e70bb03d8298e9b03ce43a928d181cf",
      "d8c6724f261f56ef753c5298222eb9464b8823bb26dc243b106e75d8f5e4e1f6",
      "222e7d8e3ee4ec00507b9ade889e699826ec35f8f49cb01950de431f1e35575f",
      "4af62a1890ab158d2fc2625ac192a4633b45d26922bd391e8e89018c22cfbfe4",
      "7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2")
def req(ok,s):
    if not ok:raise ValueError(s)
def sha(b):return hashlib.sha256(b).hexdigest()
def fields(blob):
    off=12
    while off+24<=len(blob):
        c,n,a,t,k=struct.unpack_from("<4sIQII",blob,off);off+=24
        v=blob[off:off+n];off+=n
        req(len(v)==n,"truncated .blend")
        yield c,a,t,k,v
        if c==b"ENDB":
            req(off==len(blob),"unexpected tail")
            return
    raise ValueError("missing ENDB")
def trip(v):return tuple(zip(v[::3],v[1::3],v[2::3]))
def audit(native,glb,ledger,controls,D):
    b,g0,le,nctrl=(p.read_bytes() for p in (native,glb,ledger,controls))
    req(tuple(map(sha,(b,g0,le,nctrl)))==PINS[:4] and len(b)==661028 and b[:12]==b"BLENDER-v403","wrong exact inputs")
    rx=rb"(?:/workspace/|/home/|/tmp(?:/|\x00)|/root/|/mnt/|/Users/|[a-z]:[\\/][A-Za-z0-9._ -]{2,}|file://|github_pat_[A-Za-z0-9]+|ghp_[A-Za-z0-9]{15,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
    req(not re.search(rx,b,re.I),"private path pattern present")
    j=json.loads(le);supp=json.loads(nctrl)["cedar_non_socket_original_le_bits"]
    expect=j["original_mesh_material_bindings"]; rolegraphs=j["exact_saved_shader_controls"]
    q=struct.unpack_from("<I",g0,12)[0];gl=json.loads(g0[20:20+q]);gb=g0[28+q:]
    def acc(i,f):
        a=gl["accessors"][i];w=gl["bufferViews"][a["bufferView"]]
        return struct.unpack_from(f"<{w['byteLength']//struct.calcsize('<'+f)}{f}",gb,w["byteOffset"])
    nodes={a["name"]:a for a in gl["nodes"]}
    rows=list(fields(b));ty,L=D.parse_dna(next(q for c,a,t,n,q in rows if c==b"DNA1"))
    req(all(L[t][0]==L[t][2] for t in ("Scene","RenderData","FileGlobal","FileSelectParams","Collection","CollectionObject","Object",
         "Mesh","Material","CustomData","CustomDataLayer","bNodeTree","bNode","bNodeSocket","bNodeLink","ColorBand","CBData","TexMapping","NodeTexNoise","ColorMapping")), "unknown saved layouts")
    r={a:(ty[t],k,v) for c,a,t,k,v in rows if c not in (b"DNA1",b"ENDB",b"GLOB")}
    req(not ({"Library","Image","Text","Camera","Light","World","bAction","Key","MovieClip","Sound","Volume"}&{t for t,n,b in r.values()}),"extra external/animation ID")
    sl=lambda t,b,k:D.slice_field(L,t,b,k)
    m=lambda t,b,k,f:D.mp(L,t,b,k,f)
    tx=lambda t,b,k:D.txt(sl(t,b,k))
    ids=lambda t:{a:v for a,(y,n,v) in r.items() if y==t and n==1}
    raw=lambda a:r[a][2]
    def out(a,t,k=1):
        y,n,v=r[a];req(y==t and n==k,"wrong saved owned record");return v
    def one(t):
        v=ids(t);req(len(v)==1,"unexpected saved singleton");return next(iter(v.values()))
    def walk(v,t,f,sub):
        h,last=m(t,v,f,"Q");seen={}; prev=0
        while h:
            req(h not in seen,"saved graph list cycle")
            item=out(h,sub);req(m(sub,item,"prev","Q")==prev,"list back-reference mismatch")
            seen[h]=item;prev,h=h,m(sub,item,"next","Q")
        req(prev==last,"saved linked list tail mismatch")
        return seen
    def path(v,n):
        req(len(v)==n and v[:3]==b"//\0" and set(v[3:])<={0,109},"unhygienic saved path field")
        return dict(bytes=n,sha256=sha(v),benign_count=v[3:].count(b"m"))
    sc=one("Scene");rc=sl("Scene",sc,"r")
    gfx=next(v for c,a,t,n,v in rows if c==b"GLOB")
    req(not any(sl("FileGlobal",gfx,"filename")),"saved global path not blank")
    paths={"render":path(sl("RenderData",rc,"pic"),1024),"file_browser":path(sl("FileSelectParams",one("FileSelectParams"),"dir"),1090)}
    col=out(m("Scene",sc,"master_collection","Q"),"Collection")
    objs=ids("Object"); meshes=ids("Mesh");mats=ids("Material")
    req(not any(m("Collection",col,"children","Q")) and {m("CollectionObject",o,"ob","Q") for o in walk(col,"Collection","gobject","CollectionObject").values()}==set(objs)
         and len(objs)==len(meshes)==32 and len(mats)==2,"native cedar clone ownership differs")
    matname={a:D.nname(L,"Material",x) for a,x in mats.items()}
    req(set(matname.values())==set(rolegraphs),"wrong cedar material IDs")
    assignments={};usedmeshes=set()
    def attr(me,dom,name,kind):
        w=sl("Mesh",me,dom);cnt=m("CustomData",w,"totlayer","i");a=m("CustomData",w,"layers","Q")
        if not cnt:return None
        ar=out(a,"CustomDataLayer",cnt);s=L["CustomDataLayer"][0]; matches=[]
        for i in range(cnt):
            row=ar[i*s:(i+1)*s]
            if tx("CustomDataLayer",row,"name")==name and m("CustomDataLayer",row,"type","i")==kind:
                matches.append(raw(m("CustomDataLayer",row,"data","Q")))
        req(len(matches)<2,"duplicate native mesh role")
        return matches[0] if matches else None
    for o in objs.values():
        name=D.nname(L,"Object",o); req(name in expect and name not in assignments,"unexpected native cedar object")
        ma=m("Object",o,"data","Q"); req(ma not in usedmeshes,"shared native Mesh ownership");usedmeshes.add(ma);me=meshes[ma]
        n=nodes[name];gmesh=gl["meshes"][n["mesh"]];pr=gmesh["primitives"][0]
        loc=n["translation"]; q=n["rotation"];T="Object"
        req(not m(T,o,"parent","Q") and not m(T,o,"adt","Q") and not any(m(T,o,"modifiers","Q"))
             and not any(m(T,o,"constraints","Q")) and m(T,o,"size","f")==[1.]*3
             and math.dist(m(T,o,"loc","f"),(loc[0],-loc[2],loc[1]))<2e-7
             and math.dist(m(T,o,"quat","f"),(q[3],q[0],-q[2],q[1]))<1e-7,"saved cedar clone transform differs")
        pv=tuple((x,-z,y) for x,y,z in trip(acc(pr["attributes"]["POSITION"],"f")))
        req(trip(struct.unpack("<24f",attr(me,"vdata","position",48)))==pv
             and struct.unpack("<36i",attr(me,"ldata",".corner_vert",11))==acc(pr["indices"],"H")
             and struct.unpack("<13i",raw(m("Mesh",me,"poly_offset_indices","Q")))==tuple(range(0,37,3)),
             "saved cedar clone mesh differs")
        mi=attr(me,"pdata","material_index",11)
        slot=matname[struct.unpack("<Q",raw(m("Mesh",me,"mat","Q")))[0]]
        req((mi is None or not any(mi)) and not any(raw(m(T,o,"matbits","Q"))) and slot==expect[name]["material"]
             and D.nname(L,"Mesh",me)==expect[name]["saved_mesh"],"exact source material binding lost")
        assignments[name]=slot
    req(usedmeshes==set(meshes) and collections.Counter(assignments.values())==j["role_counts"],"wrong aggregate cedar assignment")
    graphs={};numbers={"bNodeSocketValueFloat":"f","bNodeSocketValueVector":"f","bNodeSocketValueRGBA":"f",
                        "bNodeSocketValueInt":"i","bNodeSocketValueBoolean":"B"}
    for ma,mt in mats.items():
        role=matname[ma];want=rolegraphs[role];ex=supp[role]
        tree=out(m("Material",mt,"nodetree","Q"),"bNodeTree");T="bNode";S="bNodeSocket"
        nd=walk(tree,"bNodeTree","nodes",T); links=walk(tree,"bNodeTree","links","bNodeLink")
        req(len(nd)==len(links)==7 and m("bNodeTree",tree,"owner_id","Q")==ma and not m("Material",mt,"adt","Q"),"saved node tree size/owner differs")
        ptr={};defaults=0
        for a,node in nd.items():
            name=tx(T,node,"name");typ=tx(T,node,"idname"); w=want["saved_nodes"][name]
            req(typ==w["type"] and not m(T,node,"id","Q") and not m(T,node,"parent","Q"),"saved node identity/owner differs")
            for f in ("custom1","custom2","custom3","custom4"):
                req(sl(T,node,f).hex()==ex["nodes"][typ][f],"saved exact node-specific control differs")
            if typ=="ShaderNodeNoise":raise ValueError("unexpected node type")
            if typ=="ShaderNodeTexNoise":
                noise=out(m(T,node,"storage","Q"),"NodeTexNoise");bs=sl("NodeTexNoise",noise,"base")
                for f,v in ex["noise_control_bits"].items():req(sl("NodeTexNoise",noise,f).hex()==v,"saved noise values differ")
                mp=sl("NodeTexBase",bs,"tex_mapping")
                cm=sl("NodeTexBase",bs,"color_mapping")
                for f,v in ex["noise_mapping_bits"].items():req(sl("TexMapping",mp,f).hex()==v,"saved Noise mapping bits differ")
                for f,v in ex["noise_legacy_color_mapping_bits"].items():req(sl("ColorMapping",cm,f).hex()==v,"saved Noise legacy control bits differ")
                req(not m("TexMapping",mp,"ob","Q"),"unexpected source mapping object")
            if typ=="ShaderNodeValToRGB":
                cb=out(m(T,node,"storage","Q"),"ColorBand");rr=w["saved_ramp"]
                req({f:m("ColorBand",cb,f,"B") for f in rr["enum_fields"]}==rr["enum_fields"] and m("ColorBand",cb,"tot","h")==3,"saved ramp enum/count differs")
                ar=sl("ColorBand",cb,"data")
                for i,p in enumerate(rr["stops"]):
                    req({f:m("CBData",ar[24*i:24*(i+1)],f,"f") for f in p}==p,"saved exact ramp changed")
            ds={}
            for f in ("inputs","outputs"):
                for i,v in walk(node,T,f,S).items():
                    k=tx(S,v,"identifier");ptr[i]=(a,name,k)
                    dv=m(S,v,"default_value","Q")
                    if f=="inputs" and dv:
                        dt,_,db=r[dv];req(dt in numbers,"unsupported native socket type")
                        ds[k]=m(dt,db,"value",numbers[dt])
            req(ds=={k:x["stored_value"] for k,x in w["authored_defaults"].items()},"saved socket values differ")
            defaults+=len(ds)
        edges=[]
        for lk in links.values():
            T="bNodeLink"
            a,f,fp=ptr[m(T,lk,"fromsock","Q")];bb,t,tp=ptr[m(T,lk,"tosock","Q")]
            req(a==m(T,lk,"fromnode","Q") and bb==m(T,lk,"tonode","Q"),"native link ownership differs")
            edges.append([f,fp,t,tp,m(T,lk,"flag","i")])
        req(sorted(edges)==sorted(want["saved_links_with_raw_flags"]),"saved exact authored links differ")
        graphs[role]={"nodes":7,"links":7,"exact_saved_socket_defaults":defaults,"exact_noise_mapping_and_enabled_controls":True}
    return dict(asset=native.name,byte_length=len(b),sha256=PINS[0],input_glb_sha256=PINS[1],original_ledger_sha256=PINS[2],
                non_socket_controls_sha256=PINS[3],cedar_mesh_members=32,role_counts=j["role_counts"],roles=graphs,
                exact_portable_cage_positions_indices_transforms=True,serialized_path_fields=paths,whole_file_private_pattern_scan=True,
                original_master_opened=False,rendered=False,cold_reopened=False,
                scope="exact reconstructed shader controls on standalone portable cages, not original modifier/coordinate or render parity")
if __name__=="__main__":
    sys.dont_write_bytecode=True
    n,g,l,c,d=map(Path,sys.argv[1:]);req(sha(d.read_bytes())==PINS[4],"wrong pinned SDNA reader")
    s=importlib.util.spec_from_file_location("sdna",d);D=importlib.util.module_from_spec(s);s.loader.exec_module(D)
    print(json.dumps(audit(n,g,l,c,D),ensure_ascii=False,indent=2))
