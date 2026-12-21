"""Exact compressed R10 saved child00 Mesh/Key decoder. No Blender evaluation or file writes."""
import argparse, collections, hashlib, importlib.util, json, math, struct
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
HELPER="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
LEAF="Renewal · arm0.side0.shoot0 · 00"
WHIP="Whip · arm0.side0.shoot0"
MESH="arm5.side1__n2__leaf__9.002"
LAMINA="06 · Chlorophyll → straw · individual timing"
RIB="07 · Leaf midrib"
POS=("vdata","position",48); VEC=("vdata","Awase · compressed unfolding vector",17)
MIZUE=("vdata","Mizue · blade",48)
CORN=("ldata",".corner_vert",11); ROLE=("pdata","material_index",11)
SHAPES=("Full form","Folded primordium","Air · distal flex")

def req(v,msg):
    if not v: raise ValueError(msg)
def sha(path):
    with path.open("rb") as b: return hashlib.file_digest(b,"sha256").hexdigest()
def connect_components(faces, face_ids):
    owner=collections.defaultdict(list)
    for fi in face_ids:
        for vi in faces[fi]:owner[vi].append(fi)
    remain=set(face_ids); out=[]
    while remain:
        work=[min(remain)]; remain.remove(work[0]); group=[]
        while work:
            f=work.pop(); group.append(f)
            for v in faces[f]:
                for other in owner[v]:
                    if other in remain:
                        remain.remove(other); work.append(other)
        out.append(sorted(group))
    return out
def read(source,helper_path,arrays=False):
    req(source.stat().st_size==104719949 and sha(source)==MASTER,"wrong original master")
    req(sha(helper_path)==HELPER and not helper_path.is_symlink(),"wrong exact SDNA read helper")
    spec=importlib.util.spec_from_file_location("pinned_saved_sdna",helper_path)
    q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
    dna=next(t for c,_,_,_,_,t in q.files(source) if c==b"DNA1")
    types,L=q.parse_dna(dna)
    names=("Object","Mesh","Material","Key","KeyBlock","CustomData","CustomDataLayer")
    req(all(L[t][0]==L[t][2] for t in names),"wrong saved SDNA layout")
    get=lambda t,b,n,f:q.mp(L,t,b,n,f)
    def inventory():
        for c,n,a,v,num,d in q.files(source):yield c,a,types[v],num,d
    def select(needed):
        req(len(needed)<=30,"bounded indexed blocks")
        got={}
        for c,a,t,n,d in inventory():
            if a in needed:
                req(a not in got and 0<len(d)<240000,"wrong saved block bounds")
                got[a]=(c,t,n,d)
                if len(got)==len(needed):break
        req(set(got)==needed,"required source block omitted")
        return got
    obj={}; msh=[]
    for c,a,t,n,b in inventory():
        if c==b"DATA" or t not in ("Object","Mesh"):continue
        nm=q.nname(L,t,b)
        if t=="Object" and nm in (LEAF,WHIP):
            req(nm not in obj,"duplicate source Object");obj[nm]=(a,b)
        if t=="Mesh" and nm==MESH:msh.append((a,b))
    req(set(obj)=={LEAF,WHIP} and len(msh)==1,"missing exact independently named objects/cage")
    maddr,mesh=msh[0]
    leaf=obj[LEAF][1]
    req(get("Object",leaf,"data","Q")==maddr and get("Object",leaf,"parent","Q")==obj[WHIP][0],
        "child00 saved mesh/parent identity mismatch")
    require_modifiers=bool(struct.unpack("<QQ",q.slice_field(L,"Object",leaf,"modifiers"))[0])
    nv,np,nc=(get("Mesh",mesh,x,"i") for x in ("totvert","totpoly","totloop"))
    req((nv,np,nc)==(1102,878,3480) and get("Mesh",mesh,"totcol","h")==2,"wrong saved cage sizes")
    key,mat,off=(get("Mesh",mesh,x,"Q") for x in ("key","mat","poly_offset_indices"))
    domain={}
    for k in ("vdata","pdata","ldata"):
        cd=q.slice_field(L,"Mesh",mesh,k)
        req(not get("CustomData",cd,"external","Q"),"external attribute forbidden")
        domain[k]=(get("CustomData",cd,"layers","Q"),get("CustomData",cd,"totlayer","i"))
    override=get("Object",leaf,"matbits","Q")
    object_mat=get("Object",leaf,"mat","Q")
    nt=get("Object",leaf,"totcol","i")
    f0=select({key,mat,off,*[a for a,_ in domain.values()],*([override] if override else []),
               *([object_mat] if object_mat else [])})
    req(f0[mat][0]==b"DATA" and len(f0[mat][3])==16 and nt in (0,2),"wrong material slots")
    req(not override or not any(f0[override][3]),"Object overrides mesh face roles")
    # Object material pointer tables with all-zero override bits cannot replace mesh roles.
    ma=struct.unpack("<2Q",f0[mat][3])
    req(all(ma),"empty original material ID")
    slots=select(set(ma))
    role_names=[]
    for ptr in ma:
        c,t,n,d=slots[ptr];req(c!=b"DATA" and t=="Material","wrong saved material type")
        role_names.append(q.nname(L,t,d))
    req(set(role_names)=={LAMINA,RIB},"saved exact material roles are not lamina+midrib")
    layer={}
    for name,(ptr,n) in domain.items():
        c,t,num,b=f0[ptr]; k=L[t][0]
        req(t=="CustomDataLayer" and num==n and len(b)==num*k,"unsupported CustomData array")
        for i in range(n):
            row=b[i*k:(i+1)*k]; nm=q.txt(q.slice_field(L,t,row,"name"))
            keyname=(name,nm,get(t,row,"type","i"))
            req(keyname not in layer,"duplicate saved customdata layer")
            layer[keyname]=get(t,row,"data","Q")
    wanted=(POS,VEC,MIZUE,CORN,ROLE)
    req(set(wanted)<=set(layer) and len({layer[x] for x in wanted})==5,"missing exact native attribute topology")
    c,t,n,keys=f0[key]
    req(t=="Key" and get(t,keys,"from","Q")==maddr and get(t,keys,"elemsize","i")==12,
        "unsupported shape-key source backlink")
    req(get(t,keys,"type","B")==1 and get(t,keys,"flag","h")==0,"source keys are not unmodified relative")
    needed=get(t,keys,"totkey","i")
    req(2<=needed<=16,"unsupported authored shape-key count")
    head,tail=struct.unpack("<QQ",q.slice_field(L,t,keys,"block"))
    ref=get(t,keys,"refkey","Q")
    shape={}; sliders={}; seen=set(); cur=head; prior=0
    while cur:
        req(cur not in seen and len(seen)<needed,"cyclic/unsupported shape key list")
        c,t,n,b=select({cur})[cur]
        req(t=="KeyBlock" and n==1 and get(t,b,"prev","Q")==prior and get(t,b,"totelem","i")==nv,
            "unsupported shape-key record or topology")
        name=q.txt(q.slice_field(L,t,b,"name"))
        req(name not in shape and get(t,b,"type","h")==0 and get(t,b,"relative","h")==0
            and get(t,b,"flag","h")==0 and not q.txt(q.slice_field(L,t,b,"vgroup")),
            "duplicate, masked, disabled or non-Basis target")
        sliders[name]=[get(t,b,"slidermin","f"),get(t,b,"slidermax","f")]
        shape[name]=(get(t,b,"data","Q"),get(t,b,"relative","h"),get(t,b,"curval","f"))
        seen.add(cur);prior=cur;cur=get(t,b,"next","Q")
    req(head==ref and prior==tail and len(seen)==needed and tuple(shape)==SHAPES and sliders[SHAPES[2]]==[-1.,1.],"missing exact signed relative source shapes")
    found=select({layer[x] for x in wanted}|{shape[x][0] for x in SHAPES})
    def plain(ptr,count,kind):
        c,t,n,b=found[ptr]
        req(c==b"DATA" and len(b)==4*count,"wrong saved numeric payload")
        return struct.unpack(f"<{count}{kind}",b)
    cor=plain(layer[CORN],nc,"i"); rr=plain(layer[ROLE],np,"i")
    b=f0[off][3];req(len(b)==4*(np+1),"wrong polygon offset array")
    offs=struct.unpack(f"<{np+1}i",b)
    req(offs[0]==0 and offs[-1]==nc and all(a+3<=b for a,b in zip(offs,offs[1:]))
        and all(0<=i<nv for i in cor) and all(0<=i<2 for i in rr),"saved topology invalid")
    faces=[list(cor[a:b]) for a,b in zip(offs,offs[1:])]
    req(all(len(set(f))==len(f) for f in faces),"polygon repeats a source corner ID")
    face_roles=[role_names[i] for i in rr]
    components={}
    for r in role_names:
        fids=[i for i,t in enumerate(face_roles) if t==r]
        components[r]=connect_components(faces,fids)
    def xyz(ptr):
        f=plain(ptr,nv*3,"f")
        req(all(math.isfinite(x) for x in f),"nonfinite saved source vectors")
        return list(zip(f[::3],f[1::3],f[2::3]))
    req(all(found[layer[x]][1:3]==("vec3f",nv) for x in (POS,MIZUE)),
        "unproven saved float3 domain/encoding")
    pos,miz=(xyz(layer[x]) for x in (POS,MIZUE))
    ac,at,an,packed=found[layer[VEC]]
    req(ac==b"DATA" and at=="MLoopCol" and an==nv and len(packed)==4*nv,
        "unsupported Awase saved packed byte layer")
    # Its label says vector but DNA proves only four stored bytes per POINT.
    # Preserve bytes without inventing a normalization, sRGB transform or direction.
    awase=[list(packed[i:i+4]) for i in range(0,len(packed),4)]
    full,folded,flex=(xyz(shape[x][0]) for x in SHAPES)
    movement=[math.dist(a,b) for a,b in zip(full,folded)]
    req(max(movement)>.002 and sha(source)==MASTER,"missing authored shape movement or changed source")
    proof={
       "source":MASTER,"object":LEAF,"parent":WHIP,"mesh":MESH,
       "scope":"saved cage only; not evaluated f1016 and not accepted input to fold_native_lamina",
       "saved_object_has_modifier_list":require_modifiers,
       "saved_key_id_has_animation_data":bool(get("Key",keys,"adt","Q")),
       "awase_storage_scope":"MLoopCol, 4 opaque saved bytes per point; no vector/color decode",
       "counts":{"vertices":nv,"polygons":np,"corners":nc},
       "face_roles":dict(collections.Counter(face_roles)),
       "components_polygon_counts":{r:[len(f) for f in fs] for r,fs in components.items()},
       "shape_keys_relative_and_stored_value_not_f1016":{n:list(v[1:]) for n,v in shape.items()},
       "full_fold_max_delta_mm":1000*max(movement),"nonzero_full_fold_vertices":sum(x>1e-8 for x in movement),
       "saved_position_identical_to_full_key":pos==full,
       "saved_attribute_hashes":{x[1]:hashlib.sha256(found[layer[x]][3]).hexdigest() for x in wanted},
       "saved_signed_slider_minmax":sliders,
       "saved_shape_hashes":{n:hashlib.sha256(found[shape[n][0]][3]).hexdigest() for n in SHAPES},
       "unavailable_from_this_read":["evaluated shape-key weights and evaluated modifier graph",
          "n6 native surface contacts", "independent anatomical basis orientation and opposite-pair admission"],
    }
    if arrays:
        proof["saved_static_not_evaluated"]={"positions":pos,"polygons":faces,"face_roles":face_roles,
           "same_role_connected_polygon_ids":components,"full_form":full,"folded_primordium":folded,"distal_flex":flex,
           "awase_packed_byte_quartets":awase,"mizue_blade":miz}
    return proof

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("master",type=Path);ap.add_argument("pinned_sdna_helper",type=Path)
    ap.add_argument("--arrays",action="store_true",help="include bounded saved arrays, never describe as evaluated")
    args=ap.parse_args()
    print(json.dumps(read(args.master,args.pinned_sdna_helper,args.arrays),ensure_ascii=False,allow_nan=False,indent=2))
