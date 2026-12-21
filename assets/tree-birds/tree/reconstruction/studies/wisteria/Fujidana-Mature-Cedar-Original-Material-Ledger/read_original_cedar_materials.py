"""Read only the two original cedar Material node graphs and 32 bound source cages."""
import collections,hashlib,importlib.util,json,math,struct,sys
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
CAGES="a787921934c9d19bd45eca74732520252778efb67cde89281a475e32b8ce542a"
ROLES=("Fujidana · rain-dark cedar","Fujidana · split cedar end")
TYPES=("ShaderNodeBsdfPrincipled","ShaderNodeOutputMaterial","ShaderNodeTexCoord","ShaderNodeVectorMath",
       "ShaderNodeTexNoise","ShaderNodeValToRGB","ShaderNodeBump")
def need(ok,s):
    if not ok:raise ValueError(s)
def sha(b):return hashlib.sha256(b).hexdigest()
def file(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p,receipt,D):
    need(p.stat().st_size==104719949 and file(p)==MASTER and file(receipt)==CAGES,"wrong exact master or cage receipt")
    scope=json.loads(receipt.read_bytes())
    actors={n:v for n,v in scope["objects"].items() if v["role"] in ROLES}
    need(len(actors)==32 and {n for n in actors if n.startswith("Fujidana · ")}==set(actors),"wrong cage inventory")
    typ,L=D.parse_dna(next(b for c,_,_,_,_,b in D.files(p) if c==b"DNA1"))
    g=lambda t,b,k,f:D.mp(L,t,b,k,f)
    sl=lambda t,b,k:D.slice_field(L,t,b,k)
    tx=lambda t,b,k:D.txt(sl(t,b,k))
    def records():
        for c,_,a,v,k,b in D.files(p):
            yield c,a,typ[v],k,b
    kinds={"Material","Mesh","Object","bNodeTree","bNode","bNodeSocket","bNodeLink","ColorBand","CBData",
           "NodeTexNoise","NodeTexBase","TexMapping","ID"}
    scalar={"bNodeSocketValueFloat":"f","bNodeSocketValueVector":"f","bNodeSocketValueRGBA":"f",
            "bNodeSocketValueInt":"i","bNodeSocketValueBoolean":"B"}
    need(all(L[t][0]==L[t][2] for t in kinds|set(scalar)),"unsupported exact SDNA layout")
    mats,meshes,objs,pools={},{},{},{r:{} for r in ROLES}
    active=None
    for c,a,t,k,b in records():
        if c==b"DATA":
            if active is not None and (t in ("bNodeTree","bNode","bNodeSocket","bNodeLink","ColorBand","NodeTexNoise") or t in scalar):
                pool=pools[active]
                need(a and a not in pool and k==1,"unexpected duplicate selected Material payload")
                pool[a]=(t,b)
            continue
        active=None
        if t not in ("Material","Mesh","Object"):continue
        n=D.nname(L,t,b)
        if t=="Material" and n in ROLES:
            need(n not in mats,"duplicate original cedar Material")
            mats[n]=(a,b)
            active=n
        if t=="Object" and n in actors:objs[n]=b
        if t=="Mesh" and n in {v["source_mesh"] for v in actors.values()}:meshes[n]=(a,b)
    need(set(mats)==set(ROLES) and set(objs)==set(actors) and len(meshes)==32,"source role identities missing")
    ptrs=set()
    for n,v in actors.items():
        o=objs[n];a,m=meshes[v["source_mesh"]]
        need(g("Object",o,"data","Q")==a and g("Object",o,"totcol","i")==g("Mesh",m,"totcol","h")==1
             and [g("Mesh",m,q,"i") for q in ("totvert","totpoly","totloop")]==[8,6,24],"wrong cage binding")
        ptrs|={g("Mesh",m,"mat","Q"),g("Object",o,"matbits","Q")}
    raw={a:b for _,a,_,_,b in records() if a in ptrs}
    need(set(raw)==ptrs,"missing original material-slot arrays")
    assignments={}
    for n,v in sorted(actors.items()):
        m=meshes[v["source_mesh"]][1];r=v["role"]
        need(raw[g("Mesh",m,"mat","Q")]==struct.pack("<Q",mats[r][0])
             and not any(raw[g("Object",objs[n],"matbits","Q")]),"original material role not bound through mesh slot")
        assignments[n]={"saved_mesh":v["source_mesh"],"mesh_slot_index":0,"material":r}
    need(collections.Counter(v["material"] for v in assignments.values())==dict(zip(ROLES,(26,6))),"assignment totals differ")
    def obj(a,t):
        s,b=pool[a];need(s==t,"wrong saved node record type");return b
    def walk(root,t,field,k,cap):
        results={};h,tail=g(t,root,field,"Q");prev=0
        while h:
            need(h not in results and len(results)<cap,"unbounded node graph")
            b=obj(h,k)
            if "prev" in L[k][1]:need(g(k,b,"prev","Q")==prev,"wrong linked-list chain")
            results[h]=b;prev,h=h,g(k,b,"next","Q")
        need(prev==tail,"wrong node list tail")
        return results
    out={}
    for role,(ma,m) in mats.items():
        pool=pools[role]
        tid=g("Material",m,"nodetree","Q")
        T="bNodeTree";tree=obj(tid,T)
        need(g("Material",m,"use_nodes","B")==1 and not g("Material",m,"adt","Q")
             and g(T,tree,"owner_id","Q")==ma and not g(T,tree,"adt","Q")
             and tx(T,tree,"idname")=="ShaderNodeTree" and not g("ID",sl(T,tree,"id"),"lib","Q"),
             "not a self-owned stored cedar shader")
        nd=walk(tree,T,"nodes","bNode",12)
        need(tuple(tx("bNode",n,"idname") for n in nd.values())==TYPES,"unrecognized saved graph inventory")
        input_,output={},{}
        res={}
        for a,n in nd.items():
            N="bNode";name=tx(N,n,"name");it=tx(N,n,"idname")
            need(name not in res and not g(N,n,"id","Q") and not g(N,n,"parent","Q"),"external or grouped shader node")
            base=dict(type=it,authored_defaults={},links_from={})
            for key,rs in (("inputs",input_),("outputs",output)):
                for i,b in walk(n,N,key,"bNodeSocket",80).items():
                    need(i not in rs,"duplicate graph socket")
                    rs[i]=(name,b,a)
            st=g(N,n,"storage","Q")
            if it=="ShaderNodeTexNoise":
                t="NodeTexNoise";b=obj(st,t)
                base["noise_raw_enum_and_flag_fields"]={f:int.from_bytes(sl(t,b,f),"little") for f in ("dimensions","type","normalize")}
                mapping=sl("NodeTexBase",sl(t,b,"base"),"tex_mapping")
                need(not g("TexMapping",mapping,"ob","Q"),"external texture coordinates")
                base["texture_mapping"]={f:g("TexMapping",mapping,f,"f") for f in ("loc","rot","size")}
            elif it=="ShaderNodeValToRGB":
                t="ColorBand";b=obj(st,t);count=g(t,b,"tot","h");sz=L["CBData"][0];data=sl(t,b,"data")
                need(2<=count<=6,"unknown cedar ramp count")
                base["saved_ramp"]={"enum_fields":{f:g(t,b,f,"B") for f in ("ipotype","ipotype_hue","color_mode")},
                    "stops":[{f:g("CBData",r,f,"f") for f in ("pos","r","g","b","a")}
                             for r in (data[i*sz:(i+1)*sz] for i in range(count))]}
            elif it=="ShaderNodeVectorMath":
                need(not st,"unsupported vector math payload")
                base["raw_operation_code"]=g(N,n,"custom1","h")
            else:need(not st,"unexpected stored node payload")
            if it=="ShaderNodeOutputMaterial":base["raw_output_target_and_flags"]=[g(N,n,"custom1","h"),g(N,n,"flag","i")]
            res[name]=base
        links=[]
        for ln in walk(tree,T,"links","bNodeLink",20).values():
            lt="bNodeLink"
            f,fb,fo=output[g(lt,ln,"fromsock","Q")]; o,ob,oo=input_[g(lt,ln,"tosock","Q")]
            need(fo==g(lt,ln,"fromnode","Q") and oo==g(lt,ln,"tonode","Q"),"link socket ownership mismatch")
            fp=tx("bNodeSocket",fb,"identifier");op=tx("bNodeSocket",ob,"identifier")
            need(op not in res[o]["links_from"],"unhandled multiple-linked socket")
            res[o]["links_from"][op]=[f,fp]
            links.append([f,fp,o,op,g(lt,ln,"flag","i")])
        for name,b,_ in input_.values():
            S="bNodeSocket"; dp=g(S,b,"default_value","Q"); sk=tx(S,b,"identifier")
            if not dp:continue
            k,d=pool[dp]
            need(k in scalar and sk not in res[name]["authored_defaults"],"unsupported socket data")
            v=g(k,d,"value",scalar[k]); flat=v if isinstance(v,list) else [v]
            need(all(math.isfinite(x) for x in flat),"nonfinite cedar value")
            res[name]["authored_defaults"][sk]={"stored_value":v,"connected":sk in res[name]["links_from"]}
        need(len(links)==7 and res["Material Output"]["links_from"]=={"Surface":["Principled BSDF","BSDF"]}
             and res["Principled BSDF"]["links_from"]=={"Base Color":["Color Ramp","Color"],"Normal":["Bump","Normal"]}
             and res["Color Ramp"]["links_from"]=={"Fac":["Noise Texture","Fac"]}
             and res["Bump"]["links_from"]=={"Height":["Noise Texture","Fac"]}
             and res["Noise Texture"]["links_from"]=={"Vector":["Vector Math","Vector"]}
             and res["Vector Math"]["links_from"]=={"Vector":["Texture Coordinate","Generated"]},"wrong cedar shader dependency chain: "+str(links))
        out[role]={"saved_nodes":res,"saved_links_with_raw_flags":links,"image_or_node_group_links":0}
    need(file(p)==MASTER,"original source changed")
    return dict(source_master_sha256=MASTER,published_cage_receipt_sha256=CAGES,
                published_cage_glb_sha256=scope["sha256"],role_counts={r:sum(a["material"]==r for a in assignments.values()) for r in ROLES},
                original_mesh_material_bindings=assignments,exact_saved_shader_controls=out,
                scope="static Blender SDNA only; not neutral GLB shading, rendered/material parity, or native evaluation")
if __name__=="__main__":
    p,d,r=map(Path,sys.argv[1:]);sys.dont_write_bytecode=True
    need(file(d)==SDNA,"wrong static reader")
    s=importlib.util.spec_from_file_location("d",d);D=importlib.util.module_from_spec(s);s.loader.exec_module(D)
    print(json.dumps(read(p,r,D),ensure_ascii=False,allow_nan=False,indent=2))
