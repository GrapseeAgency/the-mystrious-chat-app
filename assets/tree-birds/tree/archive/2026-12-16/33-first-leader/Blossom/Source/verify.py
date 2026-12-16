"""Verify the permanent editable and numerical/native receipts, without Blender."""
from pathlib import Path
import hashlib,json,sys
A=Path(sys.argv[1]if len(sys.argv)>1 else Path(__file__).resolve().parents[1])
P=A/'Audit'
def get(n):
    return json.loads((P/n).read_text())
def bytesha(p):
    with p.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
views={}
for body in ('Studio','Profile'):
    f=A/f'Yoshino-First-Leader-{body}.blend'
    q=get(body+'-build.json')
    sha=bytesha(f)
    assert q['output_sha256']==sha and q['output_bytes']==f.stat().st_size
    assert q['added_bridge_vertices']==176 and q['preserved_scion_vertices']==66
    assert len(q['bridge_shape_stations'])==8 and not q['bridge_shape_stations'][-1]['active']
    base=None;data=[]
    for part,n in (('onset',9),('growing',8),('turns',8)):
        j=get(body+'-'+part+'.json')
        assert j['old_sha256']==q['incoming_sha256'] and j['new_sha256']==sha
        if base is None:base=j['exact_inherited']
        else:assert base==j['exact_inherited']
        assert len(j['rows'])==n and j['stage']==part
        data.extend(j['rows'])
    assert len({r['frame']for r in data})==25
    for r in data:
        assert r['unchanged_scion_upper_points']==55
        if r['age']>=69.9994:
            assert r['area_mm2']<.00025 and r['largest_scion_heel_motion_mm']<.001
        else:
            assert r['stock_triangle_pairs']>0 and r['scion_triangle_pairs']>0
            assert r['area_mm2']>0 and r['support_radius_mm']<27
    timeline={r['frame']:r for r in data}
    subject='Original autumn leaves | What Winter Keeps'
    assert timeline[1549]['org_counts'][subject]==5850
    assert timeline[1567]['org_counts'][subject]==5850
    assert timeline[1623]['org_counts'][subject]==5846
    assert timeline[1702]['org_counts'][subject]==883
    views[body]=dict(sha256=sha,bytes=f.stat().st_size,checked_dates=len(data),inherited=base,
        active_contacts=sum(r['age']<69.9994 for r in data),
        first_sampled_invisible_join_frame=min(r['frame']for r in data if r['age']>=69.9994),
        max_sampled_residue_mm2=max(r['area_mm2']for r in data if r['age']>=69.9994),
        first_heel_adjustment_mm=timeline[1]['largest_scion_heel_motion_mm'],
        winter_carry={k:timeline[k]['org_counts'][subject]for k in (1549,1567,1623,1702)})
close=get('Frame-1-matched.json')
assert close['camera_match'] and close['new_source_sha256']==views['Studio']['sha256']
assert close['before']['matrix']==close['after']['matrix'] and close['before']['optics']==close['after']['optics']
if (P/'Phone-Optics.json').exists():
    ph=get('Phone-Optics.json')
    assert ph['blender_390_by_844_original_lens'] and ph['source_sha256']==views['Profile']['sha256'] and len(ph['frames'])==8
    assert all(e['width']==390 and e['height']==844 for e in ph['frames'])
print(json.dumps(dict(views=views,native_matched_macro=True),indent=2))
