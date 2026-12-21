"""Exact original R10 mature cedar + braid saved cages: neutral and static only."""
import argparse, collections, hashlib, importlib.util, json, math, struct
from pathlib import Path
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
EXPORT="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
FILE="Wisteria-Mature-Cedar-and-Braid-Saved-Cages.glb"
GROUPS={
    "cedar upright":["1.1","1.2","2.1","2.2"],
    "long mortised header":["1","2"],"upright cross head":["1","2"],
    "upper batten":list("123456"),
    "raised bearing":[f"{i}.{j}" for i in (1,2,3,4,6) for j in (1,2)],
    "seated knee":["1.1.0.1","1.1.1.0","1.2.0.-1","1.2.1.0","2.1.-1.0","2.1.0.1","2.2.-1.0","2.2.0.-1"],
}
CEDAR={f"Fujidana · {group} {i}":group for group,items in GROUPS.items() for i in items}
BRAID={"A · Wisteria | Root collar":("stem triangle operand.001",4270,8536,25608,527.),
       "Mature twin · 0":("Mature twin · 0",4386,4371,17510,109.23529052734375),
       "Mature twin · 1":("Mature twin · 1",4012,3997,16014,122.66667175292969)}
REF=832.
ROLES=("Fujidana · rain-dark cedar","Fujidana · split cedar end","Kioku • sap through silvered grain")
PALETTES=((.245,.137,.078,1.),(.390,.225,.126,1.),(.217,.165,.121,1.))
def req(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p,expected):
    req(not p.is_symlink() and digest(p)==expected,"wrong exact static source helper")
    s=importlib.util.spec_from_file_location("saved_"+p.stem,p);module=importlib.util.module_from_spec(s);s.loader.exec_module(module);return module
def dump(o):return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()

def extract(src,D):
    typ,L=D.parse_dna(next(t for c,_,_,_,_,t in D.files(src) if c==b"DNA1"))
    req(all(L[k][0]==L[k][2] for k in ("Object","Mesh","Key","KeyBlock","AnimData","bAction","FCurve","BezTriple","CustomData","CustomDataLayer")),
        "unsupported exact storage layout")
    g=lambda t,b,k,f:D.mp(L,t,b,k,f)
    lb=lambda t,b,k:struct.unpack("<QQ",D.slice_field(L,t,b,k))
    def inventory():
        for c,_,a,v,n,d in D.files(src):yield c,a,typ[v],n,d
    names=set(CEDAR)|set(BRAID); mesh_names=set(CEDAR)|{x[0] for x in BRAID.values()}
    obj={};mesh={};mats={}; pool={}
    for c,a,t,n,b in inventory():
        if t in ("AnimData","bAction","FCurve","Key","KeyBlock"):
            req(n==1 and a not in pool,"unexpected native data record")
            pool[a]=(t,b)
        if c==b"DATA" or t not in ("Object","Mesh","Material"):continue
        nm=D.nname(L,t,b)
        if t=="Object" and nm in names:obj[nm]=(a,b)
        elif t=="Mesh" and nm in mesh_names:mesh[nm]=(a,b)
        elif t=="Material":mats[a]=nm
    req(len(CEDAR)==32 and len(BRAID)==3 and set(obj)==names and set(mesh)==mesh_names,"exact saved cohort incomplete")
    def take(a,t):
        ts,b=pool[a];req(ts==t,"wrong exact Object action datatype");return b
    def select(wanted,limit):
        req(0 not in wanted and len(wanted)<=352,"bounded saved pointer bin")
        out={}
        for c,a,t,n,b in inventory():
            if a in wanted:
                req(a not in out and 0<len(b)<=limit,"original duplicate or overlarge payload")
                out[a]=(c,t,n,b)
                if len(out)==len(wanted):break
        req(set(out)==wanted,"original payload missing")
        return out
    descriptor={}; refs=set(); curves={}
    for n in sorted(names):
        _,o=obj[n]; iscedar=n in CEDAR
        mn,nv,np,nc,expect=(n,8,6,24,320.) if iscedar else BRAID[n]
        ma,m=mesh[mn]
        O=lambda k,f:g("Object",o,k,f)
        M=lambda k,f:g("Mesh",m,k,f)
        req(O("data","Q")==ma and not O("parent","Q") and not lb("Object",o,"constraints")[0] and
            O("rotmode","h")==int(not iscedar) and bool(lb("Object",o,"modifiers")[0]),"wrong standalone original placement")
        for k,v in (("dloc",[0.]*3),("drot",[0.]*3),("dscale",[1.]*3),("size",[1.]*3)):
            req(O(k,"f")==v,"unknown original object scale or delta")
        if "dquat" in L["Object"][1]:
            req(O("dquat","f")==[1.,0.,0.,0.],"unresolved extra original rotation")
        xyz=O("loc","f");quat=O("quat","f")
        req(O("rot","f")==[0.,0.,0.] and all(math.isfinite(x) for x in xyz) and
            abs(math.hypot(*quat)-1)<2e-6 and (iscedar or quat==[1.,0.,0.,0.]),"unproved precise static rotation")
        req((M("totvert","i"),M("totpoly","i"),M("totloop","i"))==(nv,np,nc) and
            M("totcol","h")==O("totcol","i")==1,"wrong original cage counts or roles")
        kp=M("key","Q"); basis=None; basis_name=None
        req(bool(kp)==(n.startswith("Mature twin · ")),"unexpected original shape owner")
        if kp:
            k=take(kp,"Key");ref=take(g("Key",k,"refkey","Q"),"KeyBlock")
            req(g("Key",k,"from","Q")==ma and g("Key",k,"elemsize","i")==12 and
                g("KeyBlock",ref,"totelem","i")==nv,"source Basis isn't the actual exact mesh")
            basis=g("KeyBlock",ref,"data","Q");basis_name=D.txt(D.slice_field(L,"KeyBlock",ref,"name"))
        cds={}
        for dom in ("vdata","pdata","ldata"):
            d=D.slice_field(L,"Mesh",m,dom)
            req(not g("CustomData",d,"external","Q"),"unsupported external native field")
            cnt=g("CustomData",d,"totlayer","i"); ptr=g("CustomData",d,"layers","Q")
            if ptr:cds[dom]=(ptr,cnt)
            else:req(cnt==0,"unknown exact original layer wrapper")
        mat=M("mat","Q");bits=O("matbits","Q");offset=M("poly_offset_indices","Q")
        refs.update([mat,bits,offset,*[a for a,_ in cds.values()]])
        if basis:refs.add(basis)
        descriptor[n]=(xyz,quat,nv,np,nc,cds,(mat,bits,offset),mn,basis,basis_name,expect)
        ad=take(O("adt","Q"),"AnimData")
        req(not lb("AnimData",ad,"drivers")[0] and not lb("AnimData",ad,"nla_tracks")[0] and
            g("AnimData",ad,"act_influence","f")==1.,"unproved native transform ownership")
        ac=take(g("AnimData",ad,"action","Q"),"bAction")
        req(D.nname(L,"bAction",ac)==n+"Action" and g("bAction",ac,"layer_array_num","i")==0,"wrong exact action")
        head,tail=lb("bAction",ac,"curves");seen=set();rs=[]
        while head:
            req(head not in seen and len(seen)<2,"Object action animates an unverified extra channel")
            seen.add(head);row=take(head,"FCurve")
            G=lambda k,f:g("FCurve",row,k,f)
            req(G("extend","h")==0 and not G("driver","Q") and not lb("FCurve",row,"modifiers")[0],"unsupported source curve extension")
            path,key=G("rna_path","Q"),G("bezt","Q");refs.update((path,key))
            rs.append((path,key,G("totvert","i"),G("flag","h"),G("array_index","i")))
            head=G("next","Q")
        req(tail in seen and len(seen)==2,"wrong exact show channel inventory")
        curves[n]=rs
    raw=select(refs,130000); layers={}
    for n,(_,_,nv,np,nc,cds,_,_,_,_,_) in descriptor.items():
        wanted=[]
        for dom,(a,num) in cds.items():
            c,t,cnt,data=raw[a];sz=L[t][0]
            req(t=="CustomDataLayer" and cnt==num and len(data)==sz*num,"unsupported source attribute table")
            for i in range(num):
                b=data[i*sz:(i+1)*sz];field=D.txt(D.slice_field(L,t,b,"name"));kind=g(t,b,"type","i")
                if (dom,field,kind) in (("vdata","position",48),("ldata",".corner_vert",11),("pdata","material_index",11)):
                    wanted.append((field,g(t,b,"data","Q")))
        l=dict(wanted)
        req(len(l)==len(wanted) and {"position",".corner_vert"}<=set(l),"duplicate or missing original mesh attribute")
        layers[n]=l
    arr=select({p for l in layers.values() for p in l.values()},130000)
    result={}
    for n,(loc,q,nv,np,nc,_,(mp,ob,of),mn,basis,basis_name,expect) in descriptor.items():
        vis={}
        for pa,ka,nk,flag,ix in curves[n]:
            path=D.txt(raw[pa][3]); t,num,b=raw[ka][1:]
            req(t=="BezTriple" and nk==num and 2<=nk<=3 and len(b)==72*nk and ix==0 and
                path in ("hide_render","hide_viewport") and not flag&((1<<4)|(1<<10))
                and (flag&((1<<11)|(1<<12)))==6144,"wrong discrete visibility source")
            vals=[]
            for i in range(nk):
                r=b[i*72:(i+1)*72];v=g(t,r,"vec","f")
                req(g(t,r,"ipo","B")==0,"nonconstant original visibility")
                vals.append((v[3],v[4]))
            req(path not in vis,"duplicate source show");vis[path]=vals
        seq=vis["hide_render"]
        req(seq==vis["hide_viewport"] and seq[0]==(1.,1.) and seq[1]==(expect,0.)
            and next(x[1] for x in reversed(seq) if x[0]<=REF)==0.,"wrong exact coexistence window")
        req(not any(raw[ob][3]) and len(raw[mp][3])==8,"unknown stored material override")
        role=mats[struct.unpack("<Q",raw[mp][3])[0]]
        req(role in (ROLES[:2] if n in CEDAR else ROLES[2:]),"unproven authored material role")
        l=layers[n];t,size,coords=arr[l["position"]][1:]
        req(t=="vec3f" and size==nv and len(coords)==12*nv and
            (not basis or raw[basis][3]==coords),"not exact saved material prototype Basis")
        t,size,cr=arr[l[".corner_vert"]][1:]
        req(t=="MIntProperty" and size==nc and len(cr)==4*nc,"bad original corner array")
        if "material_index" in l:
            req(struct.unpack(f"<{np}i",arr[l["material_index"]][3])==(0,)*np,"nontrivial face roles not captured")
        cor=struct.unpack(f"<{nc}i",cr);offs=struct.unpack(f"<{np+1}i",raw[of][3]);p=struct.unpack(f"<{3*nv}f",coords)
        lens=collections.Counter(b-a for a,b in zip(offs,offs[1:]))
        expected_lengths={4:6} if n in CEDAR else (
            {3:8536} if n=="A · Wisteria | Root collar" else {4:np-2,17:2})
        req(offs[0]==0 and offs[-1]==nc and lens==expected_lengths and
            all(0<=i<nv for i in cor) and all(math.isfinite(x) for x in p),"unrepresentable original cage: "+n)
        result[n]={"loc":loc,"quat":q,"material":role,"xyz":list(zip(p[::3],p[1::3],p[2::3])),
           "faces":[cor[a:b] for a,b in zip(offs,offs[1:])],"mesh":mn,"saved_position_sha256":sha(coords),
           "original_show_keys":seq,"reference_key_if_used":basis_name,
           "modifier_list_present_not_applied":True}
    req(collections.Counter(r["material"] for r in result.values())==dict(zip(ROLES,(26,6,3))),"role count differs")
    return result

def build(records,T):
    bank=bytearray();views=[];access=[];nodes=[];meshes=[];evidence={}
    def put(fmt,values,shape,count,component,target,span=None):
        while len(bank)%4:bank.append(0)
        data=struct.pack(f"<{len(values)}{fmt}",*values)
        vi=len(views);views.append({"buffer":0,"byteOffset":len(bank),"byteLength":len(data),"target":target})
        bank.extend(data)
        a=len(access); r={"bufferView":vi,"componentType":component,"count":count,"type":shape}
        if span:r.update(min=span[0],max=span[1])
        access.append(r);return a
    exact=[]
    for n,r in sorted(records.items()):
        poss=tuple(map(T.rotate,r["xyz"]))
        p=[x for a in poss for x in a];tri=[t for f in r["faces"] for t in T.diagonals(f,poss,poss)]
        req(len(tri)==sum(len(x)-2 for x in r["faces"]),"source topology coverage lost: "+n)
        ix=[i for f in tri for i in f]; qs=[min(x) for x in zip(*poss)],[max(x) for x in zip(*poss)]
        pa=put("f",p,"VEC3",len(poss),5126,34962,qs)
        ia=put("H",ix,"SCALAR",len(ix),5123,34963)
        quat=r["quat"];w,x,y,z=(x/math.hypot(*quat) for x in quat)
        node={"name":n,"mesh":len(meshes),"rotation":[x,z,-y,w],"translation":T.rotate(r["loc"])}
        meshes.append({"name":r["mesh"]+" | original stored cage","primitives":[
            {"attributes":{"POSITION":pa},"indices":ia,"material":ROLES.index(r["material"]),"mode":4}]})
        nodes.append(node)
        evidence[n]={"source_mesh":r["mesh"],"role":r["material"],"vertices":len(poss),"source_polygons":len(r["faces"]),
             "export_triangles":len(tri),"basis_key_if_any":r["reference_key_if_used"],"positions_SHA256":r["saved_position_sha256"],
             "original_show_keys":r["original_show_keys"],"parentless_authored_translation_Z_up":r["loc"],
             "parentless_authored_quaternion_wxyz":r["quat"],"original_modifier_list_present":True}
        exact.extend(((pa,"f",p),(ia,"H",ix)))
    while len(bank)%4:bank.append(0)
    mat=[{"name":r+" (neutral display only)","doubleSided":True,
          "extensions":{"KHR_materials_unlit":{}},"pbrMetallicRoughness":{"baseColorFactor":PALETTES[i],"metallicFactor":0.}}
         for i,r in enumerate(ROLES)]
    j={"asset":{"version":"2.0","generator":"Fujidana mature saved-cage assembly"},
       "buffers":[{"byteLength":len(bank)}],"bufferViews":views,"accessors":access,"nodes":nodes,"meshes":meshes,
       "scenes":[{"name":"Mature cedar and central braid saved cages only","nodes":list(range(len(nodes)))}],
       "scene":0,"materials":mat,"extensionsUsed":["KHR_materials_unlit"]}
    js=dump(j);js+=b" "*((-len(js))%4)
    glb=struct.pack("<4sII",b"glTF",2,len(js)+len(bank)+28)+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(bank),b"BIN\0")+bank
    decoded=json.loads(glb[20:20+len(js)]); b=glb[28+len(js):]
    req(decoded==json.loads(dump(j)) and b==bank and "animations" not in decoded,"GLB transport failure")
    for i,fmt,array in exact:
        read=decoded["bufferViews"][decoded["accessors"][i]["bufferView"]];off=read["byteOffset"]
        req(b[off:off+read["byteLength"]]==struct.pack(f"<{len(array)}{fmt}",*array),
            "original source port transport changed")
    return glb,{"asset":FILE,"bytes":len(glb),"sha256":sha(glb),"source":MASTER,"authored_enabled_reference":REF,
       "selected_source_objects":len(nodes),"original_vertices":sum(r["vertices"] for r in evidence.values()),
       "original_polygons":sum(r["source_polygons"] for r in evidence.values()),
       "portable_triangles":sum(r["export_triangles"] for r in evidence.values()),
       "cedar_subassembly_members":{k:len(items) for k,items in GROUPS.items()},"mature_braid_actor_count":3,
       "objects":evidence,"claim":"saved independent parentless authored placement and cages; no evaluated scene, contacts, field soil, full plant, original materials or visual verification"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("master","sdna","neutral_exporter","fresh_output"):p.add_argument(k,type=Path)
    a=p.parse_args()
    req(a.master.stat().st_size==104719949 and digest(a.master)==MASTER,"wrong exact unchanged R10")
    D=load(a.sdna,SDNA);T=load(a.neutral_exporter,EXPORT)
    glb,proof=build(extract(a.master,D),T)
    d=a.fresh_output
    req(digest(a.master)==MASTER and not d.exists() and d.parent.is_dir(),"unchanged original/new output only")
    d.mkdir(mode=0o700)
    for n,b in ((FILE,glb),("mature-cages.receipt.json",json.dumps(proof,indent=2,ensure_ascii=False).encode()+b"\n")):
        with (d/n).open("xb") as f:f.write(b)
    print({k:v for k,v in proof.items() if k!="objects"})
