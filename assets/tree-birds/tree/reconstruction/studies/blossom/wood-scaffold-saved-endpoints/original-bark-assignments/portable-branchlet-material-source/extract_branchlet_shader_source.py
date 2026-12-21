"""Extract portable authored source descriptors from pinned original R11 branchlet shading, without Blender."""
import contextlib,gzip,hashlib,io,json,re,struct,sys
from pathlib import Path
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
HELPER="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MAT="Fine reddish cherry branchlet"
CORK="Yoshino | cork lines"
ACTION="Yoshino | cork linesAction"
GRAPH=("80c739a8e586cc37dcd55ea96f90904011b245909182c5a7978bc5cca364bcec","54561e84b12c428f1d9d7da1e01df12a35911871a609e400db7b2b64428adedc")
KEYS="d167c6c9d31e297374e7ad3ab10e5fbe9efd11dc0860926cb8264ac73ea5399f"
def sha(b):return hashlib.sha256(b).hexdigest()
def j(x):return (json.dumps(x,sort_keys=True,allow_nan=False,ensure_ascii=False,indent=2)+"\n").encode()
if len(sys.argv)!=4 or sys.flags.optimize:raise SystemExit("Usage: python extract_branchlet_shader_source.py EXACT.blend audit_first_leader.py EMPTY_DIR")
out=Path(sys.argv[3]); assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
src=Path(sys.argv[2]).read_bytes();assert sha(src)==HELPER
g={}
with contextlib.redirect_stdout(io.StringIO()) as f:exec(compile(src,"<pinned raw R11 reader>","exec"),g)
assert json.loads(f.getvalue())["master_sha256"]==MASTER
P,U,L,B,O,I,S=(g[k] for k in ("p","ub","lb","nodes","offset","intr","lit"))
data,D,ptrs=g["data"],g["D"],g["ptrs"]; structs=list(D)
fmt={"char":"b","uchar":"B","int8_t":"b","uint8_t":"B","short":"h","ushort":"H","int":"i","uint":"I","float":"f","double":"d","bool":"B","int32_t":"i","uint32_t":"I","int64_t":"q","uint64_t":"Q"}
omitted=[]
def field(t,a,name):
 off,kind,raw,ptr,width=D[t][1][name]
 if ptr:
  assert not P(t,a,name),(t,name)
  return None
 start=a+off
 if kind in fmt:
  ff=fmt[kind]; n=width//struct.calcsize("<"+ff)
  b=data[start:start+width]; values=struct.unpack("<"+ff*n,b)
  if kind in ("float","double"):
   # Exact bytes accompany decoded JSON numbers. Nonfinite values, if any,
   # remain exact bytes rather than generating nonportable JSON.
   clean=[x if abs(x)<float("inf") else None for x in values]
   return {"value":clean[0] if n==1 else clean,"little_endian_hex":b.hex()}
  return values[0] if n==1 else values
 if kind in D:
  step=D[kind][0];assert width%step==0
  v=[fields(kind,start+i) for i in range(0,width,step)]
  return v[0] if len(v)==1 else v
 raise ValueError((t,name,kind))
def fields(t,a):
 assert D[t][0]==D[t][2]
 out={}
 for k,(_,kind,_,ptr,w) in D[t][1].items():
  if k.startswith("_pad"):continue
  if k=="name" and kind=="char" and not ptr:out[k]=S(a+O(t,k),w)
  else:out[k]=field(t,a,k)
 return out
def typed(addr):
 if not addr:return None
 b=ptrs[addr]; t=structs[b[3]]
 assert b[4]==1 and b[1]==D[t][0],(t,b[:2])
 return {"dna_type":t,"saved_fields":fields(t,b[-1])}
def subset(t,a,ks):return {k:field(t,a,k) for k in ks if k in D[t][1]}
def txt(t,a,k):
 x=P(t,a,k)
 return S(U(x),ptrs[x][1]) if x else None
def strfield(t,a,k):return S(a+O(t,k),D[t][1][k][4])
def one(code,typ,name):return next(b for b in g["blocks"] if b[0]==code and g["name"](typ,b[-1])[2:]==name)
def socket(s):
 t="bNodeSocket"
 z=P(t,s,"default_value")
 return {**{k:strfield(t,s,k) for k in ("identifier","name","idname")},
         **subset(t,s,("type","flag","display_shape","attribute_domain","limit","default_input")),
         "default":typed(z)}
def interface(a):
 t="bNodeTreeInterfacePanel"
 root=a+O("bNodeTree","tree_interface")+O("bNodeTreeInterface","root_panel")
 children=[]
 n=I(root,t,"items_num")
 if n:
  p=P(t,root,"items_array"); p0=ptrs[p]; assert p0[1]==8*n
  for v in struct.unpack_from("<"+"Q"*n,data,p0[-1]):
   y=U(v);k=structs[ptrs[v][3]]
   assert k=="bNodeTreeInterfaceSocket" and not P(k,y,"properties")
   sd=P(k,y,"socket_data")
   d={key:txt(k,y,key) for key in ("name","description","socket_type","default_attribute_name","identifier")}
   d.update(subset(k,y,("flag","attribute_domain","default_input")));d["data"]=typed(sd);children.append(d)
 return children
def tree(addr,count,pin):
 a=U(addr);t="bNode"
 assert not P("ID",a+O("bNodeTree","id"),"lib")
 nodes=dict(B(L(a,"bNodeTree","nodes"),t))
 names={p:(strfield(t,n,"name"),strfield(t,n,"idname")) for p,n in nodes.items()}
 links=[]; shape=[]
 for _,v in B(L(a,"bNodeTree","links"),"bNodeLink"):
  tt="bNodeLink";f,o=P(tt,v,"fromnode"),P(tt,v,"tonode")
  fs,os=U(P(tt,v,"fromsock")),U(P(tt,v,"tosock"))
  lr=[names[f][0],strfield("bNodeSocket",fs,"identifier"),names[o][0],strfield("bNodeSocket",os,"identifier")]
  shape.append(lr);links.append({"link":lr,**subset(tt,v,("flag","multi_input_sort_id"))})
 assert (len(nodes),len(links))==count
 assert sha(json.dumps([sorted(names.values()),sorted(shape)],separators=(",",":"),ensure_ascii=False).encode())==pin
 ret=[]; deps=[]
 for p,n in nodes.items():
  nm,typ=names[p];z=P(t,n,"id")
  if z:
   assert typ=="ShaderNodeGroup" and g["targetid"](z)=="NT"+CORK
   deps.append(z)
  ret.append({"name":nm,"type":typ,"label":strfield(t,n,"label"),
              "linked_id":g["targetid"](z)[2:] if z else None,
              **subset(t,n,("flag","custom1","custom2","custom3","custom4")),
              "parent_node":names[P(t,n,"parent")][0] if P(t,n,"parent") else None,
              "storage":typed(P(t,n,"storage")),
              "inputs":[socket(v) for _,v in B(L(n,t,"inputs"),"bNodeSocket")],
              "outputs":[socket(v) for _,v in B(L(n,t,"outputs"),"bNodeSocket")]})
 return {"nodes":ret,"links":links,"group_interface_in_saved_order":interface(a),"structure_sha256":pin},deps
m=one(b"MA\0\0","Material",MAT)
assert not P("ID",m[-1]+O("Material","id"),"lib") and not P("Material",m[-1],"adt")
root=P("Material",m[-1],"nodetree")
assert not P("bNodeTree",U(root),"adt")
a,(cork,)=tree(root,(35,43),GRAPH[0])
b,empty=tree(cork,(86,120),GRAPH[1]);assert not empty
ad=U(P("bNodeTree",U(cork),"adt"));act=U(P("AnimData",ad,"action"))
assert not L(ad,"AnimData","drivers") and not L(ad,"AnimData","nla_tracks")
assert g["name"]("bAction",act)[2:]==ACTION and not I(act,"bAction","layer_array_num")
(_,f),=B(L(act,"bAction","curves"),"FCurve")
assert not L(f,"FCurve","modifiers") and not P("FCurve",f,"fpt") and not P("FCurve",f,"driver")
path=txt("FCurve",f,"rna_path");assert path=='nodes["Value"].outputs[0].default_value'
n=I(f,"FCurve","totvert");assert n==30
p=U(P("FCurve",f,"bezt")); w=D["BezTriple"][0]
ks=[fields("BezTriple",p+i*w) for i in range(n)]
coords=[k["vec"]["value"] for k in ks]
assert sha(b"".join(struct.pack("<6f",*(x[i] for i in (0,1,3,4,6,7))) for x in coords))==KEYS
scene=one(b"SC\0\0","Scene","Fork / Portrait"); r=scene[-1]+O("Scene","r")
clock=subset("RenderData",r,("sfra","efra","frs_sec","frs_sec_base"))
assert (clock["sfra"],clock["efra"],clock["frs_sec"],clock["frs_sec_base"]["value"])==(1,1702,24,1.0)
payload={"schema":"Yoshino R11 saved branchlet material descriptor v1","source_master_sha256":MASTER,
 "original_material":MAT,"original_source_part":2,"original_cage_owner":"B01.1","original_cage_key":"Station 133",
 "material_stored_settings":subset("Material",m[-1],("use_nodes","blend_method","surface_render_method","displacement_method","blend_flag","alpha_threshold","diffuse_color","roughness","metallic","specular_intensity")),
 "clock":{"source_scene":"Fork / Portrait","saved_fields":clock},
 "material_root_graph":a,"original_cork_group_graph":b,
 "cork_action":{"name":ACTION,"rna_path":path,"fcurve_settings":subset("FCurve",f,("array_index","extend","flag","color_mode","auto_smoothing")),
  "key_and_handle_xy_sha256":KEYS,"bezier_triple_control_records":ks},
 "scope":"Exact stored descriptors only, interpreted against Blender 4.3.2 SDNA. No native shader construction, geometry, sequenced frame evaluation, or visual parity. Opaque runtime state is not represented."}
decoded=j(payload); gz=gzip.compress(decoded,compresslevel=9,mtime=0)
r={"archive":"original-branchlet-material-action.json.gz","archive_bytes":len(gz),"archive_sha256":sha(gz),"decoded_bytes":len(decoded),"decoded_sha256":sha(decoded),
   "original_master_sha256":MASTER,"geometry_included":False,"crucial_hold":"Not a proven cross-runtime material transplant: no stock RNA reconstruction/default parity or evaluated procedural output has been verified.",
   "graph_sizes":[[35,43],[86,120]],"key_count":30,"reference_clock":[1,1702,24,1]}
for n,p in ((r["archive"],gz),("original-branchlet-material-action.receipt.json",j(r))):
 with (out/n).open("xb") as f:f.write(p)
