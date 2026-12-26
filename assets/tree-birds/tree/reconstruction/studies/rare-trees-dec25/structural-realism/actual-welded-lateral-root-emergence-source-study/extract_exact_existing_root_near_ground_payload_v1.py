"""One read-only, bounded pure extraction of already verified actual native
animated near-ground geometry. Reuses pinned ground parser up to exact
basis/pressure/corner/clock proof; no full repeated native ray audit, native
launch, shape change, or file write beyond stdout. Exact original root
surface local terrain retained, both old face triangulations available.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3 and sys.argv[2] in ('jac','silk')
base=Path(sys.argv[1]);sp=sys.argv[2];d=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=d/'audit_actual_bed_and_camera_rays.py';k=d/'opaque_continued_bed_kernel.py';q=d/('jacaranda-v33-actual-opaque-bed-candidate-proof.json'if sp=='jac'else'persian-v42-actual-bed-and-camera-limit-proof.json')
assert sha(p)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'and sha(k)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
assert sha(q)==('b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'if sp=='jac'else'a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad')
s=p.read_text();stop='\n# Native material data: exact selected substantive values and links.';assert s.count(stop)==1
sys.argv=[str(p),str(base),sp,str(k)];G={};exec(compile(s.split(stop)[0],p.name,'exec'),G)
R=json.loads(q.read_text());assert R['source_master_sha256']==G['M']and R['source_author_sha256']==G['A']
assert R['actual_source_native_relative_soil_shape_proof']==G['soil_key_proof'] and R['actual_source_ground_geometry']==G['geo0']
for lab,key in [('ground_vertex','basis'),('ground_corner_vertices','l'),('ground_face_offsets','off'),('ground_edge_vertices','e')]:assert R['actual_source_'+lab+'_sha256']==G['K']['digest'](G[key])
if sp=='jac':
 a=base/'cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/cerrado-jacaranda-native-v33-opaque-continued-bed-study.author.json';assert sha(a)=='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf';aa=json.loads(a.read_text());z=aa['local_opaque_continued_ground_study'];assert z['source_master_sha256']==G['M']and z['source_author_sha256']==G['A'] and z['actual_original_ground_mesh_and_two_relative_keys_ptrs_and_payloads_exact'] and z['actual_source_5_key_native_pressure_action_exact'] and z['actual_current_evaluated_native_ground_positions_exact'];cur=aa['sha256'];au=sha(a);assert cur=='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'
else:cur=G['M'];au=G['A']
# Store just actual full source basis/pressure/corner/offset and five-key
# old Bezier pressure path. This is readable actual geometry, not a new
# artificial ground. The next root-source computation need not unpack
# the full native parent again.
print(json.dumps(dict(scope='Read-only exact actual existing stock-proven full opaque-root-near soil basis/pressure keys and exact old native face order and old pressure action. No render, native launch, replacement soil or source mutation.',species_slug=sp,source_ground_original_master_sha256=G['M'],source_ground_original_author_sha256=G['A'],source_current_native_master_sha256=cur,source_current_native_author_sha256=au,exact_previous_ground_proof_sha256=sha(q),exact_source_ground_parser_sha256=sha(p),exact_source_ground_kernel_sha256=sha(k),actual_source_original_ground_mesh=G['mesh_name'],actual_original_ground_shape_basis_xyz=G['basis'].tolist(),actual_original_ground_relative_pressure_xyz=G['pressure'].tolist(),actual_original_ground_corner_vertices=G['l'].tolist(),actual_original_ground_face_offsets=G['off'].tolist(),actual_old_ground_pressure_bezier_control_points=G['kk'].tolist(),actual_old_ground_pressure_values_sha256=G['soil_key_proof']['source_native_pressure_curve_all_840_values_sha256'],actual_old_ground_relative_shape_key_rows=G['key_records'],actual_original_ground_vertex_sha256=R['actual_source_ground_vertex_sha256'],actual_original_ground_corner_vertices_sha256=R['actual_source_ground_corner_vertices_sha256'],actual_original_ground_face_offsets_sha256=R['actual_source_ground_face_offsets_sha256'],actual_original_ground_minimum_z_m=float(G['basis'][:,2].min()),actual_original_ground_maximum_z_m=float(G['pressure'][:,2].max()),actual_no_native_launch_or_save=True),ensure_ascii=False,separators=(',',':')))
