"""Actual exact locally stock-reopened R7 wood native Mesh custom layer
inventory from source DATA pointers. No Blender launch, native modification,
or private path disclosure. Preflight for a true additive topology branch.
"""
import sys,struct,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;Y=B/"paired-native-young-root-birth-physical-source-study";sys.path[:0]=[str(B/"paired-fine-root-garden-r3-source-study")]
from selective_native_key_read import Source,parse_sdna
def actual_layers(k):
 q=json.loads((B/"paired-native-r7-broad-root-foot-matched-optical-source"/k/"Actual-R7-Native-Local-Neutral-Proof.json").read_bytes())["actual_master"];b="autumn-gold-ginkgo-v52r7f-broad-root-foot"if k=="ginkgo"else"american-sweetgum-v41r7f-broad-root-foot";stem="Autumn-Gold-Ginkgo-Broad-Rooted-Foot-v5.2r7f"if k=="ginkgo"else"American-Sweetgum-Broad-Rooted-Foot-v4.1r7f";master=B/(b+"-native-author-first")/(stem+".blend");s=Source(master.read_bytes(),q);off=12;blocks=[];ptrs={};dna=None
 while off<s.raw[-1]:
  c,n,ptr,sd,num=struct.unpack("<4sIQII",s.take(off,24));off+=24;assert n<225_000_000 and off+n<=s.raw[-1]
  z=(c,n,ptr,sd,num,off);blocks.append(z)
  if ptr:ptrs.setdefault(ptr,[]).append(z)
  if c==b"DNA1":dna=parse_sdna(s.take(off,n))
  off+=n
  if c==b"ENDB":break
 assert dna is not None and off==s.raw[-1]
 by={d[0]:d for d in dna}
 def field(n,key):
  return next(d for d in by[n][2]if d[1]==key)
 def flds(n):return [(x[0],x[1],x[2],x[3])for x in by[n][2]]
 # Actual stock SDNA field names; do not guess pointer offsets.
 verts=field("Mesh","totvert");found=[]
 for c,n,ptr,sd,num,o in blocks:
  if sd>=len(dna)or dna[sd][0]!="Mesh":continue
  m=s.take(o,n)
  if struct.unpack_from("<i",m,verts[2])[0]==q["vertices"]:found.append(m)
 assert len(found)==1;mesh=found[0]
 ident=field("Mesh","id");idname=field("ID","name[66]");name=mesh[ident[2]+idname[2]:ident[2]+idname[2]+66].split(b"\0",1)[0].decode("utf-8")
 layers={};arrays={};typ=field("CustomDataLayer","type");ln=field("CustomDataLayer","name[68]");dp=field("CustomDataLayer","*data");lay=field("CustomData","*layers");num=field("CustomData","totlayer");sizes=by["CustomDataLayer"][1]
 for domain,custom,countname in (("POINT","vdata","totvert"),("EDGE","edata","totedge"),("FACE","pdata","totpoly"),("CORNER","ldata","totloop")):
  fd=field("Mesh",custom);datum=mesh[fd[2]:fd[2]+fd[3]];p0=struct.unpack_from("<Q",datum,lay[2])[0];n0=struct.unpack_from("<i",datum,num[2])[0];count=struct.unpack_from("<i",mesh,field("Mesh",countname)[2])[0];assert n0<=64
  L=[];arrays[domain]={}
  if n0:
   z=[x for x in ptrs.get(p0,[])if x[1]==n0*sizes and dna[x[3]][0]=="CustomDataLayer"];assert len(z)==1,(domain,z);d=s.take(z[0][5],z[0][1])
   for i in range(n0):
    at=i*sizes;kind=struct.unpack_from("<i",d,at+typ[2])[0];nm=d[at+ln[2]:at+ln[2]+ln[3]].split(b"\0",1)[0].decode("utf-8");pp=struct.unpack_from("<Q",d,at+dp[2])[0];payload=[x for x in ptrs.get(pp,[])if x[1]>0];h=[]
    for z0 in payload:
     v=s.take(z0[5],z0[1]);h.append({"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest()})
    L.append({"name":nm,"actual_custom_native_type":kind,"exact_payloads":h});assert len(payload)==1;arrays[domain][nm]=(kind,count,s.take(payload[0][5],payload[0][1]))
  layers[domain]={"actual_domain_count":count,"actual_native_layers":L}
 d={"schema":"anuxeve.rare-tree.actual-R7-native-wood-custom-layer-inventory.v1","species":k,"actual_native_master_sha256":q["encoded_sha"],"actual_native_stock_readback_sha256":q["readback_sha"],"actual_original_native_wood_mesh_id":name,"actual_native_on_disk_layers":layers,"scope":"Actual exact existing native wood mesh custom layers, source DATA identities and domains. No native launch."}
 return d,arrays
def run(k):
 d,arrays=actual_layers(k);f=P/f"{k}-Actual-R7-Native-Original-Wood-Mesh-Layer-Inventory-v3.json"
 with f.open("x")as x:json.dump(d,x,sort_keys=True,indent=2);x.write("\n")
 print(k,d["actual_original_native_wood_mesh_id"],[(z,[(x["name"],x["actual_custom_native_type"])for x in v["actual_native_layers"]])for z,v in d["actual_native_on_disk_layers"].items()],hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
if __name__=="__main__":run(sys.argv[1])
