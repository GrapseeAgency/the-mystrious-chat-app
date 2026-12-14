"""Verify inherited signatures and disclose every sampled continuation difference."""
import json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((p/'verified.json').read_text());new=json.loads(Path('verified.json').read_text())
assert h(p/'Wisteria-Hikari.blend')==old['sha256']=='8894c3e2bee52ced989f1d35f4b135e53e8062f0b56ca966af08a5e54faa19a5'
assert h(Path('Wisteria-Fuji.blend'))==new['sha256']
assert h(p/'primary-growth.csv')==h(Path('primary-growth.csv'))
assert old['arm_births']==new['arm_births'] and old['primary_roots']==new['primary_roots']
assert set(old['frames']).issubset(new['frames'])
rows=[];maxdelta=0.;overlap=[]
for f,d in old['frames'].items():
 a=new['frames'][f]
 delta={k:a['counts'].get(k,0)-d['counts'].get(k,0) for k in sorted(set(d['counts'])|set(a['counts']))}
 delta={k:x for k,x in delta.items() if x}
 assert not delta,(f,delta)
 assert d['primary_diameter_mm_at_84mm']==a['primary_diameter_mm_at_84mm']
 assert d['crown_arms']==a['crown_arms']
 assert sorted(d['text_box_vertex_hits'])==sorted(a['text_box_vertex_hits']),(f,'text-box test changed')
 if a['text_box_vertex_hits']:overlap.append(int(f))
 diff=[round((u-v)*scale,4) for u,v,scale in zip(a['insets']['21'],d['insets']['21'],[752,1483,752,1483])]
 maxdelta=max(maxdelta,max(map(abs,diff)))
 assert max(map(abs,diff))<20.0,(f,diff)
 rows.append(dict(frame=int(f),profile_delta_px_LTRB=diff,change_in_visible_counts_by_collection=delta))
result={'source_SHA256':old['sha256'],'current_SHA256':new['sha256'],'inherited_527_pose_primary_growth_csv_SHA256':h(p/'primary-growth.csv'),'arm_births':new['arm_births'],'compared':len(rows),'matching_control_vertex_overlays':overlap,'maximum_abs_inset_change_px':maxdelta,'interpretation':'Fractions rounded by the original geometry reports, multiplied by the 752 × 1483 viewport. Original fixed cameras; all object counts unchanged. Not a pixel or shading comparison.','poses':rows}
Path('lineage.json').write_text(json.dumps(result,indent=2))
print('Verified',len(rows),'common poses, maximum profile edge change in px:',maxdelta)

ref=p/'hikari-runners.json'
a=json.loads(ref.read_text());b=json.loads(Path('fuji-runners.json').read_text())
assert a['master_sha256']==old['sha256'] and b['master_sha256']==new['sha256']
for k in ('shoots','leaves','intersections'):assert a[k]==b[k],k
result['retained_runner_checks']='Four shoots; 24 leaf identities, visibility tracks, mesh digests, nine dates of wood contact.'
a=json.loads(Path('hikari-petals.json').read_text());b=json.loads(Path('fuji-petals.json').read_text())
assert a['master']==old['sha256'] and b['master']==new['sha256']
for k in ('lineage','axes','count','donor_full_banners','endpoint_pivots','calendars'):assert a[k]==b[k],k
for k in ('midway_ratio','seating','pairs','surface_orientation'):
 result[k]={'Hikari':a[k],'Fuji':b[k]}
assert a['seating']['behind_first_plane'] > 0 and b['seating']['behind_first_plane']==0
assert a['midway_ratio']['median']<.39 and b['midway_ratio']['median']>.91
Path('lineage.json').write_text(json.dumps(result,indent=2))
