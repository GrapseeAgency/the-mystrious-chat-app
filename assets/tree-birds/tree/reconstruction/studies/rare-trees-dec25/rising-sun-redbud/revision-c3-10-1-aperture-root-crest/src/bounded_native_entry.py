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
TOKEN='ROOT_GRANTED_RARE_TREE_CROWN_B_AUTHOR_OR_ONE_BEAUTY'
PINS='8cb460b1b5ceff2d05b74b1b08667cff06ac444f338139a990c127e40101863e'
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
 require(set(pins)=={'src/offline_blender_child.py','src/build_species.py','src/probe_species.py',
       'src/plant_model.py','src/species_anatomy.py','src/botanical_primitives.py','src/cambial_wood.py','src/bark_age_fields.py','src/fast_exact_author.py','src/apical_growth.py','src/bark_axis_texture.py','src/late_leaf_fall.py','src/season_handoff.py','src/fruit_node_continuity.py','src/leaf_fold_clock.py','src/juvenile_node_coverage.py','src/cultivar_leaf_pigment.py','src/true_host_seats.py','src/DISTAL-HOST-SEAT-POLICY.json','src/DISTAL-HOST-STATION-EXPECTATIONS.json','src/root_collar_fairing.py','src/root_loft.py','src/root_mapped_loft.py','src/root_continuity_author_source.py','src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json','src/leaf_mass_contact.py','src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json','src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json','src/ground-profiles/adult-leaf-0.csv','src/ground-profiles/adult-leaf-1.csv','src/ground-profiles/adult-leaf-2.csv','src/ground-profiles/adult-leaf-3.csv','src/ground-profiles/age-fill-leaf.csv','src/ground-profiles/juvenile-leaf.csv','src/ground-profiles/juvenile-node-leaf.csv','src/ground-profiles/leader-juvenile-leaf.csv','src/ground-profiles/nursery-leaf.csv','src/ground-profiles/young-heart.csv','src/root_plate_crest_candidate_v2.py','src/root_crest_author.py','src/ROOT03-EXPOSED-CREST-POLICY.json'},'invalid execution closure')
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
def main():
 if sys.flags.optimize or not sys.flags.isolated:raise SystemExit('HELD: invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser()
 p.add_argument('operation',choices=('capability-only','author','beauty'))
 p.add_argument('--blender',type=Path);p.add_argument('--sha256')
 p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','anatomy','root','fork'))
 p.add_argument('--permit',choices=(TOKEN,))
 a=p.parse_args()
 require(OUTPUT.parent==DIR and OUTPUT.is_dir() and not (DIR/'deliver').is_symlink(),'exact isolated deliver directory required')
 slug=DIR.parent.name
 require(DIR.name=='revision-c3-10-1-aperture-root-crest' and slug=='rising-sun-redbud','unexpected species')
 pin_all()
 if a.operation=='capability-only':
  require(all(v is None for k,v in vars(a).items() if k!='operation'),'non-native probe only')
  return run(['--capability-only'],15,OUTPUT/'CAPABILITY-OFFLINE-ONLY.log','capability-only')
 require(a.permit==TOKEN,'root coordination permit necessary')
 require(a.blender and a.blender.is_absolute() and a.blender.is_file() and a.blender.resolve().name=='blender' and digest(a.blender)==STOCK,
         'exact stock Blender required')
 stem={'rising-sun-redbud':'Rising-Sun-Redbud-Cambial-Rootplate-C3-10-1-Aperture-Root-Crest','copper-beech':'Copper-Beech-Cambial-Rootplate-C2'}[slug]
 blend=OUTPUT/(stem+'.blend'); require(not blend.is_symlink(),'exact scene must not be a symlink')
 args=['--background','--disable-autoexec','-t','2','--python-exit-code','19']
 result=None
 if a.operation=='author':
  require(not any(v is not None for v in (a.sha256,a.frame,a.shot)) and not blend.exists(),'fresh additive author only')
  report=OUTPUT/(stem+'.author.json');log=OUTPUT/(stem+'.author.log')
  args+=['--factory-startup','-P',str(SOURCE/'build_species.py'),'--','--species',slug,'--out',str(blend),
       '--report',str(report),'--execution','BOUNDED_RARE_TREE_CROWN_B_AUTHOR']
  budget=260
 else:
  require(a.sha256 and len(a.sha256)==64 and blend.is_file() and digest(blend)==a.sha256,'exact native checkpoint required')
  stem += f'.f{a.frame:04}.{a.shot}' if a.operation=='beauty' and a.frame is not None else '.inspect'
  report=OUTPUT/(stem+'.json');log=OUTPUT/(stem+'.log')
  args+=[str(blend),'-P',str(SOURCE/'probe_species.py'),'--',a.operation,'--species',slug,'--sha256',a.sha256,'--report',str(report),
        '--execution','BOUNDED_RARE_TREE_CROWN_B_ONE_BEAUTY']
  if a.operation=='beauty':
   require(a.frame is not None and a.shot is not None,'exact single proof framing required')
   result=OUTPUT/(stem+'.png')
   require(not result.exists() and not result.is_symlink(),'fresh output')
   args+=['--frame',str(a.frame),'--shot',a.shot,'--out',str(result)]
  else:require(a.frame is None and a.shot is None,'whole scene check is not rendering')
  budget=165 if a.operation=='inspect' else 150
 for q in (report,log):
  require(not q.exists() and not q.is_symlink(),'fresh proof log and receipt required')
 with open('/tmp/anuxeve-native.lock','a+') as lane:
  try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: sole native lane already occupied')
  pin_all();require(digest(a.blender)==STOCK,'binary changed inside native lane')
  if a.operation!='author':require(digest(blend)==a.sha256,'sealed scene changed inside native lane')
  rc=run(['--exec',str(a.blender),*args],budget,log,a.operation,report)
  if rc==0 and (a.operation=='author' and not blend.is_file() or result is not None and not result.is_file()):return 77
  return rc
if __name__=='__main__':sys.exit(main())
