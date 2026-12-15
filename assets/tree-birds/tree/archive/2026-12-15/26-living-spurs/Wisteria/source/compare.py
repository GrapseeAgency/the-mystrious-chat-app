"""Check against the exact current published archive, not screenshots alone."""
from pathlib import Path
import hashlib,json,sys,re
from PIL import Image
import numpy as np
P=Path('.');B=Path(sys.argv[1])
def H(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(folder,name):return json.loads((folder/name).read_text())
a=H(B/'Wisteria-Nodo.blend');b=H(P/'Wisteria-Fushi.blend')
assert a=='41ad44ccc679e07ebb8103f3991e6566eac8794df982b0c8b61804b1c7fe5776'
old,new=read(B,'nodo-identity.json'),read(P,'fushi-identity.json')
assert [old['master_sha256'],new['master_sha256']]==[a,b]
for k in ('counts','hashes'):assert old[k]==new[k],k
oldread,newread=read(B,'verified.json'),read(P,'verified.json')
for k in ('active_mesh_objects','v10_objects','arm_births','plant_objects','primary_roots','adult_leaflet_range','native_frame_range'):
    assert oldread[k]==newread[k],k
assert oldread['frames'].keys()==newread['frames'].keys()and len(newread['frames'])==155
assert [oldread['sha256'],newread['sha256']]==[a,b]
same=('visible_seeds','visible_husks','visible_stalk_scars','counts','crown_arms','training_laterals_before_cut','compound_leaves','primary_diameter_mm_at_84mm')
hits={}
for f,q in oldread['frames'].items():
    z=newread['frames'][f]
    for k in same:assert q[k]==z[k],(f,k)
    if z['text_box_vertex_hits']!=q['text_box_vertex_hits']:
        hits[f]=dict(before=q['text_box_vertex_hits'],after=z['text_box_vertex_hits'])
    assert min(v for row in z['insets'].values()for v in row)>0
csv=H(P/'primary-growth.csv');assert csv==H(B/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
y,x=read(B,'calendar-readback.json'),read(P,'calendar-readback.json')
for k in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert x[k]==y[k],k
for u,v in zip(x['scene_strips'],y['scene_strips'],strict=True):
    assert {k:w for k,w in u.items()if k!='saved_source'}=={k:w for k,w in v.items()if k!='saved_source'}
t=read(P,'tissue-readback.json');r=read(P,'repack-check.json')
assert t['master_sha256']in (b,r['original_sha256'])and r['master_sha256']==b and x['master_sha256']==b
assert int(r['pack_bytes'])<104857600
seats_orig=read(P,'nodo-fruit-lineage.json');seats_new=read(P,'fushi-fruit-lineage.json')
assert [seats_orig['master_sha256'],seats_new['master_sha256']]==[a,b]
for k in ('digest','count','evaluation_frame'):assert seats_orig[k]==seats_new[k],k
assert t['wood_sites']==len(read(P/'source','seat-plan.json')['selection']) and t['wood_sites']>200
assert t['maximum_bud_error_mm']<.0003
hero='Whip · arm2.side2.shoot1'
hero_dates={row['frame']:row for row in t['site_dates'][hero]}
assert all(hero_dates[i]['new_root_mm'][1]<hero_dates[i]['prior_root_mm'][1] for i in (991,1068))
site_dates=[d for group in t['site_dates'].values()for d in group]
fewer=int(sum(o['new_outward']==0 and o['prior_outward']>0 for o in site_dates))
more=int(sum(o['new_outward']>0 and o['prior_outward']==0 for o in site_dates))
def still(name):
    f=P/(name+'.png')
    with Image.open(f)as p:
        assert p.info.get('File','')==''
        return np.array(p.convert('RGB'),dtype='int16'),p.info,p.size,H(f)
stills={}
rspec=re.findall(r'(\d+):(\d+):(\d+):(\d+):((?:Fushi|Nodo)-[A-Za-z0-9-]+)',(P/'source'/'proofs.sh').read_text())
for cam,f,sp,scale,name in rspec:
    if name.endswith('Trial'):continue
    q,i,d,z=still(name)
    assert i['Scene'].startswith('Nodo 'if name.startswith('Nodo-')else 'Fushi ')and int(i['Frame'])==int(f)and i['Camera'].startswith(cam+' ')
    assert int(i['cycles.ViewLayer.samples'])==int(sp) and q.std()>3
    stills[name]={'frame':int(f),'camera':int(cam),'samples':int(sp),'size':list(d),'sha256':z}
pairs={}
for name in ('Pod-Seat','Cork-Heel','Return-Seat'):
    x0,i,r0,sha0=still('Nodo-'+name+'-Control')
    x1,j,r1,sha1=still('Fushi-'+name)
    for k in ('Camera','Frame','cycles.ViewLayer.samples'):assert i[k]==j[k],(name,k)
    assert r0==r1
    diff=abs(x0-x1)
    pairs[name]={'size':r0,'prior_sha256':sha0,'new_sha256':sha1,'native_pixel_delta_20':int((diff.max(2)>=20).sum()),'mean_rgb_delta':float(diff.mean())}
assert pairs['Cork-Heel']['native_pixel_delta_20']>50
f=read(P,'close-check.json')
assert f['master_sha256']==b
assert f['movie_sha256']==H(P/'Fushi-Wood-to-the-Bud.mp4')
assert f['distinct_source_pngs']==f['distinct_native_rgb']==f['distinct_decoded_rgb']
report={'master_sha256':b,'parent_sha256':a,'same_lineage':new['hashes'],'measured_specimen_dates':155,
  'retained_fruiting_digest':seats_new['digest'],'same_orchard_gauge_sha256':csv,'matched_frame_fields':same,'changed_profile_text_hit_dates':hits,'native_stills':stills,
  'matched_pairs':pairs,'same_calendar_intervals':x['scene_strips'],'native_wood_sites':t['wood_sites'],
  'native_wood_site_dates':t['observations'],'untouched_bud_vertex_samples':t['untouched_bud_vertex_samples'],
  'smoothed_heel_inspections':{'formerly_has_outward_samples_now_none':fewer,'formerly_none_now_some':more},
  'hero_site':hero,'hero_winter_mm':[hero_dates[991][k]for k in ('prior_root_mm','new_root_mm')],
  'hero_spring_mm':[hero_dates[1068][k]for k in ('prior_root_mm','new_root_mm')],
  'scope':'Current calendared native observations of selected wood heels. Nearest original support signed-side probes, not a general collision certificate, or new independently simulated specimen years. Original bud/leaf/flower/seed animations are not replaced; material/wood surfaces themselves do change.'}
(P/'fushi-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(stills),'stills;',len(pairs),'matched controls;',f['distinct_decoded_rgb'],'unique film poses;',fewer,more,'two-way contact tallies')
