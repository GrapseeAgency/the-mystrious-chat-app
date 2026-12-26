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
TOKEN='ROOT_GRANTED_REDBUD_C310L_EXACT_C39_LOCAL_LEAF_AUTHOR_ONLY'
PINS='99a726ed9e71b384001ce13de47fc7f2252659a0b4402f8cdb9dbfc2b56b0206'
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
 require(set(pins)=={'src/field-fixtures/juvenile-node-leaf.csv', 'src/parent_scene_source_inventory.py', 'src/field-fixtures/adult-leaf-0.csv', 'src/ACTUAL-C39-LOCAL-LEAF-TRANSFER-FIXTURES.json', 'src/exact_preserved_leaf_native_graph.py', 'src/field-fixtures/adult-leaf-2.csv', 'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json', 'src/patch_actual_native_c39_leaf_transfer.py', 'src/field-fixtures/age-fill-leaf.csv', 'src/offline_blender_child.py', 'src/leaf_mass_contact.py', 'src/field-fixtures/leader-juvenile-leaf.csv', 'src/field-fixtures/adult-leaf-3.csv', 'src/field-fixtures/juvenile-leaf.csv', 'src/field-fixtures/nursery-leaf.csv', 'src/field-fixtures/adult-leaf-1.csv', 'src/field-fixtures/young-heart.csv'},'invalid exact local leaf patch execution closure')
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

PARENT=DIR.parent/'revision-c3-9-true-root-collar-continuity'
PRIOR=DIR.parent/'revision-c3-10-actual-leaf-flight-and-soil'
PARENT_STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity'
PARENT_SCENE=PARENT/'compressed-portable-v1'/(PARENT_STEM+'.portable.blend')
PARENT_SHA='3c2b69396e6f53a52b5124a8f4a31d64fa39fd305e607cab1654a790208de432'
PARENT_AUTHOR=PARENT/'deliver'/(PARENT_STEM+'.author.json')
PARENT_STOCK=PARENT/'proof-native-true-root'/(PARENT_STEM+'.compact.inspect.json')
AUTHOR_SHA='ebd7e3eb120ea0e522c30fc30f7552c5b4159ba0d716994fff944c6620c5357c'
STOCK_SHA='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7'
def check():
 require(DIR.name=='revision-c3-10-l-exact-c39-local-leaf-transfer' and DIR.parent.name=='rising-sun-redbud','correct additive native source directory')
 require(OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact isolated deliver directory required')
 pin_all()
 require(all(x.is_file() and not x.is_symlink() for x in (PARENT_SCENE,PARENT_AUTHOR,PARENT_STOCK)) and digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'exact independently native-stock-passed unmodified C3.9 scene required')
 require(digest(PRIOR/'SOURCE-CHECKPOINT-C3-10.json')=='b59c0a45708fa12cf0171cc812593fb2eb14c95ac0ca9365f3d0c6758b3bd80a','exact prior full C3.10 source kept')
 require(digest(SOURCE/'ACTUAL-C39-LOCAL-LEAF-TRANSFER-FIXTURES.json')=='5d2428cc70828c651c0ecdc995b563dfd4cc4eb69536c3cf52de81f025f9eac3','complete exact already proven source transfer field data')
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','author'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();check()
 if a.operation=='preflight':
  require(a.blender is None and a.permit is None,'pure preflight only');print(json.dumps({'exactSourceClosureMatched':True,'exactExistingParentNativeSHA256':PARENT_SHA,'completeOriginalDirectLeafRows':14870,'nativeStarted':False}));return 0
 require(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,'explicit sole-root current bounded author permit and exact stock binary')
 stem='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer';blend=OUTPUT/(stem+'.blend');report=OUTPUT/(stem+'.author.json');log=OUTPUT/(stem+'.author.log')
 require(all(not x.exists() and not x.is_symlink() for x in (blend,report,log)),'fresh only distinct additive native output')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  check();require(digest(a.blender)==STOCK,'exact binary inside native lane')
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(PARENT_SCENE),'-P',str(SOURCE/'patch_actual_native_c39_leaf_transfer.py'),'--','--out',str(blend),'--report',str(report),'--execution','BOUNDED_EXACT_C39_LOCAL_LEAF_TRANSFER_AUTHOR_ONLY']
  rc=run(args,260,log,'author',report)
  require(digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'original native scene and actual parent receipts untouched')
  if rc==0:
   require(blend.is_file() and report.is_file(),'actual native save output and proof')
   j=json.loads(report.read_text());require(j['nativeSceneSHA256']==digest(blend) and j['nativeSceneBytes']==blend.stat().st_size and j['model']['actualComposableExactParentSceneNativePatch']['actualNewOriginalDirectLeafRows']==14870,'actual complete editable patch receipt')
  return rc
if __name__=='__main__':sys.exit(main())
