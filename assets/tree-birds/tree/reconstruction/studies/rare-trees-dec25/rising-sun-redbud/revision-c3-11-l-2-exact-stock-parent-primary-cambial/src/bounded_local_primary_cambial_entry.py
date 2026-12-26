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
TOKEN='ROOT_GRANTED_REDBUD_C311L2_EXACT_STOCK_PARENT_PRIMARY_CAMBIAL_AUTHOR_ONLY'
PINS='fd0a5990646f810485d86f5c874a5912d3dfa158ace9755724bacfc3598d040e'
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
 require(set(pins)=={'src/ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json', 'src/PRIMARY-EXACT-flower-cluster-0.csv', 'src/offline_blender_child.py', 'src/PRIMARY-EXACT-JUVENILE-LEAF-MATERIAL-TRANSFER-ROWS.csv', 'src/parent_scene_source_inventory.py', 'src/PRIMARY-EXACT-flower-cluster-1.csv', 'src/PRIMARY-EXACT-flower-cluster-2.csv', 'src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json', 'src/patch_exact_primary_cambial_current_native.py', 'src/PRIMARY-EXACT-LOCAL-BARK-COORDINATES.csv', 'src/PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv'},'exact current primary cambial local source execution closure')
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



P=DIR.parent/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest'
R=DIR.parent/'revision-c3-11-primary-cambial-material-continuity'
PSTEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-1-L-2-Exact-L2-Material-Retained-Root-Crest'
STEM='Rising-Sun-Redbud-Cambial-Primary-C311-L2-Exact-Stock-Parent'
INPUT=P/'compressed-portable-v1'/(PSTEM+'.portable.blend')
ST=P/'proof-native-exact-l2-root03-crest-v9'/(PSTEM+'.compact.inspect.json');A=P/'deliver'/(PSTEM+'.author.json');B=P/'native-exact-l2-root03-crest-stock-v9-ready/NATIVE-EXACT-L2-ROOT03-CREST-PINS.json'
def check():
 require(DIR.name=='revision-c3-11-l-2-exact-stock-parent-primary-cambial' and OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact distinct original current native primary source and fresh output directory')
 pin_all();exact={INPUT:'41fad2313633724060819addee34bb98465ec9e756d54f676cb55f95bfb36c50',ST:'a6f3244bf70019987bb6789673b5ad154cba1e7a0d3707f1cfeb1aee2440b8bc',A:'2324963d2beb4cffac6e0399c3fb4fd96f13881e7e1ab59302dd1b9f60c926f9',B:'d4b237bccc24363dd19f3eee3fdb16115e25904f39a28e441e732b7dd836130a'}
 require(all(p.is_file() and not p.is_symlink() and digest(p)==h for p,h in exact.items()),'exact independently stock-passed current root native source, no historical substitute')
 st=json.loads(ST.read_bytes());require(st['actualNativeMeasuredRootCrestVerified'] and st['actualSourceNativeLeafContinuityVerified'] and st['actualExactOriginalMaterialRetainedNativeFakeUser'] and st['sourceSHA256']==exact[INPUT] and st['actualBindingSHA256']==exact[B],'actual current complete independently verified root/material/leaf source')
 m=R/'SOURCE-CHECKPOINT-C3-11.json';require(digest(m)=='ed225ae4e17d22a88a305592af67171487f0d6b0c24a8ddf777d1a3c7d973ec3','exact historical full physically proven C3.11 source retained');j=json.loads(m.read_bytes())
 for n in ('src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json','src/PRIMARY-MATERIAL-CORRECTIONS.csv','src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json'):
  require((R/n).is_file() and not (R/n).is_symlink() and digest(R/n)==j['files'][n]['sha256'],'exact historical new physical material source input')
 w=json.loads((SOURCE/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json').read_bytes());r=json.loads((SOURCE/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json').read_bytes())
 require(w['actualCurrentExactNativeStockSHA256']==r['actualCurrentL2RootNativeStockSHA256']==exact[ST] and w['actualHistoricalC311SourceManifestSHA256']==digest(m) and w['actualHistoricalC311PolicySHA256']==digest(R/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json') and not w['nativeStarted'] and not r['nativeStarted'],'exact local new historical physical geometry source and current actual parent numerical fixtures')
 require(sum(v['actualChangedOriginalSourceVertexCount'] for v in w['actualPerDateOriginalSourceRowChanges'].values())==70838 and len(r['actualChangedOriginalRows'])==21 and sum(len(v['actualChangedOldActorRows']) for v in w['actualMatureFascicleGroups'].values())==26 and len(r['actualChangedFields'])==11,'exact local mature, juvenile and primary source scope')
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','author'));p.add_argument('--blender',type=Path);p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();check()
 if a.operation=='preflight':
  require(a.blender is None and a.permit is None,'pure source preflight');print(json.dumps({'exactCurrentActualParentNativeStockSHA256':digest(ST),'exactPreviousHistoricalSourceAndAllLocalFixtures':True,'nativeStarted':False}));return 0
 require(a.permit==TOKEN and a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,'exact sole-root coordinated native author')
 blend=OUTPUT/(STEM+'.blend');report=OUTPUT/(STEM+'.author.json');log=OUTPUT/(STEM+'.author.log')
 require(all(not x.exists() and not x.is_symlink() for x in (blend,report,log)),'fresh additive native source only')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane occupied')
  check();require(digest(a.blender)==STOCK,'exact stock binary inside native lane')
  args=['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(INPUT),'-P',str(SOURCE/'patch_exact_primary_cambial_current_native.py'),'--','--out',str(blend),'--report',str(report),'--execution','BOUNDED_EXACT_C311L2_PRIMARY_CAMBIAL_LOCAL_NATIVE_AUTHOR_ONLY']
  rc=run(args,260,log,'author',report);check()
  if rc==0:
   require(blend.is_file() and report.is_file(),'actual new editable native scene and receipt')
   j=json.loads(report.read_text());r=j['model']['actualComposablePrimaryCambialMaterialCurrentNative'];require(j['nativeSceneSHA256']==digest(blend) and j['nativeSceneBytes']==blend.stat().st_size and r['actualChangedOriginalWoodSourceVertexPoseRows']==70838 and r['actualNewExactRelativeSourceKeys']==73 and r['actualAllOtherOriginalNativeSourceInventoryExact'],'actual complete new primary physical material local native author')
  return rc
if __name__=='__main__':sys.exit(main())
