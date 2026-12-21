"""Export original bark assignment and stored field arrays beside, not into, the original wood PLY.

python extract_adult_bark_assignments.py EXACT.blend audit_first_leader.py PUBLISHED_WOOD_DIR EMPTY_DIR
Dependencies: Python 3.11+, NumPy, zstandard. No Blender, network, shader execution or master edits.
"""
import contextlib,gzip,hashlib,io,json,struct,sys
from collections import Counter
from pathlib import Path
import numpy as np
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
HELPER="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
WOOD="46bd11f602bcb2717f8701a71c013f18f5c17d5c"
PINS={
 "Yoshino-R11-wood-scaffold-saved-endpoints.ply.gz":("7f3a909530c2396caabe59625ead38d14ae0d7520f9a2b48c5ac5c63a40c685a","45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4"),
 "wood-scaffold-saved-endpoints.receipt.json.gz":("bb0a8abed76b8ebe3a708365b92dbf049243e53a2d6d73ccb877363a7b7485d1","dd34181bc60eb8f4b68cec39bbd74205138e844b8419e0fd6c7bcc4d9e13152f")}
MATERIALS=["Stem | scars of the first shoots","Cherry warm gray bark","Fine reddish cherry branchlet"]
FIELDS={"yd_cork_chart":("vdata",3,48),"yd_cork_tissue":("vdata",3,48),"yd_union_reference":("vdata",3,48),"rest_bole":("vdata",3,48),"Yoshino bark arc-length":("ldata",2,49)}
def sha(b):return hashlib.sha256(b).hexdigest()
def j(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
if len(sys.argv)!=5 or sys.flags.optimize:raise SystemExit(__doc__)
root,out=map(Path,sys.argv[3:]);assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
values=[]
for name,(compressed,decoded) in PINS.items():
 b=(root/name).read_bytes();assert sha(b)==compressed
 raw=gzip.decompress(b);assert sha(raw)==decoded;values.append(raw)
ply,raw=values
catalog=json.loads(raw)
assert catalog["source_master_sha256"]==MASTER and catalog["admitted_actors"]==1503
parts=catalog["source_parts_in_face_part_index_order"]
source=Path(sys.argv[2]).read_bytes();assert sha(source)==HELPER
g={}
with contextlib.redirect_stdout(io.StringIO()) as receipt:exec(compile(source,"<exact original wood source helper>","exec"),g)
assert json.loads(receipt.getvalue())["master_sha256"]==MASTER
P,U,L,B,O,I,S=(g[k] for k in ("p","ub","lb","nodes","offset","intr","lit"))
data,D,ptrs=g["data"],g["D"],g["ptrs"]
coll,=[b[-1] for b in g["blocks"] if b[0]==b"GR\0\0" and g["name"]("Collection",b[-1])=="GR01 Woody organs"]
ids=[P("CollectionObject",q,"ob") for _,q in B(L(coll,"Collection","gobject"),"CollectionObject")]
assert [g["targetid"](a)[2:] for a in ids]==[r["source_object"] for r in parts]
assert len(ids)==len(set(ids))==1503

def layers(m,domain):
 c=m+O("Mesh",domain); b=U(P("CustomData",c,"layers")); out={}
 for n in range(I(c,"CustomData","totlayer")):
  a=b+n*D["CustomDataLayer"][0]; name=S(a+O("CustomDataLayer","name"),68)
  if name:
   assert name not in out
   out[name]=I(a,"CustomDataLayer","type"),P("CustomDataLayer",a,"data")
 return out

def node_graph(mat):
 mt,=[b[-1] for b in g["blocks"] if b[0]==b"MA\0\0" and g["name"]("Material",b[-1])=="MA"+mat]
 seen=set(); paths=[]
 def walk(p,prefix):
  if p in seen:return
  seen.add(p);a=U(p); nm=g["name"]("bNodeTree",a)[2:];loc=prefix+[nm]
  attrs=[];lenticels=[]
  for _,n in B(L(a,"bNodeTree","nodes"),"bNode"):
   typ=S(n+O("bNode","idname"),64); label=S(n+O("bNode","label"),64)
   if typ=="ShaderNodeGroup":walk(P("bNode",n,"id"),loc)
   if typ=="ShaderNodeAttribute":
    st=U(P("bNode",n,"storage"))
    assert I(st,"NodeShaderAttribute","type")==0
    attrs.append(S(st+O("NodeShaderAttribute","name"),68))
   if "lenticel" in label.lower():lenticels.append([typ,label])
  if attrs or lenticels:paths.append({"node_tree_path":loc,"geometry_attribute_names":attrs,"authored_lenticel_node_types_and_labels":lenticels})
 walk(P("Material",mt,"nodetree"),[])
 cork,=[x for x in paths if x["node_tree_path"][-1]=="Yoshino | cork lines"]
 assert set(cork["geometry_attribute_names"])=={"yd_cork_chart","yd_cork_tissue"}
 assert ["ShaderNodeTexVoronoi","Uneven lenticels in the existing skin"] in cork["authored_lenticel_node_types_and_labels"]
 return paths

nv,nf=116419,108157
vstart=ply.index(b"end_header\n")+11
pos=vstart+12*nv; used=0; faces_used=0
extras=bytearray(); rows=[]; counts=Counter();sizes=Counter(); stored_index_objects=[]
for idx,(adr,r) in enumerate(zip(ids,parts)):
 o=U(adr); m=U(P("Object",o,"data"))
 v,f,nc=(I(m,"Mesh",k) for k in ("totvert","totpoly","totloop"))
 assert (v,f,used)==(r["vertex_count"],r["polygon_count"],r["vertex_start_zero_based"])
 k=U(P("Mesh",m,"key")); _,last=list(B(L(k,"Key","block"),"KeyBlock"))[-1]
 assert I(last,"KeyBlock","totelem")==v and S(last+O("KeyBlock","name"),64)==r["last_saved_key"]
 endblock=ptrs[P("KeyBlock",last,"data")]; xyz=data[endblock[-1]:endblock[-1]+endblock[1]]
 assert len(xyz)==v*12 and xyz==ply[vstart+12*used:vstart+12*(used+v)] and sha(xyz)==r["last_saved_key_xyz_sha256"]
 corner,domain=g["raw_attribute"](m,".corner_vert",nc,"<i4");assert domain=="ldata"
 p=ptrs[P("Mesh",m,"poly_offset_indices")]; assert p[1]==4*(f+1)
 off=np.frombuffer(data,dtype="<i4",count=f+1,offset=p[-1]);assert off[0]==0 and off[-1]==nc
 for a,b in zip(off[:-1],off[1:]):
  n=ply[pos];assert n==b-a
  payload=struct.unpack_from("<"+"i"*n+"H",ply,pos+1)
  assert payload[-1]==idx and payload[:-1]==tuple(int(x)+used for x in corner[a:b])
  pos+=1+4*n+2
 assert I(m,"Mesh","totcol","h")==I(o,"Object","totcol")==1
 matbits=U(P("Object",o,"matbits"));assert matbits is not None and data[matbits]==0
 ptr,=struct.unpack_from("<Q",data,U(P("Mesh",m,"mat")))
 color=g["targetid"](ptr)[2:];assert color in MATERIALS
 counts[color]+=1
 ll={z:layers(m,z) for z in ("vdata","ldata","pdata")}
 fi="implicit slot 0"
 if "material_index" in ll["pdata"]:
  vals,dom=g["raw_attribute"](m,"material_index",f,"<i4")
  assert dom=="pdata" and np.all(vals==0)
  fi="explicit slot 0";stored_index_objects.append(idx)
 row={"source_part":idx,"source_object":r["source_object"],"material_name_index":MATERIALS.index(color),
      "material_slot":0,"face_index_storage":fi,"vertex_start":used,"vertex_count":v,"face_start":faces_used,"face_count":f,"fields":{}}
 for field,(dom,components,typ) in FIELDS.items():
  if field not in ll[dom]:continue
  assert ll[dom][field][0]==typ
  a,k0=g["raw_attribute"](m,field,components*(v if dom=="vdata" else nc),"<f4")
  assert k0==dom and np.isfinite(a).all()
  b=a.tobytes(); sizes[field]+=1
  row["fields"][field]={"payload_byte_offset":len(extras),"scalar_count":len(a),"sha256":sha(b)}
  extras.extend(b)
 rows.append(row); used+=v; faces_used+=f
assert (used,faces_used,pos)==(nv,nf,len(ply))
assert list(counts[k] for k in MATERIALS)==[1,214,1288]
assert sizes==Counter({"yd_cork_chart":1503,"yd_cork_tissue":1503,"yd_union_reference":9,"rest_bole":1,"Yoshino bark arc-length":10})
assert stored_index_objects==[0]
header={"schema":"yoshino.r11.edited-endpoint-bark-input-sidecar.v1","source_master_sha256":MASTER,"wood_scaffold_commit":WOOD,"material_names_in_index_order":MATERIALS,
        "field_types":{k:{"domain":"POINT" if v[0]=="vdata" else "CORNER","components":v[1],"scalar":"float32 little endian"} for k,v in FIELDS.items()},
        "per_original_source_part":rows}
hb=j(header); joined=struct.pack("<Q",len(hb))+hb+extras
zipdata=gzip.compress(joined,compresslevel=9,mtime=0)
name="original-adult-bark-assignments.ydfields.gz"
r={"artifact":name,"compressed_bytes":len(zipdata),"compressed_sha256":sha(zipdata),"decoded_bytes":len(joined),"decoded_sha256":sha(joined),
   "stored_original_float_byte_order":"little endian","source_master_sha256":MASTER,"source_wood_scaffold_commit":WOOD,
   "source_wood_ply_sha256":list(PINS.values())[0][1],"exact_original_endpoint_xyz_and_face_order_join":True,
   "object_counts_by_original_slot":dict(counts),"field_object_counts":dict(sizes),
   "original_material_group_walks":{m:node_graph(m) for m in MATERIALS},
   "held":"yd_union_wood_blend is read in native material groups but is not a stored source mesh field. No material cloning, evaluated shader closure, color, texture, or visible lenticels are produced."}
for relative,b in ((name,zipdata),("original-adult-bark-assignments.receipt.json",j(r))):
 with (out/relative).open("xb") as f:f.write(b)
