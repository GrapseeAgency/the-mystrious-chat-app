"""Verify inherited signatures and disclose every sampled continuation difference."""
import json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((p/'verified.json').read_text());new=json.loads(Path('verified.json').read_text())
assert h(p/'Wisteria-Kasaneiro.blend')==old['sha256']=='3c61d12b805d1f6c6096646a0cb4fa745332efeb2d51c8565eb1813a2e8388d8'
assert h(Path('Wisteria-Aoba.blend'))==new['sha256']
assert h(p/'primary-growth.csv')==h(Path('primary-growth.csv'))
assert old['arm_births']==new['arm_births'] and old['primary_roots']==new['primary_roots']
assert set(old['frames']).issubset(new['frames'])
rows=[];maxdelta=0.;overlap=[];overlay_changes=[]
for f,d in old['frames'].items():
 a=new['frames'][f]
 delta={k:a['counts'].get(k,0)-d['counts'].get(k,0) for k in sorted(set(d['counts'])|set(a['counts']))}
 delta={k:x for k,x in delta.items() if x}
 assert not set(delta)-{'05','21'} and abs(delta.get('05',0))<=296 and 0<=delta.get('21',0)<=296,(f,delta)
 assert d['compound_leaves']==a['compound_leaves']
 assert d['primary_diameter_mm_at_84mm']==a['primary_diameter_mm_at_84mm']
 assert d['crown_arms']==a['crown_arms']
 was=set(d['text_box_vertex_hits']);now=set(a['text_box_vertex_hits'])
 if was!=now:overlay_changes.append(dict(frame=int(f),new=sorted(now-was),gone=sorted(was-now)))
 if a['text_box_vertex_hits']:overlap.append(int(f))
 diff=[round((u-v)*scale,4) for u,v,scale in zip(a['insets']['21'],d['insets']['21'],[752,1483,752,1483])]
 maxdelta=max(maxdelta,max(map(abs,diff)))
 assert max(map(abs,diff))<20.0,(f,diff)
 rows.append(dict(frame=int(f),profile_delta_px_LTRB=diff,change_in_visible_counts_by_collection=delta))
result={'source_SHA256':old['sha256'],'current_SHA256':new['sha256'],'inherited_527_pose_primary_growth_csv_SHA256':h(p/'primary-growth.csv'),'arm_births':new['arm_births'],'compared':len(rows),'current_control_vertex_overlays':overlap,'differences_in_text_box_test':overlay_changes,'maximum_abs_inset_change_px':maxdelta,'interpretation':'Fractions rounded by the original geometry reports, multiplied by the 752 × 1483 viewport. Original fixed cameras; visible counts differ only for the two collections spanning the handoff to the falling florets. Not a pixel or shading comparison.','poses':rows}
Path('lineage.json').write_text(json.dumps(result,indent=2))
print('Verified',len(rows),'common poses, maximum profile edge change in px:',maxdelta)

ref=p/'kasaneiro-runners.json'
a=json.loads(ref.read_text());b=json.loads(Path('aoba-runners.json').read_text())
assert a['master_sha256']==old['sha256'] and b['master_sha256']==new['sha256']
for k in ('shoots','leaves','intersections'):assert a[k]==b[k],k
result['retained_runner_checks']='Four shoots; 24 leaf identities, visibility tracks, mesh digests, nine dates of wood contact.'
a=json.loads(Path('kasaneiro-petals.json').read_text());b=json.loads(Path('aoba-petals.json').read_text())
assert a['master']==old['sha256'] and b['master']==new['sha256']
for k in ('lineage','axes','count','donor_full_banners','endpoint_pivots','calendars','other_flower_cages'):assert a[k]==b[k],k
for k in ('full_pose_pedicel_local_mm','aged_wing_tip_delta_mm','midway_ratio','seating','pairs','surface_orientation'):
 result[k]={'Kasaneiro':a[k],'Aoba':b[k]}
assert b['surface_orientation']['opposing_pairs_either_diagonal']<=a['surface_orientation']['opposing_pairs_either_diagonal']
assert a['seating']['behind_first_plane']==0 and b['seating']['behind_first_plane']==0
assert a['midway_ratio']['median']>.92 and b['midway_ratio']['median']>.91
a=json.loads(Path('kasaneiro-pinna.json').read_text());b=json.loads(Path('aoba-pinna.json').read_text())
assert a['master']==old['sha256'] and b['master']==new['sha256']
for k in ('objects','distinct_meshes','mesh_keys','leaflets','protected_runner_meshes','held_leaflets','leaf_and_shape_identity','shape_calendars','shaft_rings','blade_starts','key_quad_cells','unfolding_quad_cells'):
 assert a[k]==b[k],k
for k in ('tip_turn_degrees','width_ratio_91_to_42_percent_station','heel_ratio_09_to_42_percent_station','distal_flex_relative_to_base_local_mm','opposing_key_quads','opposing_unfolding_quads'):
 result[k]={'Kasaneiro':a[k],'Aoba':b[k]}
assert b['tip_turn_degrees']['median']>a['tip_turn_degrees']['median']*2
assert b['width_ratio_91_to_42_percent_station']['median']<a['width_ratio_91_to_42_percent_station']['median']
assert b['opposing_key_quads']<=a['opposing_key_quads']
assert b['opposing_unfolding_quads']<=a['opposing_unfolding_quads']
Path('lineage.json').write_text(json.dumps(result,indent=2))

a=json.loads(Path('kasaneiro-socket.json').read_text());b=json.loads(Path('aoba-socket.json').read_text())
assert a['master_sha256']==old['sha256'] and b['master_sha256']==new['sha256']
def sockets(d):
 out={}
 for item in d['samples']:
  misses=dict(item['no_proper_cut'])
  for name in item['referenced_names']:out[item['frame'],name]=misses.get(name,0.)
 return out
a=sockets(a);b=sockets(b);same=sorted(a.keys()&b.keys())
assert len(same)>480
r={'matched_poses':len(same),'previous_unconfirmed':sum(a[k]>0 for k in same),'current_unconfirmed':sum(b[k]>0 for k in same),'new_all_unconfirmed':sum(x>0 for x in b.values()),'new_all_probed':len(b),'worst_previous_unconfirmed_nearest_sample_mm':max(a[k]for k in same),'worst_current_unconfirmed_nearest_sample_mm':max(b.values())}
print('Render-smooth calyx seat',r)
result['pedicel_to_cup']=r
Path('lineage.json').write_text(json.dumps(result,indent=2))
assert r['current_unconfirmed']<=r['previous_unconfirmed']
