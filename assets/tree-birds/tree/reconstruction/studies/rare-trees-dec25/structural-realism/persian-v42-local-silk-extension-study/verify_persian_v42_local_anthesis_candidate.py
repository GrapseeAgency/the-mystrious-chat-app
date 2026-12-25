"""Pure independent target replay, no Blender execution or output writes."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
base=Path(sys.argv[1]);folder=Path(sys.argv[2])
def fd(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=folder/'actual-floret-and-dry-wood-census.py'
compact=folder/'actual-floret-and-dry-wood-census-compact.json'
kernel=folder/'local_silk_filament_extension_kernel.py'
pure=folder/'actual-local-silk-extension-pure-witness.json'
assert fd(source)=='1ce424f5e40e9e0f56e1718b5c973afc0fec4b79e08d3668431c3de09ae0d256'
assert fd(compact)=='39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389'
assert fd(kernel)=='bb8387404ad74bd488ea8f307021ee209803df10c3e7e57210e91ca6b65c2027'
assert fd(pure)=='ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817'
w=json.loads(compact.read_text());r=json.loads(pure.read_text());selected={}
for q in w['potential_front_flower_macro_sources']:selected.setdefault(q['variant'],q)
assert len(selected)==6
expected={q['actor']:q for q in r['actual_candidate_rows']}
assert set(expected)=={q['name']for q in selected.values()}
s=source.read_text().split('\nparent={}\n')[0];assert 'def donor(' in s and 'def mesh_info(' in s
sys.argv=[sys.argv[0],str(base),'persian-silk-tree']
ns={'__name__':'pinned_native_survey'}
exec(compile(s,source.name,'exec'),ns)
k={'__name__':'pinned_local_silk'}
exec(compile(kernel.read_text(),kernel.name,'exec'),k)
out=[]
for variant,q in selected.items():
 o=ns['objs'][q['name']]
 m=ns['by'][ns['val'](o,ns['OB'],'*data')]
 v,e,mat,loops,po=ns['mesh_info'](m)
 targets,proof=k['plan'](v,variant,mat,loops,po)
 dates,y=k['timing'](q['first_growth_15_35_65_90_peak_last'],q['return_growth_15_35_65_90_peak_last'])
 old=expected[q['name']]
 assert [x['native_compact_target_sha256'] for x in proof['group_rows']]==[x['native_compact_target_sha256'] for x in old['actual_donor_native_topology']['group_rows']]
 assert proof['native_source_position_sha256']==old['actual_donor_native_topology']['native_source_position_sha256']
 assert proof['all_first_stamen_rings_exact'] and proof['original_peduncle_and_calyx_vertices_exact']
 assert hashlib.sha256(y.tobytes()).hexdigest()==old['actual_native_timing_target_sha256']
 assert np.allclose(proof['minimum_relative_triangle_area_through_local_blend'],old['actual_donor_native_topology']['minimum_relative_triangle_area_through_local_blend'],atol=1.e-8)
 out.append({'actor':q['name'],'variant':variant,'all_exact_target_hashes_and_actual_source_clock_match':True})
print(json.dumps({'actual_master_sha256':ns['M'],'actual_six_head_exact_target_replay':out,'no_native_launch':True},ensure_ascii=False))
