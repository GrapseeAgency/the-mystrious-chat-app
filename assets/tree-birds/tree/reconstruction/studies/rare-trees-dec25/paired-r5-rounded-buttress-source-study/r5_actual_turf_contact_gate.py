"""Independent pure source SciPy original curved grass envelope contact proof.
Read exact actual R4 source age keys, reproduce every R5 candidate SHA from
its stock original-body records, then compute retained R4 blade withdrawal
with actual rounded-root contact at all old sample dates. No native launch.
"""
import json,sys,hashlib
from pathlib import Path
import numpy as np,scipy
from r5_exact_native_inputs import B,HERE,AGES,R4,actual_r4
from r5_original_body_sparse_source import load_original_subset
assert np.__version__=="2.3.5" and scipy.__version__=="1.17.0"
def dig(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(k):
 keys,extract,roots,rids,trunk,meta,dense,off,flat,roles,hosts,spec,m,rb=actual_r4(k,list(range(20)))
 from exact_local_crossing import local_face_triangles
 from grounded_tuft_field_r3 import contacts
 import r5_rounded_original_root_body as geom
 from r5_existing_turf_contact_source import inputs,witness,apply_records
 g=B/"paired-fine-root-garden-r3-source-study";r=B/"paired-r4-curvilinear-root-source-study"
 rows,old_ends,fine=inputs(k,spec,g,r);old_fade,old_w=witness(spec,rows,old_ends)
 r4b=json.loads(rb.read_bytes());assert old_w==fine["mesh_witness"] and all(old_w[x]==r4b["actual_grass"][x] for x in old_w if x in r4b["actual_grass"])
 # The exact previous R4 raw contact proof fixes its original basal
 # triangle scope. No widening to hide visible blades by guessing.
 oldkey=[(a,keys[i]) for i,a in enumerate(AGES)]
 tri=None;baseline=None
 for n in (10,9,8,11,12):
  ix,_=local_face_triangles(len(keys[19]),off,flat,rids,trunk[:n][trunk[:n]>=0])
  end0,w0=contacts(spec,rows,ix,oldkey)
  prev=fine["new_actual_all_age_contact"]
  if w0["source_contact_ends_sha256"]==prev["source_contact_ends_sha256"] and w0["source_envelope_sha256"]==prev["source_envelope_sha256"] and w0["source_contact_samples"]==prev["source_contact_samples"]:
   tri=ix;baseline={"actual_prior_exact_basal_ring_count":n,"actual_prior_raw_contact_proof_exact":True,"actual_prior_triangles":len(ix),"prior_contact":w0};break
  print(k,"prior exact contact scope trial",n,w0["source_contact_ends_sha256"],flush=True)
 if tri is None:raise RuntimeError("actual previous R4 raw curved grass envelope source proof mismatch; no new turf contact claim")
 print(k,"prior exact contact",baseline["actual_prior_exact_basal_ring_count"],flush=True)
 gp=HERE/f"{k}-r5-rounded-original-root-body-all-age-stock-proof.json";proof=json.loads(gp.read_bytes());expected={q["index"]:q["candidate_sha256"] for q in proof["all_age_witnesses"] if q["kind"]=="saved_key"};assert not proof["failures"]
 newkeys=[]
 for i,a in enumerate(AGES):
  v=keys[i];orig=load_original_subset(k,roots,v,i);z,_=geom.reshape(v,orig,roots,meta,a,k)
  assert dig(z)==expected[i],"exact managed replay of independent stock rounded-root source key"
  newkeys.append((a,z))
 new0,contact=contacts(spec,rows,tri,newkeys)
 final=np.minimum(old_ends,new0);records=[]
 for i,(x,y) in enumerate(zip(old_ends,final)):
  if y<x:records.append([int(rows[i][0]),int(rows[i][1]),float(x),float(y)])
 assert np.array_equal(apply_records(rows,old_ends,records),final)
 new_fade,new_w=witness(spec,rows,final)
 assert all(new_w[x]==old_w[x] for x in old_w if x!="fade_sha256") and np.all(new_fade<=old_fade)
 data={"schema":"anuxeve.rare-tree.r5-rounded-root-existing-turf-contact-proof.v1","species":k,"actual_r4_parent_master_sha256":R4[k]["encoded_sha"],"actual_r4_parent_stock_readback_sha256":R4[k]["readback_sha"],"actual_r5_source_geometry_proof_sha256":sh(gp),"actual_exact_old_r4_raw_contact_replayed":baseline,"actual_new_rounded_root_source_contact":contact,"actual_old_native_mesh_witness":old_w,"future_native_mesh_witness":new_w,"earlier_actual_blade_contact_records":records,"actual_earlier_updated_blades":len(records),"actual_native_changed_grass_fade_vertices":int(np.count_nonzero(old_fade!=new_fade)),"future_full_source_contact_end_sha256":dig(final),"all_old_rooted_grass_coordinates_origins_faces_roles_and_far_exact":True,"scope":"Actual older original R4 fine grass complete same physical source geometry, earlier contact with actual R5 root triangles projected conservative wind envelope only. All native prior blade IDs, positions, donor roles/clock graph and earlier fade protected. Finite source samples, no native evaluated visibility or art guarantee."}
 out=HERE/f"{k}-r5-actual-existing-turf-contact-proof.json"
 with out.open("x") as f:json.dump(data,f,sort_keys=True,indent=2)
 print(k,"turf",out.name,sh(out),"new earlier blades",len(records),flush=True)
if __name__=="__main__":main(sys.argv[1])
