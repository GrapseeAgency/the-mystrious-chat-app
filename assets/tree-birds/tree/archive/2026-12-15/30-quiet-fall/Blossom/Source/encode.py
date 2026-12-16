"""Native fall film and same-tree lineage; any re-used exact plate is documented."""
from pathlib import Path
import hashlib,json,shutil,subprocess as sp,sys,tempfile
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shots import GARDEN_FALL,PHONE_FALL,GROUND_FALL
P=Path(sys.argv[1]).resolve();verify='--verify' in sys.argv
if not verify:
 parent=Path(sys.argv[2]).resolve()
 work=Path(sys.argv[3]).resolve()
assert P.name=='Proof'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_text())
def loom(V,Y,p):
 x=get(V/Y);assert x['source_sha256']==p
 return {r['frame']:r for r in x['frames'] if r['view'] in ('wall','phone','ground')}
work_movies=[
 ('garden','Yoshino-The-Quiet-Fall.mp4',4,(374,448),24),
 ('phone','Yoshino-The-Quiet-Fall-Profile.mp4',3,(390,844),21),
 ('ground','Yoshino-At-the-Grass-Line.mp4',4,(488,366),10)]
if not verify:
 studio=H(P.parent/'Yoshino-The-Quiet-Fall.blend')
 portrait=H(P.parent/'Yoshino-The-Quiet-Fall-Profile.blend')
 parent_studio='09d9b3987b21b5d041c2e9f47d94e0c1a135db4f080beb0303d74d94c415c2fc'
 parent_phone='963fb4964c8c2278341f266c9cac484e2933ce6e3c3547d7a33811eaa7a9ef73'
 assert H(parent/'Yoshino-Opening-Canopy.blend')==parent_studio
 assert H(parent/'Yoshino-Opening-Canopy-Profile.blend')==parent_phone
def data(mode):
 src=[]
 if mode=='garden':
  inh=parent/'Proof'/'Studio';old=get(inh/'still.json');assert old['source_sha256']==parent_studio
  st=P/'Studio';new=get(st/'still.json');assert new['source_sha256']==studio
  lookupA={r['frame']:r for r in old['frames']if r['view']=='wall'}
  lookupB={r['frame']:r for r in new['frames']if r['view']=='wall'}
  src.append((1,st,lookupB[1],studio,'authored archive'))
  for t in (22,104,217,533,843,949,1327,1382):
   src.append((t,inh,lookupA[t],parent_studio,'exact inherited Opening Canopy frame'))
  for t in (1456,*GARDEN_FALL,1567,1623,1702):
   src.append((t,st,lookupB[t],studio,'authored archive'))
 elif mode=='phone':
  inh=parent/'Proof'/'Portrait';old=get(inh/'portrait.json');assert old['source_sha256']==parent_phone
  st=P/'Portrait';new=get(st/'portrait.json');assert new['source_sha256']==portrait
  lookupA={r['frame']:r for r in old['frames']if r['view']=='phone'}
  lookupB={r['frame']:r for r in new['frames']if r['view']=='phone'}
  for t in (1,104,533,843,949,967,1382):
   src.append((t,inh,lookupA[t],parent_phone,'exact inherited Opening Canopy frame'))
  for t in (1456,*PHONE_FALL,1567,1623,1702):
   src.append((t,st,lookupB[t],portrait,'authored archive'))
 else:
  root=work/'motion-ground';q=get(root/'motion-ground.json');assert q['source_sha256']==studio
  by={r['frame']:r for r in q['frames']}
  src=[(t,root,by[t],studio,'direct native lower-camera capture')for t in GROUND_FALL]
 return src
for mode,name,fps,wh,n in work_movies:
 film=P/name
 proof=film.with_suffix('.json')
 if verify:
  prior=get(proof);native=prior['native']
 else:
  from PIL import Image
  native=[]
  with tempfile.TemporaryDirectory(prefix='yoshino-quiet-') as x:
   temp=Path(x)
   for i,(t,R,r,base,kind) in enumerate(data(mode)):
    old=R/r['file'];assert H(old)==r['sha256'] and r['frame']==t
    q=temp/f'pose-{i:03d}.png'
    with Image.open(old) as im:
     a=im.size;assert a==(r['width'],r['height'])
     if a==wh:shutil.copyfile(old,q)
     else:im.convert('RGB').resize(wh,Image.Resampling.LANCZOS).save(q)
    v=dict(index=i,frame=t,source_file=r['file'],source_sha256=r['sha256'],source_model_sha256=base,
           source_kind=kind,native_dimensions=list(a),encode_input_sha256=H(q),view=r['view'])
    native.append(v)
   assert len(native)==n
   sp.run(['ffmpeg','-v','error','-xerror','-y','-filter_threads','1','-threads','1','-framerate',str(fps),'-i',str(temp/'pose-%03d.png'),
           '-an','-threads','2','-pix_fmt','yuv420p','-c:v','libx264','-preset','medium','-movflags','+faststart','-crf','14',str(film)],check=True)
 assert len(native)==n and len({r['encode_input_sha256']for r in native})==n
 assert all(a['frame']<b['frame'] for a,b in zip(native,native[1:]))
 info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
  'stream=codec_name,width,height,duration,nb_frames,pix_fmt,r_frame_rate','-of','json',str(film)]))['streams'][0]
 md=sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(film),'-threads','1','-map','0:v:0','-f','framemd5','-']).decode()
 frames=[v.split(',')[-1].strip()for v in md.splitlines()if not v.startswith('#')]
 assert len(frames)==len(set(frames))==n and info['width']==wh[0] and info['height']==wh[1] and info['r_frame_rate']==f'{fps}/1'
 d=dict(file=name,sha256=H(film),encoding=info,native=native,decoded_frames=frames,
        scope='Original native Blender exposures in their own simulated date order; same-tree age and early-season views carry their exact Opening Canopy source checksums, later selected captures are new. Spatial resize only if needed; never synthesized frame interpolation.')
 if verify:assert prior==d
 else:proof.write_text(json.dumps(d,indent=2,ensure_ascii=False))
 print('PASS',name,n,'native, independently decoded exposures')
