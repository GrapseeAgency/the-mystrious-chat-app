"""Encoding and re-decoding for the two true native, non-held sequences."""
from pathlib import Path
import json,hashlib,subprocess,sys
proof=Path(sys.argv[1]).resolve()
folder=Path(sys.argv[2]).resolve()if len(sys.argv)>2 else Path('.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[('motion','Yoshino-One-Tree.mp4',5,34),('motion-fork','Yoshino-Living-Forks.mp4',6,26)]
for key,title,fps,num in files:
 film=proof/title;check=film.with_suffix('.json')
 if '--verify' not in sys.argv:
  root=folder/key
  clip=json.loads((root/(key+'.json')).read_text())
  native=clip['frames'];assert len(native)==num
  for i,v in enumerate(native):
   assert v['file']==f'pose-{i:03d}.png' and sha(root/v['file'])==v['sha256']
  assert len({v['sha256'] for v in native})==num
  subprocess.run(['ffmpeg','-v','error','-xerror','-y','-filter_threads','1','-threads','1','-framerate',str(fps),'-i',str(root/'pose-%03d.png'),'-an','-threads','2','-pix_fmt','yuv420p','-c:v','libx264','-preset','medium','-movflags','+faststart','-crf','14',str(film)],check=True)
 else:
  prev=json.loads(check.read_text());clip=prev['native'];native=clip['frames']
 a=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,pix_fmt,r_frame_rate','-of','json',str(film)]))['streams'][0]
 lines=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(film),'-threads','1','-map','0:v:0','-f','framemd5','-']).decode().splitlines()
 md5=[l.split(',')[-1].strip()for l in lines if not l.startswith('#')]
 assert (a['codec_name'],a['pix_fmt'],a['r_frame_rate'])==('h264','yuv420p',f'{fps}/1')
 assert len(set(md5))==len(md5)==int(a['nb_frames'])==len(native)==num
 assert native[0]['frame']==(1 if key=='motion'else 442) and native[-1]['frame']==1702
 d=dict(file=film.name,sha256=sha(film),encoding=a,native=clip,decoded_frames=md5,scope='Every exposure is Cycles, without a hold or interpolated image. Timing samples compress the actual year windows and are not a botanical duration claim.')
 if '--verify' in sys.argv: assert prev==d
 else: check.write_text(json.dumps(d,indent=2,ensure_ascii=False))
 print('PASS',film.name,len(md5),'native/decoded distinct frames')
