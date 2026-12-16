"""Use distinct native exposures only, with the original model credited for retained early stages."""
from pathlib import Path
import hashlib,json,subprocess as sp,os,tempfile,sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shots import EARLY,OLD_PHONE,LATE,PHONE_LATE,FLOOR
P=Path(sys.argv[1]).resolve();verify='--verify'in sys.argv
if not verify:R=Path(sys.argv[2]).resolve()/'Proof'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text())
pc='ba1e816737591ae37792708f3773ef513e31ff555d1e6acbab8e8f304fa0ad39';pp='1cf53aa7ac6f9b97c144e027eeab72f3a815aa55c2d81069fbf9e28a7873ea11'
def load(sub,dir):
 D=dir/sub;q=J(D/(sub+'.json'))
 return D,q['source_sha256'],{r['frame']:r for r in q['frames']}
for part,video,fps,wh,oldseq,newseq,prior_sha in [
 ('whole','Yoshino-What-Winter-Keeps.mp4',5,(408,488),EARLY,LATE,pc),
 ('phone','Yoshino-What-Winter-Keeps-Profile.mp4',4,(390,844),OLD_PHONE,PHONE_LATE,pp),
 ('floor','Yoshino-Under-Bare-Branches.mp4',5,(616,462),(),FLOOR,pc)]:
 out=P/video;proof=out.with_suffix('.json');n=len(oldseq)+len(newseq)
 if verify:receipt=J(proof);native=receipt['source_frames']
 else:
  model=P.parent/('Yoshino-What-Winter-Keeps-Profile.blend'if part=='phone'else'Yoshino-What-Winter-Keeps.blend');md=H(model)
  new,m,idx=load(part,P);assert m==md
  plan=[]
  if oldseq:
   older,old,index=load(part,R);assert old==prior_sha
   for t in oldseq:plan.append((older,old,index[t],'exact retained Air in the Branches exposure'))
  for t in newseq:plan.append((new,m,idx[t],'new native exposure'))
  native=[]
  with tempfile.TemporaryDirectory(prefix='winter-keeps-')as d:
   for i,(base,digest,entry,tag)in enumerate(plan):
    f=base/entry['file'];assert H(f)==entry['sha256']and (entry['width'],entry['height'])==wh
    os.symlink(f,Path(d)/f'pose-{i:03d}.png')
    native.append(dict(index=i,frame=entry['frame'],file=entry['file'],source=tag,source_model_sha256=digest,source_image_sha256=entry['sha256']))
   sp.run(['ffmpeg','-v','error','-xerror','-y','-filter_threads','1','-threads','1','-framerate',str(fps),'-i',str(Path(d)/'pose-%03d.png'),'-an','-threads','2','-pix_fmt','yuv420p','-c:v','libx264','-preset','medium','-movflags','+faststart','-crf','14',str(out)],check=True)
 assert len(native)==n and len({v['source_image_sha256']for v in native})==n and all(a['frame']<b['frame']for a,b in zip(native,native[1:]))
 info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,r_frame_rate,nb_frames,pix_fmt','-of','json',str(out)]))['streams'][0]
 frames=[r.split(',')[-1].strip()for r in sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(out),'-threads','1','-f','framemd5','-']).decode().splitlines()if not r.startswith('#')]
 assert len(frames)==len(set(frames))==n and info['r_frame_rate']==f'{fps}/1' and (info['width'],info['height'])==wh
 res=dict(video=video,sha256=H(out),stream=info,source_frames=native,decoded_rgbyuv=frames,
          scope='All pictures are native Blender exposures from the claimed model. The earlier unchanged growth dates carry the old model and image checksums. Seasons are artistically compressed; no invented in-between frames.')
 if verify:assert res==receipt
 else:proof.write_text(json.dumps(res,indent=2,ensure_ascii=False))
 print('PASS',video,n,'native and independently decoded exposures')
