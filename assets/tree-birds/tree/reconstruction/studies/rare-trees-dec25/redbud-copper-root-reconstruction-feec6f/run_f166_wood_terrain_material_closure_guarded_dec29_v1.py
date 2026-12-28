#!/usr/bin/python3
"""One-shot root-coordinated f166 wood material source-only closure. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'prepare_cercis_fagus_f166_wood_terrain_material_closure_dec29_v1.py';C=D/'offline_f166_wood_terrain_material_source_child_dec29_v1.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='6ca716732d38fb3aa6059ffaf7936b7abd11e109a1af236c5c77176978034113';CH='5db3d2bd6186b06d3df8ab25f5c67c3aa19bb1070a9e0638d090371b04113d4a';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source pin '+str(p))
def pins(species):
 for p,h in [(A,AH),(C,CH),(P,PH)]:exact(p,h)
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
 p=argparse.ArgumentParser();p.add_argument('species',choices=('rising-sun-redbud','copper-beech'));p.add_argument('operation',choices=('plan','run'));p.add_argument('workspace',type=Path);p.add_argument('--permit');a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'explicit existing workspace')
 o=w/(a.species+'-dec29-f166-wood-terrain-material-source-v1');n=pins(a.species)
 actor_receipt=w/(a.species+'-f166-native-ready-actor-material-payload-v1.json');actor_bundle=w/(a.species+'-f166-native-ready-actor-material-payload-v1.npz')
 expected={'rising-sun-redbud':('79da5137ac35dea3a85810e7cd15673477f29f46f7d91169194230d3cc6dcac5','fb0f5e2d8f84ff4cbc11008f07e8d76c041d08279b3be8c87b72e63c506de891'),'copper-beech':('6b22f82b9ea7046cb32ca0ccdbe75c07afa814d98d6c53e89e099af02b7bb409','8dc65aa12382370f460bcf25cf281c55c7339a14a3dd6b919fc41c19c6f8fb65')}[a.species]
 exact(actor_receipt,expected[0]);exact(actor_bundle,expected[1])
 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_F166_WOOD_TERRAIN_MATERIAL_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'same shared host/disk reserve');
  need(pins(a.species)==n,'source pins after exclusive lane');exact(actor_receipt,expected[0]);exact(actor_bundle,expected[1]);need(not o.exists(),'new state required')
  o.mkdir(mode=0o700);(o/'home').mkdir(mode=0o700);(o/'tmp').mkdir(mode=0o700)
  cpu=min(os.sched_getaffinity(0));env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(o/'home'),'TMPDIR':str(o/'tmp'),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  receipt=o/'receipt.json';bundle=o/'receipt.npz';log=o/'source.log'
  cmd=['/usr/bin/taskset','-c',str(cpu),'/usr/bin/prlimit',f'--as={AS}:{AS}',f'--cpu={CPU}:{CPU}',f'--fsize={FS}:{FS}','--core=0:0','--','/usr/bin/python3','-I','-B',str(C),a.species,str(receipt),str(A),str(actor_receipt),str(actor_bundle)]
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
  r={'kind':'Guarded f166 actual source-only extraction','species':a.species,'result':'held','exit':rc,'heldReason':held,'wallSeconds':round(time.monotonic()-start,3),'sampledPeakRSSKiB':peak,'sourceLogSHA256':sha(log),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'nativeStarted':False}
  if rc==0 and held is None:
   need(pins(a.species)==n,'original source pins still exact')
   msgs=[l.removeprefix('SECOND_FLUSH_SOURCE_OFFLINE ') for l in log.read_text().splitlines() if l.startswith('SECOND_FLUSH_SOURCE_OFFLINE ')]
   need(len(msgs)==1,'one actual source offline child proof');v=json.loads(msgs[0]);need(v['noNewPrivileges']==1 and v['seccompMode']==2 and v['childFilters']==v['outerFilters']+1 and v['ASBytes']==AS and v['CPUSeconds']==CPU and v['fileBytes']==FS and v['cpuIDs']==[cpu] and v['probes']=={k:1 for k in ('IPv4','IPv6','AF_UNIX','socketpair','execve')},'actual offline source proof mismatch')
   need(receipt.is_file() and not receipt.is_symlink() and bundle.is_file() and not bundle.is_symlink(),'actual new source output')
   q=json.loads(receipt.read_text());need(q['species']==a.species and q['actualActorPayloadSHA256']==expected[1] and q['actualNewMaterialBundleSHA256']==sha(bundle) and q['actualNewMaterialBundleBytes']==bundle.stat().st_size and q['actualRawWoodCandidateHeldChangesExcluded'] and q['allInheritedContactAndNativePending'],'actual source output custody')
   r.update(result='success',actualSourceReceiptSHA256=sha(receipt),actualSourceBundleSHA256=sha(bundle),actualSourceBundleBytes=bundle.stat().st_size,offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
