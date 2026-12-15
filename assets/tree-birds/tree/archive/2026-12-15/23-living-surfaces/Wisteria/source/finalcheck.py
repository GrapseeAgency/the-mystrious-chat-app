"""Compare the whole inherited growth calendar on both native saves."""
import hashlib,json,sys
from pathlib import Path
R=Path(sys.argv[1]); C=Path('.')
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def j(b,p):return json.loads((b/p).read_text())
v=h(C/'Wisteria-Clasp.blend');u=h(R/'Wisteria-Grain.blend')
assert u=='bd7b08f4c2648afdd4a71cb6226a8d8e893d3162859243cbcb4b5511216d4c09'
a=j(R,'grain-identity.json');b=j(C,'clasp-identity.json')
assert a['master_sha256']==u and b['master_sha256']==v
assert a['hashes']==b['hashes'] and a['counts']==b['counts']
a=j(R,'verified.json');b=j(C,'verified.json')
assert a['sha256']==u and b['sha256']==v
assert b['frames'].keys()==a['frames'].keys()
records=[];novel=[]
for f,q in b['frames'].items():
 before=a['frames'][f]
 for k in ('counts','training_laterals_before_cut','crown_arms','compound_leaves','primary_diameter_mm_at_84mm','visible_seeds','visible_husks'):assert before[k]==q[k],(f,k,q[k],before[k])
 before_mask=set(before['text_box_vertex_hits']);after_mask=set(q['text_box_vertex_hits'])
 if after_mask-before_mask:novel.append((int(f),sorted(after_mask-before_mask)))
 records.append({'frame':int(f),'prior_overlays':len(before_mask),'current_overlays':len(after_mask),'inset_changes_px':[round((r-q)*px,4) for r,q,px in zip(q['insets']['21'],before['insets']['21'],(752,1483,752,1483))]})
assert not b['frames']['726']['text_box_vertex_hits']
assert all(min(v)>0 for row in b['frames'].values()for v in row['insets'].values())
m=j(C,'lamina-readback.json');p=j(C,'recoil-readback.json')
r=j(C,'repack-check.json')
assert r['master_sha256']==v and p['master_sha256']==r['original_sha256']
assert m['master_sha256']==v
assert p['seeds']==204 and p['fruits']==68
assert not any(p['overlaps'].get(k+'_outer')for k in ('closed','last_contact','before_switch','held','cast'))
summary={'master_sha256':v,'prior_sha256':u,'same_curve_and_geometry_signatures':j(C,'clasp-identity.json')['hashes'],
    'sampled_landmarks':len(records),'gauges':len((C/'primary-growth.csv').read_text().splitlines())-1,
    'phone_reference_new_overlays':novel,'records':records,'scope':'Inherited control meshes and curves; render-only blade rounding and the own local valve motion are checked separately. The UI is an offline Blender mockup, not a native app.'}
assert h(C/'primary-growth.csv')==h(R/'primary-growth.csv')
(C/'clasp-lineage.json').write_text(json.dumps(summary,indent=2)+'\n')
print('LINEAGE',len(records),summary['gauges'],len(novel))
