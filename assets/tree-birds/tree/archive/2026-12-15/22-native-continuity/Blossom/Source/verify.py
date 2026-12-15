"""Verify the archived study, including exact PNGs and re-decoded film. No Blender required."""
from pathlib import Path
import hashlib,json,runpy,sys,struct,tempfile,subprocess
base=Path(__file__).resolve().parent.parent
proof=base/'Proof';src=base/'Source'
L=runpy.run_path(str(src/'shots.py'));r=json.loads((proof/'Readback.json').read_text())
get=lambda k:json.loads((proof/k).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=get('Portrait-readback.json');h=p['sha256']
assert r['revision']=='a7d6eda4f1647b82d38507cc7c0ced56223a5131'
assert r['timeline']==[1,1702,24]
assert r['parent_sha256']=='d196e55f3da62a79576517cd543061691313d0d0a2b71f723aa77bd04458ccb8'
assert h['Yoshino-Petals-in-Flight-Profile.blend']=='b5611447e24d1fd9ceeb3ebcda178f654b4d0105a19e93e7099083d021f95f01'
assert sorted(k.name for k in base.glob('*.blend'))==['Yoshino-A-Bud-Becomes-a-Branch-Profile.blend','Yoshino-A-Bud-Becomes-a-Branch.blend']
for k in base.glob('*.blend'):
 assert sha(k)==h[k.name] and k.stat().st_size<104857600
assert h[r['studio']]==r['studio_sha256']
a,b,res=p['unchanged_layout']['size'];assert [a*res/100,b*res/100]==[390,844]
assert p['shared_geometry']['shape_action_station_sha256']=='c3c2cd05a6aefd3b271fff089b38fe66f64d9f5954dc25bdc1bae54c54b95564'
assert p['leaf_archive']['autumn_socket_sha256']==p['shared_geometry']['autumn_socket_sha256']
assert p['shared_geometry']['objects']==1557 and p['shared_geometry']['autumn_reference_slots']==50840
assert p['winter_controls']['positions']==241440
assert p['leaf_joint']['sockets']==1957
assert p['flight']['control_points']==25659 and p['flight']['lit_heads']==62
assert p['flight']['petals']==45 and p['flight']['pedicels']==9 and p['flight']['common_stalks']==3
assert p['flight']['digest']=='e5ccb3db434e582c89eeb6e6a43698005a3bdb820c9574420180db7e05fff900'
assert p['working_flowers']['flower_surface_sha256']=='2c9e31f7b28a196a881d95f96f70984865a6f839edca80b59a23035674915701'
assert p['working_blades']['leaf_control_sha256']=='e9750e5b1e49eef12e7d8e1c9882e8e7f3772a0b10e4371e8d0ec3d3cbe2c456'
assert p['nurse_wood']['positions']==202*5313 and p['nurse_wood']['shape_keys']==202
assert p['bud_scales']['axes']==59 and p['bud_scales']['vertices']==80594 and p['bud_scales']['scales_per_axis']==10
assert len(r['comparisons'])>=14 and all(c['vertices']==5313 for c in r['comparisons'])
assert max(c['max_vertex_distance_mm']for c in r['comparisons'])<.01
assert max(c['max_hub_distance_mm']for c in r['comparisons'])<.002
assert len(r['visible'])==59 and r['visible']==sorted(x['axis']for x in r['axes'])
assert {q['axis']for q in r['contacts']}==set(r['visible'])
assert all(not q['floating']and q['host_triangle_pairs']>0 for q in r['contacts'])
assert all(q['host_triangle_pairs']==q['parent_pairs']+q['lateral_pairs']for q in r['contacts'])
assert all(q['carrier']=={a['axis']:a['carrier'] for a in r['axes']}[q['axis']]for q in r['contacts'])
s={q['frame']:q for q in r['contacts'] if q['axis']==3}
assert s[173]['components']==11 and s[391]['components']==1
assert s[173]['open']<s[203]['open']<s[207]['open']
assert s[173]['first_segment_mm']<s[203]['first_segment_mm']<s[207]['first_segment_mm']<s[234]['first_segment_mm']
assert s[207]['shoot_radius_mm']<s[234]['shoot_radius_mm']<s[391]['shoot_radius_mm']
assert not any(z['visible']for z in r['poses'] if z['frame']>944)
inputs={r['studio']:r['studio_sha256'],r['parent']:r['parent_sha256'],**h}
images=set();mats={}
for mode in ('macro','angles','wall','branch','portrait','before'):
 folder='Portrait' if mode=='portrait' else 'Before' if mode=='before' else 'Studio'
 s=get(folder+'/'+mode+'.json');jobs=L['listings'](mode,r)
 assert all(inputs[p]==v for p,v in s['inputs'].items())
 assert len(s['frames'])==len(jobs)
 for row,(kind,f,w,h,n) in zip(s['frames'],jobs):
  path=proof/folder/L['still_name'](kind,f);images.add(path)
  assert path.name==row['file'] and path.is_file() and sha(path)==row['sha256']
  assert abs(f-row['actual'])<.00025 and (w,h,n)==(row['width'],row['height'],row['samples'])
  assert struct.unpack('>II',path.read_bytes()[16:24])==(w,h)
  if mode=='angles':
   original=mats[row['file'].removeprefix('angle-')]
   assert row['optics']['lens'] < original['optics']['lens']
   assert row['framing']['active_lateral']==original['framing']['active_lateral']
   assert row['framing']['in_frame_fraction']>.8
   assert row['camera']==original['camera']
   def aim(c):return [x[3]-x[2]*c['dof']['focus_distance']for x in c['matrix'][:3]]
   assert max(abs(a-b)for a,b in zip(aim(row),aim(original)))<.00001
  if mode=='before':
   ref=mats[path.name]
   assert ref['dof']==row['dof'] and ref['optics']==row['optics']
   assert max(abs(a-b)for x,y in zip(ref['matrix'],row['matrix'])for a,b in zip(x,y))<1.e-6
   assert ref['sha256']!=row['sha256']
  else:mats[path.name]=row
assert images==set(proof.rglob('*.png'))
m=get('Motion-readback.json');clip=proof/'Yoshino-A-Bud-Becomes-a-Branch.mp4'
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)/'decoded.json'
 subprocess.run([sys.executable,str(src/'decode.py'),str(clip),str(out)],check=True)
 assert all(m[k]==v for k,v in json.loads(out.read_text()).items())
assert m['source']['inputs']=={r['studio']:r['studio_sha256']}
assert len(set(q['sha256']for q in m['source']['frames']))==m['source_frame_count']==m['decoded_frames']
assert [v['frame']for v in m['source']['frames']]==m['native_frames']
jobs=L['listings']('movie',r)
assert [v['camera']for v in m['source']['frames']]==[L['cameras'][q[0]]for q in jobs]
assert m['decoded_frames']==m['distinct_decoded_frames']
track=[f['framing']for f in m['source']['frames']]
assert len(track)==len(jobs) and all(q['active_lateral']==3 for q in track)
assert all(.05<x<.95 for e in track for x in e['centre_uv'])
for b in ('First-Spring','Difference','One-Tree','One-Branch','Portrait','Opening','Wood','Another-Fork','New-Wood'):
 assert (proof/(b+'.jpg')).stat().st_size>25000,b
print('PASS',len(images),'native stills,',m['decoded_frames'],'decoded movie frames,',len(r['contacts']),'fork contact checks')
subprocess.run([sys.executable,str(src/'season_cut.py'),'--verify'],check=True)
subprocess.run([sys.executable,str(src/'growth.py'),'--verify'],check=True)
subprocess.run([sys.executable,str(src/'check_years.py')],check=True)
