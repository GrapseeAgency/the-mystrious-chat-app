"""Merge a complete disjoint set of native evaluated camera audits."""
from pathlib import Path
import sys,json,numpy as np
d=Path('.')
p=sorted((json.loads(a.read_text())for a in d.glob('whole-profile-*.json')),key=lambda x:x['ordinal_range'][0])
assert p
confirmed=json.loads((Path(sys.argv[1])/'verified.json').read_text())
meta=('sha256','scene','active_mesh_objects','v10_objects','plant_objects','adult_leaflet_range','source_blob','primary_roots','native_frame_range','arm_births')
result=dict(p[0]);result.pop('ordinal_range')
f={};start=0;before_counts=p[0]['phone_cameras']
for a in p:
    assert a['ordinal_range'][0]==start
    start=a['ordinal_range'][1]
    assert all(a[k]==result[k]for k in meta)
    assert a['phone_cameras'].keys()==before_counts.keys()
    for k in before_counts:
        assert {u:v for u,v in a['phone_cameras'][k].items() if u!='minimum_LTRB'}=={u:v for u,v in before_counts[k].items() if u!='minimum_LTRB'}
    assert not f.keys()&a['frames'].keys();f.update(a['frames'])
assert start==len(f)==155 and list(f)==list(confirmed['frames'])
for key in result['phone_cameras']:
    lens=key[:2];result['phone_cameras'][key]['minimum_LTRB']=np.min([v['insets'][lens]for v in f.values()],axis=0).tolist()
result['frames']=f
gauges=[x['primary_diameter_mm_at_84mm']for x in f.values()]
assert all(gauges[i]<=gauges[i+1]+.001 for i in range(len(gauges)-1))
arms=[x['crown_arms']for x in f.values()]
assert set(arms)==set(range(7)) and arms==sorted(arms)
assert f['163']['compound_leaves']==0
assert f['726']['compound_leaves']==712 and f['726']['counts']['04']==179
assert f['726']['text_box_vertex_hits']==[]
assert f['978']['compound_leaves']==0 and f['1084']['compound_leaves']==720
assert min(v for z in f.values()for q in z['insets'].values()for v in q)>0
Path('verified.json').write_text(json.dumps(result,indent=2)+'\n')
print('All 155 native camera dates, including the ending',max(map(int,f)),flush=True)
