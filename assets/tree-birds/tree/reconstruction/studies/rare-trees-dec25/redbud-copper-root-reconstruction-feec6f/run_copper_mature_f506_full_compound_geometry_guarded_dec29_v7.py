#!/usr/bin/python3
"""One-shot root-coordinated mature f506 full original source-only extraction. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'copper_mature_f506_full_qualified_compound_geometry_dec29_v7.py';C=D/'offline_copper_mature_f506_full_compound_geometry_child_dec29_v7.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='8ca6d95253790716bbab578f504b44aa20e567fec8c17a79afa3129e1d1f28f3';CH='c6e318e7bf64a64cf83062b6d62d1fc5f787d79a9f2b9fa2a2cb356a605e8a38';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source pin '+str(p))
def pins(species):
 for p,h in [(A,AH),(C,CH),(P,PH)]:exact(p,h)
 exact(D/'COPPER-ACTUAL-MATURE-FIVE-AXIS-ORGANIC-COMPOUND-V1-FAN0-DEC29.json','a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec')
 exact(D/'COPPER-ACTUAL-MATURE-FIVE-AXIS-ORGANIC-COMPOUND-V1-FAN1-DEC29.json','e31563defc698fbfd6ce4f2560254898ef603b2a77e00679a5a81d05c886ada8')
 exact(D/'copper_actual_mature_five_axis_organic_compound_dec29_v1.py','a61f4a2036bdd86876562c2d8e6dc60ad800de8ba6c0f98d5df18b0a84b5f005')
 exact(D/'COPPER-ACTUAL-MATURE-ORGANIC-LOCAL-ACTOR-SUPPORT-V1-FAN0-DEC29.json','0601ad83289aef9844da6b0b6ab5a6e4a79677bb16fc734423527195781abc57')
 exact(D/'COPPER-ACTUAL-MATURE-ORGANIC-LOCAL-ACTOR-SUPPORT-V1-FAN1-DEC29.json','4dddbdcb52935420113d2f02c69180d7f6bc204a163a34438eb41b14bd7686ca')
 exact(D/'copper_actual_mature_organic_annual_support_guard_dec29_v1.py','7a606e6efd6496c6c9b2077fce88bfb983942c7c6cc2e9fa1e7847a25c9b192e')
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
 o=w/(a.species+'-dec29-f506-mature-full-organic-five-axis-compound-geometry-v7');n=pins(a.species)
 raw=w/(a.species+'-dec29-f506-mature-full-original-source-v1');top=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json';proof=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-STRICT-V3-DEC29.json'
 exact(top,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932');exact(proof,'2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932')
 # Pin exact dependency implementing conservative candidate selection.
 exact(D/'redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2.py','f729f373b2ce0c31e371d4f49239d0e36e434657c84dffa0a4b1bfc5b11482a3')
 def raw_pin():
  g=json.loads((raw/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='0a0a0c42e0da7edd76566169eac9e89be1ba9ffbe134053f9e300669a6416c52' and g['offlineChildSHA256']=='63e25c14f0835853ace9b90cfcb572d5776be8ff832d9e39fb41cdde803b92e1','actual mature original full source guard')
  exact(raw/'receipt.json',g['actualSourceReceiptSHA256']);exact(raw/'receipt.npz',g['actualSourceBundleSHA256']);return g
 if a.operation=='run':raw_pin()

 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_STEM_UPSTREAM_TRIPLE_DISTAL_COMPOUND_ORGANIC_FIVE_AXIS_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same shared host/disk reserve');
  need(pins(a.species)==n,'source pins after exclusive lane');need(not o.exists(),'new state required')
  o.mkdir(mode=0o700);(o/'home').mkdir(mode=0o700);(o/'tmp').mkdir(mode=0o700)
  cpu=min(os.sched_getaffinity(0));env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o/'home'),'TMPDIR':str(o/'tmp'),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  receipt=o/'receipt.json';bundle=o/'receipt.npz';log=o/'source.log'
  cmd=['/usr/bin/taskset','-c',str(cpu),'/usr/bin/prlimit',f'--as={AS}:{AS}',f'--cpu={CPU}:{CPU}',f'--fsize={FS}:{FS}','--core=0:0','--','/usr/bin/python3','-I','-B',str(C),str(raw),str(top),str(proof),str(receipt),str(A)]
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
  r={'kind':'Guarded mature f506 full original source-only extraction','species':a.species,'result':'held','exit':rc,'heldReason':held,'wallSeconds':round(time.monotonic()-start,3),'sampledPeakRSSKiB':peak,'sourceLogSHA256':sha(log),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'nativeStarted':False}
  if rc==0 and held is None:
   need(pins(a.species)==n,'original source pins still exact')
   msgs=[l.removeprefix('SECOND_FLUSH_SOURCE_OFFLINE ') for l in log.read_text().splitlines() if l.startswith('SECOND_FLUSH_SOURCE_OFFLINE ')]
   need(len(msgs)==1,'one actual source offline child proof');v=json.loads(msgs[0]);need(v['noNewPrivileges']==1 and v['seccompMode']==2 and v['childFilters']==v['outerFilters']+1 and v['ASBytes']==AS and v['CPUSeconds']==CPU and v['fileBytes']==FS and v['cpuIDs']==[cpu] and v['probes']=={k:1 for k in ('IPv4','IPv6','AF_UNIX','socketpair','execve')},'actual offline source proof mismatch')
   need(receipt.is_file() and not receipt.is_symlink() and bundle.is_file() and not bundle.is_symlink(),'actual new source output')
   q=json.loads(receipt.read_text());rg=raw_pin();need(q['actualOriginalRawReceiptSHA256']==rg['actualSourceReceiptSHA256'] and q['actualOriginalRawBundleSHA256']==rg['actualSourceBundleSHA256'] and q['actualLocalStrictProofSHA256']=='2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932' and q['actualBundleSHA256']==sha(bundle) and q['actualBundleBytes']==bundle.stat().st_size and q['actualLocalOrganicFiveAxisFan0ProofSHA256']=='a219218034f5c00676f61fa978444337ee06071df3a589cb05cf2a581975eaec' and q['actualLocalOrganicFiveAxisFan1ProofSHA256']=='e31563defc698fbfd6ce4f2560254898ef603b2a77e00679a5a81d05c886ada8' and q['actualMaterialTransferPending'] and q['actualWholeFoliageAndReproductiveCollisionPending'],'actual full mature compound source output custody')
   r.update(result='held' if q['held'] else 'success',physicalContactHeld=q['held'],actualSourceReceiptSHA256=sha(receipt),actualSourceBundleSHA256=sha(bundle),actualSourceBundleBytes=bundle.stat().st_size,offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
