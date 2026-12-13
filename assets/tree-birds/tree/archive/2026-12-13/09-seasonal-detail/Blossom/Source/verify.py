"""Read-only release check from this folder's parent. Requires Python 3, FFmpeg and ffprobe."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
here=Path(__file__).resolve().parent.parent
proof=here/'Proof'
read=lambda n:json.loads((proof/n).read_text())
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
a=read('Readback.json');b=read('Portrait-readback.json');m=read('Motion-readback.json')
assert a['main']=='13fe43e468a02f878b3b6c1e486ab0d1660fdeb8'
for p in here.glob('*.blend'):
 assert sha(p)==b['sha256'][p.name]
assert sha(here/a['native'])==a['sha256']
assert a['source_structure']['native_source_members']==1503
assert a['source_structure']['unchanged_1494_members_sha256']==a['prior_structure']['unchanged_1494_members_sha256']
assert a['source_structure']['profile_cameras']==a['prior_structure']['profile_cameras']
assert a['pith_radius_comparison']['max_pith_delta_mm']==0.
assert a['cluster_support']['gaps']==[] and a['cluster_support']['triangle_contact_tests']>300
assert a['cluster_support']['triangle_contact_tests']==372
assert len(a['movie_heads']['flowers_present'])==43
assert set(a['movie_heads']['flowers_present'])<=set(m['native_frames'])
assert len(a['deformation_field']['poses'])==11
assert len(a['organ_edit']['drupes'])==5
assert len(a['organ_edit']['macro_focus'])==3
assert b['shared_geometry']['positions']==4587580 and b['unchanged_layout']['external_libraries']==0
n={k['frame']:k for k in a['nursery']}
assert n[1]['active_nurse_laterals']==2 and n[49]['active_nurse_laterals']==6
assert n[128]['nurse_subaxes']==20 and n[301]['active_nurse_laterals']==0
assert all(not q['nurse_gaps_mm'] and q['max_nurse_axis_error_mm']<.02 for q in n.values())
d=[n[f]['diameter_near_collar_mm'] for f in [1,49,128,199,228,301,440]]
assert d==sorted(d) and d[0]<11 and d[-1]>350
assert all(not x['gaps_mm'] and x['laterals_contact']==x['laterals_checked']for x in a['contact'])
assert min(a['whole_min_margin'],a['tracking_min_margin'])>.04
s={x['frame']:x for x in a['season']}
assert s[1]['flowers']==0 and 0<s[195]['flowers']<s[440]['flowers'] and s[461]['petals']>0
assert s[514]['leaf_instances']>0 and s[625]['leaf_instances']==0 and s[681]['flowers']>0
assert s[514]['fruit']>0 and s[557]['fruit']==0 and s[440]['fruit']==0
assert s[580]['leaves_below_75mm']>0
for folder,kind,size,frames in [('Studio','follow',(560,672),[1,15,129,195,232,307,440,461,514,580,625,681]),('Detail','petal',(640,480),[420,440,451]),('Detail','fruit',(640,480),[481,514]),('Detail','spray',(640,480),[440]),('Portrait','profile',(390,844),[228,440,514])]:
 for i in frames:
  p=proof/folder/f'{kind}-{i:03d}.png'
  assert p.is_file() and p.stat().st_size>51200 and struct.unpack('>II',p.read_bytes()[16:24])==size,p
for label in ['Growing-up','Late-Light','Detail','Portrait','Continuation']:
 assert (proof/f'{label}.jpg').stat().st_size>51200
v=proof/'Yoshino-Late-Light.mp4'
assert m['mp4_sha256']==sha(v) and m['decoded_frames']==m['distinct_decoded_frames']==m['source_frame_count']==125
subprocess.run(['ffmpeg','-threads','1','-v','error','-xerror','-i',str(v),'-an','-f','null','-'],check=True)
assert all(p.stat().st_size<95*1024*1024 and not p.is_symlink()for p in here.rglob('*') if p.is_file())
print('Verified: 2 native projects, 21 direct PNGs, 5 labelled sheets and 125 different decoded frames.')
print('Trunk diameters at frames 1, 49, 128, 199, 228, 301, 440 (mm):',d)
