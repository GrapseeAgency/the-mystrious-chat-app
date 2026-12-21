"""Read exact adult bank point fields as data, not visible instances.
python export_saved_adult_stations.py EXACT.blend audit_first_leader.py EMPTY_DIR
"""
import contextlib,gzip,hashlib,io,json,struct,sys
from pathlib import Path
import numpy as np
AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
WOOD_PLY="45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4"
WOOD_COMMIT="46bd11f602bcb2717f8701a71c013f18f5c17d5c"
MAT={"B | Rosy bud templates","C | Pedicel and flower templates","D | Serrate blades with petiole","F | Early summer drupes"}
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n").encode()
if len(sys.argv)!=4 or sys.flags.optimize:raise SystemExit(__doc__)
src=Path(sys.argv[2]).read_bytes();assert sha(src)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as f:
    exec(compile(src,"<exact original R11 stored-cage audit>","exec"),g)
baseline=json.loads(f.getvalue());assert baseline["master_sha256"]==MASTER
P,U,L,B,I,O,S=(g[n] for n in ("p","ub","lb","nodes","intr","offset","lit"))
def find(code,ty,prefix,name):
    b,=[b for b in g["blocks"] if b[0]==code and g["name"](ty,b[-1])==prefix+name]
    return b[2],b[-1]
def collection(name):return find(b"GR\0\0","Collection","GR",name)
def members(c):return [P("CollectionObject",a,"ob") for _,a in B(L(c,"Collection","gobject"),"CollectionObject")]
_,w=collection("01 Woody organs"); woody=[g["targetid"](n)[2:] for n in members(w)]
assert len(woody)==len(set(woody))==1503 and woody[0]=="TRUNK"
_,c=collection("04 | Flowers and leaves"); owner_members=set(members(c))
spec={"buds":("02 • Imbricate buds",19824,("light_along_the_spurs_pocket",),{"B | Rosy bud templates"}),
      "flowers":("03 • Axillary clusters",19824,("light_along_the_spurs_pocket",),{"C | Pedicel and flower templates","F | Early summer drupes"}),
      "leaves":("04 • Leaf fans",35521,("what_winter_keeps_selected","under_young_wood_annual_bits","autumn_socket"),{"D | Serrate blades with petiole"})}
common=[("position","<f4",3),("natural_roll","<f4",3),("first_frame","<f4",1),("last_frame","<f4",1),
        ("size_m","<f4",1),("microclimate","<f4",1),("salt","<f4",1),("organ_index","<i4",1),("parent_index","<i4",1)]
datatype={n:(dt,d) for n,dt,d in common}
datatype.update({"light_along_the_spurs_pocket":("<f4",1),"what_winter_keeps_selected":("<f4",1),
                 "under_young_wood_annual_bits":("<f4",1),"autumn_socket":("<f4",3)})
def nm(a,t,k):return S(a+O(t,k),64)
def contexts(a):
    found=set(); stack=[]
    for _,m in B(L(a,"Object","modifiers"),"ModifierData"):
        nm0=nm(m,"ModifierData","name");ty=I(m,"ModifierData","type")
        if ty!=57:
            stack.append([nm0,ty,None]);continue
        ptr=P("NodesModifierData",m,"node_group")
        q=U(ptr);stack.append([nm0,ty,g["targetid"](ptr)[2:]])
        for _,n in B(L(q,"bNodeTree","nodes"),"bNode"):
            if nm(n,"bNode","idname")!="GeometryNodeCollectionInfo":continue
            for _,s in B(L(n,"bNode","inputs"),"bNodeSocket"):
                if nm(s,"bNodeSocket","idname")!="NodeSocketCollection":continue
                z=U(P("bNodeSocket",s,"default_value"));coll=P("bNodeSocketValueCollection",z,"value")
                if coll:found.add(g["targetid"](coll)[2:])
    return found,stack
blocks=[]; offset=0; meta={}; storage={}; byte_columns={}
for role,(name,n,extra,banks) in spec.items():
    ptr,a=find(b"OB\0\0","Object","OB",name)
    assert ptr in owner_members and not P("Object",a,"parent") and not P("ID",a+O("Object","id"),"lib")
    assert all(struct.unpack_from("<3f",g["data"],a+O("Object",k))==v for k,v in
               (("loc",(0,0,0)),("dloc",(0,0,0)),("rot",(0,0,0)),("drot",(0,0,0)),("size",(1,1,1)),("dsize",(0,0,0))))
    m=U(P("Object",a,"data"));assert I(m,"Mesh","totvert")==n and not P("ID",m+O("Mesh","id"),"lib")
    deps,stack=contexts(a);assert deps==banks and deps<=MAT
    storage[role]={};fields={}
    for field in [name for name,_,_ in common]+list(extra):
        dt,d=datatype[field]
        a0,dom=g["raw_attribute"](m,field,n*d,dt)
        assert dom=="vdata" and np.isfinite(a0).all()
        a0=a0.reshape(n,d);b=a0.tobytes()
        fingerprint=(dt,n,d,sha(b))
        existing=byte_columns.get(fingerprint)
        if existing is not None:
            off,old=existing; assert old==b
        else:
            off=offset; byte_columns[fingerprint]=(off,b)
            blocks.append(b);offset+=len(b)
        fields[field]={"payload_offset_bytes":off,"bytes":len(b),"dtype":dt,"shape":[n,d],"sha256":fingerprint[-1]}
        storage[role][field]=a0
    sparse=storage[role]
    assert np.all(sparse["first_frame"]<=sparse["last_frame"])
    raw_indices=sparse["parent_index"][:,0];raw_points=sparse["position"]
    assert raw_indices.min()>=0 and raw_indices.max()<len(woody)
    meta[role]={"source_bank_object":name,"row_count":n,"raw_bounding_box":[raw_points.min(0).tolist(),raw_points.max(0).tolist()],
                "raw_parent_index_min_max":[int(raw_indices.min()),int(raw_indices.max())],
                "raw_parent_index_unique":int(np.unique(raw_indices).size),
                "source_modifier_stack_not_evaluated":stack,"source_collection_dependencies":sorted(deps),"fields":fields}
a,b=storage["buds"],storage["flowers"]
shared_fields=[n for n in sorted(a) if n in b and a[n].tobytes()==b[n].tobytes()]
aligned=(a["position"]==b["position"]).all(axis=1)&(a["parent_index"]==b["parent_index"]).all(axis=1)
same_sites=int(np.count_nonzero(aligned))
payload=b"".join(blocks)
header=canon({"format":"Yoshino original saved POINT bank columns v1","offset_basis":"after 8 byte LE header size and UTF-8 JSON header",
             "byte_identical_columns_may_share_offsets":True,"banks":meta,"wood_catalog_only_not_a_parent_index_join":{"commit":WOOD_COMMIT,"ply_sha256":WOOD_PLY,
             "same_source_master_sha256":MASTER,"wood_collection_membership_count":len(woody),
             "wood_catalog_members_order_sha256":sha(canon(woody))}})
raw=struct.pack("<Q",len(header))+header+payload
h,=struct.unpack_from("<Q",raw)
assert json.loads(raw[8:8+h])["banks"]==meta
for r in meta.values():
    for f in r["fields"].values():
        p=8+h+f["payload_offset_bytes"]
        assert sha(raw[p:p+f["bytes"]])==f["sha256"]
z=gzip.compress(raw,compresslevel=9,mtime=0)
assert gzip.decompress(z)==raw
fname="Yoshino-R11-saved-adult-station-columns.bin.gz"
rec={"scope":"Original stored station bank analysis; zero placed foliage or flower instances",
     "source_master_sha256":MASTER,"source_commit":baseline["master_commit"],
     "linked_wood_scaffold_commit":WOOD_COMMIT,"linked_wood_scaffold_ply_sha256":WOOD_PLY,
     "exact_bank_population_counts":{k:v["row_count"] for k,v in meta.items()},
     "bud_bloom_shared_raw_row_position_and_parent_scalar":same_sites,"bud_bloom_fully_bitmatched_field_names":shared_fields,
     "lossless_byte_unique_column_count":len(blocks),
     "artifact":{"name":fname,"gzip_sha256":sha(z),"gzip_bytes":len(z),"decoded_sha256":sha(raw),"decoded_bytes":len(raw)},
     "single_placement_blocker":"No authenticated native per-row occurrence selection and final world transform through original Geometry Nodes/lattice.",
     "limitations":"Coordinates are saved original input samples, not terminal positions or visibility. Parent indices are original numeric metadata, not verified wood actor bindings; raw first/last are not observed seasons."}
out=Path(sys.argv[3]);assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
for n,b0 in ((fname,z),("saved-adult-station-columns.receipt.json",canon(rec))):
    p=out/n
    with p.open("xb") as f:f.write(b0)
    assert p.read_bytes()==b0
