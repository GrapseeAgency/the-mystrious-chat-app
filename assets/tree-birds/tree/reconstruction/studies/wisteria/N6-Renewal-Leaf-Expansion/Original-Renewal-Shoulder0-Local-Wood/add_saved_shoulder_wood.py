"""Add only exact saved original woody Basis cages at authored Shoulder-local placement."""
import argparse,collections,copy,hashlib,importlib.util,json,math,struct
from pathlib import Path
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
PARENT="264996bfff571f663c4e192bf0faf65f2e4a9466619ff3ddb30e155cc345f8b1"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
EXPORT="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
FRAME=1090.
SHOULDER="Shoulder 0 · support pivot";FORK="Fork 0 · training hinge"
WHIP="Whip · arm0.side0.shoot0"
ACTORS=(("A · arm0","arm0.001",304,298,1200,341.3999938964844),
        ("A · arm0.side0","arm0.side0.001",304,298,1200,380.95556640625),
        ("A · arm0.side0.shoot0","arm0.side0.shoot0.001",288,282,1136,431.98309326171875))
PINVERSE=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,.12770399451255798,-.012488000094890594,-1.7119200229644775,1.]
FILE="Wisteria-Shoulder0-Wood-Whip-and-Renewal-Cages.glb"

def req(x,why):
    if not x:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p,wanted):
    req(not p.is_symlink() and digest(p)==wanted,"original helper changed")
    s=importlib.util.spec_from_file_location("reader_"+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def extract(src,D):
    types,L=D.parse_dna(next(t for c,_,_,_,_,t in D.files(src) if c==b"DNA1"))
    fields=("Object","Mesh","Key","KeyBlock","AnimData","bAction","FCurve","BezTriple","CustomData","CustomDataLayer")
    req(all(L[k][0]==L[k][2] for k in fields),"unsupported storage schema")
    get=lambda t,d,k,f:D.mp(L,t,d,k,f)
    lb=lambda t,d,k:struct.unpack("<QQ",D.slice_field(L,t,d,k))
    def inventory():
        for c,_,a,v,n,d in D.files(src):yield c,a,types[v],n,d
    def select(wanted):
        req(0 not in wanted and len(wanted)<=60,"source references out of scope")
        got={}
        for c,a,t,n,b in inventory():
            if a in wanted:
                req(a not in got and 0<len(b)<150000,"ambiguous or oversized selected native data")
                got[a]=(c,t,n,b)
                if len(got)==len(wanted):break
        req(set(got)==wanted,"required original data absent")
        return got
    obj={};mes={};material={};pool={}
    names={v[0] for v in ACTORS}|{SHOULDER,FORK,WHIP}
    for c,a,t,n,d in inventory():
        if t in ("AnimData","bAction","FCurve","Key","KeyBlock"):
            req(a not in pool and n==1,"unresolved animation/shape block")
            pool[a]=(t,d)
        if c==b"DATA" or t not in ("Object","Mesh","Material"):continue
        label=D.nname(L,t,d)
        if t=="Material":material[a]=label
        if t=="Object" and label in names:obj[label]=(a,d)
        if t=="Mesh" and label in {v[1] for v in ACTORS}:mes[label]=(a,d)
    req(set(obj)==names and len(mes)==3 and get("Object",obj[SHOULDER][1],"parent","Q")==obj[FORK][0]
        and get("Object",obj[WHIP][1],"parent","Q")==obj[SHOULDER][0],"actual original support hierarchy mismatch")
    def node(a,t):
        k,d=pool[a];req(k==t,"wrong animation or native key pointer");return d
    def curves(obj_name):
        _,o=obj[obj_name];a=node(get("Object",o,"adt","Q"),"AnimData")
        req(not lb("AnimData",a,"nla_tracks")[0] and not lb("AnimData",a,"drivers")[0] and get("AnimData",a,"act_influence","f")==1.,
            "opaque legacy action ownership")
        act=node(get("AnimData",a,"action","Q"),"bAction")
        req(D.nname(L,"bAction",act)==obj_name+"Action" and get("bAction",act,"layer_array_num","i")==0,"wrong named owner action")
        head,tail=lb("bAction",act,"curves"); seen=set();desc=[]
        while head:
            req(head not in seen and len(seen)<6,"curve scope exceeded")
            seen.add(head)
            c=node(head,"FCurve");g=lambda k,f:get("FCurve",c,k,f)
            req(not g("driver","Q") and not lb("FCurve",c,"modifiers")[0] and g("extend","h")==0,"unknown authored transform extension")
            desc.append((g("rna_path","Q"),g("bezt","Q"),g("flag","h"),g("totvert","i"),g("array_index","i")))
            head=g("next","Q")
        req(tail in seen,"original action list incomplete")
        return desc
    desc={n:curves(n) for n,*_ in ACTORS}
    # Read the Shoulder rotation only to document the exact bracket that blocks world-space export.
    desc[SHOULDER]=curves(SHOULDER)
    action_payload=select({a for rows in desc.values() for x in rows for a in x[:2]})
    def keys(owner):
        result={}
        for p,r,flag,n,ix in desc[owner]:
            path=D.txt(action_payload[p][3]);c,t,count,b=action_payload[r];step=L[t][0]
            req(t=="BezTriple" and n==count and 0<n<100 and len(b)==n*step and (path,ix) not in result,
                "unsupported authored key block")
            points=[]
            for j in range(n):
                row=b[j*step:(j+1)*step];data=get(t,row,"vec","f")
                req(all(math.isfinite(k) for k in data),"invalid stored action key")
                points.append((data[3],data[4],get(t,row,"ipo","B")))
            req(all(a[0]<b[0] for a,b in zip(points,points[1:])),"saved action keys not ordered")
            result[path,ix]=(flag,points)
        return result
    shoulder=keys(SHOULDER)
    req(set(shoulder)=={("rotation_euler",i) for i in range(3)} and not lb("Object",obj[SHOULDER][1],"constraints")[0],
        "unexpected original Shoulder authored channels")
    bracket=[]
    for i in range(3):
        flags,k=shoulder["rotation_euler",i]
        req(flags in (3,7) and k[-2][0]==1081. and k[-1][0]==1092. and
            k[-2][0]<FRAME<k[-1][0],"original Shoulder clock not matching expected hold rationale")
        bracket.append(k[-2:])
    proof={};data={}
    for name,mesh,nv,np,nc,show in ACTORS:
        o=obj[name][1]; ma,m=mes[mesh]
        req(get("Object",o,"parent","Q")==obj[SHOULDER][0] and get("Object",o,"data","Q")==ma
            and get("Object",o,"partype","h")==0 and get("Object",o,"rotmode","h")==1
            and not lb("Object",o,"constraints")[0] and not lb("Object",o,"modifiers")[0]
            and get("Object",o,"parentinv","f")==PINVERSE,"wrong exact Shoulder-local axis context")
        for key,val in (("loc",[0.]*3),("rot",[0.]*3),("dloc",[0.]*3),("drot",[0.]*3),("dscale",[1.]*3),("size",[1.]*3)):
            req(get("Object",o,key,"f")==val,"unexpected saved Object transform")
        a=keys(name); req(set(a)=={("hide_render",0),("hide_viewport",0)},"woody axis Object TRS not static")
        for ch,flag in (("hide_render",6151),("hide_viewport",6147)):
            req(a[ch,0][0]==flag and a[ch,0][1][-1]==(show,0.,0) and show<FRAME,
                "native saved presence witness missing")
        req(tuple(get("Mesh",m,k,"i") for k in ("totvert","totpoly","totloop"))==(nv,np,nc)
            and get("Mesh",m,"totcol","h")==1 and get("Object",o,"totcol","i")==1,
            "unexpected exact axis Basis shape or roles")
        key=node(get("Mesh",m,"key","Q"),"Key")
        req(get("Key",key,"from","Q")==ma and get("Key",key,"elemsize","i")==12,"Basis not owned by exact saved mesh")
        ref=node(get("Key",key,"refkey","Q"),"KeyBlock"); key_name=D.txt(D.slice_field(L,"KeyBlock",ref,"name"))
        dp=get("KeyBlock",ref,"data","Q")
        req(get("KeyBlock",ref,"totelem","i")==nv and get("KeyBlock",ref,"relative","h")==0,"wrong actual Basis point count")
        ptrs={};mp=get("Mesh",m,"mat","Q");pof=get("Mesh",m,"poly_offset_indices","Q")
        ob=get("Object",o,"matbits","Q"); om=get("Object",o,"mat","Q")
        for dom in ("vdata","ldata","pdata"):
            cd=D.slice_field(L,"Mesh",m,dom)
            req(not get("CustomData",cd,"external","Q"),"external mesh array unsupported")
            p=get("CustomData",cd,"layers","Q");n=get("CustomData",cd,"totlayer","i")
            if p:ptrs[dom]=(p,n)
            else:req(n==0,"unnamed mesh layers")
        lookup=select({mp,pof,ob,om,dp,*[p for p,_ in ptrs.values()]})
        req(lookup[ob][3]==b"\x01\x00\x00\x00" and len(lookup[mp][3])==len(lookup[om][3])==8,
            "wrong authenticated single Object-linked material")
        mesh_fallback=material[struct.unpack("<Q",lookup[mp][3])[0]]
        role=material[struct.unpack("<Q",lookup[om][3])[0]]
        req((role,mesh_fallback)==(("Kihada · green arm becomes grey bark","01 · Fibrous grey bark")
            if name=="A · arm0" else ("Kihada · green sidewood becomes cinnamon","03 · Cinnamon spur")),
            "original effective Object role or unused mesh fallback mismatch")
        layers={}
        for dom,(ptr,n) in ptrs.items():
            c,t,count,buf=lookup[ptr];sz=L[t][0]
            req(t=="CustomDataLayer" and n==count and len(buf)==n*sz,"wrong exact role/position layout")
            for j in range(n):
                b=buf[j*sz:(j+1)*sz]; k=(dom,D.txt(D.slice_field(L,t,b,"name")),get(t,b,"type","i"))
                req(k not in layers,"duplicate saved mesh layer")
                layers[k]=get(t,b,"data","Q")
        p=layers["vdata","position",48]; co=layers["ldata",".corner_vert",11]
        mat=layers.get(("pdata","material_index",11))
        payload=select({p,co,*([mat] if mat else [])})
        xyz=payload[p][3]
        req(len(xyz)==nv*12 and xyz==lookup[dp][3],"saved positions diverge from exact native reference KeyBlock")
        if mat:
            req(struct.unpack(f"<{np}i",payload[mat][3])==(0,)*np,"nontrivial axis material role ownership")
        corners=struct.unpack(f"<{nc}i",payload[co][3])
        offsets=struct.unpack(f"<{np+1}i",lookup[pof][3])
        req(offsets[0]==0 and offsets[-1]==nc and all(3<=b-a<=24 for a,b in zip(offsets,offsets[1:]))
            and all(0<=i<nv for i in corners),"source axis topology unsupported")
        p3=struct.unpack(f"<{3*nv}f",xyz); v=list(zip(p3[::3],p3[1::3],p3[2::3]))
        f=[corners[a:b] for a,b in zip(offsets,offsets[1:])]
        req(all(len(q)==len(set(q)) for q in f) and all(math.isfinite(x) for x in p3),"unrepresentable stored axis geometry")
        data[name]=(v,f,role)
        proof[name]={"native_mesh":mesh,"reference_key":key_name,"reference_sha256":sha(xyz),
          "vertices":nv,"original_polygons":np,"material_role":role,"material_link":"Object","unused_mesh_material_fallback":mesh_fallback,"held_both_show_from_frame":show,
          "native_has_other_shape_keys":get("Key",key,"totkey","i")>1,
          "source_parent":SHOULDER,"authored_local_translation_only_parentinv":PINVERSE[12:15]}
    return data,proof,bracket

def parse(raw):
    magic,ver,len_all=struct.unpack_from("<4sII",raw)
    js,jtag=struct.unpack_from("<I4s",raw,12);bi,btag=struct.unpack_from("<I4s",raw,20+js)
    req((magic,ver,len_all,jtag,btag)==(b"glTF",2,len(raw),b"JSON",b"BIN\0") and js+bi+28==len(raw),"bad GLB")
    return json.loads(raw[20:20+js]),raw[28+js:]

def make(parent,wood,receipt,bracket,B):
    req(sha(parent)==PARENT,"wrong previously preserved Whip-and-pair")
    root,keep=parse(parent)
    req(root["scenes"][0]["nodes"]==[3] and root["nodes"][3]=={
        "name":SHOULDER+" | local coordinate datum only","children":[2]} and "animations" not in root,"original local scene scope changed")
    out=copy.deepcopy(root); pay=bytearray(keep)
    for n,(v,f,role) in wood.items():
        v=tuple(map(B.rotate,v));tris=[t for p in f for t in B.diagonals(p,v,v)]
        req(len(tris)==sum(len(p)-2 for p in f),"native Basis polygon coverage lost")
        def alloc(fmt,vals,typ,count,ctype,target,span=None):
            while len(pay)%4:pay.append(0)
            flat=tuple(vals);b=struct.pack(f"<{len(flat)}{fmt}",*flat)
            vi=len(out["bufferViews"]);out["bufferViews"].append({"buffer":0,"byteOffset":len(pay),"byteLength":len(b),"target":target})
            pay.extend(b);a=len(out["accessors"]);r={"bufferView":vi,"type":typ,"count":count,"componentType":ctype}
            if span:r.update(min=span[0],max=span[1])
            out["accessors"].append(r); return a
        q=alloc("f",(x for p in v for x in p),"VEC3",len(v),5126,34962,([min(c) for c in zip(*v)],[max(c) for c in zip(*v)]))
        ix=alloc("H",(x for p in tris for x in p),"SCALAR",3*len(tris),5123,34963)
        ma=len(out["materials"]);out["materials"].append({"name":role+" (neutral Basis role)","doubleSided":True,
            "extensions":{"KHR_materials_unlit":{}},"pbrMetallicRoughness":{"baseColorFactor":[.27,.16,.082,1.],"metallicFactor":0.}})
        m=len(out["meshes"]);out["meshes"].append({"name":n+" | original saved Basis","primitives":[{"attributes":{"POSITION":q},"indices":ix,"material":ma,"mode":4}]})
        pos=list(B.rotate(PINVERSE[12:15]))
        i=len(out["nodes"]);out["nodes"].append({"name":n+" | Shoulder-local saved Basis","mesh":m,"translation":pos})
        out["nodes"][3]["children"].append(i)
        receipt[n].update(triangles=len(tris),encoded_Shoulder_local_translation=pos)
    while len(pay)%4:pay.append(0)
    out["buffers"]=[{"byteLength":len(pay)}]
    j=json.dumps(out,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode();j+=b" "*((-len(j))%4)
    blob=struct.pack("<4sII",b"glTF",2,28+len(j)+len(pay))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(pay),b"BIN\0")+pay
    b,data=parse(blob)
    req(b==json.loads(json.dumps(out)) and data==pay and data[:len(keep)]==keep and
        b["nodes"][:3]==root["nodes"][:3] and b["meshes"][:3]==root["meshes"] and "animations" not in b,"predecessor geometry or scope changed")
    return blob,{"asset":FILE,"bytes":len(blob),"sha256":sha(blob),"master":MASTER,"parent_Whip_GLBSHA256":PARENT,
        "authored_channel_reference":FRAME,"static_scope":"same original Shoulder local frame; no evaluated graph, cedar, ground, wood interconnection or live seat claims",
        "original_Whip_leaf_payload_bytes_unchanged":len(keep),"authoring_Shoulder_fork_Euler_bracket_not_exported":bracket,
        "why_not_world_orientation":"Original Shoulder Euler f1090 is between saved keys f1081 and f1092 under Fork 0; not replaced by interpolation in this asset.",
        "independent_saved_axes":receipt}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("master","sdna","neutral_encoder","prior_whip_glb","fresh_output"):p.add_argument(n,type=Path)
    a=p.parse_args();req(a.master.stat().st_size==104719949 and digest(a.master)==MASTER,"wrong exact original")
    D=load(a.sdna,SDNA);B=load(a.neutral_encoder,EXPORT)
    wood,proof,bracket=extract(a.master,D);out,receipt=make(a.prior_whip_glb.read_bytes(),wood,proof,bracket,B)
    req(digest(a.master)==MASTER and not a.fresh_output.exists() and a.fresh_output.parent.is_dir(),"immutability/fresh path required")
    a.fresh_output.mkdir(mode=0o700)
    for n,b in ((FILE,out),("saved-shoulder-wood.receipt.json",json.dumps(receipt,ensure_ascii=False,allow_nan=False,indent=2).encode()+b"\n")):
        with (a.fresh_output/n).open("xb") as f:f.write(b)
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
