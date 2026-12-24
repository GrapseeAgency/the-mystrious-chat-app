#!/usr/bin/env python3
"""One separately reviewed finite native film shard in the existing sole native lane."""
import argparse,fcntl,importlib.util,json,shutil,sys
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
sys.path.insert(0,str(p))
from film_common import *
SOURCE_MANIFEST='6f460220dfb35af3b194b54d319beda590240edda926e6fcdefa2f52ca2a3334'
GUARD_SHA='94f18b23725148c47ac1cb18255ee53909e49e0a52f891da5fb3c29688395a8a'
TOKEN='ROOT_SEPARATELY_GRANTED_CROWN_B_21S_NATIVE_FILM_CHUNK'
def check_pins():
 m=p/'FILM-PINS.json';require(hash_file(m)==SOURCE_MANIFEST,'film source manifest changed')
 pins=json.loads(m.read_text());require(set(pins)=={'film_common.py','accept_art.py','render_native_film.py','assemble_native_film.py'},'unexpected source closure')
 for name,h in pins.items():require(hash_file(p/name)==h,'film source mismatch: '+name)
 require(hash_file(root/'src/bounded_native_entry.py')==GUARD_SHA,'original native isolation wrapper changed')
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 a=argparse.ArgumentParser()
 a.add_argument('--blender',type=Path,required=True);a.add_argument('--start',type=int,required=True);a.add_argument('--count',type=int,required=True)
 a.add_argument('--acceptance-sha256',required=True);a.add_argument('--permit',choices=[TOKEN],required=True)
 x=a.parse_args();slug=root.parent.name
 require(1<=x.count<=4 and 0<=x.start<=x.start+x.count-1<N,'one to four exact film samples only; no routine retries')
 check_pins()
 accepted,b=checked_acceptance(root,x.acceptance_sha256)
 guard=root/'src'/'bounded_native_entry.py'
 modspec=importlib.util.spec_from_file_location('prior_native_guard',guard)
 w=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(w);w.pin_all()
 require(x.blender.is_absolute() and x.blender.name=='blender' and hash_file(x.blender)==w.STOCK,'exact signed stock required')
 out=root/'film-21s-v2';out.mkdir(exist_ok=True);frameout=out/'frames';frameout.mkdir(exist_ok=True)
 require(not out.is_symlink() and not frameout.is_symlink(),'artifact folder cannot be a symlink')
 require(shutil.disk_usage(out).free>1024**3,'one GiB scratch reserve required')
 stem=f'chunk-{x.start:04}-{x.start+x.count-1:04}'
 log=out/(stem+'.log');receipt=out/(stem+'.json')
 w.OUTPUT=out
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check_pins();w.pin_all()
  accepted2,b2=checked_acceptance(root,x.acceptance_sha256)
  require(accepted2==accepted and b2==b and hash_file(x.blender)==w.STOCK,'input changed after lane acquisition')
  for q in (log,receipt):require(not q.exists() and not q.is_symlink(),'no rerun of prior slot without review')
  for i in range(x.start,x.start+x.count):
   for suffix in ('json','png'):
    q=frameout/f'native-{i:04}.{suffix}';require(not q.exists() and not q.is_symlink(),'prior sample preserved; do not rerender blindly')
  return w.run(['--exec',str(x.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(b),
   '-P',str(p/'render_native_film.py'),'--','--species',slug,'--start',str(x.start),'--count',str(x.count),'--output',str(frameout),
   '--report',str(receipt),'--acceptance-sha256',x.acceptance_sha256,'--execution','RARE_TREE_CROWN_B_21S_NATIVE_CHUNK'],80+65*x.count,log,'film-chunk-crown-b-21s',receipt)
if __name__=='__main__':sys.exit(main())
