"""Root-only distinct actual render from immutable V240 stock.
Orthographic ray origins physically above terrain; same projection, no crop,
same 150s/2threads/8 samples; no prior master mutation or rerun."""
import argparse,fcntl,hashlib,json,os,struct,subprocess,sys,time
from pathlib import Path
import importlib.util
prior=Path(__file__).resolve().parent/'run_maple_v240_root_only_same_caps.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='dd39bfd6e847ac35c761cc994ef718cb30326e71e1e45742d93a4e5493c21a90'
spec=importlib.util.spec_from_file_location('old_maple_v240',prior);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
H=old.H; exact=old.exact; need=old.need;fresh=old.fresh;write=old.write
HERE=Path(__file__).resolve().parent;W=old.W;O=W/'maple-dec29-v2441-camera-ray-origin-v1';E=HERE/'native_maple_v2441_orthographic_ray_origin.py';RAY=HERE/'maple-v2441-actual-camera-grade-ray-proof.json'
PIN={
 E:'71436ec1a3767d01cfcbab10e641bd2f3cf78ab83dc2843583186dc325aa33e0',
 RAY:'5f7d8434196543a99c6e15f2b609ece4ec3ed320d7676e3f2022902d5738cbe8',
 HERE/'maple_actual_camera_grade_ray_custody_v2441.py':'0b5300ab0f503b8dd11cefeb39579a88c5a15840529e1745cdc30195c829b6e7',
 old.M:'82af92feaa988cc4a8be9b899ccb704a048e59a0bf804c7734bc67ba6b91840d',
 old.AS:'553c3c6a594dc3d4182c0a7cfa0cb835851a4dd7a927ddaf9da83cb38cacd533',
 old.SS:'102f68692e5f8396652ec153db738ed91f158fd3cec1ea67d222240ab1b7f5b8',
 old.PNG:'3702349908958e43b78203008bd1c25c8e6118a611f5814f1d7803ff4ebbafc6',
 old.RS:'bd2d82a2fe784b47831f4d1123207454c7f6c2a39dac7adb05a553670bd64fec'}
def guard():
 c=old.check()
 for p,h in PIN.items():exact(p,h)
 a=json.loads(old.AS.read_bytes());s=json.loads(old.SS.read_bytes());r=json.loads(old.RS.read_bytes());need(a['source_closure']==c==s['source_closure'] and r['stock_seal_sha256']==H(old.SS) and r['master_sha256']==H(old.M) and r['draft_png_sha256']==H(old.PNG),'exact old author, stock and optical receipt')
 exact(old.A,a['author_receipt_sha256']);exact(old.S,s['stock_receipt_sha256']);exact(old.SL,s['stock_log_sha256']);exact(old.AL,a['author_log_sha256']);exact(old.RL,r['draft_log_sha256']);exact(old.RR,r['draft_receipt_sha256'])
 return c
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'isolated root invocation');p=argparse.ArgumentParser();p.add_argument('mode',choices=['render']);p.add_argument('--permit',required=True);a=p.parse_args();need(a.permit=='ROOT_COORDINATED_MAPLE_V2441_RENDER_ONCE','distinct root permit');os.umask(0o077);old.reserve();guard()
 with open('/tmp/anuxeve-native.lock','a+')as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD shared native lane busy')
  c=guard();old.reserve();fresh(O);O.mkdir(mode=0o700);sub=O/'environment';sub.mkdir(mode=0o700);rd=O/'render';rd.mkdir(mode=0o700);receipt=rd/'receipt.json';log=O/'render.log';png=rd/'actual.png'
  for n in ('home','tmp','config','cache'):(sub/n).mkdir()
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
  cmd=['/usr/bin/timeout','--kill-after=9s','150s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background','--threads','2','--python-exit-code','17','-P',str(E),'--','render',str(old.DATA),old.PH,str(old.M),str(receipt),'--permit','ROOT_MAPLE_V2441_RENDER_CHILD_ONLY','--author',str(old.A),'--stock',str(old.S),'--render-dir',str(rd)]
  with log.open('x')as f:
   f.write(json.dumps(dict(scope='same projection physical grade ray origin',source_closure=c,resources=old.reserve(),wall_seconds=150,native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,env=env,cwd=sub,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode;f.write(f'actual_exit={rc} wall={time.monotonic()-t:.3f}\n')
  need(rc==0,'native exit; preserve held log/output, no retry');text=log.read_text(errors='replace');need(text.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and 'Traceback (most recent' not in text,'native offline guard');q=json.loads(receipt.read_bytes());st=json.loads(old.S.read_bytes());need(old.compare(st,q)and q['actual_projection_and_geometry_unchanged'] and q['actual_camera_grade_ray_proof_sha256']==H(RAY) and q['actual_native_render_completed'] and q['actual_samples']==8 and not q['art_accepted'],'exact immutable actual stock and projection result');exact(png,q['actual_image_sha256'],q['actual_image_bytes']);b=png.read_bytes()[:33];need(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',b[16:24])==(432,832)and b[24:26]==b'\x08\x02','actual PNG');guard();seal=O/'render-seal.json';write(seal,dict(actual_native_whole_draft_pass=True,prior_exact_master_sha256=H(old.M),prior_independent_stock_sha256=H(old.SS),actual_ray_proof_sha256=H(RAY),actual_render_receipt_sha256=H(receipt),actual_render_log_sha256=H(log),actual_png_sha256=H(png),art_accepted=False,continuous_lifecycle_qualified=False));print(H(seal),H(png))
if __name__=='__main__':main()
