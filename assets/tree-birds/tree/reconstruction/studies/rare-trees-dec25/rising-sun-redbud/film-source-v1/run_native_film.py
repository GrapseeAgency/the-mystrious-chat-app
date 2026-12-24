#!/usr/bin/env python3
"""One separately reviewed finite native film shard in the existing sole native lane."""
import argparse,fcntl,importlib.util,json,shutil,sys
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
sys.path.insert(0,str(p))
from film_common import *
SOURCE_MANIFEST='7f57f9c5dcce8a45618ec68748b737f8d3f0d3d8790179bfa5eede6a8f83744a'
GUARD_SHA='59445495e88dcaf4436d602744f4ff5d5bfe8f860e7e462d9cf008d2a0bd4f85'
TOKEN='ROOT_SEPARATELY_GRANTED_RARE_TREE_NATIVE_FILM_CHUNK'
def check_pins():
 m=p/'FILM-PINS.json';require(hash_file(m)==SOURCE_MANIFEST,'film source manifest changed')
 pins=json.loads(m.read_text());require(set(pins)=={'film_common.py','render_native_film.py','assemble_native_film.py'},'unexpected source closure')
 for name,h in pins.items():require(hash_file(p/name)==h,'film source mismatch: '+name)
 require(hash_file(root/'src/bounded_native_entry.py')==GUARD_SHA,'original native isolation wrapper changed')
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 a=argparse.ArgumentParser()
 a.add_argument('--blender',type=Path,required=True);a.add_argument('--start',type=int,required=True);a.add_argument('--count',type=int,required=True)
 a.add_argument('--inspect-receipt-sha256',required=True);a.add_argument('--permit',choices=[TOKEN],required=True)
 x=a.parse_args();slug=root.name;spec=SCENES[slug]
 require(1<=x.count<=4 and 0<=x.start<=x.start+x.count-1<N,'one to four exact film samples only; no routine retries')
 check_pins()
 b=root/'sanitized-v1'/(spec['stem']+'.portable.blend')
 proof=root/'sanitized-v1'/(spec['stem']+'.portable.inspect-stratified.v2.json')
 require(hash_file(b)==spec['sha256'] and b.stat().st_size==spec['bytes'],'exact existing public scene required')
 require(hash_file(proof)==x.inspect_receipt_sha256,'failed or missing native lifecycle/litter readback')
 pr=json.loads(proof.read_text());require(pr['kind']=='inspect-stratified-v2' and pr['sourceSHA256']==spec['sha256'] and pr['allWinterLeafTransformsUniquelyMatched'] is True
    and pr['renderedOrSaved'] is False,'verified exact scene-specific lifecycle proof required')
 guard=root/'src'/'bounded_native_entry.py'
 modspec=importlib.util.spec_from_file_location('prior_native_guard',guard)
 w=importlib.util.module_from_spec(modspec);modspec.loader.exec_module(w);w.pin_all()
 require(x.blender.is_absolute() and x.blender.name=='blender' and hash_file(x.blender)==w.STOCK,'exact signed stock required')
 out=root/'film-v1';out.mkdir(exist_ok=True);frameout=out/'frames';frameout.mkdir(exist_ok=True)
 require(not out.is_symlink() and not frameout.is_symlink(),'artifact folder cannot be a symlink')
 require(shutil.disk_usage(out).free>1024**3,'one GiB scratch reserve required')
 stem=f'chunk-{x.start:04}-{x.start+x.count-1:04}'
 log=out/(stem+'.log');receipt=out/(stem+'.json')
 w.OUTPUT=out
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check_pins();w.pin_all()
  require(hash_file(b)==spec['sha256'] and hash_file(proof)==x.inspect_receipt_sha256 and hash_file(x.blender)==w.STOCK,'input changed after lane acquisition')
  for q in (log,receipt):require(not q.exists() and not q.is_symlink(),'no rerun of prior slot without review')
  for i in range(x.start,x.start+x.count):
   for suffix in ('json','png'):
    q=frameout/f'native-{i:04}.{suffix}';require(not q.exists() and not q.is_symlink(),'prior sample preserved; do not rerender blindly')
  return w.run(['--exec',str(x.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(b),
   '-P',str(p/'render_native_film.py'),'--','--species',slug,'--start',str(x.start),'--count',str(x.count),'--output',str(frameout),
   '--report',str(receipt),'--execution','RARE_TREE_NATIVE_FILM_V1_EXACT_CHUNK'],80+65*x.count,log,'film-chunk-v1',receipt)
if __name__=='__main__':sys.exit(main())
