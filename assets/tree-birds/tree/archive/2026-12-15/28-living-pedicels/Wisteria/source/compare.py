"""Independent exact-parent geometry, handoff, image and film verification."""
from pathlib import Path
import sys,json,hashlib,re,numpy as np
from PIL import Image
P=Path('.');A=Path(sys.argv[1])
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def R(p,n):return json.loads((p/n).read_text())
prev=digest(A/'Wisteria-Musubi.blend');now=digest(P/'Wisteria-Fusa.blend')
assert prev=='bbcf1b26f9d49a11f4a0aeac9ba9fb5b95ae613bf4a44c7b26ae806c8f3be0c6'
x=R(A,'musubi-identity.json');y=R(P,'fusa-identity.json')
assert [x['master_sha256'],y['master_sha256']]==[prev,now]
for k in ('counts','hashes'):assert x[k]==y[k],k
b=R(A,'verified.json');c=R(P,'verified.json')
assert [b['sha256'],c['sha256']]==[prev,now]
for k in ('active_mesh_objects','v10_objects','arm_births','plant_objects','primary_roots','adult_leaflet_range','native_frame_range'):
    assert b[k]==c[k],k
assert list(c['frames'])==list(b['frames'])and len(c['frames'])==155
moved={}
for name,o in b['frames'].items():
    p=c['frames'][name]
    for k in ('visible_seeds','visible_husks','visible_stalk_scars','counts','crown_arms','training_laterals_before_cut','compound_leaves','primary_diameter_mm_at_84mm'):
        assert o[k]==p[k],(name,k)
    if o['text_box_vertex_hits']!=p['text_box_vertex_hits']:moved[name]=[o['text_box_vertex_hits'],p['text_box_vertex_hits']]
    assert min(w for pair in p['insets'].values()for w in pair)>0
growth=digest(P/'primary-growth.csv')
assert growth==digest(A/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
o=R(A,'calendar-readback.json');v=R(P,'calendar-readback.json')
assert v['master_sha256']==now
for key in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert o[key]==v[key],key
for j,i in zip(o['scene_strips'],v['scene_strips'],strict=True):
    assert {k:w for k,w in j.items()if k!='saved_source'}=={k:w for k,w in i.items()if k!='saved_source'}
m,n=R(A,'musubi-fruit-lineage.json'),R(P,'fusa-fruit-lineage.json')
assert [m['master_sha256'],n['master_sha256']]==[prev,now]
for k in ('count','digest','evaluation_frame'):assert m[k]==n[k],k
b0=R(P,'retained-collars.json')
assert b0['master_sha256']==now and b0['retained_raceme_collars']==138
pack=R(P,'repack-check.json');assert pack['master_sha256']==now and pack['pack_bytes']<104857600
native=R(P,'pedicel-readback.json')
assert native['master_sha256'] in (now,pack['original_sha256']) and native['authored_pedicels']==len(R(P/'source','pedicel-plan.json')['chosen'])
assert native['worst_pin_delta_mm']<.008 and native['worst_rest_delta_mm']<.008
rows=[r for e in native['per_stalk'].values()for r in e]
old=np.array([r['bend_deg_before']for r in rows]);new=np.array([r['bend_deg_after']for r in rows])
assert np.median(new)<np.median(old)-4
def img(name,root=P):
    f=root/(name+'.png')
    with Image.open(f)as pic:
        assert pic.info.get('File','')==''
        return np.asarray(pic.convert('RGB'),dtype='int16'),pic.info,pic.size,digest(f)
pairs={}
for previous,current in [('Musubi-Swelling','Fusa-Early-Flower'),('Musubi-Spring-Seat','Fusa-Open-Pedicel'),('Musubi-Return-Seat','Fusa-Return-Seat')]:
    g,j,sz,h=img(previous+'-Control');a,k,sc,sh=img(current)
    assert h==digest(A/(previous+'.png')) and sz==sc
    assert all(j[q]==k[q]for q in ('Frame','Camera','cycles.ViewLayer.samples'))
    z=abs(g-a)
    pairs[current]={'before_sha256':h,'after_sha256':sh,'pixels_with_delta20':int((z.max(2)>=20).sum()),'mean_rgb_change':float(z.mean()),'size':list(sz)}
assert pairs['Fusa-Early-Flower']['pixels_with_delta20']>35
stills={}
specs=re.findall(r'(\d+):(\d+):(\d+):(\d+):(Fusa-[A-Za-z0-9-]+)',(P/'source/proofs.sh').read_text())
for cam,f,ns,_,name in specs:
    if name.endswith('-Trial'):continue
    pix,info,size,sha=img(name)
    assert info['Scene'].startswith('Fusa ')and int(info['Frame'])==int(f)and info['Camera'].startswith(cam+' ')
    assert int(info['cycles.ViewLayer.samples'])==int(ns)and pix.std()>3
    stills[name]={'frame':int(f),'camera':int(cam),'samples':int(ns),'size':size,'sha256':sha}
film=R(P,'close-check.json')
assert film['master_sha256']==now and film['movie_sha256']==digest(P/'Fusa-The-Little-Stalk-Between.mp4')
assert film['distinct_source_pngs']==film['distinct_native_rgb']==film['distinct_decoded_rgb']
res={'master_sha256':now,'parent_sha256':prev,'six_lineage_domains':y['hashes'],'counts_fruit_lineage':n['count'],'existing_wood_and_raceme_seats':b0,
    'same_growth_gauge_sha256':growth,'calendar_scene_strips':v['scene_strips'],'whole_specimen_dates':len(c['frames']),
    'changed_profile_text_hit_dates':moved,'native_readback_summary':{k:w for k,w in native.items()if k!='per_stalk'},
    'prior_median_local_bend_deg':float(np.median(old)),'new_median_local_bend_deg':float(np.median(new)),
    'smaller_measured_corner':int((new<old).sum()),'larger_measured_corner':int((new>old).sum()),
    'matched_stills':pairs,'stills':stills,'scope':'Evaluated tapered tubes from the living flower stalks, with exact original root and calyx rim points. Previous crown geometry, bloom schedule and authored seasonal return remain. Offline native proof only.'}
(P/'fusa-verification.json').write_text(json.dumps(res,indent=2)+'\n')
print('VERIFIED',len(rows),'native stem dates',len(stills),'stills, film',film['distinct_decoded_rgb'],'median bends',res['prior_median_local_bend_deg'],res['new_median_local_bend_deg'],flush=True)
