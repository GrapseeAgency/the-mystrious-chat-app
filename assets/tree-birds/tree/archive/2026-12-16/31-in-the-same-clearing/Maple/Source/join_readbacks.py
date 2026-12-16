import json
from pathlib import Path
d=Path(__file__).resolve().parent.parent/'checks'
read=lambda n:json.loads((d/(n+'.json')).read_text())
a=read('native-optics');b=read('native-tissue-early');c=read('native-tissue-late')
for k in ('output_sha256','parent_sha256'):assert a[k]==b[k]==c[k]
assert b['unchanged_old_strips']==c['unchanged_old_strips']
a.update(original_tissue_points_compared=sum(x['original_tissue_points_compared'] for x in (b,c)),
 maximum_changed_original_tissue_mm=max(x['maximum_changed_original_tissue_mm'] for x in (b,c)),
 native_tissue_sampled_date_pairs=sum(x['native_tissue_sampled_date_pairs'] for x in (b,c)),
 matched_original_leaf_instance_matrices=c['matched_original_leaf_instance_matrices'],
 maximum_original_leaf_matrix_delta=c['maximum_original_leaf_matrix_delta'],
 inherited_wood_movement=dict(b['inherited_wood_movement'],**c['inherited_wood_movement']),
 unchanged_old_strips=b['unchanged_old_strips'])
(d/'native-readback.json').write_text(json.dumps(a,indent=2,ensure_ascii=False))
print('CLEARING COMPLETE REOPENED READBACK',a['original_tissue_points_compared'],a['maximum_changed_original_tissue_mm'],a['locked_pose_count'])
