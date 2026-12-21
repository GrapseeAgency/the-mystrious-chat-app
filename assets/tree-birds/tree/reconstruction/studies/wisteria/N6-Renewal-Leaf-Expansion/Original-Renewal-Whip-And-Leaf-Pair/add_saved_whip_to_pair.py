"""Independent static Whip cage added to exact portable pair. No native processing."""
import argparse,collections,copy,hashlib,importlib.util,json,math,struct
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
PAIR="f4d0b2fe0feb1dd11374a3865f3e4e263a156d15bc0c58681ed12efac995da66"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
EXPORT="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
WHIP="Whip · arm0.side0.shoot0";SHOULDER="Shoulder 0 · support pivot"
FRAME=1090
ROLE=("03 · Cinnamon spur","05 · Bud scales")
PAL=((.28,.155,.078,1.),(.19,.26,.091,1.))
ART="Wisteria-Renewal-Whip-and-Leaf-Pair-Saved-Cages.glb"
POS=("vdata","position",48);CORN=("ldata",".corner_vert",11);MATS=("pdata","material_index",11)
FUSHI=(("vdata","Fushi · old basal station",10),("vdata","Fushi · rind at the heel",10),
       ("vdata","Fushi · seated basal ring",10),("vdata","Fushi · seated offset",48),
       ("pdata","Fushi · native wood only",50),("pdata","Fushi · original base cap",50))

def req(x,why):
    if not x:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):
    with f.open("rb") as r:return hashlib.file_digest(r,"sha256").hexdigest()
def load(f,pin):
    req(not f.is_symlink() and digest(f)==pin,"wrong pinned source helper")
    s=importlib.util.spec_from_file_location("saved_"+f.stem,f);o=importlib.util.module_from_spec(s);s.loader.exec_module(o);return o

def extract(source,D):
    typ,L=D.parse_dna(next(t for c,_,_,_,_,t in D.files(source) if c==b"DNA1"))
    req(all(L[k][0]==L[k][2] for k in ("Object","Mesh","AnimData","bAction","FCurve","BezTriple","CustomData","CustomDataLayer")),
        "unsupported exact native stored layout")
    get=lambda t,b,k,f:D.mp(L,t,b,k,f)
    lb=lambda t,b,k:struct.unpack("<QQ",D.slice_field(L,t,b,k))
    def inventory():
        for c,_,a,v,n,b in D.files(source):yield c,a,typ[v],n,b
    def select(wanted):
        out={}
        req(0 not in wanted and len(wanted)<=26,"native source array pointers exceed selected scope")
        for c,a,t,n,b in inventory():
            if a in wanted:
                req(a not in out and 0<len(b)<100000,"unbounded or ambiguous selected pointer")
                out[a]=(c,t,n,b)
                if len(out)==len(wanted):break
        req(set(out)==wanted,"missing stored source blocks")
        return out
    found={}; pool={};material_ids={}
    for c,a,t,n,b in inventory():
        if t in ("AnimData","bAction","FCurve"):pool[a]=(t,b)
        if c==b"DATA" or t not in ("Mesh","Object","Material"):continue
        name=D.nname(L,t,b)
        if t=="Material":material_ids[a]=name
        if name==WHIP or (name==SHOULDER and t=="Object"):
            req((t,name) not in found,"duplicate original source ID")
            found[t,name]=(a,b)
    oa,o=found["Object",WHIP];ma,m=found["Mesh",WHIP];sa,_=found["Object",SHOULDER]
    req(get("Object",o,"data","Q")==ma and get("Object",o,"parent","Q")==sa and
        not lb("Object",o,"constraints")[0] and get("Object",o,"partype","h")==0 and get("Object",o,"rotmode","h")==1,
        "saved Whip cannot bind independently to its authored shoulder")
    for field,v in (("dloc",[0.]*3),("drot",[0.]*3),("dscale",[1.]*3),("rot",[0.]*3)):
        req(get("Object",o,field,"f")==v,"unexpected derived Whip rotation or delta")
    inv=get("Object",o,"parentinv","f");loc=get("Object",o,"loc","f")
    req(inv[:12]==[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.] and inv[15]==1.,
        "parent inverse isn't translation only; refuse unsupported local transform")
    loc_to_shoulder=[loc[i]+inv[12+i] for i in range(3)]
    req(all(math.isfinite(x) for x in loc_to_shoulder),"nonfinite local transform")
    def take(p,t):
        k,b=pool[p];req(k==t,"unsupported exact animation source pointer");return b
    a=take(get("Object",o,"adt","Q"),"AnimData")
    req(not lb("AnimData",a,"drivers")[0] and not lb("AnimData",a,"nla_tracks")[0] and
        get("AnimData",a,"act_influence","f")==1.,"cannot bind original scale/show")
    action=take(get("AnimData",a,"action","Q"),"bAction")
    req(D.nname(L,"bAction",action)==WHIP+"Action" and get("bAction",action,"layer_array_num","i")==0,"wrong exact source Whip action")
    p,last=lb("bAction",action,"curves"); seen=set(); desc=[]
    while p:
        req(p not in seen and len(seen)<6,"unexpected original action channel")
        seen.add(p); r=take(p,"FCurve")
        g=lambda k,f:get("FCurve",r,k,f)
        req(not g("driver","Q") and not lb("FCurve",r,"modifiers")[0] and g("extend","h")==0 and g("totvert","i")==2,
            "unsupported original scale or visibility tail")
        desc.append((g("rna_path","Q"),g("bezt","Q"),g("array_index","i"),g("flag","h")))
        p=g("next","Q")
    req(last in seen and len(desc)==5,"incomplete saved Whip action")
    blocks=select({p for r in desc for p in r[:2]})
    channel={}
    for k,z,i,f in desc:
        ch=D.txt(blocks[k][3]);c,t,n,b=blocks[z]; sz=L["BezTriple"][0]
        req(t=="BezTriple" and n==2 and len(b)==2*sz and (ch,i) not in channel,"invalid stored curve")
        vv=get(t,b[sz:],"vec","f");key=(vv[3],vv[4],get(t,b[sz:],"ipo","B"))
        expected=(480.02777099609375,1.,2) if ch=="scale" else (460.64752197265625,0.,0)
        req(ch in ("scale","hide_viewport","hide_render") and
            f=={"scale":3,"hide_viewport":6147,"hide_render":6151}[ch] and key==expected and key[0]<=FRAME,
            "unknown or disabled authored terminal Whip channel")
        channel[ch,i]=key
    req(set(channel)=={("scale",0),("scale",1),("scale",2),("hide_viewport",0),("hide_render",0)},
        "wrong exact native Whip transform channels")
    nv,np,nc=(get("Mesh",m,k,"i") for k in ("totvert","totpoly","totloop"))
    req((nv,np,nc)==(237,212,866) and not get("Mesh",m,"key","Q") and get("Mesh",m,"totcol","h")==2,
        "wrong exact original support mesh or material arity")
    ptrs={};mc=get("Mesh",m,"mat","Q");po=get("Mesh",m,"poly_offset_indices","Q");ob=get("Object",o,"matbits","Q")
    req(ob!=0 and get("Object",o,"totcol","i")==2,"cannot confirm source face role authority")
    for k in ("vdata","pdata","ldata"):
        d=D.slice_field(L,"Mesh",m,k)
        req(not get("CustomData",d,"external","Q"),"unproved external mesh field")
        ptrs[k]=(get("CustomData",d,"layers","Q"),get("CustomData",d,"totlayer","i"))
    lookup=select({mc,po,ob,*[v[0] for v in ptrs.values()]})
    req(not any(lookup[ob][3]) and len(lookup[mc][3])==16 and
        [material_ids[z] for z in struct.unpack("<2Q",lookup[mc][3])]==list(ROLE),
        "unknown stored wood material binding")
    layers={}
    for domain,(a,count) in ptrs.items():
        c,t,n,b=lookup[a]
        req(t=="CustomDataLayer" and n==count and len(b)==count*L[t][0],"unsupported customdata")
        for i in range(n):
            w=b[i*L[t][0]:(i+1)*L[t][0]]
            k=(domain,D.txt(D.slice_field(L,t,w,"name")),get(t,w,"type","i"))
            req(k not in layers,"duplicate source layer")
            layers[k]=get(t,w,"data","Q")
    expected=(POS,CORN,MATS,*FUSHI)
    req(set(expected)<=set(layers) and len({layers[k] for k in expected})==len(expected),"missing saved support channels")
    blobs=select({layers[z] for z in expected})
    def numeric(k,fmt,typ=None,n=None):
        c,t,count,r=blobs[layers[k]]
        req(c==b"DATA" and struct.calcsize(fmt)==len(r) and (typ is None or t==typ) and (n is None or count==n),
            "exact stored array bounds differ: "+k[1])
        return struct.unpack(fmt,r)
    v=numeric(POS,f"<{3*nv}f","vec3f",nv)
    p=numeric(CORN,f"<{nc}i","MIntProperty",nc)
    mi=numeric(MATS,f"<{np}i","MIntProperty",np)
    off=struct.unpack(f"<{np+1}i",lookup[po][3])
    req(off[0]==0 and off[-1]==nc and all(3<=b-a<=40 for a,b in zip(off,off[1:])) and
        all(math.isfinite(x) for x in v) and all(0<=i<nv for i in p) and all(i in (0,1) for i in mi),
        "invalid source polygons, roles or vertices")
    fs=[p[a:b] for a,b in zip(off,off[1:])]
    req(all(len(f)==len(set(f)) for f in fs),"duplicate source polygon corner")
    masks={}
    for k in FUSHI[-2:]:
        mm=numeric(k,f"<{np}B")
        req(set(mm)<={0,1},"unknown wood mask storage")
        masks[k[1]]={"true":sum(mm),"total":len(mm),"sha256":sha(blobs[layers[k]][3])}
    fields={}
    for k in FUSHI[:-2]:
        nn=nv*(3 if k[2]==48 else 1)
        q=numeric(k,f"<{nn}f")
        req(all(math.isfinite(x) for x in q),"nonfinite saved wood field")
        fields[k[1]]={"raw_components":nn,"sha256":sha(blobs[layers[k]][3])}
    return list(zip(v[::3],v[1::3],v[2::3])),fs,mi,{
        "whip_source_mesh":WHIP,"parent":SHOULDER,"whip_saved_modifier_list_nonempty":bool(lb("Object",o,"modifiers")[0]),
        "source_origin_shoulder_local_xyz":loc_to_shoulder,"original_Object_location":loc,"authored_parent_inverse":inv,
        "held_scale_keys":{str(i):channel["scale",i] for i in range(3)},
        "original_both_show":channel["hide_render",0],"wood_fields_metadata_only":fields,"wood_polygon_masks_not_extruded":masks}

def model_from(blob):
    magic,ver,size=struct.unpack_from("<4sII",blob)
    n,tag=struct.unpack_from("<I4s",blob,12);m,btag=struct.unpack_from("<I4s",blob,20+n)
    req((magic,ver,size,tag,btag)==(b"glTF",2,len(blob),b"JSON",b"BIN\0") and n+m+28==len(blob),"invalid GLB closure")
    j=json.loads(blob[20:20+n]);payload=blob[28+n:]
    req(j.get("buffers")==[{"byteLength":len(payload)}],"wrong GLB buffer size")
    return j,payload
def assemble(raw,v,faces,mi,proof,T):
    req(sha(raw)==PAIR,"wrong known leaf-pair asset")
    original,leaf_bytes=model_from(raw)
    req("animations" not in original and len(original["nodes"])==3 and original["scenes"][0]["nodes"]==[2]
        and original["nodes"][2]=={"name":WHIP+" | datum only, no surface","children":[0,1]},"wrong exact portable node context")
    g=copy.deepcopy(original);pay=bytearray(leaf_bytes)
    v=tuple(map(T.rotate,v)); bounds=([min(z) for z in zip(*v)],[max(z) for z in zip(*v)])
    def add(fmt,flat,count,kind,dtype,target,span=None):
        vals=list(flat);data=struct.pack(f"<{len(vals)}{fmt}",*vals)
        while len(pay)%4:pay.append(0)
        i=len(g["bufferViews"]);g["bufferViews"].append({"buffer":0,"byteLength":len(data),"byteOffset":len(pay),"target":target})
        pay.extend(data);a=len(g["accessors"])
        row={"bufferView":i,"componentType":dtype,"count":count,"type":kind}
        if span:row.update(min=span[0],max=span[1])
        g["accessors"].append(row);return a
    a=add("f",(p for t in v for p in t),len(v),"VEC3",5126,34962,bounds)
    group={i:[] for i in (0,1)}
    for f,m in zip(faces,mi):group[m]+=T.diagonals(f,v,v)
    req(sum(map(len,group.values()))==sum(len(f)-2 for f in faces) and all(group.values()),"source role coverage missing")
    prim=[]
    for i in (0,1):
        mat=len(g["materials"])
        g["materials"].append({"name":ROLE[i]+" (neutral)","doubleSided":True,
            "extensions":{"KHR_materials_unlit":{}},"pbrMetallicRoughness":{"baseColorFactor":PAL[i],"metallicFactor":0.}})
        iv=[x for t in group[i] for x in t]
        ix=add("H",iv,len(iv),"SCALAR",5123,34963)
        prim.append({"attributes":{"POSITION":a},"indices":ix,"material":mat,"mode":4})
    mesh=len(g["meshes"])
    g["meshes"].append({"name":WHIP+" | original saved wood cage","primitives":prim})
    t=list(T.rotate(proof["source_origin_shoulder_local_xyz"]))
    g["nodes"][2].update(name=WHIP+" | saved source mesh",mesh=mesh,translation=t)
    g["nodes"].append({"name":SHOULDER+" | local coordinate datum only","children":[2]})
    g["scenes"][0]["nodes"]=[3]
    while len(pay)%4:pay.append(0)
    g["buffers"]=[{"byteLength":len(pay)}]
    j=json.dumps(g,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode();j+=b" "*((-len(j))%4)
    asset=struct.pack("<4sII",b"glTF",2,28+len(j)+len(pay))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(pay),b"BIN\0")+pay
    back,b=model_from(asset)
    req(b[:len(leaf_bytes)]==leaf_bytes and back["nodes"][:2]==original["nodes"][:2]
        and back["meshes"][:2]==original["meshes"] and back["nodes"][2]["translation"]==t and
        "animations" not in back,"original leaf geometry/pose changed or support not bound")
    proof.update({"source_master":MASTER,"parent_glb":PAIR,"asset":ART,"bytes":len(asset),"sha256":sha(asset),
        "scope":"saved cages, exact authored local channels only; not evaluated attachment or scene",
        "whip_original_vertices":len(v),"whip_original_polygon_count":len(faces),
        "source_polygon_count_by_role":{ROLE[i]:mi.count(i) for i in (0,1)},
        "triangles_by_source_role":{ROLE[i]:len(group[i]) for i in (0,1)},
        "source_encoded_Shoulder_local_translation":t, "unchanged_portable_leaf_bytes":len(leaf_bytes),
        "common_stored_terminal_channel_reference":FRAME, "no_actual_live_surface_attachment_claim":True})
    return asset,proof

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ("master","sdna","neutral_exporter","parent_pair_glb","fresh_output"):ap.add_argument(k,type=Path)
    a=ap.parse_args()
    req(a.master.stat().st_size==104719949 and digest(a.master)==MASTER,"source original pin changed")
    D=load(a.sdna,SDNA);B=load(a.neutral_exporter,EXPORT)
    v,f,mi,p=extract(a.master,D)
    blob,receipt=assemble(a.parent_pair_glb.read_bytes(),v,f,mi,p,B)
    d=a.fresh_output
    req(digest(a.master)==MASTER and not d.exists() and d.parent.is_dir(),"immutable input/fresh output only")
    d.mkdir(mode=0o700)
    for n,b in ((ART,blob),("whip-cages.receipt.json",json.dumps(receipt,ensure_ascii=False,allow_nan=False,indent=2).encode()+b"\n")):
        with (d/n).open("xb") as fp:fp.write(b)
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
