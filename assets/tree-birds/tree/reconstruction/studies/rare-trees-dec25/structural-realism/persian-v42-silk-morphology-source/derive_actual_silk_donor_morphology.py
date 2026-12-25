"""Derived exact actual Persian local donor anatomy metrics.
Requires full JSON stdout from the already pinned successful native-only
SDNA census, plus its actual compact proof. No Blender or image work.
"""
import sys,json,hashlib,math
from pathlib import Path
full=Path(sys.argv[1]);compact=Path(sys.argv[2])
with compact.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389'
a=json.loads(full.read_text());b=json.loads(compact.read_text())
for k in ('source_master_sha256','source_author_sha256','flowers','corrected_wood_archive_sha256'):
 assert a[k]==b[k]
assert a['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert len(a['actual_donors'])==len(b['actual_donors'])==6
rows=[]
for d,z in zip(a['actual_donors'],b['actual_donors']):
 assert d['variant']==z['variant'] and d['native_position_sha256']==z['native_position_sha256']
 for k in ('native_edge_vertices_sha256','native_face_material_sha256','native_corner_vertices_sha256','native_face_offsets_sha256'):
  assert d[k]==z[k]
 r=d['actual_floret_rows'];assert len(r)==z['actual_florets']
 p=[x['actual_calyx_centers'][0]for x in r]
 span=max(math.dist(x,y) for x in p for y in p)
 lengths=[sum(math.dist(x,y)for x,y in zip(q['actual_calyx_centers'][:-1],q['actual_calyx_centers'][1:])) for q in r]
 n=[q['native_filament_count']for q in r];assert sum(n)==z['actual_filament_tubes']
 rows.append(dict(variant=z['variant'],actual_existing_florets=len(r),actual_native_floret_green_base_pairwise_span_mm=span*1000,actual_green_tube_centerline_length_mm_min=min(lengths)*1000,actual_green_tube_centerline_length_mm_max=max(lengths)*1000,actual_filaments_per_floret_min=min(n),actual_filaments_per_floret_max=max(n),actual_florets_below_24_filaments=sum(x<24 for x in n),actual_total_filament_tubes=z['actual_filament_tubes'],actual_local_head_bounds_m=z['native_head_bounds_local_m'],actual_filament_centerline_lengths_mm_min_median_max=[z['actual_filament_centerline_length_m_quantiles_0_5_50_95_100'][i]*1000 for i in (0,2,4)]))
assert sum(x['actual_existing_florets']for x in rows)==84 and sum(x['actual_florets_below_24_filaments']for x in rows)==67
print(json.dumps(dict(actual_native_donor_morphology=rows,scope='Actual source geometry metrics derived from already verified full native SDNA donor census; not a new botanical specimen or render.'),ensure_ascii=False,indent=2))
