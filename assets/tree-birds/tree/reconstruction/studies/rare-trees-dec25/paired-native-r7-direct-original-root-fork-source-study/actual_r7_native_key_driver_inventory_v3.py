"""Physical root topology native author prerequisites from exact prior
native SDNA: verify original wood data has no hidden mesh custom ID props,
vertex groups or complex shape driver modifiers/action/NLA. No native launch."""
import sys,json,struct,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-fine-root-garden-r3-source-study"))
from selective_native_key_read import Source,parse_sdna
def run(k):
 q=json.loads((B/"paired-native-r7-broad-root-foot-matched-optical-source"/k/"Actual-R7-Native-Local-Neutral-Proof.json").read_bytes())["actual_master"];b="autumn-gold-ginkgo-v52r7f-broad-root-foot"if k=="ginkgo"else"american-sweetgum-v41r7f-broad-root-foot";stem="Autumn-Gold-Ginkgo-Broad-Rooted-Foot-v5.2r7f"if k=="ginkgo"else"American-Sweetgum-Broad-Rooted-Foot-v4.1r7f";master=B/(b+"-native-author-first")/(stem+".blend");s=Source(master.read_bytes(),q);off=12;ptrs={};blocks=[];dna=None
 while off<s.raw[-1]:
  c,n,ptr,sd,cnt=struct.unpack("<4sIQII",s.take(off,24));off+=24;assert n<225_000_000 and off+n<=s.raw[-1];z=(c,n,ptr,sd,cnt,off);blocks.append(z)
  if ptr:ptrs.setdefault(ptr,[]).append(z)
  if c==b"DNA1":dna=parse_sdna(s.take(off,n))
  off+=n
  if c==b"ENDB":break
 assert dna is not None and off==s.raw[-1];by={d[0]:d for d in dna}
 def field(n,key):return next(x for x in by[n][2]if x[1]==key)
 def ptr(n,fieldname,buf):return struct.unpack_from("<Q",buf,field(n,fieldname)[2])[0]
 def integer(n,fieldname,buf):return struct.unpack_from("<i",buf,field(n,fieldname)[2])[0]
 def embedded(n,fieldname,buf):
  x=field(n,fieldname);return buf[x[2]:x[2]+x[3]]
 def record(address,n):
  z=[q for q in ptrs[address]if q[3]<len(dna)and dna[q[3]][0]==n];assert len(z)==1 and z[0][4]==1;return s.take(z[0][5],z[0][1])
 def linked(bf):
  return ptr("ListBase","*first",bf),ptr("ListBase","*last",bf)
 meshes=[]
 for c,n,p,sd,cnt,addr in blocks:
  if sd<len(dna)and dna[sd][0]=="Mesh":
   raw=s.take(addr,n)
   if integer("Mesh","totvert",raw)==q["vertices"]:meshes.append(raw)
 assert len(meshes)==1;mesh=meshes[0];key=record(ptr("Mesh","*key",mesh),"Key");mid=embedded("Mesh","id",mesh);props=ptr("ID","*properties",mid);groups=linked(embedded("Mesh","vertex_group_names",mesh));adt=record(ptr("Key","*adt",key),"AnimData");action=ptr("AnimData","*action",adt);nla=linked(embedded("AnimData","nla_tracks",adt));first,last=linked(embedded("AnimData","drivers",adt));rows=[];seen=set();prev=0
 while first:
  assert first not in seen and len(seen)<20;seen.add(first);fc=record(first,"FCurve");mod=linked(embedded("FCurve","modifiers",fc));dr=ptr("FCurve","*driver",fc);assert dr
  rna=ptr("FCurve","*rna_path",fc);s0=[z for z in ptrs[rna]if z[1]>0];assert len(s0)==1;path=s.take(s0[0][5],s0[0][1]).split(b"\0",1)[0].decode()
  mods=[];mf,ml=mod;mprev=0;mseen=set()
  while mf:
   assert mf not in mseen and len(mseen)<4;mseen.add(mf);fm=record(mf,"FModifier");kind=struct.unpack_from("<h",fm,field("FModifier","type")[2])[0];flag=struct.unpack_from("<h",fm,field("FModifier","flag")[2])[0];g0=record(ptr("FModifier","*data",fm),"FMod_Generator");n0=integer("FMod_Generator","arraysize",g0);ptr0=ptr("FMod_Generator","*coefficients",g0);raw=[z for z in ptrs[ptr0]if z[1]==n0*4];assert len(raw)==1
   co=struct.unpack("<"+"f"*n0,s.take(raw[0][5],raw[0][1]));vals={n:struct.unpack_from("<f",fm,field("FModifier",n)[2])[0]for n in ("influence","sfra","efra","blendin","blendout")}
   mods.append({"actual_native_modifier_type":kind,"actual_native_modifier_flags":flag,"actual_native_generator_mode":integer("FMod_Generator","mode",g0),"actual_native_generator_flags":integer("FMod_Generator","flag",g0),"actual_native_generator_poly_order":integer("FMod_Generator","poly_order",g0),"actual_native_generator_coefficients":list(co),**vals});mprev=mf;mf=ptr("FModifier","*next",fm)
  assert mprev==ml
  rows.append({"original_shape_key_driver_path":path,"original_curve_array_index":integer("FCurve","array_index",fc),"original_curve_points":integer("FCurve","totvert",fc),"actual_original_native_driver_modifiers":mods})
  prev=first;first=ptr("FCurve","*next",fc)
 assert prev==last and len(rows)==19
 z={"schema":"anuxeve.rare-tree.actual-R7-native-root-topology-author-driver-prerequisites.v1","species":k,"actual_R7_native_master_sha256":q["encoded_sha"],"actual_R7_native_stock_sha256":q["readback_sha"],"actual_original_mesh_custom_id_props_empty":props==0,"actual_original_mesh_vertex_groups_empty":groups==(0,0),"actual_original_shape_key_action_empty":action==0,"actual_original_shape_key_NLA_empty":nla==(0,0),"actual_original_shape_key_drivers":rows}
 assert z["actual_original_mesh_custom_id_props_empty"]and z["actual_original_mesh_vertex_groups_empty"]and z["actual_original_shape_key_action_empty"]and z["actual_original_shape_key_NLA_empty"]and all(x["original_curve_array_index"]==x["original_curve_points"]==0 and len(x["actual_original_native_driver_modifiers"])==1 for x in rows)
 f=P/f"{k}-Actual-R7-Original-Key-Driver-Topology-Prerequisites-v3.json"
 with f.open("x")as x:json.dump(z,x,sort_keys=True,indent=2);x.write("\n")
 print(k,hashlib.sha256(f.read_bytes()).hexdigest(),"actual original drivers",len(rows),flush=True)
if __name__=="__main__":run(sys.argv[1])
