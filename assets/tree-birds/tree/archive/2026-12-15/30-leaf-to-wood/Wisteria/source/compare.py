"""Verify the Sawa editable, not just its native review renders."""
from pathlib import Path
import hashlib,json,sys
A=Path(sys.argv[1]);P=Path('.')
parent='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def j(p,n):return json.loads((p/n).read_text())
assert h(A/'Wisteria-Uke.blend')==parent
now=h(P/'Wisteria-Sawa.blend')
u=j(A,'uke-identity.json');v=j(P,'sawa-identity.json')
assert u['master_sha256']==parent and v['master_sha256']==now
for k in ('counts','hashes'):assert u[k]==v[k],k
a=j(A,'calendar-readback.json');b=j(P,'calendar-readback.json')
assert b['master_sha256']==now
for k in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert a[k]==b[k],k
for src,dst in zip(a['scene_strips'],b['scene_strips'],strict=True):
 assert {k:v for k,v in src.items()if k!='saved_source'}=={k:v for k,v in dst.items()if k!='saved_source'}
a=j(A,'retained-collars.json');b=j(P,'retained-collars.json')
assert b['master_sha256']==now and a['retained_raceme_collars']==b['retained_raceme_collars']==138 and a['record_hash']==b['record_hash']
oldfruit=j(A,'uke-fruit-lineage.json');fruit=j(P,'sawa-fruit-lineage.json')
assert oldfruit['master_sha256']==parent and fruit['master_sha256']==now
for k in ('count','digest','evaluation_frame'):assert oldfruit[k]==fruit[k],k
oldg=h(A/'primary-growth.csv');g=h(P/'primary-growth.csv')
assert oldg==g=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
optics=j(P,'framing-readback.json');assert optics['master_sha256']==now and optics['parent_sha256']==parent
assert optics['existing_authored_dates']==155 and optics['smallest_conservative_all_plant_inset']>0
fit=j(P,'contacts-plan.json');assert fit['parent_sha256']==parent
stat=j(P,'contact-readback.json')
pack=j(P,'repack-check.json')
assert pack['master_sha256']==now and pack['pack_bytes']<104857600
assert stat['master_sha256'] in (now,pack['original_sha256'])
assert fit['edited'] and len(fit['edited'])==stat['native_contacts_authored']==stat['sampled_edited_sites']
assert max(stat['preserved_inlet_max_mm'],stat['unchanged_rachis_and_other_pinnae_max_mm'])<.00001
n=stat['totals'];assert n['new_pairs']<n['old_pairs']*.3 and n['new_acute_edge_crossings']<n['old_acute_edge_crossings']*.3
slots=[q for p in stat['per_site'].values()for q in p]
assert min(q['frame']for q in slots if q['old_pairs']>q['new_pairs'])<399
assert any(q['frame']>1030 and q['old_pairs']>q['new_pairs']for q in slots)
assert not optics['new_text_insets'],optics['new_text_insets']
clip=j(P,'clip-native-check.json')
assert clip['native_parent_sha256']==parent and clip['native_current_sha256']==now
assert clip['distinct_native_pose_pairs']==clip['distinct_decoded_frames']==14
assert clip['paired_lens_record_sha256']==h(P/'source/proof-lens.json')
result={'master_sha256':now,'parent_sha256':parent,'fixed_leaflet_roots_and_other_panels':{k:stat[k]for k in ('preserved_inlet_max_mm','unchanged_rachis_and_other_pinnae_max_mm')},
 'whole_specimen_differential_framing_dates':155,'minimum_native_merged_inset':optics['smallest_conservative_all_plant_inset'],
 'native_dates_and_poses':{k:stat[k]for k in ('native_contacts_authored','all_checks','new_contact_pose_count','worse_contact_pose_count','totals')},
 'same_six_shape_and_clock_domains':v['hashes'],'native_growth_gauges_unchanged':g,'native_review':j(P,'calendar-readback.json'),'temporary_paired_clip_sha256':clip['sha256'],
 'native_retained_fruit_counts':fruit['count'],'same_fitted_musubi_catkin_bases':138,
 'scope':'Measured contact reduction in selected existing pinned leaflets. Unaffected old wood, full scene timings, panes and existing mesh basis remain. Not all possible contacts, a live collision solver, new years, or a device audit.'}
(P/'sawa-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print('VERIFIED',stat['native_contacts_authored'],stat['all_checks'],stat['totals'],flush=True)
