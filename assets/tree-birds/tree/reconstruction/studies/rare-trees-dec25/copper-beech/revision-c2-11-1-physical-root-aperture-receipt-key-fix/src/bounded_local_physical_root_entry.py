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
TOKEN='ROOT_GRANTED_COPPER_C2111_EXACT_C2102_PHYSICAL_ROOT_RECEIPT_FIX_AUTHOR_ONLY'
PINS='abd33fe64a5de57fabb0d33d74f2ab5e7f7eb4f3eb7fb86043bf23d2d5404993'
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
 require(set(pins)=={'src/offline_blender_child.py', 'src/ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv', 'src/patch_actual_c2102_root_aperture.py', 'src/parent_scene_source_inventory.py', 'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json'},'invalid exact physical root source closure')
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


PARENT=DIR.parent/'revision-c2-10-2-exact-c29-local-transfer-patch'
STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch'
PARENT_SCENE=PARENT/'compressed-portable-v1'/(STEM+'.portable.blend')
PARENT_SHA='b305bafb1d6052acca3a32419475aa42fe94a4e44a7185377c10f7b752feb020'
PARENT_AUTHOR=PARENT/'deliver'/(STEM+'.author.json')
PARENT_STOCK=PARENT/'proof-native-local-transfer-patch-v10'/(STEM+'.compact.inspect.json')
AUTHOR_SHA='3c03b237398b58521b9089b7b7f6ca6aded47fa29fedf5aa71a7f58b97bcd4a8'
STOCK_SHA='25742cfb6192134716fa708be34856aa12cdf16d93313878f533c18a76a87e4b'
def check():
 require(DIR.name=='revision-c2-11-1-physical-root-aperture-receipt-key-fix' and DIR.parent.name=='copper-beech','exact distinct root source')
 require(OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact isolated deliver')
 pin_all()
 require(all(p.is_file() and not p.is_symlink() for p in (PARENT_SCENE,PARENT_AUTHOR,PARENT_STOCK)) and digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'exact current independently native stock-passed C2.10.2 whole scene')
 require(digest(DIR.parent/'revision-c2-11-physical-root-aperture-local-continuity/SOURCE-CHECKPOINT-C2-11.json')=='eb36249aa1ae410cdaa123a1eb81658fa158e664f4fb3aa600d4fe524dda1cf2','exact failed prior C2.11 source preserved')
 require(digest(PARENT/'SOURCE-CHECKPOINT-C2-10-2.json')=='9088ede9235e960a7db3213023223ea2ccdc4fcadc360c85cd712b4b60384618','exact source parent')
 q=SOURCE/'PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';z=json.loads(q.read_text())
 require(z['actualAllActualSourceNewUnintendedContactSampleCount']==0 and z['actualExactCurrentNativeParentStockSHA256']==STOCK_SHA and z['actualFinalContinuousSourceProofSHA256']=='11bf714ff31e3f1cbc4cbfdd873281e95eb262c933fd2f446f41692d995e72d8' and digest(DIR.parent/'revision-c2-11-physical-root-aperture-local-continuity/proof/ACTUAL-C29-MAPPED-PRIMARY-ROOT-APERTURE-CONTINUOUS-SOURCE-V2.json')==z['actualFinalContinuousSourceProofSHA256'],'exact all-life rest/wind physical source proof')
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','author'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();check()
 if a.operation=='preflight':
  require(a.blender is None and a.permit is None,'pure source preflight only');print(json.dumps({'exactNativeParentAndSourceClosureVerified':True,'actualLocalOriginalRootSourceVertices':708,'actualAllOutsideCurrentOriginalWoodVerticesExact':220564,'nativeStarted':False}));return 0
 require(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,'explicit sole root coordinated exact binary native author')
 stem='Copper-Beech-Cambial-Rootplate-C2-11-1-Physical-Root-Aperture-Receipt-Key-Fix';blend=OUTPUT/(stem+'.blend');report=OUTPUT/(stem+'.author.json');log=OUTPUT/(stem+'.author.log')
 require(all(not p.exists() and not p.is_symlink() for p in (blend,report,log)),'fresh distinct actual native output only')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check();require(digest(a.blender)==STOCK,'exact binary inside lane')
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(PARENT_SCENE),'-P',str(SOURCE/'patch_actual_c2102_root_aperture.py'),'--','--out',str(blend),'--report',str(report),'--execution','BOUNDED_EXACT_C2102_LOCAL_PHYSICAL_ROOT_AUTHOR_ONLY']
  rc=run(args,260,log,'author',report)
  require(digest(PARENT_SCENE)==PARENT_SHA and digest(PARENT_AUTHOR)==AUTHOR_SHA and digest(PARENT_STOCK)==STOCK_SHA,'original native parent unchanged')
  if rc==0:
   require(blend.is_file() and report.is_file(),'actual editable source and native proof saved')
   j=json.loads(report.read_text());r=j['model']['actualCurrentThreePhysicalRootApertureContinuity'];require(j['nativeSceneSHA256']==digest(blend) and j['nativeSceneBytes']==blend.stat().st_size and r['actualOriginalRootSourceVertexScope']==708 and r['actualAllOutsideOriginalRootSourceVerticesExact']==220564 and r['actualAllOriginalNativeWoodSourceShapeKeysReadbackExact'],'actual source root local native author proof exact')
  return rc
if __name__=='__main__':sys.exit(main())
