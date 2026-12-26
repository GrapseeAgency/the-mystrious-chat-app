"""Native author-side exact original true-root coordinate record loader.
No second loaded native master, raw decoder, external dependency or writer.
The outer exact manifest pins each actual discrete original source age.
"""
import hashlib,json,numpy as np
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def load_subset(stage,k,roots,old,index,manifest):
 if index<13:return old
 n=f"{k}-actual-original-root-body-record-manifest.json";p=stage/n;b=p.read_bytes();assert len(b)==manifest["files"][n]["bytes"] and hashlib.sha256(b).hexdigest()==manifest["files"][n]["sha256"]
 m=json.loads(b);ids=np.asarray([int(v) for r in roots for row in r["rings"] for v in row],dtype=np.int32)
 assert len(ids)==7*13*14 and len(np.unique(ids))==len(ids) and m["actual_original_root_vertex_ids"]==ids.tolist() and m["actual_original_root_index_sha256"]==digest(ids)
 assert m["species"]==k and m["actual_r4_parent_master_sha256"]==manifest["actual_parents"][k]["master"]["sha256"]
 z=m["records"][str(index)];n=z["file"];assert manifest["files"][n]=={q:z[q] for q in ("bytes","sha256")}
 v=(stage/n).read_bytes();assert len(v)==z["bytes"] and hashlib.sha256(v).hexdigest()==z["sha256"]
 a=json.loads(v);xyz=np.asarray(a["original_root_coordinates_f32"],dtype=np.float32)
 assert a["species"]==k and a["age"]==AGES[index] and a["index"]==index and a["original_native_root_index_sha256"]==digest(ids) and a["original_native_full_key_sha256"]==m["actual_source_original_body"]["actual_exact_original_key_sha256s"][index-13] and xyz.shape==(len(ids),3) and digest(xyz)==a["actual_original_root_subset_sha256"]
 result=old.copy();result[ids]=xyz;return result
