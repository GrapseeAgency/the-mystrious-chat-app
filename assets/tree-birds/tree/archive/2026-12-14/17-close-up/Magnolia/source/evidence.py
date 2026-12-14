"""Non-render verification of native and edited output files. Run after encoding."""
import json,hashlib,subprocess
from pathlib import Path
from PIL import Image
from collections import Counter
D=Path(__file__).resolve().parents[1]
def read(f):return json.loads((D/f).read_text())
sha=hashlib.sha256((D/'Magnolia-Velvet.blend').read_bytes()).hexdigest()
for n,key in [('continuity','output_SHA256'),('verification','fileSHA256'),('internodes','SHA256'),('scar-contact','SHA256'),('unions','SHA256'),('profile-meter','SHA256'),('abscission','SHA256'),('flowerproof','SHA256')]:
 assert read(n+'.json')[key]==sha,(n,key)
for pose in ('01','04'):
 observed=read('internodes.json')[pose]
 contact=read('scar-contact.json')[pose]
 assert observed['bark_samples']==contact['original_measurements'] and contact['overall_upper_mm']<.001
 assert observed['nearest_blade_observations']==observed['live'] and observed['live']>0
 assert observed['nearest_nursery_blade_to_socket_mm_P50_P95_P100'][2]<.001
 assert observed['relief_error_mm']<.001 and observed['lens_alignment_mm']<.001
 union=read('unions.json')[pose]
 assert union['max_contact_delta_mm']<.01 and union['rise_error_mm']<.002
 assert all(v['moving_vertices']>0 for v in union['records'])
 assert len(set(v['arm'] for v in union['records']))==10
assert read('profile-meter.json')['worst_px']<.004
key_data=read('key-blocks.json')
assert key_data['output_SHA256']==sha and key_data['matched']
fibre=read('velvet-readback.json')
assert fibre['master']==sha and sum(x['hairs']for x in fibre['donors'].values())==4598
assert all(x['closed_shell_quads']==2664 for x in fibre['donors'].values())
contact=read('leaf-contact.json')
assert contact['output']==sha and contact['input']==read('continuity.json')['input_SHA256']
assert all(v['max_pivot_displacement_mm']<.002 for v in contact['records'].values())
assert all(any(q['turned_back']>0 for q in read('unions.json')[pose]['records'] if q['arm']==arm)for pose in ('01','04') for arm in set(r['arm'] for r in read('unions.json')[pose]['records']))
images={};hashes=set()
for name in ('node','shoot','wood','floral','field','phone'):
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
shots=read('shots.json');film=D/'Magnolia-Velvet.mp4'
stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=duration,width,height,codec_name,pix_fmt,nb_read_frames,r_frame_rate','-of','json',str(film)]))['streams'][0]
count=sum(x['hold'] for x in shots)
assert int(stream['nb_read_frames'])==count
assert stream['width']==376 and stream['height']==426 and stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
rows=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(film),'-vf','crop=376:376:0:0','-f','framemd5','-']).decode().splitlines()
dec=[s.split(',')[-1].strip()for s in rows if s and not s.startswith('#')]
assert len(dec)==count
result=dict(master_SHA256=sha,source_views=len(shots),native_views=int(len(set((q['cam'],q['f'])for q in shots))),source_from_stills=sum(q['original']!=None for q in shots),chapters=dict(Counter(q['chapter']for q in shots)),stream=stream,observed_decoded_yuv_hashes_without_caption=len(set(dec)),images=images,note='H.264 may give a different decoded hash on intentionally repeated frames. Count native camera/frame pairs rather than decoded hashes for source views.')
(D/'evidence.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Checked',len(images),'native plates and',count,'playback frames')


