#!/usr/bin/python3
"""One-shot root-coordinated mature f506 full original bark and crown source-only extraction. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'copper_mature_f506_full_bark_crown_material_source_dec29_v6.py';C=D/'offline_copper_mature_f506_full_bark_crown_child_dec29_v6.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='42a1a70a1b96473f17c3a8e11605a6ed9e182958258ceed7ee2127830be7492d';CH='490cc5f0af9186c32eb176baeb2dd79668da420a74846159454410a8297ee0f1';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source pin '+str(p))
def pins(species):
 for p,h in [(A,AH),(C,CH),(P,PH)]:exact(p,h)
 exact(D/'cercis_fagus_mature_paired_lamina_source_bank_dec29_v1.py','a81697e7f53cf20e4c0a94d6048b1ae90f4b67d659273ed06e8fcfc0bb1acd1a')
 exact(D/'cercis_fagus_mature_original_lamina_paired_source_dec29_v2.py','e7555180ab63892eedbba3ecf2a30c2a7638a632da79968e16f42f59124218b9')
 exact(D/'REDBUD-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','2746ffca33798db9c91173dd88e33dac1568c19b17b0bb2390cf309bf6de6acb')
 exact(D/'REDBUD-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','9a58af3965d127c38711e1c1aa3f2896e598f26685d01a96bd6a42ce605fd1c3')
 exact(D/'COPPER-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json','fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46')
 exact(D/'COPPER-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json','d2a2ba3d4dce5e3bcacc2fac970c83eabd4cf0d544b0cb98500ab003f980071a')
 exact(D/'COPPER-ACTUAL-STEM-ARM00-DEVELOPMENTAL-ROOT-V3-DEC29.json','0b1f2d581a664de02d813ddb6331b265586c5bc0eae2a1e7f1347b8947c73341')
 q=json.loads(P.read_text())[species]
 for rel,h in q.items():
  p=D.parent/rel;need(p.resolve().is_relative_to(D.parent),'source pin relative containment');exact(p,h)
 return len(q)
def available():return int(next(r.split()[1] for r in Path('/proc/meminfo').read_text().splitlines() if r.startswith('MemAvailable:')))
def rss(pid):
 try:return int(next(r.split()[1] for r in Path('/proc/'+str(pid)+'/status').read_text().splitlines() if r.startswith('VmRSS:')))
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize,'isolated parent guard')
 p=argparse.ArgumentParser();p.add_argument('species',choices=('copper-beech',));p.add_argument('operation',choices=('plan','run'));p.add_argument('workspace',type=Path);p.add_argument('--permit');a=p.parse_args()
 w=a.workspace.resolve(strict=True);exact(w/'copper-beech-dec29-actual-later-local-branch-organs-schema-v2'/'receipt.npz','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5');exact(D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json','2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932');need(w.is_dir() and not a.workspace.is_symlink(),'explicit existing workspace')
 o=w/(a.species+'-dec29-f506-mature-full-stem-upstream-triple-distal-bark-crown-material-v6');n=pins(a.species)
 raw=w/(a.species+'-dec29-f506-mature-full-original-source-v1');top=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json';proof=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json'
 exact(top,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932');exact(proof,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932')
 # Pin exact dependency implementing conservative candidate selection.
 exact(D/'redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2.py','f729f373b2ce0c31e371d4f49239d0e36e434657c84dffa0a4b1bfc5b11482a3')
 def raw_pin():
  g=json.loads((raw/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='0a0a0c42e0da7edd76566169eac9e89be1ba9ffbe134053f9e300669a6416c52' and g['offlineChildSHA256']=='63e25c14f0835853ace9b90cfcb572d5776be8ff832d9e39fb41cdde803b92e1','actual mature original full source guard')
  exact(raw/'receipt.json',g['actualSourceReceiptSHA256']);exact(raw/'receipt.npz',g['actualSourceBundleSHA256']);return g
 geom=w/(a.species+'-dec29-f506-mature-full-stem-upstream-triple-distal-compound-geometry-v6')
 def geom_pin():
  g=json.loads((geom/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='1f0f4bc3019e33f8f3d26a5595e87b7d66d0d6a9f6aaecdf0846e1c90880ca5a' and g['offlineChildSHA256']=='691ae8784a3044868a5a31b2fb0f128220404e3e151518de22c47fae553e930c','actual full source compound strict pass');exact(geom/'receipt.json',g['actualSourceReceiptSHA256']);exact(geom/'receipt.npz',g['actualSourceBundleSHA256']);return g
 if a.operation=='run':raw_pin();geom_pin()

 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_STEM_UPSTREAM_TRIPLE_DISTAL_PAIRED_LAMINA_BARK_CROWN_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same shared host/disk reserve');
  need(pins(a.species)==n,'source pins after exclusive lane');need(not o.exists(),'new state required')
  o.mkdir(mode=0o700);(o/'home').mkdir(mode=0o700);(o/'tmp').mkdir(mode=0o700)
  cpu=min(os.sched_getaffinity(0));env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o/'home'),'TMPDIR':str(o/'tmp'),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  receipt=o/'receipt.json';bundle=o/'receipt.npz';log=o/'source.log'
  cmd=['/usr/bin/taskset','-c',str(cpu),'/usr/bin/prlimit',f'--as={AS}:{AS}',f'--cpu={CPU}:{CPU}',f'--fsize={FS}:{FS}','--core=0:0','--','/usr/bin/python3','-I','-B',str(C),str(raw),str(geom),str(receipt),str(A)]
  start=time.monotonic();peak=0;held=None
  with log.open('xb') as f:
   pr=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=o,env=env,close_fds=True,start_new_session=True)
   while pr.poll() is None:
    peak=max(peak,rss(pr.pid))
    if available()<6*1024**2:held='shared memory below unchanged 6GiB reserve'
    elif peak>2368*1024:held='shared 2368MiB sampled process RSS ceiling'
    elif time.monotonic()-start>240:held='240s original source wall limit'
    if held:
     os.killpg(pr.pid,signal.SIGTERM)
     try:pr.wait(timeout=3)
     except subprocess.TimeoutExpired:os.killpg(pr.pid,signal.SIGKILL);pr.wait()
     break
    time.sleep(.25)
   rc=pr.wait()
  r={'kind':'Guarded mature f506 full original bark and crown source-only extraction','species':a.species,'result':'held','exit':rc,'heldReason':held,'wallSeconds':round(time.monotonic()-start,3),'sampledPeakRSSKiB':peak,'sourceLogSHA256':sha(log),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'nativeStarted':False}
  if rc==0 and held is None:
   need(pins(a.species)==n,'original source pins still exact')
   msgs=[l.removeprefix('SECOND_FLUSH_SOURCE_OFFLINE ') for l in log.read_text().splitlines() if l.startswith('SECOND_FLUSH_SOURCE_OFFLINE ')]
   need(len(msgs)==1,'one actual source offline child proof');v=json.loads(msgs[0]);need(v['noNewPrivileges']==1 and v['seccompMode']==2 and v['childFilters']==v['outerFilters']+1 and v['ASBytes']==AS and v['CPUSeconds']==CPU and v['fileBytes']==FS and v['cpuIDs']==[cpu] and v['probes']=={k:1 for k in ('IPv4','IPv6','AF_UNIX','socketpair','execve')},'actual offline source proof mismatch')
   need(receipt.is_file() and not receipt.is_symlink() and bundle.is_file() and not bundle.is_symlink(),'actual new source output')
   q=json.loads(receipt.read_text());rg=raw_pin();gg=geom_pin();need(q['actualOriginalRawReceiptSHA256']==rg['actualSourceReceiptSHA256'] and q['actualFullGeometryReceiptSHA256']==gg['actualSourceReceiptSHA256'] and q['actualFullGeometryBundleSHA256']==gg['actualSourceBundleSHA256'] and q['actualBundleSHA256']==sha(bundle) and q['actualBundleBytes']==bundle.stat().st_size and q['actualOriginalOriginalBarkAttributesPreserved'] and q['actualWholeFoliageAndReproductiveCollisionPending'] and q['actualFullSeasonalLifecyclePending'],'actual full source material and source organ identity custody')
   r.update(result='success',actualSourceReceiptSHA256=sha(receipt),actualSourceBundleSHA256=sha(bundle),actualSourceBundleBytes=bundle.stat().st_size,offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
