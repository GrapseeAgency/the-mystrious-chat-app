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
TOKEN='ROOT_GRANTED_COPPER_C2102_EXACT_C29_LOCAL_TRANSFER_AUTHOR_ONLY'
PINS='b357cc0800b921f2084ab96a7dbf20c9873b8017636dfc95238fb8cce5709caa'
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
 require(set(pins)=={'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json', 'src/spray_shedding.py', 'src/field-fixtures/young-detached-leaf.csv', 'src/host_wind_routes.py', 'src/field-fixtures/falling-leaf-1.csv', 'src/parent_scene_source_inventory.py', 'src/juvenile_node_coverage.py', 'src/offline_blender_child.py', 'src/apical_growth.py', 'src/ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json', 'src/detached_petiole_transfer.py', 'src/field-fixtures/falling-leaf-0.csv', 'src/leaf_fold_clock.py', 'src/cambial_wood.py', 'src/patch_actual_native_c29.py', 'src/persistent_spray_wood.py', 'src/exact_detached_native_graph.py', 'src/season_handoff.py', 'src/plant_model.py', 'src/field-fixtures/falling-leaf-3.csv', 'src/field-fixtures/falling-leaf-2.csv'},'invalid exact local patch execution closure')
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

PARENT=DIR.parent/'revision-c2-9-persistent-spray-wood-node-leaves'
PRIOR=DIR.parent/'revision-c2-10-1-exact-c29-native-node-provenance'
PARENT_STEM='Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves'
PARENT_SCENE=PARENT/'compressed-portable-v1'/(PARENT_STEM+'.portable.blend')
PARENT_SHA='b4d89598c391f9aedc9138cab36d9e2898a9aea8c63d6da7c7560897507b6c94'
PARENT_AUTHOR=PARENT/'deliver'/(PARENT_STEM+'.author.json')
PARENT_STOCK=PARENT/'proof-native-persistent-spray-v7'/(PARENT_STEM+'.compact.inspect.json')
AUTHOR_SHA='343f235ac1c8b068b7be8fa839c99ca57cb109f38fef43ba2128ef3d7b30cd50'
STOCK_SHA='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c'
def check():
 require(DIR.name=='revision-c2-10-2-exact-c29-local-transfer-patch' and DIR.parent.name=='copper-beech','correct additive native source directory')
 require(OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact isolated deliver directory required')
 pin_all()
 require(all(x.is_file() and not x.is_symlink() for x in (PARENT_SCENE,PARENT_AUTHOR,PARENT_STOCK)) and digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'exact independently native-stock-passed unmodified C2.9 scene required')
 require(digest(PRIOR/'SOURCE-CHECKPOINT-C2-10-1.json')=='0300ca9bb6b4071222cae3a71c49b6f194ac276a028e3f987f810857020390b0','exact prior source correction and timeout kept')
 require(digest(SOURCE/'ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json')=='7d1aa0c9e902d888786f20ef0cd63028955656fb93bee3ebf229899ebd2f7493','complete exact already proven source transfer field data')
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser()
 p.add_argument('operation',choices=('preflight','author'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args()
 check()
 if a.operation=='preflight':
  require(a.blender is None and a.permit is None,'pure preflight only')
  print(json.dumps({'exactSourceClosureMatched':True,'exactExistingParentNativeSHA256':PARENT_SHA,'completeOriginalDetachedFieldsSourceRows':11988,'nativeStarted':False},sort_keys=True));return 0
 require(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,'explicit sole-root current bounded author permit and exact stock binary')
 stem='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch'
 blend=OUTPUT/(stem+'.blend');report=OUTPUT/(stem+'.author.json');log=OUTPUT/(stem+'.author.log')
 require(all(not x.exists() and not x.is_symlink() for x in (blend,report,log)),'fresh only distinct additive native output')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  check();require(digest(a.blender)==STOCK,'exact binary inside native lane')
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(PARENT_SCENE),'-P',str(SOURCE/'patch_actual_native_c29.py'),'--','--out',str(blend),'--report',str(report),'--execution','BOUNDED_EXACT_C29_LOCAL_TRANSFER_AUTHOR_ONLY']
  rc=run(args,260,log,'author',report)
  require(digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'original native scene and actual parent receipts untouched')
  if rc==0:
   require(blend.is_file() and report.is_file(),'actual native save output and proof')
   j=json.loads(report.read_text());require(j['nativeSceneSHA256']==digest(blend) and j['nativeSceneBytes']==blend.stat().st_size and j['model']['actualComposableExactParentSceneNativePatch']['actualNewOriginalRepresentativeRows']==11988,'actual complete editable patch receipt')
  return rc
if __name__=='__main__':sys.exit(main())
