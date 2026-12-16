"""Check the exact sealed bodies and recorded pose evidence without opening Blender."""
from pathlib import Path
import sys,hashlib,json
A=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]);G=A/'Audit'
def load(x):return json.loads((G/x).read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
out={}
for body in ('Studio','Profile'):
    meta=load(body+'-build.json');n=A/f'Yoshino-Leaf-Yield-{body}.blend'
    assert sha(n)==meta['output_sha256'] and n.stat().st_size==meta['output_bytes']
    assert len(meta['templates'])==22 and sum(q['protected_seat_vertices']for q in meta['templates'])==3757
    R={};old=None
    for part,length in (('young',14),('crown',13),('year',12)):
        a=load(body+'-'+part+'.json')
        assert a['input_sha256']==meta['input_sha256'] and a['output_sha256']==meta['output_sha256']
        assert a['chapter']==part and len(a['rows'])==length
        if old is None:old=a['preserved_controls']
        assert old==a['preserved_controls']
        for row in a['rows']:
            assert row['frame']not in R
            assert sum(p['seats_exact']for p in row['detail'])==3757
            R[row['frame']]=row
    results={}
    for f in (7,216,1456,1646):
        q=R[f]
        assert q['maximum_upper_petiole_mm']>.06 and q['instances_with_active_geometry']>16 and q['max_world_lamina_bound_mm']<26
        results[f]={k:q[k]for k in ('maximum_template_mm','maximum_upper_petiole_mm','max_world_lamina_bound_mm','instances_with_active_geometry')}
    inactive=(1,24,40,49,1327,1382,1469,1480,1498,1522,1549,1567,1623,1632,1699,1702)
    assert all(R[k]['maximum_template_mm']==0 for k in inactive)
    b='Original autumn leaves | What Winter Keeps'
    assert [R[k]['counts'][b]for k in (1549,1567,1623,1702)]==[5850,5850,5846,883]
    out[body]=dict(file=n.name,bytes=n.stat().st_size,sha256=meta['output_sha256'],dates=len(R),pinned_leaf_vertices=3757,
           original=old,maximum_world_bounded_delta_mm=max(x['max_world_lamina_bound_mm']for x in R.values()),
           active_comparison=results,unchanged_leaf_control_poses=list(inactive),winter_carry=[5850,5850,5846,883])
P=load('Matched-Optics.json');assert P['optics_matched'] and len(P['rows'])==4
for p in P['rows']:
    assert p['new_source_sha256']==out['Studio']['sha256']
    assert p['after']['matrix']==p['before']['matrix'] and p['after']['optics']==p['before']['optics']
if (G/'Phone-Optics.json').is_file():
    d=load('Phone-Optics.json');assert d['source_sha256']==out['Profile']['sha256'] and len(d['frames'])==8
print(json.dumps(dict(views=out,matched_native_views=4),indent=2))
