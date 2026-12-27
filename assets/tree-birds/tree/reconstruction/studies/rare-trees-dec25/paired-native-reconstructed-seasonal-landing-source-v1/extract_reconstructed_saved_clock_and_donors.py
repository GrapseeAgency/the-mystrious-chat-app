#!/usr/bin/env python3
"""Pure exact SDNA read of an actual saved reconstructed native master.
Direct scene→AnimData→Action→FCurve→BezTriple pointer chain, and actual
source Mesh→CustomData→typed data blocks. No Blender launch, no
executable old binary modification, no claimed arbitrary-time native
evaluation. Binds actual immutable native output and source donor IDs."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;PARSER=HERE.parent/"paired-fine-root-garden-r3-source-study"
MASTER_NAME={"sweetgum":"American-Sweetgum-Rooted-Reconstruction-v1.blend","ginkgo":"Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend"}
SCENE={"sweetgum":"American Sweetgum | Rooted Reconstruction V1","ginkgo":"Autumn Gold Ginkgo | Rooted Reconstruction V3"}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def arrsha(a):return digest(np.ascontiguousarray(a).tobytes())
def txt(b):return b.split(b"\0",1)[0].decode("utf-8")
class Native:
 def __init__(self,path,h):
  need(sha(PARSER/"selective_native_key_read.py")=="11017a9450be15b371818012f246b71938b958c87c4463b73dc2307fa006401c","exact prior published pure source reader")
  sys.path.insert(0,str(PARSER))
  from selective_native_key_read import Source,parse_sdna
  need(path.is_file() and not path.is_symlink() and sha(path)==h,"actual exact immutable local native master")
  b=path.read_bytes();n,d,m=struct.unpack_from("<IBI",b,len(b)-9);table=len(b)-17-8*n
  need(d==0 and m==0x8f92eab1 and 1<=n<=1000,"bounded actual seek table")
  rows=[struct.unpack_from("<II",b,table+8+8*i)for i in range(n)];self.s=Source(b,{"encoded_bytes":len(b),"encoded_sha":h,"frames":n,"decoded_bytes":sum(y for x,y in rows)})
  self.name=path.name;self.sha=h;self.blocks=[];self.index={};self.dna=None
  s=self.s;need(s.take(0,12)==b"BLENDER-v403","actual source Blender 4.3 little-endian 64bit")
  off=12
  while off<s.raw[-1]:
   c,n,ptr,sd,it=struct.unpack("<4sIQII",s.take(off,24));off+=24;q=(c,n,ptr,sd,it,off)
   need(0<=n<225_000_000 and off+n<=s.raw[-1],"actual native block bounds")
   self.blocks.append(q)
   if ptr:self.index.setdefault(ptr,[]).append(q)
   if c==b"DNA1":
    need(self.dna is None,"one actual SDNA");self.dna=parse_sdna(s.take(off,n))
   off+=n
   if c==b"ENDB":break
  need(off==s.raw[-1] and self.blocks[-1][0]==b"ENDB" and self.dna,"actual complete block-header traversal")
  self.types={q[0]:q for q in self.dna}
 def fields(self,t):
  return {q[1]:(q[2],q[3],q[0])for q in self.types[t][2]}
 def u64(self,b,t,n,base=0):return struct.unpack_from("<Q",b,base+self.fields(t)[n][0])[0]
 def i32(self,b,t,n,base=0):return struct.unpack_from("<i",b,base+self.fields(t)[n][0])[0]
 def payload(self,p,t=None,count=None,size=None):
  rows=self.index.get(p,[])
  if t is not None:rows=[q for q in rows if q[3]<len(self.dna) and self.dna[q[3]][0]==t]
  if count is not None:rows=[q for q in rows if q[4]==count]
  if size is not None:rows=[q for q in rows if q[1]==size]
  need(rows,"actual addressed native data block")
  data=[self.s.take(q[5],q[1])for q in rows]
  need(all(x==data[0]for x in data),"one exact addressed native payload")
  return data[0]
 def id_blocks(self,code,t):
  for q in self.blocks:
   if q[0][:2]==code:
    need(self.dna[q[3]][0]==t and q[4]==1,"actual typed native ID")
    r=self.s.take(q[5],q[1]);n=txt(r[40:106])
    yield q[2],n,r
 def clock(self,kind,expected):
  scene=[(p,n,r)for p,n,r in self.id_blocks(b"SC","Scene")if n=="SC"+SCENE[kind]];need(len(scene)==1,"one exact reconstructed native scene")
  sp,sn,sr=scene[0];adt=self.u64(sr,"Scene","*adt");a=self.payload(adt,"AnimData",1,self.types["AnimData"][1]);ap=self.u64(a,"AnimData","*action")
  act=self.payload(ap,"bAction",1,self.types["bAction"][1]);curves=self.fields("bAction")["curves"][0];ptr,last=struct.unpack_from("<QQ",act,curves)
  need(ptr and last,"actual scene Action direct legacy stored FCurve list");out={};seen=[];prev=0
  while ptr:
   need(ptr not in seen and len(seen)<8,"direct scene action FCurve linked list");seen.append(ptr)
   r=self.payload(ptr,"FCurve",1,self.types["FCurve"][1]);need(self.u64(r,"FCurve","*prev")==prev and self.u64(r,"FCurve","*driver")==0,"actual ordinary scene FCurve, not a driver")
   rp=self.u64(r,"FCurve","*rna_path");n=txt(self.payload(rp))
   need(n in expected and n not in out,"only exact two original scene clock paths")
   cnt=self.i32(r,"FCurve","totvert");bp=self.u64(r,"FCurve","*bezt");sz=self.types["BezTriple"][1]
   need(cnt==len(expected[n]) and self.u64(r,"FCurve","*fpt")==0,"actual original authored Bezier row count")
   z=self.payload(bp,"BezTriple",cnt,cnt*sz);f=self.fields("BezTriple");rows=[]
   for i in range(cnt):
    q=np.asarray(struct.unpack_from("<9f",z,i*sz+f["vec[3][3]"][0]),np.float32).reshape(3,3)
    ipo=z[i*sz+f["ipo"][0]]
    need(ipo==2 and np.array_equal(q[1,:2],np.asarray(expected[n][i],np.float32)),"actual authored native clock centers and Bezier interpolation")
    rows.append({"actual_native_bezier_vec":q.astype(float).tolist(),"ipo":ipo,"h1":z[i*sz+f["h1"][0]],"h2":z[i*sz+f["h2"][0]]})
   out[n]={"actual_native_key_rows":rows,"actual_saved_curve_block_sha256":digest(r),"actual_saved_bezier_block_sha256":digest(z),"key_count":cnt}
   prev=ptr;ptr=self.u64(r,"FCurve","*next")
  need(prev==last and set(out)==set(expected),"two exact actual scene-bound stored source clocks")
  return out
 def mesh(self,name):
  q=[r for p,n,r in self.id_blocks(b"ME","Mesh")if n=="ME"+name]
  need(len(q)==1,"one actual native source mesh "+name);return q[0]
 def layer(self,r,domain,name,nbytes):
  d=self.fields("Mesh")[domain][0];cp=self.u64(r,"CustomData","*layers",d);cnt=self.i32(r,"CustomData","totlayer",d);sz=self.types["CustomDataLayer"][1]
  z=self.payload(cp,"CustomDataLayer",cnt,cnt*sz);f=self.fields("CustomDataLayer");found=[]
  for j in range(cnt):
   a=j*sz;nm=txt(z[a+f["name[68]"][0]:a+f["name[68]"][0]+68])
   if nm==name:
    ptr=self.u64(z,"CustomDataLayer","*data",a);found.append(self.payload(ptr,size=nbytes))
  need(len(found)==1,"actual native typed mesh field "+name)
  return found[0]
 def donor(self,name,V,F,M):
  r=self.mesh(name);nv=self.i32(r,"Mesh","totvert");nf=self.i32(r,"Mesh","totpoly");nl=self.i32(r,"Mesh","totloop")
  expectV=np.asarray(V,dtype="<f4").reshape(-1,3);expectF=np.asarray([x for f in F for x in f],dtype="<i4")
  expectO=np.r_[0,np.cumsum([len(f)for f in F])].astype("<i4");expectM=np.asarray(M,dtype="<i4")
  need((nv,nf,nl)==(len(expectV),len(F),len(expectF)),"actual native donor topology count "+name)
  vp=self.layer(r,"vdata","position",nv*12);lf=self.layer(r,"ldata",".corner_vert",nl*4);mr=self.layer(r,"pdata","material_index",nf*4)
  op=self.u64(r,"Mesh","*poly_offset_indices");of=self.payload(op,size=4*(nf+1))
  need(vp==expectV.tobytes() and lf==expectF.tobytes() and of==expectO.tobytes() and mr==expectM.tobytes(),"actual exact stored native donor positions, faces and material indices "+name)
  return {"actual_native_vertices":nv,"faces":nf,"corners":nl,"actual_native_position_sha256":digest(vp),"actual_native_corner_sha256":digest(lf),"actual_native_offsets_sha256":digest(of),"actual_native_material_sha256":digest(mr)}
 def actor(self,name,rows):
  r=self.mesh(name);n=self.i32(r,"Mesh","totvert");need(n==len(rows),"actual source actor stable row count "+name)
  values={}
  for k,dt,src in (("original_host","<i4",[x["host"]for x in rows]),("branch_id","<i4",[x["branch"]for x in rows]),("stable_organ_id","<i4",[x["index"]for x in rows]),("spur_id","<i4",[x["spur"]for x in rows]),
                 ("born_age","<f4",[x["age"]for x in rows]),("leaf_phase","<f4",[x["phase"]for x in rows]),("leaf_scale","<f4",[x["scale"]for x in rows]),("rest_angles","<f4",[(x["tilt"],x["roll"],x["spin"])for x in rows])):
   a=np.asarray(src,dtype=dt);b=self.layer(r,"vdata",k,a.nbytes);need(b==a.tobytes(),"actual native original actor field bytes "+name+" "+k);values[k]=digest(b)
  ground=self.layer(r,"vdata","ground_seat",n*12);land=np.frombuffer(ground,dtype="<f4").reshape(n,3)
  need(np.isfinite(land).all(),"actual stored landing fields")
  return {"native_mesh_name":name,"actual_rows":n,"actual_original_source_field_sha256s":values,"actual_previous_native_ground_field_sha256":digest(ground),"ground_bounds_m":[land.min(0).astype(float).tolist(),land.max(0).astype(float).tolist()]},land
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(MASTER_NAME),required=True);p.add_argument("--master",type=Path,required=True);p.add_argument("--master-sha",required=True);p.add_argument("--author",type=Path,required=True);p.add_argument("--author-sha",required=True)
 p.add_argument("--stock-source",type=Path,required=True);p.add_argument("--cache",type=Path,required=True);p.add_argument("--cache-sha",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 need(not a.out.exists() and a.master.name==MASTER_NAME[a.species] and sha(a.author)==a.author_sha,"exact actual native authored source")
 ar=json.loads(a.author.read_bytes());need(ar["native_master_sha256"]==a.master_sha and ar["exact_new_source_cache_sha256"]==a.cache_sha,"same actual native new source/candidate cache")
 cm=a.cache/"Reconstructed-Cambial-Source-Cache.json";need(sha(cm)==a.cache_sha,"exact original source row cache")
 j=json.loads(cm.read_bytes());org=a.cache/"Original-Organ-Rows.json";need(sha(org)==j["members"][org.name]["sha256"] and sha(a.stock_source/"botanical_geometry.py")==j["original_stock_source_sha256"]["botanical_geometry.py"],"exact original source donors and row cache")
 sys.path.insert(0,str(a.stock_source));from botanical_geometry import lamina
 L,R=json.loads(org.read_bytes());b=Native(a.master,a.master_sha)
 clock=b.clock(a.species,{'["Growth age"]':ar["age_keys"],'["Season clock"]':ar["unwrapped_annual_clock_keys"]})
 donors={};actors={}
 for i in range(4):
  V,F,M=lamina(a.species,i)
  for name in (f"True {a.species} leaf {i} | lamina and veins",f"Verified persistence {a.species} leaf {i}"):
   donors[name]=b.donor(name,V,F,M)
  if a.species=="sweetgum":
   v,f,m=lamina(a.species,i,True);name=f"Nursery-only fewer shallow lobes | {i}";donors[name]=b.donor(name,v,f,m)
  rows=[x for x in L if x["variant"]==i and x["spur"]!=-1];nur=[x for x in L if x["variant"]==i and x["spur"]==-1]
  for name,rs in ((f"Leaf and falling cohort {i}",rows),(f"Nursery form {i}",nur),(f"Own last-fall litter {i}",[x for x in rows if x["index"]%4==0])):
   if rs:actors[name],land=b.actor(name,rs)
 need(sum(q["actual_rows"]for n,q in actors.items() if n.startswith(("Leaf and falling cohort","Nursery form")))==len(L),"all actual live source leaf rows")
 need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha,"actual native source and author unchanged")
 out={"schema":"anuxeve.reconstructed-native.saved-source-clock-and-donors-v1","species":a.species,"actual_native_master_sha256":a.master_sha,"actual_native_author_sha256":a.author_sha,
  "actual_native_source_cache_sha256":a.cache_sha,"actual_native_growth_season_fcurves":clock,"actual_exact_native_donor_variants":donors,"actual_exact_native_leaf_actors":actors,
  "native_saved_header_blocks":len(b.blocks),"native_seek_frames_decoded":len(b.s.decoded),"native_saved_decoded_bytes":b.s.raw[-1],"actual_native_original_leaf_rows":len(L),"actual_native_prior_litter_rows":sum(q["actual_rows"]for n,q in actors.items() if n.startswith("Own last-fall litter")),
  "scope":"Exact current stored native scene action→FCurve→Bezier and donor/actor SDNA data, compared with source arrays. No Blender/native process, actual arbitrary-time native evaluation or visual proof."}
 with a.out.open("x") as f:json.dump(out,f,sort_keys=True,indent=2);f.write("\n")
 print(sha(a.out),"actual stored scene clock/donor/actor rows",len(L),len(donors),len(actors))
if __name__=="__main__":main()
