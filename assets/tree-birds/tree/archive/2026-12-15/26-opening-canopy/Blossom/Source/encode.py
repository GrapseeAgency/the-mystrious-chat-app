"""Encode and verify exact native exposure sequences, with no synthesized frames."""
from pathlib import Path
import json,hashlib,subprocess as sub,sys,tempfile,shutil
from PIL import Image
sys.dont_write_bytecode=True
from pacing import WALL_DATES,WALL_STILLS,REUSE_AFTER
proof=Path(sys.argv[1]).resolve()
work=Path(sys.argv[2]).resolve()if len(sys.argv)>2 and not sys.argv[2].startswith('--')else Path('.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_text())

def garden_movie(target_dir):
    """Assemble the same actual native dates, reusing already high-res stills."""
    x=work/'motion';pre=get(x/'motion.json');sources={r['index']:r for r in pre['frames']}
    F=proof/'Studio';still=get(F/'still.json')
    assert pre['source_sha256']==still['source_sha256']
    h={r['frame']:r for r in still['frames']if r['view']=='wall'}
    captures=[]
    for i,t in enumerate(WALL_DATES):
        frame_file=f'pose-{i:03d}.png'
        if i in sources:
            r=sources[i];p=x/r['file']
            assert (r['frame'],r['file'],r['view'])==(t,frame_file,'wall')
            assert r['sha256']==sha(p) and (r['width'],r['height'])==(374,448)
            q=target_dir/frame_file;shutil.copyfile(p,q)
            captures.append(dict(r,source_kind='dedicated native movie exposure',encode_input_sha256=sha(q)))
        else:
            assert t in WALL_STILLS and i>=REUSE_AFTER
            r=h[t];p=F/r['file'];assert r['sha256']==sha(p)
            with Image.open(p) as img:
                assert img.size==(r['width'],r['height'])
                q=target_dir/frame_file
                img.convert('RGB').resize((374,448),Image.Resampling.LANCZOS).save(q)
            captures.append(dict(r,index=i,source_kind='same-date native garden plate, spatially resized',encode_input_sha256=sha(q)))
    return dict(source=pre['source'],source_sha256=pre['source_sha256'],frames=captures)

for mode,title,fps,n,start,end in [
    ('motion','Yoshino-Opening-Canopy.mp4',5,34,1,1702),
    ('motion-stem','Yoshino-The-First-Green.mp4',6,21,208,234),
    ('portrait','Yoshino-Opening-Canopy-Profile.mp4',3,13,1,1702)]:
 film=proof/title;q=film.with_suffix('.json');verify='--verify' in sys.argv
 if verify:
  prior=get(q);exposures=prior['native']
 else:
  with tempfile.TemporaryDirectory(prefix='yoshino-encode-') as tmp:
   if mode=='motion':
    x=Path(tmp);exposures=garden_movie(x);files=['-i',str(x/'pose-%03d.png')]
   else:
    x=proof/'Portrait' if mode=='portrait' else work/mode
    exposures=get(x/(mode+'.json'));rows=exposures['frames'];assert len(rows)==n
    for i,r in enumerate(rows):
     expected=f"phone-{r['frame']:04d}.png" if mode=='portrait' else f'pose-{i:03d}.png'
     assert i==r['index'] and expected==r['file'] and r['sha256']==sha(x/r['file'])
    files=['-pattern_type','glob','-i',str(x/'phone-*.png')]if mode=='portrait'else ['-i',str(x/'pose-%03d.png')]
   sub.run(['ffmpeg','-v','error','-xerror','-y','-filter_threads','1','-threads','1','-framerate',str(fps),
            *files,'-an','-threads','2','-pix_fmt','yuv420p','-c:v','libx264',
            '-preset','medium','-movflags','+faststart','-crf','14',str(film)],check=True)
 rows=exposures['frames'];assert len(rows)==n and len({r['sha256']for r in rows})==n
 assert (rows[0]['frame'],rows[-1]['frame'])==(start,end)
 if mode=='motion':
  assert [r['frame']for r in rows]==list(WALL_DATES)
  assert len({r['encode_input_sha256']for r in rows})==n
  for i,r in enumerate(rows):
   if r['source_kind'].startswith('same-date'):
    assert (proof/'Studio'/r['file']).is_file() and r['sha256']==sha(proof/'Studio'/r['file'])
    assert r['frame'] in WALL_STILLS and i>=REUSE_AFTER
 probe=json.loads(sub.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
    'stream=codec_name,width,height,duration,nb_frames,pix_fmt,r_frame_rate','-of','json',str(film)]))['streams'][0]
 z=sub.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(film),'-threads','1','-map','0:v:0','-f','framemd5','-']).decode().splitlines()
 md=[k.rsplit(',',1)[1].strip()for k in z if not k.startswith('#')]
 assert (probe['codec_name'],probe['pix_fmt'],probe['r_frame_rate'])==('h264','yuv420p',f'{fps}/1')
 assert len(md)==len(set(md))==int(probe['nb_frames'])==n,(len(md),n)
 data=dict(file=film.name,sha256=sha(film),encoding=probe,native=exposures,decoded_frames=md,
  scope='Direct native Cycles captures, including the same-date higher resolution garden plates where noted in the native manifest. Spatial reduction only; no interposed or held frames. Dates condense the existing calendar.')
 if verify:assert prior==data
 else:q.write_text(json.dumps(data,indent=2,ensure_ascii=False))
 print('PASS',title,len(md),'different native and independently decoded frames')
