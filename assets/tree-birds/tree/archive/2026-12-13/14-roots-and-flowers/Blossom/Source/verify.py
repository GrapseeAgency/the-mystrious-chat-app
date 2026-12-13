"""From the release directory: python3 Source/verify.py. Requires FFmpeg and ffprobe."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,tempfile
base=Path(__file__).resolve().parent.parent
proof=base/'Proof'
read=lambda p: json.loads((proof/p).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=read('Readback.json');b=read('Portrait-readback.json');m=read('Motion-readback.json')
assert a['main']=='4b2fa64d0ad5347555d22f3a0225af27e010f656'
assert a['timeline']==[1,1702,24] and not a['linked_projects']
assert set(p.name for p in base.glob('*.blend'))=={'Yoshino-A-Flower-Opens.blend','Yoshino-A-Flower-Opens-Profile.blend'}
for p in base.glob('*.blend'):assert sha(p)==b['sha256'][p.name]
assert sha(base/a['native'])==a['sha256']
assert a['prior_sha256']=='43873398321b337c23b7f702cbb8ffdd5bc47a24926e7aad31bbfc5ba9d6f065'
assert b['sha256']['Yoshino-Bark-and-Wood-Profile.blend']=='8baaa289581d8e6f41cde379c63b78cde688ea9c4955d9d52dd46f8cb90e63f8'
w=a['source_structure'];assert w['native_source_members']==1503 and w['keys']==6286 and w['keyed_positions']==455898
for k in ('source_layout_sha256','unchanged_1494_members_sha256','profile_cameras'):assert w[k]==a['prior_structure'][k]
assert a['pith_radius_comparison']==dict(rings_compared=896,max_pith_delta_mm=0)
assert a['cluster_support']['gaps']==[] and a['cluster_support']['triangle_contact_tests']==372
assert a['annual_clock']['axis_count']==128 and a['annual_clock']['leaf_sites']==751 and a['annual_clock']['cluster_sites']==11
assert len(a['deformation_field']['poses'])==13 and len(a['annual_clock']['season_windows'])==15
assert len(a['organ_edit']['drupes'])==5 and len(a['organ_edit']['macro_focus'])==3
assert b['retained_geometry']['positions']==8511468 and b['retained_geometry']['objects']==1557
assert b['shared_geometry']['positions']==8511468 and b['shared_geometry']['objects']==1557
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
assert b['retained_leaf_controls']['keyed_positions']==22*148*4
assert b['shared_geometry']['autumn_reference_slots']==50840
assert len(a['blade_detail'])==22
for x in a['blade_detail']:
 assert x['max_face_corners']==9 and x['max_gland_face_box_mm']<3
 assert max(x['apex_or_heel_error_mm'],x['petiole_or_midrib_error_mm'])==0
 assert x['open_width_mm']>x['folded_width_mm'] and x['maximum_margin_curl_mm']>.1
before=a['resting_leaf']['before'];after=a['resting_leaf']['after']
assert before['minimum_abs_normal_z']>.97 and after['minimum_abs_normal_z']>.97
assert before['path_xy_mm']<.03 and after['path_xy_mm']<.03
assert after['maximum_heel_height_m']<.047
for t in a['before_timeline']:
 q=next(x for x in a['blade_timeline']if x['frame']==t['frame'])
 assert q['instance_count']==t['instance_count']
 if t['frame']==1542:assert q['near_horizontal']>.96*q['low_count'] and q['low_count']>1000
leaves={(u['frame'],l['node']):l for u in a['blade_timeline']for l in u['tracked']}
assert all(l['template']=='Blade 10 | source leaf' for (f,n),l in leaves.items() if n==3)
assert [round(leaves[f,n]['visible_width_mm'],1) for f,n in ((1432,3),(1432,7),(1445,7),(1456,3),(1518,3))]==[33.9,1.8,40.2,35.3,29.2]
assert max(leaves[f,3]['distance_from_support_mm']for f in (1432,1445,1456,1499,1518,1525))<.01
heights=[leaves[f,3]['heel'][2]for f in (1525,1533,1536,1540,1542)]
assert 6.35>heights[0]>6.3>4.7>heights[1]>4.6 and 2.6>heights[2]>2.5 and .39>heights[3]>.35 and .04>heights[4]>.02
assert after['samples']==before['samples']==[1542,1545,1547]
assert round(before['path_xy_mm'],2)==0 and round(after['path_xy_mm'],2)==0
assert next(x for x in a['blade_timeline'] if x['frame']==1542)['near_horizontal']==21297
w=a['woundwood'];r=w['sites']
assert len(r)==12 and [s['site'] for s in r]==[0,1,2,5,10,23,36,49,58,67,76,85]
assert w['attachment_vertices_on_skin']==w['attachment_vertices_tested'] and w['attachment_vertices_tested']>90000
assert len(w['samples'])==65 and w['attachment_vertices_tested']==201670
assert w['nonpositive_triangles']==0 and w['outward_triangles_checked']==430*39*23
assert w['actual_triangle_contacts']==430 and w['largest_skin_projection_error_mm']<.01 and not w['gaps']
assert w['lens_measurements']>65 and w['precut_collapsed']>60
assert b['collars']['positions']>800000 and b['working_blades']['source_blades']==22
for s in r:
 rows=[q for arow in w['samples']for q in arow['views']if q['site']==s['site']]
 assert all(0.<x['center_width_mm']<=x['width_mm']+.0002 for x in rows)
 assert rows[0]['center_width_mm']>rows[-1]['center_width_mm']*5
 assert rows[0]['width_mm']>rows[-1]['width_mm']*5 and all(t['contact']for t in rows)
flower=a['flower']
assert flower['total_heads']==b['working_flowers']['heads']==62 and len(flower['templates'])==b['working_flowers']['templates']==21
assert b['working_flowers']['keyed_positions']==1305643 and b['collars']['positions']==1725840
assert b['shared_geometry']['shape_action_station_sha256']==b['retained_geometry']['inherited_key_positions_and_attributes']
assert b['shared_geometry']['shape_action_station_sha256']=='c3c2cd05a6aefd3b271fff089b38fe66f64d9f5954dc25bdc1bae54c54b95564'
assert b['unchanged_layout']['ground_mesh_and_placement_sha256']=='a76e64d595391a8cc048c07df43528f201058e6ba335ba00c6eff11b6a7e823e'
assert flower['flower_support_intersections_tested']==62*5 and not flower['missing_contacts']
assert flower['organ_cup_intersections_tested']==62*42*5
assert flower['corolla_clearance_tests']==62*32*5 and not flower['stamen_petals_intersections']
assert flower['retained_support_key_positions']==sum(q['keys']*(q['heads']+1)*15 for q in flower['templates'])
assert flower['max_optic_error_mm']<.004 and flower['maximum_station_error_mm']<.002
tracking={q['frame']:{k['lens']:k for k in q['views']}for q in flower['field_observations']}
for name in ('Yoshino | one cup','Yoshino | anthers'):
 f=tracking[1366][name];m0=tracking[1382][name];e=tracking[1394][name]
 assert f['widest_tip_chord_mm']<m0['widest_tip_chord_mm'] and f['fold'][0]>m0['fold'][0] and e['reflex'][0]>m0['reflex'][0]
 assert f['site']==m0['site']==e['site'] and f['template']==m0['template']==e['template']
 assert len(set(f['fold']))>1
for tag,dates in [('cup',[1366,1382]),('side',[1382]),('heart',[1382])]:
 l=read('Before/'+tag+'-lens.json')
 assert l['sha256']=={a['native']:a['sha256'],a['prior']:a['prior_sha256']}
 assert [z['frame']for z in l['measurements']]==dates and max(z['matrix_max_abs_delta']for z in l['measurements'])<1.e-6
 for f in dates:assert sha(proof/'Studio'/f"{tag}-{f:04d}.png")!=sha(proof/'Before'/f"{tag}-{f:04d}.png")
stills=[('Studio','cup',(600,450),[1358,1362,1366,1370,1374,1378,1382,1390,1396]),('Studio','side',(600,450),[1362,1370,1378,1382,1390,1396]),('Studio','heart',(600,450),[1366,1374,1382,1390]),('Studio','whorl',(600,450),[1382]),('Before','cup',(600,450),[1366,1382]),('Before','side',(600,450),[1382]),('Before','heart',(600,450),[1382]),('Studio','wall',(500,600),[22,442,1072,1382,1522,1702]),('Portrait','profile',(390,844),[489,1382,1702])]
# The branch lens is attached to the first long axis, not a detached insert.
g={x['frame']:x for x in a['renewal']['timeline']}
c={x['frame']:x for x in a['contact']}
assert [c[f]['active']for f in (442,1072,1382)]==[6,803,1503]
assert [round(n[f]['diameter_near_collar_mm'],1)for f in (1,22,442,1072,1382,1702)]==[10.,14.6,64.4,281.3,370.5,395.9]
assert [round(g[f]['target_unit_one_mm'],1)for f in (1327,1391,1403,1456)]==[0.,2.3,40.4,193.5]
assert round(g[1702]['target_unit_two_mm'],1)==179.2
assert all(q['lens_distance_error_mm']['Yoshino | two summers']<.005 for q in g.values())
seasonal={x['frame']:x for x in a['season']}
assert seasonal[1327]['buds']>0 and seasonal[1327]['leaf_instances']==0
assert seasonal[1403]['petals']>seasonal[1382]['petals'] and seasonal[1403]['flowers']<seasonal[1382]['flowers']
assert seasonal[1456]['flowers']==0 and seasonal[1567]['buds']>0 and seasonal[1567]['leaf_instances']==0
assert len(list((proof/'Studio').glob('tip-*.png')))==8
assert (proof/'One-Branch.jpg').stat().st_size>51200

stills.append(('Studio','tip',(432,324),[1327,1391,1403,1456,1522,1567,1623,1702]))
for folder,kind,size,frames in stills:
 for i in frames:
  p=proof/folder/f'{kind}-{i:04d}.png'
  assert p.is_file() and p.stat().st_size>20480 and struct.unpack('>II',p.read_bytes()[16:24])==size,p
for label in ['A-Flower-Opens','Difference','Underneath','Pollen','One-Tree','Portrait']:
 assert (proof/f'{label}.jpg').stat().st_size>51200
v=proof/'Yoshino-A-Flower-Opens.mp4'
assert m['mp4_sha256']==sha(v) and m['decoded_frames']==m['distinct_decoded_frames']==m['source_frame_count']==90
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)/'read.json'
 subprocess.run([sys.executable,str(base/'Source/decode.py'),str(v),str(t)],check=True)
 assert json.loads(t.read_text())=={k:x for k,x in m.items()if k!='source_frame_count'}
assert all(p.stat().st_size<95*1024*1024 and not p.is_symlink()for p in base.rglob('*') if p.is_file())
print('Verified: 2 native projects, 41 direct PNGs, 7 labelled sheets, 90 distinct decoded frames.')
print('Organ attachments:',flower['organ_cup_intersections_tested'],'flower / support',flower['flower_support_intersections_tested'])
