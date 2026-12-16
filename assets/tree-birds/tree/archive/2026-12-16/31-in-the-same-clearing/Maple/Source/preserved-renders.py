"""Use the identical inherited landscape or close lens before and after the opt-in portrait."""
import bpy,sys,runpy,hashlib
from pathlib import Path
P,M,R=map(Path,sys.argv[sys.argv.index('--')+1:]);H=Path(__file__).resolve().parent
expected=('558748645441a06b3c8c50cb5750050656d5b76f3ef290146d06c38f43ca7eec','73aa1ea3367459f4d8f8e1760c53c0b799ac7b00475172cbe8b2b0eb39abf6b8')
for i,(p,q) in enumerate(zip((P,M),('before','after'))):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==expected[i]
 if Path(bpy.data.filepath).resolve()!=p.resolve():
  bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
 for mode,out in (('outdoor','outdoor-'+q),('root-controls','root-'+q)):
  sys.argv=['proofs-lean','--',mode,str(R/out),'0','1']
  runpy.run_path(str(H/'proofs-lean.py'),run_name='__main__')
print('CLEARING FOUR NATIVE LEGACY CONTROLS RENDERED',flush=True)
