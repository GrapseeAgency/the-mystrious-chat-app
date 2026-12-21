"""Export original Closed bud 0 and its proven raw shared station with Cluster 08.
Usage: python export_paired_closed_bud.py EXACT.blend audit_first_leader.py EMPTY_DIR
"""
import contextlib,hashlib,io,json,struct,sys
from pathlib import Path
import numpy as np
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2)+"\n").encode()
if sys.flags.optimize or len(sys.argv)!=4:raise SystemExit(__doc__)
q=Path(sys.argv[2]).read_bytes();assert sha(q)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as s:
    exec(compile(q,"<exact original R11 stored-cage audit>","exec"),g)
base=json.loads(s.getvalue());assert base["master_sha256"]==MASTER
P,U,L,B,I,O,S=(g[k] for k in ("p","ub","lb","nodes","intr","offset","lit"))
def lookup(code,t,tag,name):
    b,=[b for b in g["blocks"] if b[0]==code and g["name"](t,b[-1])==tag+name]
    return b[2],b[-1]
def cob(c):
    return [P("CollectionObject",a,"ob") for _,a in B(L(c,"Collection","gobject"),"CollectionObject")]
def sval(n,field,t):return S(n+O(t,field),64)
def key(n):return sval(n,"idname","bNode")
def sockets(n,side):return {sval(a,"identifier","bNodeSocket"):(r,a) for r,a in B(L(n,"bNode",side),"bNodeSocket")}
def val(sock,t):
    return U(P("bNodeSocket",sock,"default_value"))
def bool_value(n,k):
    _,p=sockets(n,"inputs")[k];r=val(p,"bool")
    return bool(I(r,"bNodeSocketValueBoolean","value","b"))
def source_for(owner_name,graph_name,bank_name,index,expected_name):
    o,a=lookup(b"OB\0\0","Object","OB",owner_name)
    bank,c=lookup(b"GR\0\0","Collection","GR",bank_name)
    _,y=lookup(b"GR\0\0","Collection","GR","11 | Spurs in the young crown")
    assert o in cob(y) and not L(c,"Collection","children")
    order=sorted(g["targetid"](n)[2:] for n in cob(c));assert len(order)==len(set(order)) and order[index]==expected_name
    mods=[m for _,m in B(L(a,"Object","modifiers"),"ModifierData") if I(m,"ModifierData","type")==57]
    q,=[U(P("NodesModifierData",m,"node_group")) for m in mods if g["targetid"](P("NodesModifierData",m,"node_group"))=="NT"+graph_name]
    nodes={sval(n,"name","bNode"):(p,n) for p,n in B(L(q,"bNodeTree","nodes"),"bNode")}
    inst=nodes["Instance on Points"][1];coll=nodes["Collection Info"][1];attr=nodes["Named Attribute.005"][1]
    assert key(inst)=="GeometryNodeInstanceOnPoints" and key(coll)=="GeometryNodeCollectionInfo" and key(attr)=="GeometryNodeInputNamedAttribute"
    _,cs=sockets(coll,"inputs")["Collection"]
    assert P("bNodeSocketValueCollection",val(cs,"collection"),"value")==bank
    assert bool_value(inst,"Pick Instance") and bool_value(coll,"Separate Children") and bool_value(coll,"Reset Children")
    _,ns=sockets(attr,"inputs")["Name"]
    assert S(val(ns,"str")+O("bNodeSocketValueString","value"),1024)=="organ_index"
    wires=set()
    for _,l in B(L(q,"bNodeTree","links"),"bNodeLink"):
        a0,b0,sa,sb=[U(P("bNodeLink",l,k)) for k in ("fromnode","tonode","fromsock","tosock")]
        wires.add((sval(a0,"name","bNode"),sval(sa,"identifier","bNodeSocket"),
                   sval(b0,"name","bNode"),sval(sb,"identifier","bNodeSocket")))
    assert {("Collection Info","Instances","Instance on Points","Instance"),
            ("Named Attribute.005","Attribute","Instance on Points","Instance Index")}<=wires
    assert not any(w[2:] in {("Collection Info","Separate Children"),("Collection Info","Reset Children"),
                             ("Instance on Points","Pick Instance"),("Collection Info","Collection"),
                             ("Named Attribute.005","Name")} for w in wires)
    m=U(P("Object",a,"data"));total=I(m,"Mesh","totvert");assert total==11
    res={}
    fields=[("position",3,"<f4"),("natural_roll",3,"<f4"),("young_spur_index",1,"<i4"),("internode",1,"<i4"),
            ("first_frame",1,"<f4"),("last_frame",1,"<f4"),("size_m",1,"<f4"),("microclimate",1,"<f4"),
            ("salt",1,"<f4"),("organ_index",1,"<i4")]
    for n,t,dt in fields:
        x,dom=g["raw_attribute"](m,n,total*t,dt);assert dom=="vdata" and np.isfinite(x).all()
        res[n]=x.reshape(total,t)
    return res,{"owner":owner_name,"graph":graph_name,"collection":bank_name,"index":index,"template":expected_name,
                "sorted_original_name_at_index":order[index],"pick_instance":True,"separate_children":True,"reset_children":True}
b,bb=source_for("Short shoots | winter tips","Yoshino • 02 • Imbricate buds","B | Rosy bud templates",0,"Closed bud 0")
f,ff=source_for("Short shoots | axillary flowers","Yoshino • 03 • Axillary clusters","C | Pedicel and flower templates",8,"Cluster 08 | 2 flowers")
common=sorted(set(b)-{"organ_index"})
assert all(b[k].tobytes()==f[k].tobytes() for k in common)
key_ids=[(int(a[0]),int(c[0])) for a,c in zip(b["young_spur_index"],b["internode"])]
assert len(set(key_ids))==11 and key_ids[2]==(43,5)
assert [int(b["organ_index"][2,0]),int(f["organ_index"][2,0])]==[0,8]
r=g["object_record"]("Closed bud 0"); v,e,p=r[2:5]
assert len(v)==135 and len(p)==108 and not r[5]
header=(f"ply\nformat binary_little_endian 1.0\ncomment original stored Yoshino R11 closed bud, no transform or material\n"
        f"element vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\n"
        f"element face {len(p)}\nproperty list uchar ushort vertex_indices\nend_header\n").encode("ascii")
xyz=np.asarray(v,dtype="<f4").tobytes()
blob=header+xyz+b"".join(struct.pack("<B"+"H"*len(face),len(face),*face) for face in p)
at=len(header);assert blob[at:at+len(xyz)]==xyz;at+=len(xyz)
for face in p:
    count,=struct.unpack_from("<B",blob,at);at+=1
    assert count==len(face) and struct.unpack_from("<"+"H"*count,blob,at)==face
    at+=count*2
assert at==len(blob)
name="Yoshino-R11-original-closed-bud-0.ply"
r={"scope":"Exact stored local closed bud and authored same original station as published bloom template; no evaluated time, pose, visibility or attachment",
   "source_master_sha256":MASTER,"source_master_commit":base["master_commit"],
   "stock_order_semantics":"Blender v4.3.2 Collection Info sorts direct entries by name; Instance on Points chooses the wired organ_index.",
   "shared_raw_site_count":11,"shared_raw_attributes_sha256":{k:sha(b[k].tobytes()) for k in common},
   "matched_station":{"zero_based_raw_row":2,"young_spur_index":43,"internode":5,
                      "raw_source_attributes":{k:b[k][2].tolist() for k in common}},
   "bud":bb,"bloom":ff,"linked_bloom_existing_commit":"01494476c77c58774d739ded7fe72719e7ca5741",
   "linked_bloom_existing_ply_sha256":"cc78bb2516b1e76315ee97813c3263600e4303c72affeeff7a5c42a72f4769ef",
   "artifact":{"name":name,"bytes":len(blob),"sha256":sha(blob),"vertices":len(v),"polygon_faces":len(p),
               "roundtrip_xyz_f32_polygon_loops_exact":True},
   "limits":"Raw first_frame/last_frame are shared authoring fields, not visible bud-open dates. No applied station placement, evaluated occupancy, motion, rendering, or app claim."}
d=Path(sys.argv[3]);assert d.is_dir() and not d.is_symlink() and not any(d.iterdir())
for n,b0 in ((name,blob),("paired-closed-bud.receipt.json",enc(r))):
    x=d/n
    with x.open("xb") as file:file.write(b0)
    assert x.read_bytes()==b0
