#!/usr/bin/python3
"""Fresh factory-only source replay on the distinct installed Blender 4.3.2.

The original historical runtime and guarded source remain immutable; this
is NOT a recovery of an old .blend or a workaround for a denied native
operation. The parent must explicitly coordinate each new local author or
base independent stock operation. Reuse the original exact source pins,
original unmodified offline process child and exactly the original 2.5 GiB,
two CPU, 128 MiB output-file and time limits. No beauty, network, GitHub
write, old scene modification, runtime installation or automatic retry.
"""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile,time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
GIB=1024**3
RUNTIME=Path('/usr/bin/blender')
RUNTIME_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
RUNTIME_BYTES=94967000
PROBE=HERE/'probe_reconstructed_native_stock_v6_3_float_input_candidate.py'
PROBE_SHA='5e35c44d54dda72a4e8516ea0847340ed55ff580ea27362156bfc005ea593852'
OFFLINE_CHILD_SHA='83eac11fb896fd9a2d604b86608bbe79d339f776ea3799c91cfa00ce16ede6e7'
BASE={
 'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','d58bfba1c3b3cef70a6ca5017a72aabf36cee7c4df639f9d96e1d1c7d2239fab','fcfddf04a35ef9af53004cb5476b3e2586105f683ac5ec80aa3c1db9d2e34cd1','Copper-Beech-C2-9-Installed432-Cold-Dec28-v1'),
 'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','0d50474b6bf85dc1311fd26630598dfe2b2d3ccff802eb19ef0c6e7bf6e0171e','d2cd2588ee2051f1aad4955328548737e9a0d3068391bc5fc6ccf34992e7f7f0','Rising-Sun-Redbud-C3-9-Installed432-Cold-Dec28-v1'),
}
PERMITS={
 'author':'ROOT_COORDINATED_INSTALLED432_FRESH_TREE_FACTORY_AUTHOR_ONLY',
 'stock':'ROOT_COORDINATED_INSTALLED432_FRESH_TREE_BASE_STOCK_ONLY',
}

def require(q,m):
 if not q:raise SystemExit('HELD: '+m)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h):require(p.is_absolute() and p.is_file() and not p.is_symlink() and H(p)==h,'exact source mismatch: '+str(p))
def write_new(p,d):
 with p.open('x') as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n')
def no_existing(paths):require(all(not q.exists() and not q.is_symlink() for q in paths),'fresh additive output names must not exist')

def source_pins(species):
 rev,guard_sha,pin_sha,stem=BASE[species];D=ROOT/species/rev;S=D/'src';guard=S/'bounded_native_entry.py'
 exact(guard,guard_sha);exact(D/'EXECUTION-PINS.json',pin_sha);exact(S/'offline_blender_child.py',OFFLINE_CHILD_SHA);exact(PROBE,PROBE_SHA)
 # Import only the verified original source module's pin and environment
 # functions. Its main and run code are not invoked. No old guard hash,
 # old binary constant, or original permit is modified.
 spec=importlib.util.spec_from_file_location('exact_legacy_bounded_source',guard);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);g.pin_all()
 return D,S,g,stem,pin_sha

def sample_resources(output):
 cpu=sorted(os.sched_getaffinity(0))[:2];require(len(cpu)==2,'requires two available CPUs')
 av=next(int(l.split()[1])*1024 for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))
 require(av>=5*GIB,f'host reserve too low: {av} bytes')
 free=shutil.disk_usage(output).free;require(free>600*1024**2,'disk reserve too low')
 return cpu,av,free

def run_exact_child(S,g,output,tail,budget,log,kind,source_pin):
 # Original historical guard policy copied verbatim for the resource
 # values. The exact original child itself is reused without alteration.
 as_max=5*GIB//2;cpu,av,free=sample_resources(output)
 cmd=['/usr/bin/timeout','--signal=TERM','--kill-after=5s',str(budget)+'s','/usr/bin/prlimit',
      f'--as={as_max}:{as_max}','--fsize=134217728:134217728',f'--cpu={budget*2}:{budget*2}','--core=0:0','--',
      '/usr/bin/taskset','-c',','.join(map(str,cpu)),'/usr/bin/python3','-I','-B',str(S/'offline_blender_child.py'),*tail]
 with tempfile.TemporaryDirectory(prefix='.installed432-slot-',dir=output) as priv,log.open('x') as q:
  clean=g.environment(Path(priv));q.write(json.dumps({'kind':kind,'factoryRuntimePath':str(RUNTIME),'installedRuntimeSHA256':RUNTIME_SHA,'historicalRuntimeNotRecovered':True,'pinManifestSHA256':source_pin,'asAndProcessRssUpperBoundBytes':as_max,'CPUs':cpu,'fileCapBytes':134217728,'wallBudgetSec':budget,'hostFreeMemoryBefore':av,'diskBefore':free,'envKeyCount':len(clean),'network':'exact original child seccomp and socket proofs mandatory; no fallback'})+'\n');q.flush()
  t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=q,stderr=subprocess.STDOUT,cwd=output,env=clean,close_fds=True).returncode
  q.write(json.dumps({'exit':rc,'wallSeconds':round(time.monotonic()-t,3)})+'\n')
 if rc:return rc,None
 # The original child's proof must be present from this particular run.
 messages=[l.removeprefix('MAGNOLIA_OFFLINE_CAPABILITY ') for l in log.read_text().splitlines() if l.startswith('MAGNOLIA_OFFLINE_CAPABILITY ')]
 require(len(messages)==1,'one exact original offline child proof required');p=json.loads(messages[0]);require(p['noNewPrivileges']==1 and p['seccompMode']==2 and p['childFilters']==p['outerFilters']+1 and p['rawAddressLimitBytes']==[as_max,as_max] and p['twoCPUIds']==cpu and set(p['ordinarySocketProbesErrno'])=={'IPv4','IPv6','AF_UNIX','socketpair'} and all(x==1 for x in p['ordinarySocketProbesErrno'].values()),'original offline child proof mismatch')
 return 0,p

def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('species',choices=BASE);p.add_argument('operation',choices=('plan','author','stock'));p.add_argument('--permit');a=p.parse_args()
 D,S,g,stem,pin_sha=source_pins(a.species);output=D/'deliver'
 require(output.parent==D and not output.is_symlink(),'exact original fresh deliver parent')
 blend=output/(stem+'.blend');author=output/(stem+'.author.json');alog=output/(stem+'.author.log');aseal=output/(stem+'.installed-author-seal.json')
 stock=output/(stem+'.base-stock.json');slog=output/(stem+'.base-stock.log');sseal=output/(stem+'.installed-base-stock-seal.json')
 if a.operation=='plan':
  require(a.permit is None,'source-only plan never accepts a native permit');rows=json.loads((D/'EXECUTION-PINS.json').read_text());print(json.dumps({'species':a.species,'exactOriginalExecutionMembers':len(rows),'actualSourcePinManifestSHA256':pin_sha,'originalFactoryAuthor':str(S/'build_species.py'),'originalIndependentBaseStockProbe':str(PROBE),'runtimeExpectedPath':str(RUNTIME),'runtimeExpectedSHA256':RUNTIME_SHA,'sourceCompatibilityUnverified':True,'nativeStarted':False,'authorOutput':str(blend),'stockOutput':str(stock),'historicalSceneBytesRecovered':False,'artAccepted':False},sort_keys=True));return 0
 require(a.permit==PERMITS[a.operation],'explicit root-coordinated single operation permit required')
 exact(RUNTIME,RUNTIME_SHA);require(RUNTIME.stat().st_size==RUNTIME_BYTES,'installed runtime size mismatch')
 if a.operation=='author':
  output.mkdir(exist_ok=True);require(output.is_dir(),'isolated deliver directory required');no_existing((blend,author,alog,aseal))
  tail=['--exec',str(RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19','--factory-startup','-P',str(S/'build_species.py'),'--','--species',a.species,'--out',str(blend),'--report',str(author),'--execution','BOUNDED_RARE_TREE_CROWN_B_AUTHOR'];budget=260;log=alog
 else:
  require(output.is_dir() and aseal.is_file() and not aseal.is_symlink(),'actual successful same-route fresh author required');q=json.loads(aseal.read_text())
  require(q['species']==a.species and q['installedRuntimeSHA256']==RUNTIME_SHA and q['sourcePinManifestSHA256']==pin_sha and q['actualFreshNativeAuthor'] and not q['historicalSceneBytesRecovered'],'distinct same-route author seal required')
  exact(blend,q['actualMasterSHA256']);exact(author,q['actualAuthorReceiptSHA256']);exact(alog,q['actualGuardLogSHA256']);no_existing((stock,slog,sseal))
  tail=['--exec',str(RUNTIME),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(blend),'-P',str(PROBE),'--','--species',a.species,'--stage','base','--master',str(blend),'--master-sha',q['actualMasterSHA256'],'--author',str(author),'--author-sha',q['actualAuthorReceiptSHA256'],'--report',str(stock)];budget=165;log=slog
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  source_pins(a.species);exact(RUNTIME,RUNTIME_SHA)
  if a.operation=='author':no_existing((blend,author,alog,aseal))
  else:exact(blend,q['actualMasterSHA256']);exact(author,q['actualAuthorReceiptSHA256']);no_existing((stock,slog,sseal))
  rc,offline=run_exact_child(S,g,output,tail,budget,log,a.operation,pin_sha)
  if rc:return rc
  source_pins(a.species);exact(RUNTIME,RUNTIME_SHA)
  if a.operation=='author':
   require(blend.is_file() and author.is_file() and not blend.is_symlink() and not author.is_symlink(),'actual fresh author outputs absent');d=json.loads(author.read_text());geo=H(blend);ar=H(author)
   require(d['nativeSceneSHA256']==geo and d['nativeSceneBytes']==blend.stat().st_size and d['species']==a.species and d['blenderVersion'].startswith('4.3.2') and d['executedBeautyFrames']==0,'actual fresh author custody mismatch')
   write_new(aseal,{'species':a.species,'actualFreshNativeAuthor':True,'installedRuntimeSHA256':RUNTIME_SHA,'sourcePinManifestSHA256':pin_sha,'actualMasterSHA256':geo,'actualMasterBytes':blend.stat().st_size,'actualAuthorReceiptSHA256':ar,'actualGuardLogSHA256':H(alog),'offlineChildProof':offline,'historicalSceneBytesRecovered':False,'independentBaseStockPending':True,'artAccepted':False})
  else:
   exact(blend,q['actualMasterSHA256']);exact(author,q['actualAuthorReceiptSHA256']);require(stock.is_file() and not stock.is_symlink(),'actual independent base stock missing');d=json.loads(stock.read_text())
   require(d['species']==a.species and d['stage']=='base' and d['actualNativeLoaded'] and d['sourceUnchanged'] and not d['nativeRendered'] and d['actualSceneSHA256']==q['actualMasterSHA256'] and d['actualNewAuthorSHA256']==q['actualAuthorReceiptSHA256'] and d['wood']['all_exact'] and all(v['all_exact'] for v in d['actualStationGroups'].values()),'actual exact original base stock proof missing')
   write_new(sseal,{'species':a.species,'actualIndependentBaseStockPass':True,'installedRuntimeSHA256':RUNTIME_SHA,'sourcePinManifestSHA256':pin_sha,'actualMasterSHA256':q['actualMasterSHA256'],'actualAuthorReceiptSHA256':q['actualAuthorReceiptSHA256'],'actualStockReceiptSHA256':H(stock),'actualGuardLogSHA256':H(slog),'offlineChildProof':offline,'historicalSceneBytesRecovered':False,'currentRootContactAndOpticalAcceptancePending':True,'artAccepted':False})
 print(json.dumps({'species':a.species,'operation':a.operation,'actualOutputSeal':str(aseal if a.operation=='author' else sseal),'actualOutputSealSHA256':H(aseal if a.operation=='author' else sseal),'historicalSceneBytesRecovered':False,'artAccepted':False},sort_keys=True),flush=True);return 0

if __name__=='__main__':sys.exit(main())
