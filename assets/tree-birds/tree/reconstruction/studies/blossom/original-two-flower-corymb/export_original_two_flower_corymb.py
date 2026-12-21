"""Read-only export of exact Cluster 08 original template of Yoshino R11.
Usage: python export_original_two_flower_corymb.py EXACT.blend audit_first_leader.py EMPTY_DIR
"""
import contextlib, hashlib, io, json, struct, sys
from collections import Counter
from pathlib import Path
import numpy as np
AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
ACTOR="Cluster 08 | 2 flowers"
PALETTE="C | Pedicel and flower templates"
YOUNG="Short shoots | axillary flowers"
YCOL="11 | Spurs in the young crown"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
if len(sys.argv)!=4 or sys.flags.optimize:raise SystemExit(__doc__)
source=Path(sys.argv[2]).read_bytes();assert sha(source)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as report:
    exec(compile(source,"<pinned exact R11 saved-cage helper>","exec"),g)
prior=json.loads(report.getvalue());assert prior["master_sha256"]==MASTER
def one(code,typ,prefix,name):
    x,=[b for b in g["blocks"] if b[0]==code and g["name"](typ,b[-1])==prefix+name]
    return x[2],x[-1]
def members(c):
    return {g["p"]("CollectionObject",a,"ob") for _,a in g["nodes"](g["lb"](c,"Collection","gobject"),"CollectionObject")}
P=g["p"];U=g["ub"];LB=g["lb"];S=g["lit"];O=g["offset"]; I=g["intr"]
proto,proto_a=one(b"OB\0\0","Object","OB",ACTOR)
owner,owner_a=one(b"OB\0\0","Object","OB",YOUNG)
bank,bank_a=one(b"GR\0\0","Collection","GR",PALETTE)
_,young_coll=one(b"GR\0\0","Collection","GR",YCOL)
assert proto in members(bank_a) and owner in members(young_coll)
capture=[]
for _,m in g["nodes"](LB(owner_a,"Object","modifiers"),"ModifierData"):
    if I(m,"ModifierData","type")!=57:continue
    gt=P("NodesModifierData",m,"node_group");q=U(gt)
    for nptr,n in g["nodes"](LB(q,"bNodeTree","nodes"),"bNode"):
        if S(n+O("bNode","idname"),64)!="GeometryNodeCollectionInfo":continue
        for _,s in g["nodes"](LB(n,"bNode","inputs"),"bNodeSocket"):
            if S(s+O("bNodeSocket","idname"),64)!="NodeSocketCollection":continue
            raw=U(P("bNodeSocket",s,"default_value"))
            if P("bNodeSocketValueCollection",raw,"value")!=bank:continue
            consumers=[]
            for _,x in g["nodes"](LB(q,"bNodeTree","links"),"bNodeLink"):
                if P("bNodeLink",x,"fromnode")==nptr:
                    dest=U(P("bNodeLink",x,"tonode"))
                    consumers.append(S(dest+O("bNode","idname"),64))
            capture.append({"group":g["targetid"](gt)[2:],"collection_info_next_node_types":sorted(consumers)})
assert len(capture)==1 and capture[0]["group"]=="Yoshino • 03 • Axillary clusters"
# Original young bank path. Membership/reference does not identify an occurrence.
r=g["object_record"](ACTOR)
assert r[0]==proto_a and g["targetid"](P("Object",r[0],"data"))=="MECherry / open throat 08"
_,m,v,e,f,mods,_=r
assert (len(v),len(f))==(5707,5024) and len(v)<65536
roles,dom=g["raw_attribute"](m,"material_index",len(f),"<i4")
assert dom=="pdata" and np.count_nonzero(roles==0)==36
nmat=I(m,"Mesh","totcol","h")
mp=U(P("Mesh",m,"mat"))
mats=[g["targetid"](i)[2:] for i in struct.unpack_from("<"+"Q"*nmat,g["data"],mp)]
assert mats[0]=="Cherry | pedicel" and mats[1]=="Flower | russet hypanthium" and len(mats)==12
fields={}
for key,n,ty in (("floral_zone",len(f),"<i4"),("floral_vertex",len(v),"<i4"),
                 ("yoshino_corymb_pedicel_phase_lag",len(v),"<f4"),
                 ("yoshino_pedicel_retracted_rest",3*len(v),"<f4")):
    x,domain=g["raw_attribute"](m,key,n,ty)
    fields[key]={"domain":domain,"scalar_count":n,"f32_or_i32le_sha256":sha(x.tobytes())}
header=("ply\nformat binary_little_endian 1.0\ncomment Yoshino R11 original stored floral template, no materials or transform\n"
        f"element vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\n"
        f"element face {len(f)}\nproperty list uchar ushort vertex_indices\nend_header\n").encode("ascii")
xyz=np.asarray(v,dtype="<f4").tobytes()
loops=b"".join(struct.pack("<B"+"H"*len(x),len(x),*x) for x in f)
blob=header+xyz+loops
cursor=len(header)
assert blob[cursor:cursor+len(xyz)]==xyz
cursor+=len(xyz)
for face in f:
    count,=struct.unpack_from("<B",blob,cursor);cursor+=1
    assert count==len(face) and struct.unpack_from("<"+"H"*count,blob,cursor)==face
    cursor+=2*count
assert cursor==len(blob)
dest=Path(sys.argv[3]);assert dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir())
name="Yoshino-R11-original-stored-two-flower-corymb.ply"
receipt={"scope":"neutral stored original local flower/pedicel template only, not placed growth pose or evaluated seat",
         "source_master_commit":prior["master_commit"],"source_master_sha256":MASTER,
         "source_object":ACTOR,"source_mesh":"Cherry / open throat 08","source_template_collection":PALETTE,
         "source_young_family_emitter":YOUNG,"source_young_family_owner_collection":YCOL,
         "source_collection_feed":capture,"young_family_membership_not_specific_native_occurrence":True,
         "stored_transform":"original local XYZ, original unparented identity object placement, no recenter, rotation or scale",
         "material_roles_source_only_faces":{mats[i]:int(n) for i,n in sorted(Counter(roles).items())},
         "pedicel_role_face_count":36,"stock_modifiers_not_applied":mods,"unchanged_source_field_fingerprints":fields,
         "artifact":{"name":name,"bytes":len(blob),"sha256":sha(blob),"vertices":len(v),"polygon_faces":len(f),
                     "vertex_f32_sha256":sha(xyz),"ordered_polygon_loops_sha256":pin([[int(i) for i in z] for z in f]),
                     "byte_position_and_face_roundtrip_exact":True},
         "no_attachment_appearance_or_app_claim":True}
for n,b in ((name,blob),("two-flower-corymb.receipt.json",json.dumps(receipt,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()+b"\n")):
    p=dest/n
    with p.open("xb") as f0:f0.write(b)
    assert p.read_bytes()==b
