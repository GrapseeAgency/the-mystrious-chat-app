#!/usr/bin/python3
"""One-shot root-coordinated actual Redbud/Copper late juvenile foliage source and winter bud/reproductive clocks. Same existing
Ginkgo source shared lane 4GiB AS, one CPU, 240s CPU/wall, 80MiB file cap,
2368MiB sampled RSS, 8/6GiB host start/stop floors, 400MiB disk reserve.
Distinct new state per species. No native launch, no network.
"""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;A=D/'replay_cercis_fagus_actual_f166_late_juvenile_coverage_source_dec29_v1.py';C=D/'offline_cercis_fagus_actual_f166_late_juvenile_coverage_child_dec29_v1.py';P=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json'
AH='5d4a18f79a135762fe0b99122930dfc29e647dda1092230a19731f17b4923e36';CH='25069db0734ec398f2a4b6d56f37d9718c25f9dd20bd23a254915942bb3563bb';PH='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3';AS=4*1024**3;CPU=240;FS=80*1024**2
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
 o=w/(a.species+'-dec29-actual-f166-late-juvenile-coverage-source-v1');n=pins(a.species)
 actor_receipt=w/(a.species+'-dec29-f166-second-flush-original-source-v1')/'receipt.json';actor_bundle=actor_receipt.with_suffix('.npz')
 expected={'rising-sun-redbud':('126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3'),'copper-beech':('7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc')}[a.species]
 exact(actor_receipt,expected[0]);exact(actor_bundle,expected[1])
 if a.operation=='plan':
  need(a.permit is None,'plan does not accept execution permission')
  print(json.dumps({'species':a.species,'exactSourcePins':n,'newOutput':str(o),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'noNative':True,'runNotStarted':True},sort_keys=True));return 0
 need(a.permit=='ROOT_COORDINATED_CERCIS_FAGUS_LATE_JUVENILE_COVERAGE_GUARDED_SOURCE_ONLY' and not o.exists() and not o.is_symlink(),'root-coordinated one fresh isolated source result')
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
  r={'kind':'Guarded actual f166 late juvenile coverage and original winter/reproductive source extraction','species':a.species,'result':'held','exit':rc,'heldReason':held,'wallSeconds':round(time.monotonic()-start,3),'sampledPeakRSSKiB':peak,'sourceLogSHA256':sha(log),'sourceExtractorSHA256':AH,'sourcePinManifestSHA256':PH,'offlineChildSHA256':CH,'nativeStarted':False}
  if rc==0 and held is None:
   need(pins(a.species)==n,'original source pins still exact')
   msgs=[l.removeprefix('SECOND_FLUSH_SOURCE_OFFLINE ') for l in log.read_text().splitlines() if l.startswith('SECOND_FLUSH_SOURCE_OFFLINE ')]
   need(len(msgs)==1,'one actual source offline child proof');v=json.loads(msgs[0]);need(v['noNewPrivileges']==1 and v['seccompMode']==2 and v['childFilters']==v['outerFilters']+1 and v['ASBytes']==AS and v['CPUSeconds']==CPU and v['fileBytes']==FS and v['cpuIDs']==[cpu] and v['probes']=={k:1 for k in ('IPv4','IPv6','AF_UNIX','socketpair','execve')},'actual offline source proof mismatch')
   need(receipt.is_file() and not receipt.is_symlink() and not bundle.exists(),'actual new ordinary source output only')
   q=json.loads(receipt.read_text());need(q['species']==a.species and q['actualOriginalAllF166LeafStationsExact'] and q['actualOriginalLeafSourceReceiptSHA256']==expected[0] and q['actualOriginalRawWoodSourceSHA256']==expected[1] and q['actualOriginalActorRowsAndClocksPreserved'] and q['strictNewFoliageAndContinuousAcrossAgePending'],'actual source output custody')
   r.update(result='success',actualSourceReceiptSHA256=sha(receipt),actualSourceReceiptBytes=receipt.stat().st_size,actualNewCandidateLeafCount=len(q['actualNewRows']),actualOriginalBudRows=len(q['actualOriginalWinterBudClockRows']),offlineProof=v)
  with (o/'guard.json').open('x') as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
  print(json.dumps({'guardSHA256':sha(o/'guard.json'),'result':r['result'],'path':str(o)},sort_keys=True),flush=True)
  return 0 if r['result']=='success' else 1
if __name__=='__main__':sys.exit(main())
