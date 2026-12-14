"""Check the delivery and re-decode the movie. Does not require Blender."""
from pathlib import Path
import hashlib,json,runpy,sys,struct,tempfile,subprocess
base=Path(__file__).resolve().parent.parent
proof=base/'Proof';src=base/'Source'
L=runpy.run_path(str(src/'shots.py'));r=L['read']()
get=lambda k:json.loads((proof/k).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=get('Portrait-readback.json');h=p['sha256']
assert r['revision']=='7d86b5246d840a8dcbb67797738ef160a0c6ca60'
assert r['timeline']==[1,1702,24]
assert r['parent_sha256']=='572c12b00d0a7be4b3b674aa2de702605cdf340ed20ce19ea16f342f6e535815'
assert h['Yoshino-Winter-Wood-Profile.blend']=='fac366dc513a6107dc2ae4401372286978d8ea3e1d77514dd245d93524af61e3'
assert sorted(k.name for k in base.glob('*.blend'))==['Yoshino-After-the-Leaf-Profile.blend','Yoshino-After-the-Leaf.blend']
for k in base.glob('*.blend'):
 assert sha(k)==h[k.name] and k.stat().st_size<104857600
assert h[r['studio']]==r['studio_sha256']
a,b,res=p['unchanged_layout']['size']
assert [a*res/100,b*res/100]==[390,844]
for key in ('shape_action_station_sha256','autumn_socket_sha256'):
 assert p['original_geometry'][key]==p['shared_geometry'][key]
assert p['shared_geometry']['objects']==1557 and p['shared_geometry']['autumn_reference_slots']==50840
assert p['winter_controls']['positions']==241440
d=p['leaf_joint']
assert d['sockets']==1957 and d['signal_links']==48*1957
assert d['active_leaf_points']>d['original_leaf_points']
assert d['hairs']*5==d['hair_attachments'] and d['min_detail_face_area_mm2']>0.
assert max(d['basal_seat_mm'],d['distal_centroid_change_mm'],d['hair_anchor_error_mm'])<.001
assert d['largest_offset_over_smaller_end_radius']<.05
assert d['footprint']['total']==1957 and d['footprint']['outward']>0
assert r['phase_tests']==len(r['stages'])*1957 and r['worst_phase_error']<.0002 and r['worst_exposure_error']<.002
assert r['worst_mark_transfer_error']<.00001
assert r['worst_attached_mm']<.035 and r['stalk_tests']>8000 and r['worst_attached_or_flying_scale_error']<.0005
frames={q['frame']:q for q in r['stages']}
assert frames[1456]['exposed']==0 and frames[1567]['exposed']==1957 and frames[1702]['exposed']==1957
assert frames[1528]['focus']['exposed']==0 and frames[1533]['focus']['exposed']>.995
fall=[q['exposed'] for f,q in frames.items() if 1456<=f<=1567]
assert fall==sorted(fall)
for f in (1456,1528,1533,1542):
 assert frames[f]['focus']['closest_matching_leaf_mm']<.002
assert frames[1567]['leaves']==0 and frames[1623]['flowers']>0
assert frames[1702]['next_branch_mm']>frames[1456]['next_branch_mm']
a={q['frame']:q for q in r['against_winter_wood']}
assert all(q['pith_mm']<.001 and q['max_delta_outside_release_mm']<.002 for q in a.values())
assert a[1561]['new_last']['shown'] and not a[1561]['old_last']['shown']
assert a[1561]['new_active']>=r['schedule']['land_after_old_hide']>0
assert a[1567]['old_active']==a[1567]['new_active']==0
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
m=get('Motion-readback.json');clip=proof/'Yoshino-After-the-Leaf.mp4'
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)/'decoded.json'
 subprocess.run([sys.executable,str(src/'decode.py'),str(clip),str(out)],check=True)
 assert all(m[k]==v for k,v in json.loads(out.read_text()).items())
assert m['source']['inputs']=={r['studio']:r['studio_sha256']}
assert len(set(q['sha256']for q in m['source']['frames']))==m['source_frame_count']==m['decoded_frames']
assert [v['frame']for v in m['source']['frames']]==m['native_frames']
assert all(v['camera']==L['cameras']['stalk'] for v in m['source']['frames'])
for b in ('Difference','One-Tree','One-Branch','Under-the-Leaf','The-Release','A-Trace','Landing','Portrait'):
 assert (proof/(b+'.jpg')).stat().st_size>25000,b
print('PASS',len(images),'native stills,',m['decoded_frames'],'decoded movie frames,',r['phase_tests'],'native station checks')
