#!/usr/bin/env python3
"""Independently verify all native sample identities and encode one 21s offline silent portrait."""
import argparse,json,math,os,subprocess,sys
from fractions import Fraction
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
sys.path.insert(0,str(p))
from film_common import *
TOKEN='ROOT_GRANTED_COPPER_B2_FILM_ASSEMBLY'
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p0=argparse.ArgumentParser();p0.add_argument('--permit',choices=[TOKEN],required=True);p0.add_argument('--acceptance-sha256',required=True);a=p0.parse_args()
 slug=root.parent.name;out=root/'film-21s-b2';d=out/'frames'
 render_source=Path(__file__).resolve().parent/'render_native_film.py';b=check_inputs(root,render_source)[0];check_acceptance(root,a.acceptance_sha256,hash_file(render_source))
 require(hash_file(b)==COMPACT and out.is_dir() and d.is_dir() and not out.is_symlink() and not d.is_symlink(),'source or output path mismatch')
 names={f'native-{i:04}.{suffix}' for i in range(N) for suffix in ('json','png')}
 require({q.name for q in d.iterdir()}==names,'exact 336 completed native PNG and receipt pairs required')
 rows=[];hashes=set()
 for i in range(N):
  rr=d/f'native-{i:04}.json';q=d/f'native-{i:04}.png'
  require(rr.is_file() and not rr.is_symlink(),'regular native frame receipt needed')
  rec=json.loads(rr.read_text())
  if i==EVIDENCE_INDEX:require(rec['role']=='reused-exact-native-f470-scout' and rec['nativeSourceScoutReceiptSHA256']==SCOUT_RECEIPT,'wrong exact reused native scout')
  else:require(rec['role']=='accepted-film-sample' and rec['artAcceptanceSHA256']==a.acceptance_sha256,'frame not from accepted exact artwork')
  num,sha0=verify_native_receipt(rec,i,q)
  hashes.add(sha0);rows.append({'index':i,'sourceFrame':frame(i),'pngSHA256':sha0,'bytes':num,'receiptSHA256':hash_file(rr)})
 require(len(set(v['sourceFrame'] for v in rows))==N and rows[0]['sourceFrame']==1 and rows[-1]['sourceFrame']==672,'full native 24→16 fps time mapping mismatch')
 name=STEM+'.native-21s-16fps.mp4';dst=out/name;receipt=out/(name+'.receipt.json')
 require(not dst.exists() and not receipt.exists() and not dst.is_symlink() and not receipt.is_symlink(),'existing final outputs preserved')
 ff='/usr/bin/ffmpeg';fp='/usr/bin/ffprobe'
 cpus=','.join(str(x) for x in sorted(os.sched_getaffinity(0))[:2]);require(len(cpus.split(','))==2,'two CPUs required')
 clean={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8','HOME':'/nonexistent'}
 cmd=['/usr/bin/timeout','--signal=TERM','--kill-after=5s','240s','/usr/bin/taskset','-c',cpus,ff,'-nostdin','-v','error','-n','-protocol_whitelist','file,pipe',
      '-threads','2','-filter_threads','2','-f','image2','-framerate','16','-start_number','0','-i',str(d/'native-%04d.png'),
      '-map','0:v:0','-frames:v','336','-an','-sn','-dn','-map_metadata','-1','-map_chapters','-1',
      '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-threads','2','-preset','medium','-crf','18','-pix_fmt','yuv420p',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart',str(dst)]
 subprocess.run(cmd,check=True,env=clean,stdin=subprocess.DEVNULL,timeout=250,close_fds=True)
 r=subprocess.run([fp,'-v','error','-protocol_whitelist','file,pipe','-count_frames','-show_streams','-show_format','-of','json',str(dst)],check=True,capture_output=True,env=clean,timeout=180)
 data=json.loads(r.stdout);ss=data['streams']
 require(len(ss)==1,'video-only film required')
 s=ss[0];fm=data['format'];require(s['codec_name']=='h264' and s['codec_type']=='video' and s['pix_fmt']=='yuv420p'
   and (s['width'],s['height'])==(W,H) and Fraction(s['avg_frame_rate'])==16 and Fraction(s['r_frame_rate'])==16
   and int(s['nb_read_frames'])==N and abs(float(fm['duration'])-21.)<.000001,'encoded frame/duration/codec mismatch')
 require(set(fm.get('tags',{}))<={'major_brand','minor_version','compatible_brands','encoder'},'unexpected MP4 metadata')
 require(set(s.get('tags',{}))<={'language','handler_name','vendor_id','encoder'},'unexpected stream metadata')
 subprocess.run([ff,'-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-threads','2','-i',str(dst),
    '-map','0:v:0','-f','null','-'],check=True,env=clean,stdin=subprocess.DEVNULL,timeout=180)
 require(hash_file(b)==COMPACT,'original portable scene was modified')
 json_new(receipt,{'species':slug,'sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'artAcceptanceSHA256':a.acceptance_sha256,'nativeSamples':N,'reusedExactNativeScoutIndex':EVIDENCE_INDEX,'reusedExactNativeScoutSHA256':SCOUT_PNG,'distinctSourceFrames':N,'distinctPNGHashes':len(hashes),
  'resolution':[W,H],'fps':FPS,'durationSeconds':21,'codec':'h264 yuv420p BT.709','noAudioOrSubtitles':True,
  'decodedAllFrames':True,'mp4SHA256':hash_file(dst),'mp4Bytes':dst.stat().st_size,'frames':rows})
if __name__=='__main__':main()
