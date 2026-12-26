#!/usr/bin/env python3
"""Bind earlier readable metric bark charts/analytic species atlas to actual
new source geometry. New root collar interpolation is authored .30/.71;
other existing branch chart assignments are precisely retained. Arrays are
local reproducible derived source, not a native scene or image fetched from
elsewhere. No Blender import in source generation."""
import argparse,hashlib,json,sys,time
from pathlib import Path
import numpy as np
from reconstructed_source_cache import manifest,decode,need,sha,raw,jbytes,rec,EXPECT,META,af
BASE=Path(__file__).resolve().parent
MEMBERS={"Flow.f32le":("f32",3),"Birth.f32le":("f32",1),"Radial.f32le":("f32",3),"Axial.f32le":("f32",1),"Stratified-RGBA.u8":("u8",4)}
BARK_MANIFEST="Reconstructed-Living-Bark-Source.json"
SOURCE_FILES=("grounded_bark.py","paired_root_r4_curvilinear_grain.py","r7_native_bark_stratified_atlas_v2.py","reconstructed_bark_assembly.py")
def source_pins():return {name:sha(BASE/name) for name in SOURCE_FILES}
def bark_manifest(p,species,cache_sha,h):
 need(p.is_dir() and not p.is_symlink() and len(h)==64,"explicit actual source bark cache binding")
 b=raw(p/BARK_MANIFEST,128*1024);need(rec(b)["sha256"]==h,"exact actual source bark receipt")
 j=json.loads(b);need(j["species"]==species and j["candidate_cache_sha256"]==cache_sha and j["source_pins"]==source_pins() and set(j["members"])==set(MEMBERS) and set(x.name for x in p.iterdir())==set(MEMBERS)|{BARK_MANIFEST},"complete matching actual candidate bark source")
 for n,r in j["members"].items():need((p/n).is_file() and not (p/n).is_symlink() and (p/n).stat().st_size==r["bytes"] and sha(p/n)==r["sha256"],"whole actual source bark payload "+n)
 return j
def generate(species,cache,cache_sha,out):
 from grounded_bark import fields as age_fields
 from paired_root_r4_curvilinear_grain import fields as metric_fields
 from r7_native_bark_stratified_atlas_v2 import field,RES
 need(not out.exists() and out.parent.is_dir(),"fresh disjoint derived bark cache")
 m=manifest(cache,species,cache_sha);nv,nf,na,nl,nr=EXPECT[species];meta=json.loads(raw(cache/META))
 dense=decode(cache,"<i4",(meta["dense_count"],),m,"Dense-Vertex-Map.i32le")
 off=decode(cache,"<i4",(nf+1,),m,"Face-Offsets.i32le");flat=decode(cache,"<i4",(int(off[-1]),),m,"Face-Indices.i32le")
 roles=decode(cache,"<i4",(nf,),m,"Face-Material-Roles.i32le");a=decode(cache,"<f4",(nv,3),m,af(1.))
 t=time.monotonic();rest,flow,birth=age_fields(meta,dense,a);(radial,ax),w=metric_fields(meta,dense,off,flat,roles,a)
 need(np.array_equal(rest,a) and np.allclose(np.linalg.norm(flow,axis=1),1.,atol=2e-6) and np.isfinite(radial).all() and np.isfinite(ax).all(),"actual candidate geometry and finite normalized tissue charts")
 rgba,atlas=field(species,RES);need(tuple(rgba.shape)==(RES[1],RES[0],4),"actual analytically authored atlas")
 out.mkdir(mode=0o700);rows={}
 for name,a0 in (("Flow.f32le",flow),("Birth.f32le",birth),("Radial.f32le",radial),("Axial.f32le",ax),("Stratified-RGBA.u8",rgba)):
  dtype="<u1" if name.endswith(".u8") else "<f4";b=np.ascontiguousarray(a0,dtype=np.dtype(dtype)).tobytes()
  with (out/name).open("xb") as f:f.write(b)
  need(raw(out/name)==b,"exact derived bark cache bytes");rows[name]=rec(b)
 j={"schema":"anuxeve.actual-reconstruction.metric-bark-source-v1","species":species,"candidate_cache_sha256":cache_sha,"vertices":nv,
 "source_pins":source_pins(),"members":rows,"chart_geometry":w,"atlas":atlas,
 "actual_flow_norm_max_error":float(np.max(np.abs(np.linalg.norm(flow,axis=1)-1))),
 "scope":"Actual candidate adult curvilinear chart, age-dependent prior analytic fissures/lamellae recalculated on new real root geometry. Not native or an optical appearance claim."}
 b=jbytes(j);h=rec(b)["sha256"]
 with (out/BARK_MANIFEST).open("xb") as f:f.write(b)
 bark_manifest(out,species,cache_sha,h)
 print(json.dumps({"species":species,"source_bark_cache_sha256":h,"members":len(rows),"bytes":sum(x["bytes"]for x in rows.values()),"wall_s":round(time.monotonic()-t,3),"actual_source_bark_cache":True}),flush=True)
def apply_native(wood,scene,species,cache_sha,bark,h):
 from grounded_bark import A,D
 from paired_root_r4_curvilinear_grain import RAD,AX
 from r7_native_bark_stratified_atlas_v2 import build_existing_chart,RES
 j=bark_manifest(bark,species,cache_sha,h);n=len(wood.data.vertices);need(n==j["vertices"],"actual authored new candidate wood count")
 for name,kind,p in ((D,"FLOAT_VECTOR","Flow.f32le"),(A,"FLOAT","Birth.f32le"),(RAD,"FLOAT_VECTOR","Radial.f32le"),(AX,"FLOAT","Axial.f32le")):
  a=np.fromfile(bark/p,dtype="<f4");need(a.size==n*(3 if kind=="FLOAT_VECTOR" else 1) and np.isfinite(a).all(),"exact actual derived field")
  need(name not in wood.data.attributes,"fresh only exact new chart")
  at=wood.data.attributes.new(name=name,type=kind,domain="POINT");prop="vector" if kind=="FLOAT_VECTOR" else "value";at.data.foreach_set(prop,a)
  tmp=np.empty_like(a);at.data.foreach_get(prop,tmp);need(np.array_equal(tmp,a),"native actual field exact assignment")
 rgba=np.fromfile(bark/"Stratified-RGBA.u8",dtype=np.uint8).reshape(RES[1],RES[0],4)
 im=build_existing_chart(wood,scene,species,rgba)
 need(im.packed_file is not None,"self-contained actual packed analytic bark")
 bark_manifest(bark,species,cache_sha,h)
 return {"source_bark_cache_sha256":h,"actual_native_chart_attributes":[D,A,RAD,AX],"native_atlas_name":im.name,"actual_native_atlas_packed":True,"source_atlas_sha256":j["members"]["Stratified-RGBA.u8"]["sha256"],"source_chart_geometry":j["chart_geometry"]}
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(EXPECT),required=True);p.add_argument("--cache",type=Path,required=True);p.add_argument("--cache-manifest-sha",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 generate(a.species,a.cache,a.cache_manifest_sha,a.out)
if __name__=="__main__":main()
