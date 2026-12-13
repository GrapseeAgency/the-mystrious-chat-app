"""From the release directory: python3 Source/verify.py. Requires FFmpeg and ffprobe."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,tempfile
base=Path(__file__).resolve().parent.parent
proof=base/'Proof'
read=lambda p: json.loads((proof/p).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=read('Readback.json');b=read('Portrait-readback.json');m=read('Motion-readback.json')
assert a['main']=='2e162a54bc3330a9ad9715634eeebb4b3f2eb4b8'
assert a['timeline']==[1,1702,24] and not a['linked_projects']
assert set(p.name for p in base.glob('*.blend'))=={'Yoshino-Orchard-Years.blend','Yoshino-Orchard-Years-Profile.blend'}
for p in base.glob('*.blend'):assert sha(p)==b['sha256'][p.name]
assert sha(base/a['native'])==a['sha256']
assert a['prior_sha256']=='4a1dfbab4c992e0e176888c5fbfba496234456f9903d082a4fae3fdcf6453265'
assert b['sha256']['Yoshino-Late-Light-Profile.blend']=='0096be5c01ba6f4c4a0e185092d4bd120b5bed6b4b3dc7a2f2ae43c48540bec0'
w=a['source_structure'];assert w['native_source_members']==1503 and w['keys']==6286 and w['keyed_positions']==455898
for k in ('source_layout_sha256','unchanged_1494_members_sha256','profile_cameras'):assert w[k]==a['prior_structure'][k]
assert a['pith_radius_comparison']==dict(rings_compared=896,max_pith_delta_mm=0)
assert a['cluster_support']['gaps']==[] and a['cluster_support']['triangle_contact_tests']==372
assert a['annual_clock']['axis_count']==128 and a['annual_clock']['leaf_sites']==751 and a['annual_clock']['cluster_sites']==11
assert len(a['deformation_field']['poses'])==13 and len(a['annual_clock']['season_windows'])==15
assert len(a['organ_edit']['drupes'])==5 and len(a['organ_edit']['macro_focus'])==3
assert b['retained_geometry']['positions']==4587580 and b['retained_geometry']['objects']==1533
assert b['shared_geometry']['positions']>4587580 and b['shared_geometry']['objects']==1550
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
assert s[1456]['leaf_instances']==44493 and s[1567]['leaf_instances']==0 and s[1623]['flowers']>0
assert s[1456]['fruit']>0 and s[1499]['fruit']==0 and s[1382]['fruit']==0
assert s[1522]['leaves_below_75mm']>0 and s[1702]['leaf_instances']>0
for folder,kind,size,frames in [('Studio','follow',(560,672),[1,15,319,510,742,950]),('Studio','wall',(500,600),[22,232,442,652,862,1072,1282,1382,1403,1456,1522,1567,1702]),('Portrait','profile',(390,844),[742,1382,1702])]:
 for i in frames:
  p=proof/folder/f'{kind}-{i:04d}.png'
  assert p.is_file() and p.stat().st_size>20480 and struct.unpack('>II',p.read_bytes()[16:24])==size,p
for label in ['One-Tree','Orchard-Years','First-Boughs','Return','Portrait','Continuation']:
 assert (proof/f'{label}.jpg').stat().st_size>51200
v=proof/'Yoshino-Orchard-Years.mp4'
assert m['mp4_sha256']==sha(v) and m['decoded_frames']==m['distinct_decoded_frames']==m['source_frame_count']==212
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)/'read.json'
 subprocess.run([sys.executable,str(base/'Source/decode.py'),str(v),str(t)],check=True)
 assert json.loads(t.read_text())=={k:x for k,x in m.items()if k!='source_frame_count'}
assert all(p.stat().st_size<95*1024*1024 and not p.is_symlink()for p in base.rglob('*') if p.is_file())
print('Verified: 2 native projects, 22 direct PNGs, 6 labelled sheets and 212 distinct decoded frames.')
print('Stem diameter next to collar, mm by frame:',dict(zip(ends,d)))

