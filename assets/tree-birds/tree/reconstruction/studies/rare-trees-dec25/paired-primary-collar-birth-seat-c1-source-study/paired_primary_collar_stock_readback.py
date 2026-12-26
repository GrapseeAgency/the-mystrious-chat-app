#!/usr/bin/env python3
"""Independent actual original native readback and non-native source gate.
Stock NumPy 2.2.4 and exact system libzstd decode; no native process. Run one
species at a time. All evidence is a fresh incremental source-only file.
"""
from __future__ import annotations
import argparse,hashlib,json,os,sys
from pathlib import Path
import numpy as np
import paired_primary_collar_stock_zstd as zs
assert np.__version__=="2.2.4"
sys.modules["zstandard"]=zs
HERE=Path(__file__).resolve().parent
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
PINS={
 "ginkgo":{"old_dir":"autumn-gold-ginkgo-v51-cambial-crown","cache":"autumn-gold-ginkgo-v51-exact-source-cache","parent_dir":"autumn-gold-ginkgo-v52r3-garden-native-author-first","master":"Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend","readback_dir":"autumn-gold-ginkgo-v52r3-garden-native-reopen-first","proof":"Ginkgo-V52-Source-Proof.json","proof_sha":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109","encoded_bytes":64488917,"encoded_sha":"58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201","decoded_bytes":209088678,"frames":262,"vertices":529964,"readback_sha":"3ff5e10d6cbcb3f09de87cfa8a9eb1e3a399dc22b33b728a9104b7c9549a0c06"},
 "sweetgum":{"old_dir":"american-sweetgum-v4-cambial-crown","cache":"sweetgum-v41-exact-old-topology-inputs","parent_dir":"american-sweetgum-v41r3-garden-native-author-first","master":"American-Sweetgum-Fine-Root-Garden-v4.1r3.blend","readback_dir":"american-sweetgum-v41r3-garden-native-reopen-first","proof":"Sweetgum-V41-Source-Proof.json","proof_sha":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca","encoded_bytes":40650820,"encoded_sha":"18af429ff92c0146223255be5d71261286950eb10746e64aadb37e19721cb703","decoded_bytes":125181512,"frames":174,"vertices":290447,"readback_sha":"45788edf529553600f18b73307dc6fa960df19e9f7b7f56a0e412462d203f43d"}
}
def dig(b):return hashlib.sha256(b).hexdigest()
def info(p):b=p.read_bytes();return {"bytes":len(b),"sha256":dig(b)}
def pinned(p,h):b=p.read_bytes();assert dig(b)==h;return b
def read_inputs(base,k):
 p=PINS[k];old=base/p["old_dir"];ground=base/"grounded-cambial-pair-v52-v41-source";r3=base/"paired-fine-root-garden-r3-source-study";asym=base/"asymmetric-grounded-root-bark-source-study"
 sys.path[:0]=[str(HERE),str(old),str(ground),str(r3),str(asym)]
 from botanical_presets import SPEC
 import paired_primary_collar_curved_mantle as collar
 pp=json.loads(pinned(ground/p["proof"],p["proof_sha"]));cache=base/p["cache"]
 if k=="ginkgo":
  mf=json.loads(pinned(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pp["existing_cache_sha256"]));members=mf["members"];assert len(members)==34 and tuple(mf["keyages"])==AGES
 else:
  members=pp["original_topology_members"];assert len(members)==6
 def member(n):
  x=(cache/n).read_bytes();v=members[n];assert len(x)==v["bytes"] and dig(x)==v["sha256"];return x
 meta=json.loads(member("Geometry-Metadata.json"));dense=np.frombuffer(member("Dense-Vertex-Map.i32le"),"<i4");off=np.frombuffer(member("Face-Offsets.i32le"),"<i4");flat=np.frombuffer(member("Face-Indices.i32le"),"<i4");roles=np.frombuffer(member("Face-Material-Roles.i32le"),"<i4")
 hosts=np.unique(np.asarray([q["host"] for group in json.loads(member("Original-Organ-Rows.json")) for q in group],np.int32))
 assert len(hosts)==pp["original_organ_hosts"] and int(dense.max())+1==p["vertices"] and len(roles)==len(off)-1
 master=base/p["parent_dir"]/p["master"];rb=base/p["readback_dir"]/"Native-Lifecycle-Readback.json"
 layout,_=collar.layout(meta,dense,off,flat,hosts,k)
 return master,rb,meta,dense,off,flat,hosts,SPEC[k],layout
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--base",type=Path,required=True);ap.add_argument("--species",choices=tuple(PINS),required=True);ap.add_argument("--start",type=int,default=0);ap.add_argument("--stop",type=int,default=19);ap.add_argument("--evidence",type=Path,required=True)
 a=ap.parse_args();k=a.species;assert 0<=a.start<a.stop<20 and not a.evidence.exists()
 master,rb,meta,dense,off,flat,hosts,spec,layout=read_inputs(a.base,k)
 import paired_primary_collar_curved_mantle as collar
 import paired_primary_collar_full_foreign_gate as gate
 from paired_primary_collar_exact_native_field_reader import extract_fields
 from paired_primary_collar_dependent_bark_fields import update_primary_fields
 from selective_native_key_read import extract_keys
 from exact_local_crossing import screen
 key_indices=list(range(a.start,a.stop+1));keys,extract=extract_keys(master,rb,PINS[k],key_indices);tri,face=gate.fan_triangles(off,flat)
 path=a.evidence
 allowed=np.unique(np.concatenate([collar.allowed_axis_vertices(q) for q in layout]))
 with path.open("x",encoding="utf-8") as log:
  def emit(v):
   log.write(json.dumps(v,separators=(",",":"),allow_nan=False)+"\n");log.flush();os.fsync(log.fileno())
  emit({"kind":"header","species":k,"numpy":np.__version__,"exact_system_libzstd_sha256":zs.PIN,"actual_parent_master_sha256":PINS[k]["encoded_sha"],"actual_stock_readback_sha256":PINS[k]["readback_sha"],"exact_key_extraction":extract,"all_original_fan_triangles":len(tri),"selected_primary_axes":[q["axis"] for q in layout],"all_old_organ_hosts":len(hosts),"source_kernel_pin":info(HERE/"paired_primary_collar_curved_mantle.py"),"foreign_gate_pin":info(HERE/"paired_primary_collar_full_foreign_gate.py"),"all_original_allowed_addresses":len(allowed)})
  def check(old,new,ch,age,kind):
   assert np.all(np.isin(ch,allowed)) and np.array_equal(old[hosts],new[hosts])
   rows=gate.audit(new,tri,face,layout,ch)
   return {"kind":kind,"age":age,"old_sha256":collar.digest(old),"candidate_sha256":collar.digest(new),"changed_vertices":len(ch),"all_old_organ_hosts_exact":len(hosts),"whole_original_affected_face_rows":rows,"strict_total":sum(q["strict_cross_pairs"] for q in rows)}
  last=None
  for i in key_indices:
   old=keys[i];y,w,ch=collar.revise_saved_key(old,layout,meta,spec,AGES[i],hosts,k)
   if last is not None:
    j,o0,y0=last
    for f in (.25,.5,.75):
     om=((1.-f)*o0.astype(np.float64)+f*old.astype(np.float64)).astype(np.float32);nm=((1.-f)*y0.astype(np.float64)+f*y.astype(np.float64)).astype(np.float32)
     c=np.flatnonzero(np.any(om!=nm,axis=1));age=(1.-f)*AGES[j]+f*AGES[i]
     if f==.5:r=check(om,nm,c,age,"midpoint")
     else:
      # The original native topology and exact strict local quarter rule.
      assert np.array_equal(om[hosts],nm[hosts]) and np.all(np.isin(c,allowed))
      lc=[screen(nm,q["triangles"],q["face_ids"])["strict_nonadjacent_cross_pairs"] for q in layout]
      r={"kind":"quarter","age":age,"old_sha256":collar.digest(om),"candidate_sha256":collar.digest(nm),"changed_vertices":len(c),"all_old_organ_hosts_exact":len(hosts),"local_cross_by_axis":{str(q["axis"]):n for q,n in zip(layout,lc)},"strict_total":sum(lc)}
     emit(r)
   r=check(old,y,ch,AGES[i],"saved_key");r["index"]=i;emit(r);last=(i,old,y)
   print(k,"stock source key",i,"strict",r["strict_total"],flush=True)
   if i==19:
    oldg=gate.audit(old,tri,face,layout,ch);emit({"kind":"actual_adult_physical","old_adult_native_sha256":collar.digest(old),"candidate_adult_sha256":collar.digest(y),"old_whole_affected_face_rows":oldg,"actual_physical_source":w})
    previous,fields_read=extract_fields(master,rb,PINS[k]);updated,local=update_primary_fields(meta,dense,old,y,*previous,layout,w,k)
    bits=lambda z:{"bytes":z.nbytes,"sha256":collar.digest(z)}
    emit({"kind":"bark","numpy":np.__version__,"actual_r3_parent_sha256":PINS[k]["encoded_sha"],"actual_stock_readback_sha256":PINS[k]["readback_sha"],"actual_old_native_field_read":fields_read,"actual_old_native_fields":{n:bits(v) for n,v in zip(("rest","flow","birth"),previous)},"actual_future_native_fields":{n:bits(v) for n,v in zip(("rest","flow","birth"),updated)},"actual_local_bark_update":local})
  emit({"kind":"completed_range","start":a.start,"stop":a.stop,"scope":"Actual original saved key bank and exact original linear source interpolation at 1/4, 1/2, 3/4. Whole-original affected-face strict proof at saved key and midpoint; local quarter proof. This is not a native launch or continuous-time intersection theorem."})
if __name__=="__main__":main()
