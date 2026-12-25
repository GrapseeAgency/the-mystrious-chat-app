#!/usr/bin/env python3
"""Exact Sweetgum V4 source-only topology preparation for separate V4.1 author.
No Blender, no cache binary transport/publication, no original modification.
"""
from __future__ import annotations
import argparse,dataclasses,hashlib,json,os,resource,sys
from pathlib import Path
import numpy as np
STAGE_SHA="c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"
PROOF_SHA="31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca"
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":sha(b)}
def raw(p):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<80_000_000,"bounded source member")
 return p.read_bytes()
def jbytes(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser();p.add_argument("--source-stage",type=Path,required=True);p.add_argument("--source-proof",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--mode",choices=("write","verify"),required=True);a=p.parse_args()
 os.sched_setaffinity(0,[min(os.sched_getaffinity(0))]);resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(150,150));resource.setrlimit(resource.RLIMIT_FSIZE,(80_000_000,80_000_000));sys.dont_write_bytecode=True
 stage=a.source_stage.resolve(strict=True);need(stage.is_dir() and not stage.is_symlink(),"original exact source stage")
 m=raw(stage/"source-manifest.json");need(sha(m)==STAGE_SHA,"sealed original Sweetgum V4 source")
 for n,v in json.loads(m)["files"].items():need(rec(raw(stage/n))==v,"exact original source member")
 proof=raw(a.source_proof);need(sha(proof)==PROOF_SHA,"actual independently derived source proof")
 proof=json.loads(proof);expect=proof["original_topology_members"];need(proof["species"]=="sweetgum" and proof["existing_source_manifest_sha256"]==STAGE_SHA and len(expect)==6,"exact six topology source inputs")
 sys.path.insert(0,str(stage));from botanical_presets import SPEC
 from cambial_geometry import CambialPlant
 p=CambialPlant(SPEC["sweetgum"]);need((p.n_verts,len(p.faces),len(p.axes))==(290447,308379,5865),"same original editable indexed wood")
 meta={"axes":[dataclasses.asdict(x) for x in p.axes],"offset":[p.offset[i] for i in range(len(p.axes))],"collar_offsets":[list(p.collar_offsets.get(i,())) for i in range(len(p.axes))],"baseline_axes":p.baseline_axes,"ring_vertices":p.ring_vertices,"dense_count":len(p._dense),"nrings":p.nrings,"witness":p.witness()}
 rows=p.organs();d={"Geometry-Metadata.json":jbytes(meta),"Dense-Vertex-Map.i32le":np.asarray(p._dense,dtype="<i4").tobytes(),"Face-Offsets.i32le":np.r_[0,np.cumsum([len(q) for q in p.faces],dtype=np.int64)].astype("<i4").tobytes(),"Face-Indices.i32le":np.asarray([j for q in p.faces for j in q],dtype="<i4").tobytes(),"Face-Material-Roles.i32le":np.asarray(p.face_role,dtype="<i4").tobytes(),"Original-Organ-Rows.json":jbytes(rows)}
 need({k:rec(v) for k,v in d.items()}==expect,"exact independently measured topology source input closure")
 out=a.out;need(out.parent.is_dir() and out.resolve()!=stage and stage not in out.resolve().parents,"separate new topology preparation only")
 if a.mode=="write":
  need(not out.exists() and not out.is_symlink(),"fresh exact topology preparation only");out.mkdir(mode=0o700)
  for n,b in d.items():
   with (out/n).open("xb") as f:f.write(b)
 need(out.is_dir() and not out.is_symlink() and {q.name for q in out.iterdir()}==set(d),"exact original six newly staged members")
 for n,b in d.items():need(raw(out/n)==b,"independent exact generated source readback")
 for n,v in json.loads(m)["files"].items():need(rec(raw(stage/n))==v,"prior source unchanged")
 print(json.dumps({"species":"sweetgum","original_topology_members":expect,"source_proof_sha256":PROOF_SHA,"scope":"Reproduced exact original pure source topology. No native engine, no master writes or upload."},sort_keys=True))
if __name__=="__main__":main()
