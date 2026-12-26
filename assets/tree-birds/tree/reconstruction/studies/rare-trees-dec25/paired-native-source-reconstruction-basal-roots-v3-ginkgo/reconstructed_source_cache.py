#!/usr/bin/env python3
"""Pure, source-bound materialization of all actual 20 shape-key coordinate
arrays, all camera age coordinates, full candidate topology, and original
organ rows. Local cache is reproducible; no native binary or old scene transfer."""
import argparse,dataclasses,hashlib,json,os,resource,sys,time
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent
SHARED_CAMBIAL_SHA="c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67"
CANDIDATE_SHA="6584e881c827799b022c0c0979e124aa83c1a7f3e9eff954f19aaf89eaa6e1ce"
STOCK={
 "sweetgum":{"botanical_geometry.py":"f8a2cccd8f3057bb600c48934014ccfccf306254149ea4a5575ce2bb68e58dcf",
 "botanical_nodes.py":"c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937",
 "botanical_presets.py":"857d9d0ba8be609e428f0e7b53b145c8c76be55ffea6fd9bd1e078d9d45e2748",
 "cambial_geometry.py":SHARED_CAMBIAL_SHA,"author_rare_tree.py":"59ad1e8897685c020f8b39c54d7f86feae2d74509f81fd1c18c6961aa36a25d5"},
 "ginkgo":{"botanical_geometry.py":"28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4",
 "botanical_nodes.py":"c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937",
 "botanical_presets.py":"5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74",
 "cambial_geometry.py":SHARED_CAMBIAL_SHA,"author_rare_tree.py":"a1919ab9d2f48249529746ce8b5f12adf7529f24d86956ee02a7913756dbc23e"}}
EXPECT={"sweetgum":(290461,308409,5865,49737,396),"ginkgo":(529990,572844,19092,82374,754)}
KEYAGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.860,.906,.955,1.)
CAMAGES=(0.,.088,.221,.36,.52,.68,.86,1.)
MANIFEST="Reconstructed-Cambial-Source-Cache.json";META="Source-Geometry-Metadata.json";ORG="Original-Organ-Rows.json"
def need(b,m):
 if not bool(b):raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def rec(b):return {"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}
def jbytes(j):return (json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def af(a):return "Wood-Age-"+format(a,".3f").replace(".","p")+".f32le"
def cf(a):return "Camera-Age-"+format(a,".3f").replace(".","p")+".f64le"
def raw(p,limit=80_000_000):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<limit,"bounded local real cache/source member")
 return p.read_bytes()
def arr(a,dt):
 q=np.ascontiguousarray(a,dtype=np.dtype(dt));need(np.isfinite(q).all(),"finite source payload")
 return q.tobytes(order="C")
def stock_check(stock,k):
 need(k in STOCK and stock.is_dir() and not stock.is_symlink(),"verified stock source")
 for f,h in STOCK[k].items():need(sha(stock/f)==h,"exact earlier published source: "+f)
 need(sha(BASE/"reconstructed_cambial_geometry.py")==CANDIDATE_SHA,"exact candidate source checked by adult/lifecycle gate")
def manifest(cache,k,expected):
 need(cache.is_dir() and not cache.is_symlink() and len(expected)==64,"explicit source cache pin")
 b=raw(cache/MANIFEST,96*1024);need(rec(b)["sha256"]==expected,"immutable generated cache manifest")
 j=json.loads(b);nv,nf,na,nl,nr=EXPECT[k]
 need(j["schema"]=="anuxeve.source-reconstruction.basal-roots-v3-ginkgo.cache" and j["species"]==k
   and j["original_stock_source_sha256"]==STOCK[k] and j["candidate_source_sha256"]==CANDIDATE_SHA and j["keyages"]==list(KEYAGES)
   and j["camera_ages"]==list(CAMAGES) and tuple(j["expected_source_counts"])==(nv,nf,na,nl,nr),"bound actual source cache scope")
 names={META,ORG,"Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Face-Material-Roles.i32le"}|{af(a) for a in KEYAGES}|{cf(a) for a in CAMAGES}
 need(set(j["members"])==names and {p.name for p in cache.iterdir()}==names|{MANIFEST},"all and only expected exact source cache members")
 for n,v in j["members"].items():
  p=cache/n
  need(p.is_file() and not p.is_symlink() and p.stat().st_size==v["bytes"] and 0<v["bytes"]<80_000_000 and sha(p)==v["sha256"],"exact actual local source member "+n)
 return j
def decode(p,dt,shape,meta,name):
 q=np.fromfile(p/name,dtype=np.dtype(dt));need(q.size==int(np.prod(shape)) and q.nbytes==meta["members"][name]["bytes"],"exact cache member shape "+name)
 return q.reshape(shape)
class CachedReconstructedPlant:
 def __init__(self,c,cache,expected_manifest_sha):
  from botanical_geometry import Axis
  self.c=c;self.is_g=c["kind"]=="ginkgo";k=c["kind"];self.k=k
  nv,nf,na,nl,nr=EXPECT[k];self.cache=Path(cache).resolve(strict=True);self.cache_sha=expected_manifest_sha
  j=self.manifest=manifest(self.cache,k,expected_manifest_sha)
  meta=json.loads(raw(self.cache/META));self.axes=[Axis(**x) for x in meta["axes"]]
  need(len(self.axes)==na and all(b.id==i for i,b in enumerate(self.axes)),"exact actual axis source roster")
  self.offset={i:int(x) for i,x in enumerate(meta["offset"])};self.collar_offsets={i:tuple(x) for i,x in enumerate(meta["collar_offsets"])}
  self.baseline_axes=int(meta["baseline_axes"]);self.n_verts=nv;self.ring_vertices=int(meta["ring_vertices"]);self._witness=meta["witness"]
  need(self._witness["total_wood_vertices"]==nv and self._witness["faces"]==nf and self._witness["welded_parent_sockets"]==na-1,"whole actual connected candidate geometry")
  self._dense=decode(self.cache,"<i4",(meta["dense_count"],),j,"Dense-Vertex-Map.i32le")
  offs=decode(self.cache,"<i4",(nf+1,),j,"Face-Offsets.i32le");flat=decode(self.cache,"<i4",(int(offs[-1]),),j,"Face-Indices.i32le")
  need(int(offs[0])==0 and np.all(np.diff(offs)>=3) and int(flat.min())>=0 and int(flat.max())<nv,"actual native face range")
  self.faces=[tuple(flat[int(offs[i]):int(offs[i+1])].tolist()) for i in range(nf)]
  self.face_role=decode(self.cache,"<i4",(nf,),j,"Face-Material-Roles.i32le")
  self._rings=np.asarray([b.rings for b in self.axes],np.int32);self._ring_offsets=np.r_[0,np.cumsum(self._rings)].astype(np.int64)
  self.nrings=int(self._ring_offsets[-1]);need(self.nrings==meta["nrings"],"exact source ring station count")
  self._organs=json.loads(raw(self.cache/ORG));need(tuple(map(len,self._organs))==(nl,nr),"exact original original organ rows")
 def wood(self,a):
  need(a in KEYAGES,"only actual original exact shape key")
  return decode(self.cache,"<f4",(self.n_verts,3),self.manifest,af(a))
 def centres(self,a):
  need(a in CAMAGES,"only exact original camera age")
  z=decode(self.cache,"<f8",(self.nrings,4),self.manifest,cf(a));p=z[:,:3].tolist();w=z[:,3].tolist()
  return [[tuple(x) for x in p[int(l):int(h)]] for l,h in zip(self._ring_offsets[:-1],self._ring_offsets[1:])],[w[int(l):int(h)] for l,h in zip(self._ring_offsets[:-1],self._ring_offsets[1:])]
 def organs(self):return self._organs
 def witness(self):return dict(self._witness)
def build(stock,k,cache,mode,expected):
 stock_check(stock,k);sys.path.insert(0,str(stock.resolve()))
 from botanical_presets import SPEC,STAGE_CAMERA
 from reconstructed_cambial_geometry import CambialPlant
 need(tuple(dict.fromkeys(a for _,a in STAGE_CAMERA))==CAMAGES,"exact original camera ages")
 if mode=="write":
  need(not cache.exists() and cache.parent.is_dir() and cache.resolve()!=stock.resolve(),"fresh cache separate from stock")
  cache.mkdir(mode=0o700)
 else:manifest(cache,k,expected)
 members={}
 def emit(name,data):
  need(0<len(data)<80_000_000 and name not in members,"bounded exact derived source array")
  p=cache/name
  if mode=="write":
   with p.open("xb") as f:f.write(data)
  need(raw(p)==data,"actual generated source readback "+name);members[name]=rec(data)
 t=time.monotonic();plant=CambialPlant(SPEC[k]);nv,nf,na,nl,nr=EXPECT[k]
 need((plant.n_verts,len(plant.faces),len(plant.axes))==(nv,nf,na),"actual adult source-gated candidate")
 meta={"axes":[dataclasses.asdict(x)for x in plant.axes],"offset":[plant.offset[i]for i in range(na)],"collar_offsets":[list(plant.collar_offsets.get(i,()))for i in range(na)],
 "baseline_axes":plant.baseline_axes,"ring_vertices":plant.ring_vertices,"dense_count":len(plant._dense),"nrings":plant.nrings,"witness":plant.witness()}
 emit(META,jbytes(meta));emit("Dense-Vertex-Map.i32le",arr(plant._dense,"<i4"))
 counts=np.asarray([len(f)for f in plant.faces],np.int32);offs=np.r_[0,np.cumsum(counts,dtype=np.int64)].astype(np.int32)
 emit("Face-Offsets.i32le",arr(offs,"<i4"));emit("Face-Indices.i32le",arr(np.fromiter((v for f in plant.faces for v in f),np.int32,count=int(offs[-1])),"<i4"));emit("Face-Material-Roles.i32le",arr(plant.face_role,"<i4"))
 L,R=plant.organs();need((len(L),len(R))==(nl,nr),"all prior real source organ rows");emit(ORG,jbytes([L,R]));del L,R
 for a in sorted(set(KEYAGES)|set(CAMAGES)):
  if a in KEYAGES:
   v=plant.wood(a);need(v.shape==(nv,3) and v.dtype==np.float32,"exact actual new source coordinates")
   emit(af(a),arr(v,"<f4"))
  if a in CAMAGES:
   cc,rr=plant.centres(a);z=np.asarray([(*x,r) for ps,ws in zip(cc,rr) for x,r in zip(ps,ws)],dtype="<f8");need(z.shape==(plant.nrings,4),"exact actual lens geometry")
   emit(cf(a),arr(z,"<f8"))
  print(json.dumps({"species":k,"age":a,"members":len(members),"mode":mode}),flush=True)
 stock_check(stock,k)
 j={"schema":"anuxeve.source-reconstruction.basal-roots-v3-ginkgo.cache","species":k,"candidate_source_sha256":CANDIDATE_SHA,"original_stock_source_sha256":STOCK[k],"keyages":list(KEYAGES),"camera_ages":list(CAMAGES),
 "expected_source_counts":list(EXPECT[k]),"members":members,"scope":"Reproducible actual new pure source. No native R10C/R11 recovery or visual claim."}
 b=jbytes(j);h=rec(b)["sha256"]
 if mode=="write":
  with (cache/MANIFEST).open("xb") as f:f.write(b)
 else:need(raw(cache/MANIFEST,96*1024)==b and h==expected,"full independent source generation equal")
 manifest(cache,k,h)
 print(json.dumps({"species":k,"source_cache_sha256":h,"bytes":sum(v["bytes"]for v in members.values()),"members":len(members),"wall_s":round(time.monotonic()-t,3),"actual_source_cache_verified":True}),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("ginkgo",),required=True);p.add_argument("--stock",type=Path,required=True);p.add_argument("--cache",type=Path,required=True);p.add_argument("--mode",choices=("write","verify"),required=True);p.add_argument("--cache-manifest-sha");a=p.parse_args()
 need((a.mode=="write" and a.cache_manifest_sha is None) or (a.mode=="verify" and a.cache_manifest_sha and len(a.cache_manifest_sha)==64),"explicit fresh write or exact prior verify")
 os.sched_setaffinity(0,[min(os.sched_getaffinity(0))]);resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(80_000_000,80_000_000));resource.setrlimit(resource.RLIMIT_CPU,(240,240))
 build(a.stock,a.species,a.cache,a.mode,a.cache_manifest_sha)
if __name__=="__main__":main()
