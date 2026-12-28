"""Current installed mathutils: exact historical pure-source probe only.
The original recipe module executes unchanged; this driver records interpreter
identity and never opens, mutates, renders, or saves a native scene.
"""
from pathlib import Path
import sys,hashlib,json,importlib
D=Path(__file__).resolve().parent
P=D/'reconstruct_archived_prior_wood_key_coordinates_v1.py'
PIN='0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def module_identity(m):
 f=getattr(m,'__file__',None)
 p=Path(f).resolve() if f else None
 return dict(name=m.__name__,file=str(p)if p else None,sha256=sha(p)if p and p.is_file()else None)
def main(sp,out,state):
 assert sp in ('jac','silk')and out.is_dir() and not any(out.iterdir())
 assert state.is_dir()and state==out.parent/(out.name+'-state')
 assert sha(P)==PIN
 assert Path('/usr/bin/blender').is_file()
 sys.path.insert(0,str(D))
 import reconstruct_archived_prior_wood_key_coordinates_v1 as source
 assert Path(source.__file__).resolve()==P
 import mathutils,numpy
 multi=importlib.import_module('numpy._core._multiarray_umath')if int(numpy.__version__.split('.')[0])>=2 else importlib.import_module('numpy.core._multiarray_umath')
 result=dict(scope='Distinct current installed Blender pure-source mathutils probe; no native scene output.',actual_system_blender_sha256=sha(Path('/usr/bin/blender')),historical_official_runtime_sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4',actual_python=sys.version,actual_numpy_version=numpy.__version__,actual_mathutils_module=module_identity(mathutils),actual_numpy_module=module_identity(numpy),actual_numpy_array_extension=module_identity(multi),exact_original_source_sha256=PIN,species=sp,original_native_master_recovered=False)
 try:
  source.execute(D.parents[1],sp,'probe',out)
 finally:
  f=state/'current-runtime-observation.json';assert not f.exists()
  f.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];assert len(a)==3
 main(a[0],Path(a[1]).resolve(),Path(a[2]).resolve())
