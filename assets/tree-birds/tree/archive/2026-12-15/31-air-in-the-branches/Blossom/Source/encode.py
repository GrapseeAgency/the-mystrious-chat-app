"""Encode independent direct native exposure sets. Never generate temporal in-betweens."""
from pathlib import Path
import subprocess as S,tempfile,sys,hashlib,json,os
sys.dont_write_bytecode=True
root=Path(sys.argv[1]).resolve();verify='--verify' in sys.argv
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda path:json.loads(path.read_text())
for mode,name,r,size,n in [('whole','Yoshino-Air-in-the-Branches.mp4',5,(408,488),38),('phone','Yoshino-Air-in-the-Branches-Profile.mp4',4,(390,844),16),('detail','Yoshino-When-the-Wind-Softens.mp4',6,(536,402),21)]:
 d=root/mode;q=J(d/(mode+'.json'));seq=q['frames'];target=root/name;meta=target.with_suffix('.json')
 assert len(seq)==n and all(a['frame']<b['frame']for a,b in zip(seq,seq[1:]))
 for i,p in enumerate(seq):assert i==p['index'] and tuple([p['width'],p['height']])==size and H(d/p['file'])==p['sha256']
 if not verify:
  with tempfile.TemporaryDirectory(prefix='yoshino-branches-')as work:
   for row in seq:os.symlink((d/row['file']).resolve(),Path(work)/('pose-%03d.png'%row['index']))
   S.run(['ffmpeg','-v','error','-xerror','-y','-filter_threads','1','-threads','1','-framerate',str(r),'-i',str(Path(work)/'pose-%03d.png'),
       '-an','-threads','2','-pix_fmt','yuv420p','-c:v','libx264','-preset','medium','-movflags','+faststart','-crf','14',str(target)],check=True)
 x=S.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,pix_fmt,duration','-of','json',str(target)])
 m=json.loads(x)['streams'][0]
 frames=[line.split(',')[-1].strip()for line in S.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(target),'-threads','1','-f','framemd5','-']).decode().splitlines()if not line.startswith('#')]
 assert m['r_frame_rate']==f'{r}/1' and (m['width'],m['height'])==size and len(frames)==len(set(frames))==n
 receipt=dict(file=name,sha256=H(target),stream=m,native_model_sha256=q['source_sha256'],native=seq,decoded=frames,
  scope='Selected native exposures in chronological order. Close consecutive dates show movement; whole years are discontinuously compressed. No interpolated or fabricated images.')
 if verify:assert J(meta)==receipt
 else:meta.write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
 print('PASS',name,n,'decoded and independently distinct exposures')
