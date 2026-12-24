#!/usr/bin/env python3
"""One exact, separately coordinated sanitized candidate reopen or one beauty."""
import argparse,fcntl,hashlib,importlib.util,sys
from pathlib import Path
base=Path(__file__).resolve().parents[1];slug=base.name
guard=base/'src'/'bounded_native_entry.py'
probe=Path(__file__).resolve().parent/'probe_public_derivative.py'
GUARD_SHA='59445495e88dcaf4436d602744f4ff5d5bfe8f860e7e462d9cf008d2a0bd4f85'
PROBE_SHA='1db0ecabe8326267ef7aba4dd277941102c8b396daa4bfaf5ceecea52998e8a2'
PUBLISHED={
 'rising-sun-redbud':('Rising-Sun-Redbud-Living-Tree-v1','abe78ee5e3f1f5f98d3ea796870fc1d2432b53da09ba0e44dc63834b9a102112',25397508,347),
 'copper-beech':('Copper-Beech-Living-Tree-v1','28acab06e1ef3eed8d6f514253b6ceb9e04453fcceb1d168f41c999a3e20192d',32508947,365)}
PERMIT='ROOT_GRANTED_RARE_TREE_SANITIZED_NATIVE_PROBE'
def require(x,reason):
 if not x:raise SystemExit('HELD: '+reason)
def sha(path):
 require(path.is_file() and not path.is_symlink(),'exact regular file required')
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check_src():
 require(sha(guard)==GUARD_SHA and sha(probe)==PROBE_SHA,'public probe script pin changed')
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser()
 p.add_argument('operation',choices=('inspect','beauty'));p.add_argument('--blender',type=Path,required=True);p.add_argument('--permit',choices=(PERMIT,),required=True)
 p.add_argument('--frame',type=int);p.add_argument('--shot',choices=('whole','anatomy'));a=p.parse_args()
 require(slug in PUBLISHED,'unexpected species')
 name,bsha,bsize,spring=PUBLISHED[slug]
 out=base/'sanitized-v1';dst=out/(name+'.portable.blend')
 require(out.is_dir() and not out.is_symlink(),'fresh dedicated derivative directory required')
 require(sha(dst)==bsha and dst.stat().st_size==bsize,'exact sanitized file required')
 check_src()
 spec=importlib.util.spec_from_file_location('exact_exec_policy',guard);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 w.pin_all()
 w.OUTPUT=out
 require(a.blender.is_absolute() and a.blender.name=='blender' and sha(a.blender)==w.STOCK,'stock pinned official Blender required')
 stem=name+'.portable.'+a.operation
 extras=[];output=None
 if a.operation=='beauty':
  require(a.frame in (3,132,282,spring,470,582,651) and a.shot is not None and (a.shot!='anatomy' or a.frame==spring),'one exact optical proof only')
  stem+=f'.f{a.frame:04}.{a.shot}'
  output=out/(stem+'.png');require(not output.exists() and not output.is_symlink(),'fresh proof PNG required')
  extras=['--out',str(output),'--frame',str(a.frame),'--shot',a.shot]
 else:require(a.frame is None and a.shot is None,'reopen only has no shot/render')
 log=out/(stem+'.log');receipt=out/(stem+'.json')
 for file in (log,receipt):
  require(not file.exists() and not file.is_symlink(),'additive fresh receipt and log only')
 with open('/tmp/anuxeve-native.lock','a+') as l:
  try:fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: native lane occupied')
  check_src();w.pin_all()
  require(sha(dst)==bsha and sha(a.blender)==w.STOCK,'native binary or derivative changed inside lane')
  rc=w.run(['--exec',str(a.blender),'--background','--disable-autoexec','-t','2','--python-exit-code','19',str(dst),
    '-P',str(probe),'--',a.operation,'--species',slug,'--sha256',bsha,'--report',str(receipt),
    '--execution','BOUNDED_RARE_TREE_PUBLIC_DERIVATIVE_READBACK',*extras],
    170 if a.operation=='inspect' else 150,log,a.operation+'-sanitized',receipt)
  if rc==0:require(sha(dst)==bsha and (not output or output.is_file()),'sealed scene or actual proof output mismatch')
  return rc
if __name__=='__main__':sys.exit(main())
