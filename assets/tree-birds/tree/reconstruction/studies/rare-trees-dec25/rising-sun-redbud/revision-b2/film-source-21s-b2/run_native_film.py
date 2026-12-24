#!/usr/bin/env python3
"""Exact one native B2 evidence frame or up to six accepted film samples; sole lane."""
import argparse,fcntl,importlib.util,json,shutil,sys
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
sys.path.insert(0,str(p));from film_common import *
MANIFEST='b95009e15d2b2b06b817ab135b2edbae0260a6221c785b618b39684f83085dfc'
GUARD='f06df8a76a1349ebd08426a8487ef4258906a99d6d0a299a722af594e5be2fe4'
EVIDENCE='ROOT_GRANTED_REDBUD_B2_FILM_EVIDENCE_F470'
FILM='ROOT_GRANTED_REDBUD_B2_FILM_CHUNK'
def pins():
 m=p/'FILM-PINS.json';require(hash_file(m)==MANIFEST,'exact film closure required')
 rows=json.loads(m.read_text());require(set(rows)=={'film_common.py','accept_film_evidence.py','render_native_film.py','assemble_native_film.py'},'bad film closure')
 for n,h in rows.items():require(hash_file(p/n)==h,'film source changed '+n)
 require(hash_file(root/'src/bounded_native_entry.py')==GUARD,'approved native isolation wrapper changed')
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 q=argparse.ArgumentParser()
 q.add_argument('operation',choices=('evidence','film'))
 q.add_argument('--blender',type=Path,required=True);q.add_argument('--start',type=int,required=True);q.add_argument('--count',type=int,required=True)
 q.add_argument('--acceptance-sha256');q.add_argument('--permit',choices=(EVIDENCE,FILM),required=True)
 a=q.parse_args();pins();b=check_inputs(root)
 require(1<=a.count<=6 and 0<=a.start<=a.start+a.count-1<N,'one to six actual samples only')
 if a.operation=='evidence':
  require(a.permit==EVIDENCE and a.start==EVIDENCE_INDEX and a.count==1 and a.acceptance_sha256 is None,'only f470 actual evidence granted')
  budget=150
 else:
  require(a.permit==FILM and a.acceptance_sha256 and EVIDENCE_INDEX not in range(a.start,a.start+a.count),'film requires actual image acceptance and excludes completed sample')
  check_acceptance(root,a.acceptance_sha256);budget=70+40*a.count
 sp=importlib.util.spec_from_file_location('old_exact_guard',root/'src/bounded_native_entry.py')
 w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w);w.pin_all()
 require(a.blender.is_absolute() and a.blender.name=='blender' and hash_file(a.blender)==w.STOCK,'exact signed native binary')
 out=root/'film-21s-b2';out.mkdir(exist_ok=True);d=out/'frames';d.mkdir(exist_ok=True)
 require(out.is_dir() and not out.is_symlink() and d.is_dir() and not d.is_symlink() and shutil.disk_usage(out).free>1024**3,'fresh output/disk guard')
 w.OUTPUT=out;stem=f'chunk-{a.start:04}-{a.start+a.count-1:04}'
 log=out/(stem+'.log');receipt=out/(stem+'.json')
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  pins();w.pin_all();require(check_inputs(root)==b and hash_file(a.blender)==w.STOCK,'input changed inside lane')
  if a.operation=='film':check_acceptance(root,a.acceptance_sha256)
  for f in (log,receipt):require(not f.exists() and not f.is_symlink(),'previous slot must not be overwritten')
  for i in range(a.start,a.start+a.count):
   for ext in ('png','json'):
    f=d/f'native-{i:04}.{ext}';require(not f.exists() and not f.is_symlink(),'previous actual sample preserved')
  extras=['--acceptance-sha256',a.acceptance_sha256] if a.acceptance_sha256 else []
  return w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(b),
    '-P',str(p/'render_native_film.py'),'--','--operation',a.operation,'--start',str(a.start),'--count',str(a.count),'--output',str(d),
    '--report',str(receipt),'--execution','REDBUD_B2_COMPACT_21S_NATIVE_CHUNK',*extras],budget,log,'film-chunk-redbud-b2',receipt)
if __name__=='__main__':sys.exit(main())
