"""Verify inherited signatures and disclose every sampled continuation difference."""
import json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((p/'verified.json').read_text());new=json.loads(Path('verified.json').read_text())
assert h(p/'Wisteria-Nebari.blend')==old['sha256']=='15356d3fce363fe67a26bd8025a59ca7dc1010a33867d8a58001e4ef7235ebb5'
assert h(Path('Wisteria-Hikari.blend'))==new['sha256']
assert h(p/'primary-growth.csv')==h(Path('primary-growth.csv'))
assert old['arm_births']==new['arm_births'] and old['primary_roots']==new['primary_roots']
assert set(old['frames']).issubset(new['frames'])
rows=[];maxdelta=0.;overlap=[]
for f,d in old['frames'].items():
 a=new['frames'][f]
 delta={k:a['counts'].get(k,0)-d['counts'].get(k,0) for k in sorted(set(d['counts'])|set(a['counts']))}
 delta={k:x for k,x in delta.items() if x}
 assert set(delta)<=set(['20']),(f,delta)
 assert d['primary_diameter_mm_at_84mm']==a['primary_diameter_mm_at_84mm']
 assert d['crown_arms']==a['crown_arms']
 assert sorted(d['text_box_vertex_hits'])==sorted(a['text_box_vertex_hits']),(f,'text-box test changed')
 if a['text_box_vertex_hits']:overlap.append(int(f))
 diff=[round((u-v)*scale,4) for u,v,scale in zip(a['insets']['21'],d['insets']['21'],[752,1483,752,1483])]
 maxdelta=max(maxdelta,max(map(abs,diff)))
 assert max(map(abs,diff))<20.0,(f,diff)
 rows.append(dict(frame=int(f),profile_delta_px_LTRB=diff,change_in_visible_counts_by_collection=delta))
result={'source_SHA256':old['sha256'],'current_SHA256':new['sha256'],'inherited_527_pose_primary_growth_csv_SHA256':h(p/'primary-growth.csv'),'arm_births':new['arm_births'],'compared':len(rows),'matching_control_vertex_overlays':overlap,'maximum_abs_inset_change_px':maxdelta,'interpretation':'Fractions rounded by the original geometry reports, multiplied by the 752 × 1483 viewport. Original fixed cameras; only 20 (axillary buds) may add visible objects. Not a pixel or shading comparison.','poses':rows}
Path('lineage.json').write_text(json.dumps(result,indent=2))
print('Verified',len(rows),'common poses, maximum profile edge change in px:',maxdelta)
ref=Path('nebari-runners.json')
if ref.is_file():
 a=json.loads(ref.read_text());b=json.loads(Path('hikari-runners.json').read_text())
 assert a['master_sha256']==old['sha256'] and b['master_sha256']==new['sha256']
 for k in ('shoots','leaves'):assert a[k]==b[k],k
 summary={}
 for title,src in [('Nebari',a),('Hikari',b)]:
  r=list(src['intersections'].values())
  summary[title]={'compound_leaf_observations':sum(x['leaves'] for x in r),'touching_wood':sum(x['leaves_touching']for x in r),'triangle_pairs':sum(x['intersecting_pairs']for x in r)}
 assert summary['Nebari']['touching_wood']>summary['Hikari']['touching_wood']
 result['sampled_intersections']=summary
 result['identity_checks']='Compared the 4 parent pivots, their 7-key growth clocks and breeze tracks; all 24 leaf identities, shape hashes and visibility tracks preserved.'
 Path('lineage.json').write_text(json.dumps(result,indent=2))
 print('Contact improvement:',summary)
