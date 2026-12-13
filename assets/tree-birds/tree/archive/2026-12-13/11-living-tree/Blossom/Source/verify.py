"""From the release directory: python3 Source/verify.py. Requires FFmpeg and ffprobe."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,tempfile
base=Path(__file__).resolve().parent.parent
proof=base/'Proof'
read=lambda p: json.loads((proof/p).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=read('Readback.json');b=read('Portrait-readback.json');m=read('Motion-readback.json')
assert a['main']=='c63437e31f7863de7fc8cdbc82f38324b8c98b43'
assert a['timeline']==[1,1702,24] and not a['linked_projects']
assert set(p.name for p in base.glob('*.blend'))=={'Yoshino-Two-Summers.blend','Yoshino-Two-Summers-Profile.blend'}
for p in base.glob('*.blend'):assert sha(p)==b['sha256'][p.name]
assert sha(base/a['native'])==a['sha256']
assert a['prior_sha256']=='71af2a4e01f629b84bb21af652ed8929c3a4ada924ad6caeb5ac00f91b63c99c'
assert b['sha256']['Yoshino-Orchard-Years-Profile.blend']=='a6c4c950b04b8b6884c43952fd280177c8055df98e059e6fc8f47a8518fb4059'
w=a['source_structure'];assert w['native_source_members']==1503 and w['keys']==6286 and w['keyed_positions']==455898
for k in ('source_layout_sha256','unchanged_1494_members_sha256','profile_cameras'):assert w[k]==a['prior_structure'][k]
assert a['pith_radius_comparison']==dict(rings_compared=896,max_pith_delta_mm=0)
assert a['cluster_support']['gaps']==[] and a['cluster_support']['triangle_contact_tests']==372
assert a['annual_clock']['axis_count']==128 and a['annual_clock']['leaf_sites']==751 and a['annual_clock']['cluster_sites']==11
assert len(a['deformation_field']['poses'])==13 and len(a['annual_clock']['season_windows'])==15
assert len(a['organ_edit']['drupes'])==5 and len(a['organ_edit']['macro_focus'])==3
assert b['retained_geometry']['positions']==5788518 and b['retained_geometry']['objects']==1550
assert b['shared_geometry']['positions']>5788518 and b['shared_geometry']['objects']==1557
assert b['unchanged_layout']['external_libraries']==0
assert a['pioneer_sites']['sites']>1000 and a['pioneer_sites']['worst_centroid_error_mm']<.001
n={x['frame']:x for x in a['nursery']}
assert n[1]['active_nurse_laterals']==2 and n[49]['active_nurse_laterals']==6
assert n[1]['short_shoots']==0 and n[874]['short_shoots']==86 and n[930]['active_nurse_laterals']==0
assert all(not q['nurse_gaps_mm'] and max(q['max_nurse_axis_error_mm'],q['spur_error_mm'])<.025 for q in n.values())
ends=[1,49,*range(139,1295,105)]
d=[n[f]['diameter_near_collar_mm'] for f in ends]
assert all(u<v for u,v in zip(d,d[1:])) and d[0]<11 and d[-1]>350
assert all(not x['gaps_mm'] and x['laterals_contact']==x['laterals_checked']for x in a['contact'])
assert min(a['whole_min_margin'],a['tracking_min_margin'],a['wall_min_margin'])>.04
s={x['frame']:x for x in a['season']}
assert all(s[22+i*105]['leaf_instances']for i in range(13))
assert s[77]['leaf_instances']==0 and s[488]['leaf_instances']==0
assert s[1]['flowers']==0 and 0<s[510]['flowers']<s[1382]['flowers']==71867 and s[1403]['petals']>0
assert s[1456]['leaf_instances']==46450 and s[1567]['leaf_instances']==0 and s[1623]['flowers']>s[1382]['flowers']
assert s[1456]['fruit']>0 and s[1499]['fruit']==0 and s[1382]['fruit']==0
assert s[1522]['leaves_below_75mm']>0 and s[1702]['leaf_instances']>s[1456]['leaf_instances']
r=a['renewal'];t={x['frame']:x for x in r['timeline']}
assert len(r['old_seats'])==12 and r['new_growing_axes']==282 and r['rosettes']==472
assert r['sockets']['keyed_samples']==595800 and r['sockets']['max_error_mm']<.001
assert max(z['worst_attached_ring_error_mm'] for z in t.values())<.08
assert max(max(z['lens_distance_error_mm'].values())for z in t.values())<.005
assert t[1327]['long_axes']==0 and t[1456]['long_axes']==t[1567]['long_axes']==t[1702]['long_axes']==282
assert t[1456]['short_spurs']==t[1567]['short_spurs']==0 and t[1702]['short_spurs']==472
for f in (1456,1567,1623,1702):assert 170<t[f]['target_unit_one_mm']<215
assert t[1567]['target_unit_two_mm']<.01 and 154<t[1702]['target_unit_two_mm']<192
assert t[1456]['live_instances']['Renewal | petioles and blades']==1957
assert t[1567]['live_instances']['Renewal | resting tips 2']==754
assert t[1623]['live_instances']['Renewal | flowers on last year’s wood']==187
assert t[1702]['live_instances']['Renewal | petioles and blades']==4390
size=[n[f]['diameter_near_collar_mm'] for f in (1382,1456,1567,1623,1702)]
assert size[0]<size[1]<size[2]<size[4] and abs(size[2]-size[3])<.02
l=read('Before/Lens.json')
assert l['sha256']=={a['native']:a['sha256'],a['prior']:a['prior_sha256']}
assert [z['frame']for z in l['measurements']]==[1456,1567,1623,1702]
assert max(z['matrix_max_abs_delta']for z in l['measurements'])<1.e-6
for z in l['measurements']:assert sha(proof/'Studio'/f"tip-{z['frame']}.png")!=sha(proof/'Before'/f"tip-{z['frame']}.png")
q=read('Before/Fork-lens.json')
assert q['sha256']==l['sha256']and [z['frame']for z in q['measurements']]==[1567,1623]
assert max(z['matrix_max_abs_delta']for z in q['measurements'])<1.e-6
for z in q['measurements']:assert sha(proof/'Studio'/f"fork-{z['frame']}.png")!=sha(proof/'Before'/f"fork-{z['frame']}.png")
stills=[('Before','fork',(600,450),[1567,1623]),('Studio','tip',(600,450),[1327,1391,1403,1456,1522,1567,1623,1702]),('Studio','fork',(600,450),[1382,1567,1623,1650]),('Studio','stem',(600,450),[1072,1382,1567,1702]),('Before','tip',(600,450),[1456,1567,1623,1702]),('Studio','wall',(500,600),[22,442,1072,1382,1456,1522,1567,1623,1702]),('Portrait','profile',(390,844),[1382,1456,1702])]
for folder,kind,size,frames in stills:
 for i in frames:
  p=proof/folder/f'{kind}-{i:04d}.png'
  assert p.is_file() and p.stat().st_size>20480 and struct.unpack('>II',p.read_bytes()[16:24])==size,p
for label in ['One-Shoot','Two-Summers','Fork','Stem','One-Tree','Seasons','Portrait','Continuation']:
 assert (proof/f'{label}.jpg').stat().st_size>51200
v=proof/'Yoshino-Two-Summers.mp4'
assert m['mp4_sha256']==sha(v) and m['decoded_frames']==m['distinct_decoded_frames']==m['source_frame_count']==95
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)/'read.json'
 subprocess.run([sys.executable,str(base/'Source/decode.py'),str(v),str(t)],check=True)
 assert json.loads(t.read_text())=={k:x for k,x in m.items()if k!='source_frame_count'}
assert all(p.stat().st_size<95*1024*1024 and not p.is_symlink()for p in base.rglob('*') if p.is_file())
print('Verified: 2 native projects, 34 direct PNGs, 8 labelled sheets and 95 distinct decoded frames.')
print('Stem diameter next to collar, mm by frame:',{f:n[f]['diameter_near_collar_mm']for f in ends+[1382,1456,1567,1623,1702]})
