"""Source-only comparison of the exact Sawa -> Hirari continuation."""
import sys,hashlib,json
from pathlib import Path
A=Path(sys.argv[1]);P=Path('.')
PRE='0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed'
def R(d,n):return json.loads((d/n).read_text())
def h(d):
 with d.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert h(A/'Wisteria-Sawa.blend')==PRE
now=h(P/'Wisteria-Hirari.blend')
pack=R(P,'repack-check.json')
assert pack['master_sha256']==now and pack['pack_bytes']<104857600
x=R(A,'sawa-identity.json');y=R(P,'hirari-identity.json')
assert x['master_sha256']==PRE and y['master_sha256']==now
for k in ('counts','hashes'):assert x[k]==y[k],k
x=R(A,'calendar-readback.json');y=R(P,'calendar-readback.json')
assert y['master_sha256']==now
for k in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert x[k]==y[k],k
for a,b in zip(x['scene_strips'],y['scene_strips'],strict=True):
 assert {k:v for k,v in a.items()if k!='saved_source'}=={k:v for k,v in b.items()if k!='saved_source'}
x=R(A,'sawa-fruit-lineage.json');y=R(P,'hirari-fruit-lineage.json')
assert y['master_sha256']==now
for k in ('count','digest','evaluation_frame'):assert x[k]==y[k],k
u=R(A,'retained-collars.json');v=R(P,'retained-collars.json')
assert v['master_sha256']==now and u['record_hash']==v['record_hash'] and v['retained_raceme_collars']==138
g=h(P/'primary-growth.csv')
assert g==h(A/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
r=R(P,'takeoff-readback.json')
assert r['master_sha256'] in (now,pack['original_sha256']) and r['parent_sha256']==PRE
assert r['fully_original_release_action_hashes']==296 and r['adjusted_native_flights']>140
assert r['old_step_median_mm']>30 and r['corrected_step_median_mm']<r['old_step_median_mm']*.3
assert r['minimum_full_view_inset']>0 and r['max_rejoined_old_route_error_mm']<.001
q=R(A,'framing-readback.json');assert q['master_sha256']==PRE and q['existing_authored_dates']==155
new_min={}
for f,data in q['frames'].items():
 t=float(f);m=min(w for x in data['conservative_all_plant_min_insets'].values()for w in x)
 motion=[v['minimum_native_inset']for q0 in r['per_flight'].values()for v in q0 if v['frame']==t]
 new_min[f]=min([m]+motion)
assert len(new_min)==155 and min(new_min.values())>0
s={'master_sha256':now,'parent_sha256':PRE,'unchanged_native_growth_gauge_hash':g,'all_existing_camera_study_dates':new_min,
   'smallest_conservative_inset':min(new_min.values()),'native_calendar':R(P,'calendar-readback.json'),
   'flower_releases':{k:v for k,v in r.items()if k!='per_flight'},
   'retained_musubi_seats':138,'retained_fruit':y['count'],
   'scope':'A small motion splice on the original Aoba tracks. Other full plant and phone framing is the prior retained native envelope. Same authored life and review, not a new independent biological simulation or a device result.'}
(P/'hirari-verification.json').write_text(json.dumps(s,indent=2)+'\n')
print('VERIFIED',r['adjusted_native_flights'],r['all_actual_pose_checks'],r['old_step_median_mm'],r['corrected_step_median_mm'],flush=True)
