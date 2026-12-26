"""Pure source field author from narrow exact actual native donor inputs;
four-dimensional source group opening, shape fields only. No further
Blender decode, native launch or render. Each actual variant immutable
mature donor and original tissue attachments verified.
"""
from pathlib import Path
import json,hashlib,numpy as np,sys
assert len(sys.argv)==5
base=Path(sys.argv[1]);slug=sys.argv[2];out=Path(sys.argv[3]);variant_only=int(sys.argv[4]);assert slug=='silk'and variant_only==5
root=base/'structural-realism';folder=root/'actual-shared-flower-anthesis-study';source=folder/('actual-'+slug+'-native-flower-inputs-v3-attempt1')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
r=source/'actual-native-flower-donor-and-actor-inputs-receipt.json';assert sha(r)=={'jac':'a894fc6e783e4eb3f7b7f5ce7b4e12337c170a9fc31503022947dfaebc359767','silk':'42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b'}[slug]
R=read(r);assert R['actual_source_original_geometry_unchanged']
p=folder/'shared_flower_anthesis_fields_v3.py';assert sha(p)=='a6cf3279c0b54bafac29efc3986771d2ec5980c4e11b2c4b191380f28812bb55';K={};exec(compile(p.read_bytes(),p.name,'exec'),K)
if slug=='silk':
 prev=root/'persian-v42-local-silk-extension-study';pk=prev/'local_silk_filament_extension_kernel.py';pw=prev/'actual-local-silk-extension-pure-witness.json';assert sha(pk)=='bb8387404ad74bd488ea8f307021ee209803df10c3e7e57210e91ca6b65c2027'and sha(pw)=='ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817'
 S={};exec(compile(pk.read_bytes(),pk.name,'exec'),S);old={x['variant']:x['actual_donor_native_topology']for x in read(pw)['actual_candidate_rows']}
assert out.parent.is_dir()and not out.exists();out.mkdir(mode=0o700)
reports=[]
for m in R['actual_six_original_native_donors']:
 if m['variant']!=variant_only:continue
 f=source/m['path'];assert sha(f)==m['sha256'];D=read(f);var=D['variant'];v=np.array(D['actual_vertices_xyz_float32_m'],dtype='f4');L=np.array(D['actual_native_corner_vertices'],dtype='i4');P=np.array(D['actual_native_face_offsets'],dtype='i4');M=np.array(D['actual_native_face_material_index'],dtype='i4')
 assert hd(v)==D['actual_native_source_position_sha256']and hd(L)==D['actual_native_corner_sha256']and hd(P)==D['actual_native_face_offsets_sha256']and hd(M)==D['actual_native_face_material_sha256']
 if slug=='silk':delta,g,proof=K['silk_field'](v,L,P,M,var,S,old[var])
 else:delta,g,proof=K['jac_field'](v,L,P,M,var)
 touched=np.any(delta!=0,axis=1)
 assert np.isfinite(delta).all()and np.max(np.abs(delta))<.035
 assert not touched[:6].any()and np.all(np.isin(g,[0,1,2]))
 areas=K['verify_samples'](v,delta,g,L,P);pts=np.flatnonzero(touched)
 # Actual shared geometry input field, no source position alteration.
 # Cohort fields are stored per point; zero delta preserves untouched
 # base, stalk, all older actual vertices. Mature phase1 is exact.
 a=np.asarray(K['ON'][g],dtype='f4');b=np.asarray(K['END'][g],dtype='f4')
 field=dict(scope='Actual source donor shared point-field compact offset and independent sampled local shape proof. No persistent mesh change, native Geometry Nodes author or visual result.',species_slug=slug,source_master_sha256=R['source_master_sha256'],variant=var,exact_original_donor_input_sha256=sha(f),exact_native_source_position_sha256=hd(v),exact_native_edge_vertices_sha256=D['actual_native_edge_vertices_sha256'],exact_native_corner_sha256=hd(L),exact_native_face_offset_sha256=hd(P),exact_native_face_material_sha256=hd(M),actual_original_native_material_slots=D['actual_native_material_slots'],actual_original_point_count=len(v),actual_changed_vertex_count=len(pts),actual_untouched_original_donor_vertices=len(v)-len(pts),actual_first_donor_peduncle_ring_exact=True,actual_candidate_sampled_native_surface_health_both_fans=areas,actual_species_opening_morphology_proof=proof,actual_mature_original_geometry_phase_one_byte_exact=True,actual_shared_sparse_compact_offset_indices=pts.tolist(),actual_shared_sparse_compact_delta_xyz_float32_m=delta[pts].tolist(),actual_shared_sparse_group_id=g[pts].tolist(),exact_full_point_compact_delta_sha256=hd(delta),exact_full_point_open_begin_float32_sha256=hd(a),exact_full_point_open_end_float32_sha256=hd(b),actual_shared_group_begin=K['ON'].tolist(),actual_shared_group_end=K['END'].tolist())
 q=out/('variant-%02d-shared-field.json'%var);q.write_text(json.dumps(field,ensure_ascii=False,separators=(',',':'))+'\n')
 reports.append(dict(variant=var,sha256=sha(q),path=q.name,bytes=q.stat().st_size,actual_original_vertices=len(v),actual_changed_vertices=len(pts),actual_morphology=proof,actual_surface_sampled_health=areas));print('Actual shared source anthesis field',slug,var,len(pts),proof.get('actual_whole_florets_selected',proof.get('actual_corolla_rim_florets_selected')),flush=True,file=sys.stderr)
q=dict(scope='Actual six existing native shared flower donor shape fields, species-specific exact old morphology and stationary original attachment tissue. Mature geometry exact phase1; sampled local surface/contact bounds, no full continuous collision or rendered proof. Actual actor-specific shared node phase author remains separate.',species_slug=slug,source_master_sha256=R['source_master_sha256'],source_author_sha256=R['source_author_sha256'],exact_actual_narrow_native_input_source_receipt_sha256=sha(r),exact_opening_field_kernel_sha256=sha(p),actual_single_unattempted_remaining_donor_field=reports,actual_all_original_native_source_unchanged=True,actual_all_shared_mature_geometry_phase_one_exact=True,actual_no_native_or_render=True)
f=out/'actual-native-shared-flower-fields-receipt.json';f.write_text(json.dumps(q,ensure_ascii=False,separators=(',',':'))+'\n');print('Actual single remaining native shared donor field prepared',slug,sha(f))
