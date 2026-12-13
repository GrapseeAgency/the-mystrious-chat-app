"""Read-only release check from this folder's parent. Requires Python 3, FFmpeg and ffprobe."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
here=Path(__file__).resolve().parent.parent
proof=here/'Proof'
read=lambda n:json.loads((proof/n).read_text())
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
a=read('Readback.json');b=read('Portrait-readback.json');m=read('Motion-readback.json')
assert a['main']=='3fa80e41baf05438e63d9dae99458c1aba51af5e'
for p in here.glob('*.blend'):
 assert sha(p)==b['sha256'][p.name]
assert sha(here/a['native'])==a['sha256']
assert a['source_structure']['native_source_members']==1503
assert a['source_structure']['unchanged_1494_members_sha256']==a['prior_structure']['unchanged_1494_members_sha256']
assert a['source_structure']['profile_cameras']==a['prior_structure']['profile_cameras']
assert a['mature_pith_max_delta_mm']<.001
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
for folder,kind,size,frames in [('Leader','follow',(570,684),[1,15,32,129,195,232,307,440,514,580,625,681]),('Scale','wide',(440,528),[1,32,109,129,149,232,307,440]),('Portrait','profile',(390,844),[31,128,228,440])]:
 for i in frames:
  p=proof/folder/f'{kind}-{i:03d}.png'
  assert p.is_file() and p.stat().st_size>51200 and struct.unpack('>II',p.read_bytes()[16:24])==size
for label in ['Earlier-and-now','First-Branches','Seasons','Fixed-Scale']:
 assert (proof/f'{label}.jpg').stat().st_size>51200
v=proof/'Yoshino-First-Branches.mp4'
assert m['mp4_sha256']==sha(v) and m['decoded_frames']==m['distinct_decoded_frames']==m['source_frame_count']==138
subprocess.run(['ffmpeg','-threads','1','-v','error','-xerror','-i',str(v),'-an','-f','null','-'],check=True)
assert all(p.stat().st_size<95*1024*1024 and not p.is_symlink()for p in here.rglob('*') if p.is_file())
print('Verified: 2 native projects, 24 direct PNGs, 4 labelled sheets and 138 different decoded frames.')
print('Trunk diameters at frames 1, 49, 128, 199, 228, 301, 440 (mm):',d)
