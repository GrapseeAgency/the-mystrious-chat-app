"""Audit authored lineage, actual geometry, fixed stills and native animation."""
from pathlib import Path
import sys,hashlib,json,re
import numpy as np
from PIL import Image
p=Path('.');q=Path(sys.argv[1])
def digest(x):
    with x.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(where,name):return json.loads((where/name).read_text())
master=digest(p/'Wisteria-Nodo.blend');base=digest(q/'Wisteria-Hibiki.blend')
assert base=='73b523db7446843929f5d027df9a4362681004899a0131e3ae9dfff839672c1b'
r=load(p,'repack-check.json');assert r['master_sha256']==master and r['pack_bytes']==(p/'Wisteria-Nodo.blend').stat().st_size<104857600
x,y=load(q,'hibiki-identity.json'),load(p,'nodo-identity.json')
assert [x['master_sha256'],y['master_sha256']]==[base,master]
assert all(x[d]==y[d] for d in ('counts','hashes'))
lineage_hashes=y['hashes']
a,b=load(q,'verified.json'),load(p,'verified.json')
assert [a['sha256'],b['sha256']]==[base,master]
for k in ('active_mesh_objects','v10_objects','arm_births','plant_objects','primary_roots','adult_leaflet_range','native_frame_range'):
    assert a[k]==b[k],k
assert a['phone_cameras'].keys()==b['phone_cameras'].keys()
for k in a['phone_cameras']:
    assert {n:w for n,w in a['phone_cameras'][k].items() if n!='minimum_LTRB'}=={n:w for n,w in b['phone_cameras'][k].items() if n!='minimum_LTRB'}
assert len(b['frames'])==155 and a['frames'].keys()==b['frames'].keys()
changed={};visual={}
same=('visible_seeds','visible_husks','counts','crown_arms','training_laterals_before_cut','compound_leaves','primary_diameter_mm_at_84mm')
for f,y0 in b['frames'].items():
    x0=a['frames'][f]
    for k in same: assert x0[k]==y0[k],(f,k)
    if x0['text_box_vertex_hits']!=y0['text_box_vertex_hits']:
        changed[f]={'before':x0['text_box_vertex_hits'],'after':y0['text_box_vertex_hits']}
    visual[f]=min(min(w)for w in y0['insets'].values())
g=digest(p/'primary-growth.csv')
assert g==digest(q/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
c=load(p,'calendar-readback.json')
assert c['master_sha256']==master and c['original_editable_scene_frames']==[1,1092] and c['review_frame_range']==[1,1815]
cd=load(q,'calendar-readback.json')
for x0,y0 in zip(cd['scene_strips'],c['scene_strips'],strict=True):
    assert {a:v for a,v in x0.items()if a!='saved_source'}=={a:v for a,v in y0.items()if a!='saved_source'}
assert cd['linked_native_materials']==c['linked_native_materials']
mark=load(p,'mark-readback.json');seed=load(p,'kernel-readback.json')
assert all(t['master_sha256'] in (master,r['original_sha256'])for t in (mark,seed))
assert mark['scars']==68 and mark['samples']==340 and mark['root_offset_at_transfer_max_mm']<.002
assert seed['seeds']==204 and seed['fruits']==68
old=load(p,'hibiki-kernel-control.json')
learned=dict(closed=204,last_contact=114,before_switch=65,held=65,cast=65)
assert old['master_sha256']==base and old['seeds']==204 and old['fruits']==68
for name,total in learned.items():
    assert len(old['overlaps'].get(name+'_inner',[]))==total
    assert not seed['overlaps'].get(name+'_inner') and not seed['overlaps'].get(name+'_outer')
def pic(label):
    n=p/(label+'.png')
    with Image.open(n)as im:
        assert im.format=='PNG' and im.info.get('File','')=='',(label,im.info)
        return np.asarray(im.convert('RGB'),dtype='int16'),im.size,im.info,digest(n)
stills={}
specs=re.findall(r'(\d+):(\d+):(\d+):(\d+):([A-Za-z0-9-]+)',(p/'source/proofs.sh').read_text())
for cam,t,samples,scale,label in specs:
    px,size,info,sha=pic(label)
    assert info['Scene'].startswith('Nodo 'if label.startswith('Nodo-')else 'Hibiki ')
    assert int(info['Frame'])==int(t)and info['Camera'].startswith(cam+' ')
    assert int(info['cycles.ViewLayer.samples'])==int(samples)
    assert px.std()>3,label
    stills[label]=dict(frame=int(t),camera=int(cam),size=list(size),samples=int(samples),sha256=sha)
pairs={}
for name in ('On-Valve','Winter-Seat','New-Spring'):
    x,size,j,h=pic('Hibiki-'+name+'-Control');y,ys,k,i=pic('Nodo-'+name)
    for key in ('Frame','Camera','cycles.ViewLayer.samples'):assert j[key]==k[key],(name,key)
    assert size==ys
    delta=np.abs(y-x)
    pairs[name]=dict(prior_sha256=h,nodo_sha256=i,pixels_differing_at_least_20=int((delta.max(2)>=20).sum()),
                      mean_rgb_difference=float(delta.mean()),size=list(size))
film=load(p,'close-check.json')
assert film['master_sha256']==master
assert film['movie_sha256']==digest(p/'Nodo-The-Old-Fruit-Seat.mp4')
assert film['distinct_source_pngs']==film['distinct_native_rgb']==film['distinct_decoded_rgb']
report={'master_sha256':master,'parent_sha256':base,'lineage_domains':len(lineage_hashes),'lineage_hashes':lineage_hashes,'growth_csv_sha256':g,'native_specimen_sample_dates':len(b['frames']),
    'same_frame_keys':same,'min_camera_insets':{str(k):round(v,5)for k,v in visual.items()},'text_box_hit_changes':changed,
    'review_strips':c['scene_strips'],'scars':{'root_offset_maximum_mm':mark['root_offset_at_transfer_max_mm'],'samples':340},
    'seed_inner_overlap_counts':{name:len(seed['overlaps'].get(name+'_inner',[]))for name in learned},
    'seed_prior_inner_overlap_counts':learned,
    'seed_outer_overlap_counts':{name:len(seed['overlaps'].get(name+'_outer',[]))for name in learned},
    'native_stills':stills,'matched_pairs':pairs,
    'scope':'Independent native readback of the inherited plant and retained review. The accepted film shows authored motion, not a live app, physics clearance, or new separately simulated seasonal growth. Small projection changes are listed rather than erased.'}
(p/'nodo-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(stills),'stills;',len(pairs),'matched controls;',len(b['frames']),'native measurements')
