"""Check the delivery and re-decode the movie. Does not require Blender."""
from pathlib import Path
import hashlib,json,runpy,sys,struct,tempfile,subprocess
base=Path(__file__).resolve().parent.parent
proof=base/'Proof';src=base/'Source'
L=runpy.run_path(str(src/'shots.py'));r=L['read']()
get=lambda k:json.loads((proof/k).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=get('Portrait-readback.json');h=p['sha256']
assert r['revision']=='d1ab9f290fb7532cb394b61cb466499e16b25972'
assert r['timeline']==[1,1702,24]
assert r['parent_sha256']=='fdf77f2fbc4a30765718b948d57d3ba65b4cd4e16ffbe5daeb51798aa0e8a9bd'
assert h['Yoshino-After-the-Leaf-Profile.blend']=='625017029c23dceeed3c2d8c57841843417d93900d64909a8daac9dcea760703'
assert sorted(k.name for k in base.glob('*.blend'))==['Yoshino-Petals-in-Flight-Profile.blend','Yoshino-Petals-in-Flight.blend']
for k in base.glob('*.blend'):
 assert sha(k)==h[k.name] and k.stat().st_size<104857600
assert h[r['studio']]==r['studio_sha256']
a,b,res=p['unchanged_layout']['size']
assert [a*res/100,b*res/100]==[390,844]
for key in ('shape_action_station_sha256','autumn_socket_sha256'):
 assert p['leaf_archive'][key]==p['shared_geometry'][key]
assert p['shared_geometry']['objects']==1557 and p['shared_geometry']['autumn_reference_slots']==50840
assert p['winter_controls']['positions']==241440
d=p['leaf_joint']
assert d['sockets']==1957 and d['signal_links']==48*1957
assert d['active_leaf_points']>d['original_leaf_points']
assert d['hairs']*5==d['hair_attachments'] and d['min_detail_face_area_mm2']>0.
assert max(d['basal_seat_mm'],d['distal_centroid_change_mm'],d['hair_anchor_error_mm'])<.001
assert d['largest_offset_over_smaller_end_radius']<.05
assert d['footprint']['total']==1957 and d['footprint']['outward']>0
assert r['retained']['objects']==1558 and r['retained']['positions']==10237308
assert p['flight']['control_points']==25659 and p['flight']['lit_heads']==62
assert p['flight']['petals']==45 and p['flight']['pedicels']==9 and p['flight']['common_stalks']==3
assert r['counts']['distinct_flight_roles']==r['counts']['distinct_at_rest_roles']==114
assert len(r['pre_release'])==6 and max(k['max_discrepancy_mm']for k in r['pre_release'])<.01
assert len(set(k['serial']for k in r['calendar']))==57
for t in r['contact']:
 assert not any(t[n]for n in ('cup_or_stalk_gaps','attached_gaps','delayed_clearance'))
assert sum(t['attached_tests']for t in r['contact'])>=90
assert sum(t['released_tests']for t in r['contact'])>=90
for key in ('flower_selection','airborne_selection'):
 rows=[q[key]for q in r['samples']]
 assert any(q['old_selected_targets']==3 for q in rows)
 assert all(q['duplicates']==0 for q in rows)
assert r['maximum_clock_error']<.001 and r['maximum_phase_error']<.0001
assert r['max_attached_mm']<.002 and r['max_landed_drift_mm']<.01
assert r['max_landing_centroid_error_mm']<1.2 and r['widest_air_aim_offset_over_width']<.25
assert .993<min(r['rms_ratio_limits'])<=max(r['rms_ratio_limits'])<1.007
assert sum(x['spring']!=x['returning']for x in r['release_order'].values())>=7
inputs={r['studio']:r['studio_sha256'],r['parent']:r['parent_sha256'],**h}
images=set();mats={}
for mode in ('macro','wall','branch','portrait','before'):
 folder='Portrait' if mode=='portrait' else 'Before' if mode=='before' else 'Studio'
 s=get(folder+'/'+mode+'.json');jobs=L['listings'](mode,r)
 assert all(inputs[p]==v for p,v in s['inputs'].items())
 assert len(s['frames'])==len(jobs)
 for row,(kind,f,w,h,n) in zip(s['frames'],jobs):
  path=proof/folder/L['still_name'](kind,f);images.add(path)
  assert path.name==row['file'] and path.is_file() and sha(path)==row['sha256']
  assert abs(f-row['actual'])<.00025 and (w,h,n)==(row['width'],row['height'],row['samples'])
  assert struct.unpack('>II',path.read_bytes()[16:24])==(w,h)
  if mode=='before':
   ref=mats[path.name]
   assert ref['dof']==row['dof'] and ref['optics']==row['optics']
   assert max(abs(a-b)for x,y in zip(ref['matrix'],row['matrix'])for a,b in zip(x,y))<1.e-6
   assert ref['sha256']!=row['sha256']
  else:mats[path.name]=row
assert images==set(proof.rglob('*.png'))
m=get('Motion-readback.json');clip=proof/'Yoshino-Petals-in-Flight.mp4'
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
track=[f['framing']for f in m['source']['frames'] if f['kind']=='air']
assert len(track)==45 and all(e['serial']==450105 for e in track)
assert len(set(e['sampled_vertices']for e in track))==1
assert all(.08<x<.92 for e in track for x in e['centre_uv'])
for b in ('At-the-Same-Fork','Difference','One-Tree','One-Branch','Portrait','On-the-Stalk','In-the-Air','Next-Spring','On-the-Twig'):
 assert (proof/(b+'.jpg')).stat().st_size>25000,b
print('PASS',len(images),'native stills,',m['decoded_frames'],'decoded movie frames,',r['counts']['role_times'],'native component checks')
