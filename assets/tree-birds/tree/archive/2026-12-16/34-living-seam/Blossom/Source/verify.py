"""Validate the recorded native audits and exact editable bytes offline."""
from pathlib import Path
import json,hashlib,sys
A=Path(sys.argv[1]if len(sys.argv)>1 else Path(__file__).resolve().parents[1])
P=A/'Audit'
def read(n):return json.loads((P/n).read_text())
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
views={}
for b in ('Studio','Profile'):
    f=A/f'Yoshino-Living-Seam-{b}.blend';D=sha(f);conf=read(b+'-build.json')
    assert conf['output_sha256']==D and conf['output_bytes']==f.stat().st_size
    assert conf['cage_points']==176 and conf['unchanged_opening_frame']==1 and conf['full_strength_frame']==6
    inherited=None;rows={}
    for part,count in (('heel',11),('crown',9),('year',9)):
        j=read(b+'-'+part+'.json')
        assert j['input_sha256']==conf['incoming_sha256'] and j['output_sha256']==D
        assert j['stage']==part and len(j['rows'])==count
        if inherited:assert inherited==j['exact_inherited']
        inherited=j['exact_inherited']
        for r in j['rows']:
            assert r['frame'] not in rows
            rows[r['frame']]=r
    subject='Original autumn leaves | What Winter Keeps'
    assert len(rows)==29
    preserved={k:rows[k]['counts'][subject]for k in (1549,1567,1623,1702)}
    assert preserved=={1549:5850,1567:5850,1623:5846,1702:883}
    assert rows[1]['max_tuck_mm']==0.
    active=[r for r in rows.values()if r['age']<69.9994]
    old_pose=[r for r in rows.values()if r['age']>=69.9994]
    assert all((x['current_native_vertices']==0 and x['previous_native_vertices']>0)for x in old_pose)
    assert all(x['current_native_vertices']==x['previous_native_vertices'] for x in active)
    assert min(min(x['current_contacts']) for x in active)>0,[(x['frame'],x['current_contacts'])for x in active]
    stages={}
    for k in (7,40):
        q=rows[k]
        assert q['stock']['sample_count']>=230 and q['stock']['after_p90_mm']<.03 and q['stock']['before_p90_mm']>.23
        assert q['stock']['after_above_020_mm']==0 and q['stock']['before_above_020_mm']>35
        stages[k]={'stock':q['stock'],'scion':q['scion'],'max_tuck_mm':q['max_tuck_mm']}
    views[b]=dict(file=f.name,sha256=D,bytes=f.stat().st_size,native_dates=len(rows),active_contacts=len(active),
       earliest_culled_frame=min(x['frame']for x in old_pose),opened_original_pose_mm=rows[1]['max_tuck_mm'],
       max_measured_tuck_mm=max(x['max_tuck_mm']for x in active),collar_samples=stages,litter_winter_return=preserved,
       original_tree=inherited)
w=read('Matched-Optics.json')
assert w['native_matched'] and len(w['rows'])==3
assert next(r for r in w['rows'] if r['frame']==1)['max_channel_change']<=1
for r in w['rows']:
    assert r['new_source_sha256']==views['Studio']['sha256']
    assert r['earlier']['matrix']==r['current']['matrix'] and r['earlier']['optics']==r['current']['optics']
if (P/'Phone-Optics.json').is_file():
    p=read('Phone-Optics.json');assert p['source_sha256']==views['Profile']['sha256'] and len(p['frames'])==8
print(json.dumps({'views':views,'native_matched_three_loupes':True},indent=2))
