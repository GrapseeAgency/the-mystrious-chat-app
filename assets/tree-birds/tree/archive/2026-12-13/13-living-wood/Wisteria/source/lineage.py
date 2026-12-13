"""Verify inherited signatures and disclose every sampled continuation difference."""
import json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((p/'verified.json').read_text());new=json.loads(Path('verified.json').read_text())
assert h(p/'Wisteria-Kasumi.blend')==old['sha256']=='a4c726844cad2799d86adf5106a0fb04888a19303930ed31c4078420f2603e96'
assert h(Path('Wisteria-Kioku.blend'))==new['sha256']
assert h(p/'primary-growth.csv')==h(Path('primary-growth.csv'))
assert old['arm_births']==new['arm_births'] and old['primary_roots']==new['primary_roots']
assert set(old['frames']).issubset(new['frames'])
rows=[];maxdelta=0.;overlap=[]
for f,d in old['frames'].items():
 a=new['frames'][f]
 delta={k:a['counts'].get(k,0)-d['counts'].get(k,0) for k in sorted(set(d['counts'])|set(a['counts']))}
 delta={k:x for k,x in delta.items() if x}
 assert set(delta)<=set(['18']),(f,delta)
 assert d['primary_diameter_mm_at_84mm']==a['primary_diameter_mm_at_84mm']
 assert d['crown_arms']==a['crown_arms']
 assert sorted(d['text_box_vertex_hits'])==sorted(a['text_box_vertex_hits']),(f,'text-box test changed')
 if a['text_box_vertex_hits']:overlap.append(int(f))
 diff=[round((u-v)*scale,4) for u,v,scale in zip(a['insets']['21'],d['insets']['21'],[752,1483,752,1483])]
 maxdelta=max(maxdelta,max(map(abs,diff)))
 assert max(map(abs,diff))<20.0,(f,diff)
 rows.append(dict(frame=int(f),profile_delta_px_LTRB=diff,change_in_visible_counts_by_collection=delta))
result={'source_SHA256':old['sha256'],'current_SHA256':new['sha256'],'inherited_527_pose_primary_growth_csv_SHA256':h(p/'primary-growth.csv'),'arm_births':new['arm_births'],'compared':len(rows),'matching_control_vertex_overlays':overlap,'maximum_abs_inset_change_px':maxdelta,'interpretation':'Fractions rounded by the original geometry reports, multiplied by the 752 × 1483 viewport. Original fixed cameras; only 18 (training cut seals) may add visible objects. Not a pixel or shading comparison.','poses':rows}
Path('lineage.json').write_text(json.dumps(result,indent=2))
print('Verified',len(rows),'common poses, maximum profile edge change in px:',maxdelta)
