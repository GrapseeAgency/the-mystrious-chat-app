"""Authentic original Mejiro saved mesh assembly in original branch-local coordinates."""
import argparse, collections, hashlib, importlib.util, json, math, struct
from pathlib import Path
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
EXPORT="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
WITNESS="d56adc7c47b7d8854b252908cce3aa7adfe8e7d4f845f53aa3e9e9f21080947f"
FRAME=726
# Exact selected numbers from the prior immutable R10 bounded-motion receipt at f726.
# Used solely as independent local transform comparisons, not as analysis of contact.
REF_ROOT=(-.424235075712204,.40157538652420044,2.44897723197937)
REF_BODY=(2.6682290250405647e-08,.6768075002813831,1.5953311264212864)
REF_HINGE=((-1,(0.,-1.1172679370004053,-.2864784909557126)),
           (1,(0.,1.1172682571655226,.28647923800765307)))
PREFIX="Fujidana · Mejiro · "; BRANCH="A · arm2.side0"; SHOULDER="Shoulder 2 · support pivot"
ANCHOR=PREFIX+"native perch frame"; BODY=PREFIX+"small feathered body"
HINGES={i:PREFIX+f"wing hinge {i:+d}" for i in (-1,1)}
MESHES={
 BRANCH:("arm2.side0.001",304,298,1,SHOULDER),
 PREFIX+"beak":(PREFIX+"beak",60,42,3,BODY),
 PREFIX+"breast to crown":(PREFIX+"breast to crown",180,162,3,BODY),
 PREFIX+"layered wing -1":(PREFIX+"layered wing -1",315,168,2,HINGES[-1]),
 PREFIX+"layered wing +1":(PREFIX+"layered wing +1",315,168,2,HINGES[1]),
 PREFIX+"narrow tail fan":(PREFIX+"narrow tail fan",105,56,1,BODY),
 PREFIX+"white feather rings and dark eyes":(PREFIX+"white feather rings and dark eyes",170,112,2,BODY),
}
HIERARCHY={**{n:k[4] for n,k in MESHES.items()},ANCHOR:BRANCH,BODY:ANCHOR,**{n:BODY for n in HINGES.values()}}
PALETTE={
 "Kihada · green sidewood becomes cinnamon":(.29,.178,.093,1.),
 PREFIX+"cornea and fine bill":(.021,.025,.020,1.),
 PREFIX+"olive crown and back":(.38,.46,.202,1.),
 PREFIX+"warm grey underparts":(.62,.58,.49,1.),
 PREFIX+"yellow green wash":(.59,.63,.254,1.),
 PREFIX+"smoke primary feathers":(.205,.24,.17,1.),
 PREFIX+"white orbital feathers":(.88,.875,.825,1.),
}
FILE="Wisteria-Mejiro-And-Original-Perch-Saved-Cages.glb"
IDM=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.]
def req(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def dig(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p,expected):
    req(not p.is_symlink() and dig(p)==expected,"wrong exact helper")
    s=importlib.util.spec_from_file_location("read_"+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def dump(o):return json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def euler(x):
    u,v,w=(k*.5 for k in x);s=math.sin;c=math.cos
    return(s(u)*c(v)*c(w)-c(u)*s(v)*s(w),c(u)*s(v)*c(w)+s(u)*c(v)*s(w),
           c(u)*c(v)*s(w)-s(u)*s(v)*c(w),c(u)*c(v)*c(w)+s(u)*s(v)*s(w))
def euler_matrix(a):
    x,y,z,w=euler(a)
    return [[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
            [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
            [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
def mm(A,B):return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]
def mv(A,b):return [sum(x*y for x,y in zip(a,b)) for a in A]

def extract(src,D):
    ty,L=D.parse_dna(next(b for c,_,_,_,_,b in D.files(src) if c==b"DNA1"))
    req(all(L[k][0]==L[k][2] for k in ("Object","Mesh","Key","KeyBlock","CustomData","CustomDataLayer","Scene","RenderData")),
        "unsupported saved file layout")
    g=lambda t,b,k,f:D.mp(L,t,b,k,f)
    lb=lambda t,b,k:struct.unpack("<QQ",D.slice_field(L,t,b,k))
    natures=set(HIERARCHY)|{SHOULDER}
    obj={};mesh={};mats={};keys={};frame=None
    def inventory():
        for c,_,a,v,n,b in D.files(src):yield c,a,ty[v],n,b
    def select(pointers):
        req(0 not in pointers and len(pointers)<=80,"closed static scope")
        out={}
        for c,a,t,n,b in inventory():
            if a in pointers:
                req(a not in out and 0<len(b)<100000,"oversized/ambiguous original payload")
                out[a]=(c,t,n,b)
                if len(out)==len(pointers):break
        req(set(out)==pointers,"required saved bytes absent")
        return out
    for c,a,t,n,b in inventory():
        if t in ("Key","KeyBlock"):
            req(n==1 and a not in keys,"wrong original Key block");keys[a]=(t,b)
        if c==b"DATA" or t not in ("Object","Mesh","Material","Scene"):continue
        name=D.nname(L,t,b)
        if t=="Object" and name in natures:obj[name]=(a,b)
        elif t=="Mesh" and name in {v[0] for v in MESHES.values()}:mesh[name]=(a,b)
        elif t=="Material":mats[a]=name
        elif t=="Scene" and name=="Ochiba • Japanese wisteria":
            frame=g("RenderData",D.slice_field(L,t,b,"r"),"cfra","i")
    req(set(obj)==natures and len(mesh)==len(MESHES) and frame==FRAME,"wrong saved pose/donor scope")
    desc={};ptrs=set();trans={}
    for n,parent in HIERARCHY.items():
        _,o=obj[n];O=lambda k,f:g("Object",o,k,f)
        req(O("parent","Q")==obj[parent][0] and O("partype","h")==0 and O("rotmode","h")==1
            and not lb("Object",o,"constraints")[0] and not lb("Object",o,"modifiers")[0],"wrong original Mesh/rig parent path: "+n)
        req(O("dloc","f")==O("drot","f")==[0.]*3 and O("dscale","f")==[1.]*3,"unproved additional Object channels")
        loc,rot,size,iv=(O(k,"f") for k in ("loc","rot","size","parentinv"))
        req(all(math.isfinite(v) for v in loc+rot+size+iv) and
            (n in (BRANCH,ANCHOR) or iv==IDM) and all(abs(v-1.)<2e-6 for v in size),"unclear saved transform")
        trans[n]={"original_parent":parent,"xyz":loc,"euler":rot,"scale":size,"parent_inverse":iv}
        if n not in MESHES:
            req(O("type","h")==0,"original pivot unexpectedly has own surface")
            continue
        mn,nv,np,nm,_=MESHES[n]; ma,m=mesh[mn];M=lambda k,f:g("Mesh",m,k,f)
        nc=M("totloop","i");req(O("type","h")==1 and O("data","Q")==ma and
            (M("totvert","i"),M("totpoly","i"),M("totcol","h"),O("totcol","i"))==(nv,np,nm,nm) and 3*np<=nc<=5*np,
            "wrong saved exact original mesh")
        basis=None; kp=M("key","Q")
        req(bool(kp)==(n==BRANCH),"unexpected saved morph in bird geometry")
        if kp:
            t,k=keys[kp];t2,r=keys[g(t,k,"refkey","Q")]
            req(t=="Key" and t2=="KeyBlock" and g(t,k,"from","Q")==ma and
                g(t2,r,"totelem","i")==nv and g(t,k,"elemsize","i")==12,"wrong saved branch reference")
            basis=g(t2,r,"data","Q");ptrs.add(basis)
        matspec=(O("matbits","Q"),O("mat","Q"),M("mat","Q"));offset=M("poly_offset_indices","Q")
        ptrs.update(x for x in (*matspec,offset) if x)
        cd={}
        for dom in ("vdata","pdata","ldata"):
            k=D.slice_field(L,"Mesh",m,dom);p=g("CustomData",k,"layers","Q");i=g("CustomData",k,"totlayer","i")
            req(not g("CustomData",k,"external","Q"),"external source geometry unsupported")
            if p:cd[dom]=(p,i);ptrs.add(p)
            else:req(i==0,"missing native material/position domain")
        desc[n]=(mn,nv,np,nc,nm,basis,matspec,offset,cd)
    orig=select(ptrs);layers={}
    for n,d in desc.items():
        keep={}
        for dom,(p,count) in d[-1].items():
            _,t,num,raw=orig[p];sz=L[t][0]
            req(t=="CustomDataLayer" and num==count and len(raw)==count*sz,"unproved static data layers")
            for i in range(count):
                b=raw[i*sz:(i+1)*sz];k=D.txt(D.slice_field(L,t,b,"name"));f=g(t,b,"type","i")
                if (dom,k,f) in (("vdata","position",48),("ldata",".corner_vert",11),("pdata","material_index",11)):
                    req(k not in keep,"duplicate native mesh field");keep[k]=g(t,b,"data","Q")
        req({"position",".corner_vert"}<=set(keep),"source cage missing")
        layers[n]=keep
    blocks=select({p for a in layers.values() for p in a.values()})
    result={}
    for n,(mn,nv,np,nc,nm,basis,ms,offset,_) in desc.items():
        l=layers[n]; p=blocks[l["position"]][3]; cr=blocks[l[".corner_vert"]][3];
        req(len(p)==nv*12 and len(cr)==nc*4 and (not basis or p==orig[basis][3]),"wrong original mesh Basis")
        co=struct.unpack(f"<{nc}i",cr); of=struct.unpack(f"<{np+1}i",orig[offset][3]); q=struct.unpack(f"<{nv*3}f",p)
        expected_sides={BRANCH:{4:296,8:2},PREFIX+"beak":{4:40,20:2},
                        PREFIX+"breast to crown":{4:160,20:2},
                        PREFIX+"white feather rings and dark eyes":{3:56,4:56}}.get(n,{4:np})
        req(of[0]==0 and of[-1]==nc and collections.Counter(b-a for a,b in zip(of,of[1:]))==expected_sides and
            all(0<=i<nv for i in co) and all(math.isfinite(x) for x in q),"unproved original mesh topology: "+n)
        role=struct.unpack(f"<{np}i",blocks[l["material_index"]][3]) if "material_index" in l else (0,)*np
        mode,objmat,meshm=ms; bits=orig[mode][3][:nm]
        req(tuple(bits)==((1,) if n==BRANCH else (0,)*nm),"unproved native material overrides")
        matptr=struct.unpack(f"<{nm}Q",orig[objmat if n==BRANCH else meshm][3])
        names=tuple(mats[x] for x in matptr)
        req(all(x in PALETTE for x in names) and all(0<=i<nm for i in role),"unproved source role scope")
        result[n]={"xyz":list(zip(q[::3],q[1::3],q[2::3])),"faces":[co[a:b] for a,b in zip(of,of[1:])],
            "material_slots":names,"face_slot_ids":role,"original_position_SHA256":sha(p),"original_mesh":mn}
    return trans,result

def placement(data,T):
    r=data[ANCHOR];im=r["parent_inverse"];a=[[im[4*j+i] for j in range(3)] for i in range(3)]
    o=mv(a,r["xyz"]);o=[x+im[12+i] for i,x in enumerate(o)]
    err=math.dist(o,REF_ROOT)
    req(err<2e-6 and all(abs(im[k])<1e-7 for k in (3,7,11)) and im[15]==1.,
        "raw branch-local perch origin fails prior pinned read-only evaluation")
    body_err=math.dist(tuple(map(math.degrees,data[BODY]["euler"])),REF_BODY)
    hinge_err=max(math.dist(tuple(map(math.degrees,data[HINGES[i]]["euler"])),ref) for i,ref in REF_HINGE)
    req(body_err<1e-4 and hinge_err<1e-4,"original saved body/wing frame inconsistent")
    rot=mm(a,euler_matrix(r["euler"]));rot=[[x*r["scale"][j] for j,x in enumerate(row)] for row in rot]
    axes=[[0.]*3 for i in range(3)]
    sx=((1,0,0),(0,0,1),(0,-1,0))
    for j,p in enumerate(sx):
        for i,x in enumerate(T.rotate(mv(rot,p))):axes[i][j]=x
    cols=tuple(zip(*axes))
    req(max(abs(sum(a*b for a,b in zip(cols[i],cols[j]))) for i in range(3) for j in range(i))<2e-6,
        "saved transform has ambiguous shear")
    matrix=[x for col in cols for x in (*col,0.)]+[*T.rotate(o),1.]
    return matrix,{"branch_coordinates":o,"reference_origin_distance_mm":1000*err,
         "body_euler_local_witness_difference_deg":body_err,"hinge_euler_local_max_witness_difference_deg":hinge_err}

def build(trans,parts,T):
    perch,witness=placement(trans,T); data=bytearray();vs=[];ac=[];nodes=[];meshes=[];proof={}
    def put(fmt,vals,kind,count,ctype,target,span=None):
        while len(data)%4:data.append(0)
        vals=list(vals);i=len(vs);b=struct.pack(f"<{len(vals)}{fmt}",*vals)
        vs.append({"buffer":0,"byteOffset":len(data),"byteLength":len(b),"target":target});data.extend(b)
        k=len(ac);r={"bufferView":i,"componentType":ctype,"type":kind,"count":count}
        if span:r.update(min=span[0],max=span[1])
        ac.append(r);return k
    order=tuple(HIERARCHY); mats=list(PALETTE)
    mats_out=[{"name":m+" | neutral display color","doubleSided":True,"extensions":{"KHR_materials_unlit":{}},
        "pbrMetallicRoughness":{"baseColorFactor":PALETTE[m],"metallicFactor":0.}} for m in mats]
    for n in order:
        d=trans[n]; r={"name":n}
        if n==ANCHOR:r["matrix"]=perch
        elif n!=BRANCH:
            x,y,z,w=euler(d["euler"])
            r.update(translation=T.rotate(d["xyz"]),rotation=[x,z,-y,w],scale=d["scale"])
        kids=[i for i,label in enumerate(order) if HIERARCHY[label]==n]
        if kids:r["children"]=kids
        if n in parts:
            s=parts[n];v=tuple(map(T.rotate,s["xyz"]));f=s["faces"]
            span=([min(x) for x in zip(*v)],[max(x) for x in zip(*v)])
            pa=put("f",(x for k in v for x in k),"VEC3",len(v),5126,34962,span)
            primitives=[];role_map=collections.Counter();total=0
            for i,role in enumerate(s["material_slots"]):
                tris=[t for j,ff in enumerate(f) if s["face_slot_ids"][j]==i for t in T.diagonals(ff,v,v)]
                if not tris:continue
                ix=put("H",(x for tri in tris for x in tri),"SCALAR",len(tris)*3,5123,34963)
                primitives.append({"attributes":{"POSITION":pa},"indices":ix,"material":mats.index(role),"mode":4,
                    "extras":{"sourceMaterialSlot":i}})
                role_map[role]+=len(tris);total+=len(tris)
            req(total==sum(len(p)-2 for p in f),"original polygon coverage missing: "+n)
            r["mesh"]=len(meshes);meshes.append({"name":s["original_mesh"],"primitives":primitives})
            proof[n]={"original_mesh":s["original_mesh"],"source_positions_sha256":s["original_position_SHA256"],
                      "vertices":len(v),"polygons":len(f),"triangles":total,"triangle_count_by_role":dict(role_map)}
        nodes.append(r)
    while len(data)%4:data.append(0)
    model={"asset":{"version":"2.0","generator":"Mejiro original saved branch-local assembly"},
           "scenes":[{"name":"Original saved Mejiro meshes in branch-local reference","nodes":[order.index(BRANCH)]}],
           "scene":0,"nodes":nodes,"meshes":meshes,"materials":mats_out,"extensionsUsed":["KHR_materials_unlit"],
           "buffers":[{"byteLength":len(data)}],"bufferViews":vs,"accessors":ac}
    j=dump(model);j+=b" "*((-len(j))%4)
    glb=struct.pack("<4sII",b"glTF",2,28+len(j)+len(data))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(data),b"BIN\0")+data
    reader=json.loads(glb[20:20+len(j)]); p=glb[28+len(j):]
    req(reader==json.loads(dump(model)) and p==data and len(parts)==7 and "animations" not in reader,"assembled saved payload not exact")
    return glb,{"asset":FILE,"bytes":len(glb),"sha256":sha(glb),"source":MASTER,"source_saved_frame":FRAME,
        "source_prior_readonly_witness_sha256":WITNESS,"perch_branch":BRANCH,"saved_transform_corroboration":witness,
        "source_mesh_parts":proof,"stored_total_vertices":sum(v["vertices"] for v in proof.values()),
        "scope":"one branch-local saved cage and six original named bird mesh parts; no grip Curves, evaluated branch surface, live seat, world flight, animation, rendered pose or app",
        "mature_f832_context":"separate scene reference interval; not overlaid"}

if __name__=="__main__":
    pa=argparse.ArgumentParser(description=__doc__)
    for n in ("original","sdna","triangle_producer","fresh_output"):pa.add_argument(n,type=Path)
    a=pa.parse_args()
    req(a.original.stat().st_size==104719949 and dig(a.original)==MASTER,"wrong exact R10")
    D=load(a.sdna,SDNA);T=load(a.triangle_producer,EXPORT)
    t,p=extract(a.original,D);out,proof=build(t,p,T)
    d=a.fresh_output
    req(dig(a.original)==MASTER and not d.exists() and d.parent.is_dir(),"original changed or output exists")
    d.mkdir(mode=0o700)
    for n,b in ((FILE,out),("saved-mejiro-perch.receipt.json",json.dumps(proof,ensure_ascii=False,indent=2).encode()+b"\n")):
        with (d/n).open("xb") as fp:fp.write(b)
    print(json.dumps(proof,ensure_ascii=False,indent=2))
