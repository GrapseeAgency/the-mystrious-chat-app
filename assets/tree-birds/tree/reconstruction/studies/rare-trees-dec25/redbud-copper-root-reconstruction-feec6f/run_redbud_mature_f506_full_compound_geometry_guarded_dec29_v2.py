#!/usr/bin/python3
"""One-shot root-coordinated mature f506 full original source-only extraction. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'redbud_mature_f506_full_qualified_compound_geometry_dec29_v2.py';C=D/'offline_redbud_mature_f506_full_compound_geometry_child_dec29_v2.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='c10f23ce09367d247e8cfd4aee2f02fe6b2ccb15ccfc1810e588d3000e3533bd';CH='9240a2b1e63974e011beac3b8d38656f3e587cd1fc70f4f63f074430ee987c23';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source pin '+str(p))
def pins(species):
 for p,h in [(A,AH),(C,CH),(P,PH)]:exact(p,h)
 exact(D/'REDBUD-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V5-FAN0-DEC29.json','dc46c48b985661216a79f7b1df4f0510ba8d5417fe38ff3e8041f2db8b926720')
 exact(D/'REDBUD-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V5-FAN1-DEC29.json','2eb386701729ff5be0fe476ced1903a47eb575ab14b3c5ea50903877c82577e4')
 exact(D/'cercis_fagus_actual_mature_distal_organic_interstitial_skin_dec29_v5.py','5803c2fb369f25cfa1164449a4c17a6f01b8c2e2b17510281873dd46b3df5155')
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
 p=argparse.ArgumentParser();p.add_argument('species',choices=('rising-sun-redbud',));p.add_argument('operation',choices=('plan','run'));p.add_argument('workspace',type=Path);p.add_argument('--permit');a=p.parse_args()
 w=a.workspace.resolve(strict=True);exact(w/'rising-sun-redbud-dec29-actual-later-local-branch-organs-schema-v2'/'receipt.npz','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259');exact(D/'REDBUD-ACTUAL-MATURE-TRUNK-COMPOUND-STRICT-SPATIAL-V2-DEC29.json','2dd7344e7b37d088cf97dac1dd3708692453edc971d1c810cfae34cf76a51088');need(w.is_dir() and not a.workspace.is_symlink(),'explicit existing workspace')
 o=w/(a.species+'-dec29-f506-mature-full-compound-organic-distal-geometry-v2');n=pins(a.species)
 raw=w/(a.species+'-dec29-f506-mature-full-original-source-v1');top=D/'REDBUD-ACTUAL-MATURE-TRUNK-UPSTREAM-PRIMARY-DISTAL-COMPOUND-TOPOLOGY-V2-DEC29.json';proof=D/'REDBUD-ACTUAL-MATURE-TRUNK-COMPOUND-STRICT-SPATIAL-V2-DEC29.json'
 exact(top,'7dbd578c7cca181df0d5b57a5248469befbec4fc3a1e5f31216d1330671710e7');exact(proof,'2dd7344e7b37d088cf97dac1dd3708692453edc971d1c810cfae34cf76a51088')
 # Pin exact dependency implementing conservative candidate selection.
 exact(D/'redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2.py','f729f373b2ce0c31e371d4f49239d0e36e434657c84dffa0a4b1bfc5b11482a3')
 def raw_pin():
  g=json.loads((raw/'guard.json').read_text());need(g['result']=='success' and g['sourceExtractorSHA256']=='be8213f3912af58c1e9cf7407f89c28dd70a82d83918037ef4007951a265082b' and g['offlineChildSHA256']=='1e7cca5ca87faf2693c7191073b2b5f1fcc6f885ed0e75ec96632e47e15db9e5','actual mature original full source guard')
  exact(raw/'receipt.json',g['actualSourceReceiptSHA256']);exact(raw/'receipt.npz',g['actualSourceBundleSHA256']);return g
 if a.operation=='run':raw_pin()

 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_REDBUD_MATURE_F506_FULL_COMPOUND_ORGANIC_DISTAL_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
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
   q=json.loads(receipt.read_text());rg=raw_pin();need(q['actualOriginalRawReceiptSHA256']==rg['actualSourceReceiptSHA256'] and q['actualOriginalRawBundleSHA256']==rg['actualSourceBundleSHA256'] and q['actualLocalStrictProofSHA256']=='2dd7344e7b37d088cf97dac1dd3708692453edc971d1c810cfae34cf76a51088' and q['actualBundleSHA256']==sha(bundle) and q['actualBundleBytes']==bundle.stat().st_size and q['actualLocalOrganicDistalFan0ProofSHA256']=='dc46c48b985661216a79f7b1df4f0510ba8d5417fe38ff3e8041f2db8b926720' and q['actualLocalOrganicDistalFan1ProofSHA256']=='2eb386701729ff5be0fe476ced1903a47eb575ab14b3c5ea50903877c82577e4' and q['actualMaterialTransferPending'] and q['actualWholeFoliageAndReproductiveCollisionPending'],'actual full mature compound source output custody')
   r.update(result='held' if q['held'] else 'success',physicalContactHeld=q['held'],actualSourceReceiptSHA256=sha(receipt),actualSourceBundleSHA256=sha(bundle),actualSourceBundleBytes=bundle.stat().st_size,offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
