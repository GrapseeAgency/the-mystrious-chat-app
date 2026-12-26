"""Exact same actual R4 original and fine patch blades, donor positions,
material roles, origins and wind graph. R5 rounded roots may require only
earlier proven retirement of existing physical blade sites; do not add,
remove, enlarge or repaint any blade. Native author independent of SciPy.
"""
import json,hashlib,numpy as np
from pathlib import Path
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def bits(p):b=p.read_bytes();return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def exact_json(p,rec):b=p.read_bytes();assert bits(p)=={q:rec[q] for q in ("bytes","sha256")};return json.loads(b)
def inputs(species,spec,garden,r4):
 import paired_root_r4_fine_grass_patch as patch
 gm=json.loads((garden/"source-manifest.json").read_bytes());rm=json.loads((r4/"source-manifest.json").read_bytes());p=rm["actual_parents"][species]
 n=gm["native_parents"][species]["meadow_proof"];old=exact_json(garden/n,gm["files"][n])
 n=p["existing_meadow_proof"];c=exact_json(r4/n,rm["files"][n])
 n=p["fine_grass_proof"];fine=exact_json(r4/n,rm["files"][n])
 old_rows,rows,old_end,ends,_,new_patch=patch.reconstruct(spec,old["exact_contact_end_records"],c["actual_existing_true_blade_row_updates"],fine["additional_new_root_contact_records"])
 assert new_patch==fine["actual_new_fine_patch_source"] and digest(ends)==fine["new_contiguous_source_full_contact_sha256"] and digest(old_end)==c["future_source_contact_ages_sha256"]
 return rows,ends,fine
def witness(spec,rows,ends):
 import paired_root_r4_fine_grass_patch as patch
 V,F,C,SM,OR,E,far=patch.final_mesh(spec,rows,ends)
 near=np.asarray([float(r[-1]) for r in rows for _ in range(22 if r[-1] else 5)],dtype=np.float32)
 V=np.asarray(V,dtype=np.float32);OR=np.asarray(OR,dtype=np.float32);E=np.asarray(E,dtype=np.float32)
 data={"vertices":len(V),"faces":len(F),"vertices_sha256":digest(V),"face_sizes_sha256":digest(np.asarray([len(x) for x in F],np.int32)),"faces_flat_sha256":digest(np.asarray([j for x in F for j in x],np.int32)),"roles_sha256":digest(np.asarray(C,np.int32)),"smooth_sha256":digest(np.asarray(SM,np.bool_)),"origin_sha256":digest(OR),"fade_sha256":digest(E),"near_sha256":digest(near),"exact_old_far_vertices":len(far),"exact_old_far_vertices_sha256":digest(np.asarray(far,np.float64))}
 return E,data
def apply_records(rows,ends,records):
 out=ends.copy();idx={(int(r[0]),int(r[1])):i for i,r in enumerate(rows)};seen=set()
 for j,l,old,new in records:
  q=(int(j),int(l));assert q not in seen and q in idx;seen.add(q);i=idx[q]
  assert rows[i][-1] and out[i]==old and 0<=new<old<=2.
  out[i]=new
 return out
def native_fade(species,spec,garden,r4,proof):
 rows,old,fine=inputs(species,spec,garden,r4);e0,w0=witness(spec,rows,old)
 assert w0==fine["mesh_witness"] and w0==proof["actual_old_native_mesh_witness"]
 new=apply_records(rows,old,proof["earlier_actual_blade_contact_records"]);e1,w1=witness(spec,rows,new)
 assert digest(new)==proof["future_full_source_contact_end_sha256"] and w1==proof["future_native_mesh_witness"] and all(w1[q]==v for q,v in w0.items() if q!="fade_sha256")
 return e0,e1,w0,w1
