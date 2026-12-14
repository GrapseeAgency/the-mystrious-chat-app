"""Non-render verification of native and edited output files. Run after encoding."""
import json,hashlib,subprocess
from pathlib import Path
from PIL import Image
from collections import Counter
D=Path(__file__).resolve().parents[1]
def read(f):return json.loads((D/f).read_text())
sha=hashlib.sha256((D/'Magnolia-Unfurl.blend').read_bytes()).hexdigest()
for n,key in [('continuity','output_SHA256'),('verification','fileSHA256'),('internodes','SHA256'),('scar-contact','SHA256'),('unions','SHA256'),('profile-meter','SHA256'),('abscission','SHA256'),('flowerproof','SHA256')]:
 assert read(n+'.json')[key]==sha,(n,key)
quick=read('seat-test.json')
assert quick['SHA256']==sha
for pose in ('01','04'):
 assert quick[pose]['cap_hits']==quick[pose]['live'] and quick[pose]['live']>0
 observed=read('internodes.json')[pose]
 contact=read('scar-contact.json')[pose]
 assert observed['bark_samples']==contact['original_measurements'] and contact['overall_upper_mm']<.001
 assert observed['nearest_blade_observations']==observed['live'] and observed['live']>0
 assert observed['anchor_error_max_mm']<.004 and abs(observed['nearest_nursery_blade_to_skin_mm_P50_P95_P100'][2]-.34)<.005
 assert observed['relief_error_mm']<.001 and observed['lens_alignment_mm']<.001
 union=read('unions.json')[pose]
 assert union['max_contact_delta_mm']<.01 and union['rise_error_mm']<.002
 assert all(v['moving_vertices']>0 for v in union['records'])
 assert len(set(v['arm'] for v in union['records']))==10
assert read('profile-meter.json')['worst_px']<.004
key_data=read('key-blocks.json')
assert key_data['output_SHA256']==sha and key_data['matched']
fibre=read('unfurl-readback.json')
assert fibre['master']==sha and sum(x['hairs']for x in fibre['donors'].values())==4598
assert all(x['closed_shell_quads']==2664 for x in fibre['donors'].values())
contact=read('leaf-contact.json')
assert contact['output']==sha and contact['input']==read('continuity.json')['input_SHA256']
assert all(v['full']['resting_shift_max_mm']<.002 for v in contact['records'].values())
assert sum(v['full']['before'] for v in contact['records'].values())==17
assert sum(v['full']['after'] + v['full']['new_contacts'] for v in contact['records'].values())<17
coat=read('fine-hairs.json')
assert coat['master']==sha and coat['contacts']==coat['observations']
fit=read('edge-fit.json')
assert fit['observations']==coat['observations'] and fit['missing_before']>0 and fit['missing_after']==0
assert len(coat['camera_calibration'])==6 and len(coat['shape_samples'])==48
assert all(w['verified_edges']==1954 for w in coat['shape_samples'])
base=read('baseline/inputs.json')
with Image.open(D/'baseline'/'Nap.png')as before:
 assert before.size==(base['Nap']['width'],base['Nap']['height'])
 base['Nap']['raw_pixels_SHA256']=hashlib.sha256(before.tobytes()).hexdigest()
(D/'baseline'/'inputs.json').write_text(json.dumps(base,indent=2,ensure_ascii=False)+'\n')
assert contact['rib_tissue']['output']['max_offset_mm']<.051
assert all(any(q['bearing_points']>0 and q['max_roll_mm']>0 for q in read('unions.json')[p]['parent_frames']) for p in ('01','04'))
assert all(any(q['turned_back']>0 for q in read('unions.json')[pose]['records'] if q['arm']==arm)for pose in ('01','04') for arm in set(r['arm'] for r in read('unions.json')[pose]['records']))
scope=read('output-blades.json')['field_study']
assert all(x['source06_hits']>0 and x['focus_offset_mm']<.002 for x in scope if not x['camera'].startswith('Above'))
assert [s['frame'] for s in scope if s['camera'].startswith('Pinnate')]==[1319,1390,1434]
assert len(scope)==5
images={};hashes=set()
for name in ('node','shoot','vein','down','air','journey','wood','floral','field','phone'):
 for spp,sc,cam,f,w,h,file in read(name+'-shots.json'):
    p=D/'renders'/(file+'.png');im=Image.open(p);im.load()
    assert im.size==(w,h)
    digest=hashlib.sha256(im.tobytes()).hexdigest();assert digest not in hashes,file
    hashes.add(digest)
    assert max([b-a for a,b in im.getextrema()])>8,file
    info=dict(camera=cam,frame=f,width=w,height=h,samples=spp,raw_pixels_SHA256=digest)
    if sc=='04':
        assert im.mode=='RGBA';info['tree_bounds']=im.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox();assert info['tree_bounds']
    images[file]=info
shots=read('shots.json');film=D/'Magnolia-Unfurl.mp4'
stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=duration,width,height,codec_name,pix_fmt,nb_read_frames,r_frame_rate','-of','json',str(film)]))['streams'][0]
count=sum(x['hold'] for x in shots)
assert int(stream['nb_read_frames'])==count
assert stream['width']==448 and stream['height']==498 and stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
rows=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(film),'-vf','crop=448:448:0:0','-f','framemd5','-']).decode().splitlines()
dec=[s.split(',')[-1].strip()for s in rows if s and not s.startswith('#')]
assert len(dec)==count
follow=read('journey.json')
assert follow['master']==sha and len(follow['trajectory'])==29 and len(follow['photographs'])==7
route={row['frame']:row for row in follow['trajectory']}
for row in shots:
 if row['chapter']=='drift':
    assert route[row['f']]['view'].startswith(row['cam'])
    assert route[row['f']]['donor'].startswith('Blade 11 ')
    assert route[row['f']]['station']==6
assert min(r['first_surface_hits']for r in route.values())>0
assert min(r['fraction_of_vertices_in_gate']for r in route.values())>.97
assert -float(follow['blade_origin_delta_mm'][2])>300
result=dict(master_SHA256=sha,source_views=len(shots),native_views=int(len(set((q['cam'],q['f'])for q in shots))),source_from_stills=sum(q['original']!=None for q in shots),chapters=dict(Counter(q['chapter']for q in shots)),stream=stream,observed_decoded_yuv_hashes_without_caption=len(set(dec)),images=images,note='H.264 may give a different decoded hash on intentionally repeated frames. Count native camera/frame pairs rather than decoded hashes for source views.')
(D/'evidence.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Checked',len(images),'native plates and',count,'playback frames')




