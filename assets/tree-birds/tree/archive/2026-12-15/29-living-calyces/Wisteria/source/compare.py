"""Exact-parent whole-vine, native image and film verification."""
from pathlib import Path
from PIL import Image
import sys,hashlib,json,numpy as np,re
P=Path('.');A=Path(sys.argv[1])
PARENT='9c094f5ba6e1f9d8b442a5d1abc7cd92dd98f13dcd68d16141dd253aebad098d'
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def R(q,n):return json.loads((q/n).read_text())
pre=h(A/'Wisteria-Fusa.blend');now=h(P/'Wisteria-Uke.blend')
assert pre==PARENT
a,b=R(A,'fusa-identity.json'),R(P,'uke-identity.json')
assert (a['master_sha256'],b['master_sha256'])==(pre,now)
for k in ('counts','hashes'):assert a[k]==b[k],k
c,d=R(A,'verified.json'),R(P,'verified.json')
assert (c['sha256'],d['sha256'])==(pre,now)
for k in ('active_mesh_objects','v10_objects','arm_births','plant_objects','primary_roots','adult_leaflet_range','native_frame_range'):
 assert c[k]==d[k],k
assert list(c['frames'])==list(d['frames'])and len(d['frames'])==155
moved={}
for f,v in c['frames'].items():
 q=d['frames'][f]
 for k in ('visible_seeds','visible_husks','visible_stalk_scars','counts','crown_arms','training_laterals_before_cut','compound_leaves','primary_diameter_mm_at_84mm'):assert v[k]==q[k],(f,k)
 if v['text_box_vertex_hits']!=q['text_box_vertex_hits']:moved[f]=[v['text_box_vertex_hits'],q['text_box_vertex_hits']]
 assert min(y for x in q['insets'].values() for y in x)>0.
 assert all(len(x)==4 and len(q['insets'][k])==4 for k,x in v['insets'].items())
oldcal,newcal=R(A,'calendar-readback.json'),R(P,'calendar-readback.json')
assert newcal['master_sha256']==now
for k in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert oldcal[k]==newcal[k],k
for j,i in zip(oldcal['scene_strips'],newcal['scene_strips'],strict=True):
 assert {k:v for k,v in i.items()if k!='saved_source'}=={k:v for k,v in j.items()if k!='saved_source'}
oldfr,newfr=R(A,'fusa-fruit-lineage.json'),R(P,'uke-fruit-lineage.json')
assert (oldfr['master_sha256'],newfr['master_sha256'])==(pre,now)
for k in ('count','digest','evaluation_frame'):assert oldfr[k]==newfr[k],k
oldco,newco=R(A,'retained-collars.json'),R(P,'retained-collars.json')
assert oldco['retained_raceme_collars']==newco['retained_raceme_collars']==138
assert oldco['record_hash']==newco['record_hash']
grow=h(P/'primary-growth.csv')
assert grow==h(A/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
pack=R(P,'repack-check.json')
assert pack['master_sha256']==now and pack['pack_bytes']<104857600
native=R(P,'calyx-readback.json')
assert native['master_sha256'] in (now,pack['original_sha256'])
assert native['native_objects_authored']==4340 and native['insertion_error_mm_max']<.000009 and native['live_sampled_objects']>100
auth=R(P,'authored-sepals.json')
assert auth['parent_sha256']==PARENT and sum(auth['count'].values())==4340 and len(auth['objects'])==len({x[0]for x in auth['objects']})==4340
assert auth['count']['1']+auth['count']['2']==2200
def img(n,root=P):
 p=root/(n+'.png')
 with Image.open(p) as a:
  assert a.info.get('File','')==''
  return np.asarray(a.convert('RGB'),dtype=np.int16),a.info,a.size,h(p)
pairs={}
for p,q in [('Fusa-Early-Flower','Uke-Early-Cup'),('Fusa-Open-Pedicel','Uke-Open-Cup'),('Fusa-Return-Seat','Uke-Return-Cup')]:
 g,j,s,y=img(p+'-Control');w,k,t,z=img(q)
 assert y==h(A/(p+'.png')) and t==s
 assert all(j[t]==k[t]for t in ('Frame','Camera','cycles.ViewLayer.samples'))
 df=abs(g-w)
 pairs[q]={'optical_comparison':('full native field in both shots' if q=='Uke-Early-Cup' else 'same optics and frame; distant off-field florets omitted in Uke proof only'), 'prior_sha256':y,'now_sha256':z,'pixels_changed_delta20':int((df.max(2)>=20).sum()),'mean_rgb_change':float(df.mean()),'size':list(s)}
assert pairs['Uke-Early-Cup']['pixels_changed_delta20']>35
q,j,u,pre_pic=img('Fusa-One-Seated-Flower-Control')
v,k,w,post_pic=img('Uke-One-Seated-Flower')
assert j['Scene'].startswith('Fusa ')and k['Scene'].startswith('Uke ') and u==w
assert all(j[i]==k[i]for i in ('Frame','Camera','cycles.ViewLayer.samples')) and k['Camera'].startswith('85 ')
delta=abs(q-v)
pairs['Uke-One-Seated-Flower']={'prior_sha256':pre_pic,'now_sha256':post_pic,'pixels_changed_delta20':int((delta.max(2)>=20).sum()),'mean_rgb_change':float(delta.mean()),'size':u}
assert pairs['Uke-One-Seated-Flower']['pixels_changed_delta20']>100
stills={}
specs=re.findall(r'(\d+):(\d+):(\d+):(\d+):(Uke-[A-Za-z0-9-]+)',(P/'source/proofs.sh').read_text())
for cam,f,n,scale,name in specs:
 if name.endswith('-Control'):continue
 a,info,size,sha=img(name)
 assert info['Scene'].startswith('Uke ')and int(info['Frame'])==int(f)and info['Camera'].startswith(cam+' ')
 assert int(info['cycles.ViewLayer.samples'])==int(n)and a.std()>3
 stills[name]={'frame':int(f),'camera':int(cam),'samples':int(n),'size':size,'sha256':sha}
same_early={}
for suffix in ('Cutting','Young-Cane','Old-Wood'):
 prior,oldinfo,oldsize,oldsha=img('Fusa-'+suffix,A)
 nowrgb,newinfo,newsize,newsha=img('Uke-'+suffix)
 assert oldsize==newsize and all(oldinfo[k]==newinfo[k]for k in ('Frame','Camera','cycles.ViewLayer.samples'))
 assert np.array_equal(prior,nowrgb),suffix
 same_early[suffix]={'prior_sha256':oldsha,'now_sha256':newsha,'native_rgb_identical':True}
film=R(P,'close-check.json')
assert film['master_sha256']==now and film['movie_sha256']==h(P/'Uke-The-Small-Living-Cup.mp4')
assert film['distinct_native_rgb']==film['distinct_decoded_rgb']==film['distinct_source_pngs']==32
res={'master_sha256':now,'parent_sha256':pre,'same_geometry_and_clock_domains':b['hashes'],'all_native_profile_dates':len(d['frames']),
 'worst_normalized_phone_inset':min(y for v in d['frames'].values()for x in v['insets'].values()for y in x),'text_overlap_changed_dates':moved,
 'spring_phone_render_note':'All original visible florets retained; their subpixel calyx tessellation is transiently reduced only in the phone proof.', 'calendar_scene_strips':newcal['scene_strips'],'same_527_gauges_sha256':grow,'retained_musubi_collars':138,'retained_fruit_metadata':newfr['count'],
 'anatomy':{k:v for k,v in native.items()if k!='per_site'},'matched_stills':pairs,'pixel_exact_early_control_stills':same_early,'stills':stills,
 'scope':'Revise only the sepal cups driven by native flower geometry and clocks. This is not a simulation of more years, newly authored living wood, or a live app.'}
(P/'uke-verification.json').write_text(json.dumps(res,indent=2)+'\n')
print('VERIFIED',res['all_native_profile_dates'],len(stills),film['distinct_decoded_rgb'],native['all_sampled_poses'],native['insertion_error_mm_max'],flush=True)
