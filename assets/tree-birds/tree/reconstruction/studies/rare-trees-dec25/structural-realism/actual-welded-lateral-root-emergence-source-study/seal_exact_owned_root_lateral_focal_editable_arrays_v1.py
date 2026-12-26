"""Materialize actual focal-pass NEW root vertices and exact replacement
surface topology, with unchanged existing original root vertices
referenced by pinned native source archive. These are concrete editable
geometry/absolute-key source payloads, not accepted native source yet.
Only a separately fully verified single-site proof can authorize future
native author, never the focal source by itself.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np

def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 assert not p.exists()and p.parent.is_dir()and not p.is_symlink()
 with p.open('x',encoding='utf-8')as f:json.dump(x,f,ensure_ascii=False,separators=(',',':'))
def main(base,sp,plan,pin,source,source_pin,out):
 assert sha(plan)==pin and sha(source)==source_pin and not out.exists()and out.parent.is_dir()
 J={'__name__':'root_exact_focal_key_source'};exec(compile(source.read_bytes(),source.name,'exec'),J);_,G,rk,K,SAT,soil,D,old,crest,C=J['bind'](base,sp);P=read(plan);assert P['species_slug']==sp and P['source_exact_native_master_sha256']==G['source_current_native_master_sha256'];R=P['actual_source_focal_candidates'];assert R
 out.mkdir();members=[]
 for row in R:
  i=row['actual_original_root_owner'];f=row['actual_original_socket_face_index'];F,keep,new,socket=K['topology'](f);assert list(socket)==row['actual_original_socket_old_vertex_indices'];
  for case,data in (('original',old),('separate_crest_and_cap_source',crest)):
   V=J['make_native_keys'](data,D,i,f,row['actual_buried_birth_source_frame'],row['actual_source_mature_branch_growth_frame'],row['source_geometry_parameters'],K);assert hd(V)==row['source_old_and_crest_candidate_native_absolute_key_payload_sha256'][case] and np.array_equal(V[:,:K['OLD']],data[i].reshape(len(D),K['OLD'],3));newV=V[:,K['OLD']:];file=out/('root-%02d-%s-focal-native-source-keys.json'%(i,case));write(file,dict(scope='Concrete native absolute-key/closed welded socket mesh source for one existing original root, focal source only. Exact source original parent root coordinates remain in prior archive and original native scene. New appended vertex coordinates are real source candidate. Full all-age proof, unrelated organ/contact and native actual verified gate needed before author.',species_slug=sp,source_current_native_master_sha256=P['source_exact_native_master_sha256'],source_current_native_author_sha256=P['source_native_author_sha256'],exact_focal_plan_sha256=pin,exact_focal_plan_source_sha256=source_pin,exact_native_root_original_ring_archive_sha256=sha(rk),source_upstream_root_geometry_case=case,actual_existing_owner_axis=i,actual_prior_root_vertex_count=K['OLD'],actual_original_shared_socket_quad_boundary_ids=list(socket),actual_original_removed_face_index=f,actual_native_exact_root_helper_face_lists=[list(q)for q in F],exact_old_original_root_vertices_float32_archive_sha256=hd(data[i]),exact_new_native_full_absolute_key_vertex_payload_sha256=hd(V),exact_new_only_native_source_absolute_key_payload_sha256=hd(newV),actual_old_original_native_source_key_dates=D.tolist(),actual_tiny_root_source_fully_buried_switch_frame=row['actual_fully_buried_new_topology_switch_source_frame'],actual_new_only_local_native_source_absolute_key_xyz_m=newV.tolist(),actual_native_author_held=True));members.append(dict(path=file.name,sha256=sha(file),bytes=file.stat().st_size,actual_original_axis=i,upstream_case=case,exact_full_native_shape_payload_sha256=hd(V)))
 write(out/'actual-root-lateral-focal-editable-geometry-source-receipt.json',dict(scope='Actual focal-pass new-only geometry coordinates and exact attached closed topology. Source author-ready ONLY after an independent full physical and actual native input gate; no native/binary or rendered proof.',species_slug=sp,exact_focal_plan_sha256=pin,exact_focal_plan_source_sha256=source_pin,actual_new_readable_source_members=members,actual_no_native_launch_or_save=True))
if __name__=='__main__':
 assert len(sys.argv)==8;main(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),sys.argv[4],Path(sys.argv[5]),sys.argv[6],Path(sys.argv[7]))
