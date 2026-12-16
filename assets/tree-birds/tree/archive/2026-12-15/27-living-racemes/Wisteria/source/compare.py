"""Check native lineages, fixed profiles and matched first growing seats."""
from pathlib import Path
import hashlib,json,sys,re
import numpy as np
from PIL import Image
P=Path('.');B=Path(sys.argv[1])
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def R(d,n):return json.loads((d/n).read_text())
old=H(B/'Wisteria-Fushi.blend');new=H(P/'Wisteria-Musubi.blend')
assert old=='53346a2e9086add610a6493340f6eb020f14b1bbcaab4e668bbebd8ee18ace92'
f,g=R(B,'fushi-identity.json'),R(P,'musubi-identity.json')
assert [f['master_sha256'],g['master_sha256']]==[old,new]
for k in ('hashes','counts'):assert f[k]==g[k],k
a,b=R(B,'verified.json'),R(P,'verified.json')
assert [a['sha256'],b['sha256']]==[old,new]
for k in ('active_mesh_objects','v10_objects','arm_births','plant_objects','primary_roots','adult_leaflet_range','native_frame_range'):
    assert a[k]==b[k],k
assert a['frames'].keys()==b['frames'].keys()and len(b['frames'])==155
hold=('visible_seeds','visible_husks','visible_stalk_scars','counts','crown_arms','training_laterals_before_cut','compound_leaves','primary_diameter_mm_at_84mm')
hits={}
for f0,t in a['frames'].items():
    n=b['frames'][f0]
    assert min(x for v in n['insets'].values()for x in v)>0
    for k in hold:assert t[k]==n[k],(f0,k)
    if t['text_box_vertex_hits']!=n['text_box_vertex_hits']:hits[f0]=[t['text_box_vertex_hits'],n['text_box_vertex_hits']]
growth=H(P/'primary-growth.csv')
assert growth==H(B/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
o,n=R(B,'calendar-readback.json'),R(P,'calendar-readback.json')
assert n['master_sha256']==new
for k in ('original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials'):assert o[k]==n[k],k
for x,y in zip(o['scene_strips'],n['scene_strips'],strict=True):
    assert {k:z for k,z in x.items()if k!='saved_source'}=={k:z for k,z in y.items()if k!='saved_source'}
c,d=R(B,'fushi-fruit-lineage.json'),R(P,'musubi-fruit-lineage.json')
assert [c['master_sha256'],d['master_sha256']]==[old,new]
for k in ('digest','count','evaluation_frame'):assert c[k]==d[k],k
native=R(P,'raceme-readback.json');packed=R(P,'repack-check.json')
assert native['master_sha256']in (new,packed['original_sha256']) and packed['master_sha256']==new
assert packed['pack_bytes']<104857600 and native['racemes']==len(R(P/'source','collar-plan.json')['chosen'])
samples=[t for rows in native['records'].values()for t in rows]
old_lip=[t['old_rachis_inside_socket_mm'][1]for t in samples]
new_lip=[t['new_rachis_inside_socket_mm'][1]for t in samples]
widths={t['frame']:t for t in native['lead_dates']}
assert 1068 in widths, list(widths)
assert widths[1068]['new_rachis_inside_socket_mm'][1]<widths[1068]['old_rachis_inside_socket_mm'][1]
assert widths[1068]['new_ring_into_wood_mm'][0]<=widths[1068]['old_ring_into_wood_mm'][0]+.10
def pic(p):
    with Image.open(p)as o:
        assert o.info.get('File','')==''
        return np.asarray(o.convert('RGB'),dtype='int16'),o.info,o.size,H(p)
stills={}
specs=re.findall(r'(\d+):(\d+):(\d+):(\d+):(Musubi-[A-Za-z0-9-]+)',(P/'source'/'proofs.sh').read_text())
for cam,f1,ns,scale,name in specs:
    if name.endswith('Trial'):continue
    px,info,shape,sh=pic(P/(name+'.png'))
    assert info['Scene'].startswith('Musubi ')and int(info['Frame'])==int(f1)and info['Camera'].startswith(cam+' ')
    assert int(info['cycles.ViewLayer.samples'])==int(ns) and px.std()>3
    stills[name]=dict(camera=int(cam),frame=int(f1),samples=int(ns),size=shape,sha256=sh)
pairs={}
for n0 in ('Return-Seat','Flowering'):
    old_still='Fushi-'+n0+'.png'
    prev,c,rc,x=pic(P/('Fushi-'+n0+'-Control.png'))
    assert x==H(B/old_still)
    now,d0,rd,y=pic(P/('Musubi-'+n0+'.png'))
    assert rc==rd
    for k in ('Camera','Frame','cycles.ViewLayer.samples'):assert c[k]==d0[k],(n0,k)
    difference=np.abs(now-prev)
    pairs[n0]={'hash_before':x,'hash_after':y,'rgb_mean_delta':float(difference.mean()),'pixels_at_least_20_different':int((difference.max(2)>=20).sum())}
assert pairs['Return-Seat']['pixels_at_least_20_different']>80
m=R(P,'close-check.json')
assert m['master_sha256']==new and m['movie_sha256']==H(P/'Musubi-Where-the-Flowers-Start.mp4')
assert m['distinct_native_rgb']==m['distinct_decoded_rgb']==m['distinct_source_pngs']
result={'master_sha256':new,'parent_sha256':old,'original_lineage':g['hashes'],'birth_gauge_csv_sha256':growth,
        'prior_fruit_and_seed_digest':d['digest'],'sampled_whole_poses':len(b['frames']),'changed_profile_label_hits':hits,
        'calendar':n,'racemes_measured':native['racemes'],'actual_seat_observations':native['raceme_dates'],
        'distal_points_retained':native['untouched_distal_positions'],'central_rim_lip_max_mm_median_before_after':[float(np.median(old_lip)),float(np.median(new_lip))],
        'inside_prior_socket_before_after':[sum(q<=0 for q in old_lip),sum(q<=0 for q in new_lip)],'hero_return':widths[1068],
        'native_stills':stills,'matched_pairs':pairs,'scope':'Matched local geometry and original growth/season control data. Not a simulation of further independent years, a universal intersection check, or an installed app.'}
(P/'musubi-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(len(stills),'stills;',len(pairs),'matched still pairs;',len(samples),'native seat samples; movie',m['distinct_decoded_rgb'],flush=True)
