#!/usr/bin/env python3
"""One explicit parent-coordinated author/technical/beauty slot, plus non-Blender capability proof."""
from hashlib import file_digest
from pathlib import Path
import argparse,fcntl,json,os,shutil,subprocess,sys,tempfile,time
SOURCE=Path(__file__).resolve().parent
DIR=SOURCE.parent
OUTPUT=(DIR/'deliver').resolve()
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
GIB=1024**3
TOKEN='ROOT_GRANTED_REDBUD_C3101L_EXACT_C310L_ROOT03_CREST_AUTHOR_ONLY'
PINS='3109d877e0e8b27ecab79f71dd50e7122e7240afec799475875d2e006fbb8124'
CHILD=SOURCE/'offline_blender_child.py'
TOOLS={'timeout':'/usr/bin/timeout','prlimit':'/usr/bin/prlimit','taskset':'/usr/bin/taskset','python':'/usr/bin/python3'}
def require(c,m):
 if not c:raise SystemExit('HELD: '+m)
def digest(path):
 with path.open('rb') as h:return file_digest(h,'sha256').hexdigest()
def pin_all():
 m=DIR/'EXECUTION-PINS.json'
 require(digest(m)==PINS,'strict execution manifest mismatch')
 pins=json.loads(m.read_bytes())
 for name,h in pins.items():
  p=DIR/name
  require(p.resolve().is_relative_to(DIR) and p.is_file() and not p.is_symlink() and digest(p)==h,'source pin mismatch: '+name)
 require(set(pins)=={'src/actual_parent_binding.py', 'src/ROOT03-EXACT-LOCAL-COORDINATES.csv', 'src/parent_scene_source_inventory.py', 'src/patch_native_root03_crest.py', 'src/ROOT03-EXACT-BARK-DIFFERENCES.csv', 'src/EXACT-LOCAL-ROOT03-CREST-FIXTURES.json', 'src/offline_blender_child.py'},'invalid exact local root03 execution closure')
def environment(folder):
 home=folder/'home'; tmp=folder/'tmp'
 m={'HOME':str(home),'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8',
  'XDG_CONFIG_HOME':str(folder/'config'),'XDG_CACHE_HOME':str(folder/'cache'),'XDG_DATA_HOME':str(folder/'data'),
  'XDG_RUNTIME_DIR':str(folder/'runtime'),'TMPDIR':str(tmp),'TMP':str(tmp),'TEMP':str(tmp),
  'BLENDER_USER_CONFIG':str(folder/'blenderconfig'),'BLENDER_USER_SCRIPTS':str(folder/'blenderscripts'),
  'BLENDER_USER_DATAFILES':str(folder/'blenderdata'),'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1',
  'PYTHONOPTIMIZE':'0','OPENBLAS_NUM_THREADS':'2','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','MALLOC_ARENA_MAX':'2'}
 for q in sorted({Path(v) for k,v in m.items() if (k in ('HOME','TMPDIR') or k.startswith(('XDG_','BLENDER_USER_')))}):
  q.mkdir(mode=0o700)
 return m
def run(tail,budget,log,kind,result=None):
 as_max=5*GIB//2
 cpu=sorted(os.sched_getaffinity(0))[:2]
 require(len(cpu)==2,'requires two available CPUs')
 av=next(int(l.split()[1])*1024 for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))
 require(av>=5*GIB,f'host reserve too low: {av} B')
 free=shutil.disk_usage(OUTPUT).free;require(free>600*1024**2,f'disk free too low: {free} B')
 cmd=[TOOLS['timeout'],'--signal=TERM','--kill-after=5s',str(budget)+'s',TOOLS['prlimit'],
      f'--as={as_max}:{as_max}','--fsize=134217728:134217728',f'--cpu={budget*2}:{budget*2}','--core=0:0','--',
      TOOLS['taskset'],'-c',','.join(map(str,cpu)),TOOLS['python'],'-I','-B',str(CHILD),*tail]
 with tempfile.TemporaryDirectory(prefix='.slot-',dir=OUTPUT) as priv, log.open('x') as q:
  clean=environment(Path(priv))
  q.write(json.dumps({'kind':kind,'pinManifestSHA256':PINS,'binarySHA256':STOCK if result else None,'asAndProcessRssUpperBoundBytes':as_max,'CPUs':cpu,
                     'fileCapBytes':134217728,'wallBudgetSec':budget,'HostFreeMemoryBefore':av,'diskBefore':free,'envKeyCount':len(clean),
                     'network':'mandatory child unprivileged seccomp; no fallback','denoising':'CPU OIDN requested explicitly' if kind.startswith(('beauty','film-chunk')) else False})+'\n')
  q.flush()
  start=time.monotonic()
  rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=q,stderr=subprocess.STDOUT,cwd=OUTPUT,env=clean,close_fds=True).returncode
  q.write(json.dumps({'exit':rc,'wallSeconds':round(time.monotonic()-start,3),'outputExists':result.is_file() if result else None})+'\n')
  return rc if rc or result is None or result.is_file() else 77



def parent_module():
 import importlib.util
 p=SOURCE/'actual_parent_binding.py';s=importlib.util.spec_from_file_location('exact_local_crest_parent',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check():
 require(DIR.name=='revision-c3-10-1-l-exact-c310l-local-root-crest' and DIR.parent.name=='rising-sun-redbud','exact separate local historical root03 source')
 require(OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact isolated fresh native output')
 pin_all();m=parent_module();f=json.loads((SOURCE/'EXACT-LOCAL-ROOT03-CREST-FIXTURES.json').read_text())
 require(digest(m.HIST/'SOURCE-CHECKPOINT-C3-10-1.json')==f['priorFullC3101SourceManifestSHA256'] and digest(m.HIST/'src/ROOT03-EXPOSED-CREST-POLICY.json')==f['priorFullC3101RootPolicySHA256'] and digest(m.P/'SOURCE-CHECKPOINT-C3-10-L.json')==f['currentC310LSourceManifestSHA256'] and f['actualPriorHalfFrameNewSourceContacts']==0 and f['actualAllOriginalAerialOrganOwnersAndClocksUnchanged'],'exact sealed prior full C3.10.1 all-life root and earlier actual organ source')
 require(digest(SOURCE/f['actualSparseSourceCSV'])==f['actualSparseSourceCSVsha256'] and digest(SOURCE/f['actualBarkSparseCSV'])==f['actualBarkSparseCSVsha256'],'exact historically source-proven new sparse geometry and bark fields')
 return m
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','parent-preflight','author'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--parent-binding-sha256');p.add_argument('--parent-stock-sha256');a=p.parse_args();m=check()
 if a.operation=='preflight':
  require(all(v is None for k,v in vars(a).items() if k!='operation'),'pure source-only preflight');print(json.dumps({'exactSourceClosureVerified':True,'nativeStarted':False,'requiresActualIndependentNewC310LStock':True}));return 0
 FILE,A,REP,b,s=m.check_parent(a.parent_binding_sha256,a.parent_stock_sha256)
 if a.operation=='parent-preflight':
  require(a.blender is None and a.permit is None,'non-native future parent readiness only');print(json.dumps({'actualExactParentCompactSHA256':b['compactSHA256'],'actualIndependentParentStockSHA256':a.parent_stock_sha256,'nativeStarted':False}));return 0
 require(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,'explicit sole root coordinated exact stock native author')
 stem=m.STEM;blend=OUTPUT/(stem+'.blend');report=OUTPUT/(stem+'.author.json');log=OUTPUT/(stem+'.author.log')
 require(all(not q.exists() and not q.is_symlink() for q in (blend,report,log)),'fresh separate native output only')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  m=check();FILE,A,REP,b,s=m.check_parent(a.parent_binding_sha256,a.parent_stock_sha256);require(digest(a.blender)==STOCK,'exact binary inside coordinated lane')
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(FILE),'-P',str(SOURCE/'patch_native_root03_crest.py'),'--','--parent-binding-sha256',a.parent_binding_sha256,'--parent-stock-sha256',a.parent_stock_sha256,'--out',str(blend),'--report',str(report),'--execution','BOUNDED_EXACT_C310L_LOCAL_ROOT03_CREST_AUTHOR_ONLY']
  rc=run(args,260,log,'author',report)
  m.check_parent(a.parent_binding_sha256,a.parent_stock_sha256)
  if rc==0:
   require(blend.is_file() and report.is_file(),'actual editable scene and receipt')
   j=json.loads(report.read_text());r=j['model']['actualComposablePhysicalRoot03CrestContinuity']
   require(j['nativeSceneSHA256']==digest(blend) and j['nativeSceneBytes']==blend.stat().st_size and r['actualOriginalChangedRootRotationVertexScope']==260 and r['actualAllOtherWoodSourceRowsExact']==99246 and r['actualOriginalLeafTransferGraphsAndSoilCameraPreserved'],'actual precise local root03 native author proof')
  return rc
if __name__=='__main__':sys.exit(main())
