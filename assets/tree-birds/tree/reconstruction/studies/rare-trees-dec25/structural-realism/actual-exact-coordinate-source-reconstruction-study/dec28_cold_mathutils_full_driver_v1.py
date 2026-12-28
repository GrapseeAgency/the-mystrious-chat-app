"""One distinct current-runtime full ORIGINAL RAW coordinate recipe, after
actual exact 18-axis compatibility. No native scene/master/render operations.
"""
from pathlib import Path
import sys,hashlib,json,importlib
D=Path(__file__).resolve().parent
P=D/'reconstruct_archived_prior_wood_key_coordinates_v1.py'
PIN='0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(sp,out,state,h):
 assert sp in ('jac','silk')and out.is_dir()and not any(out.iterdir())and not out.is_symlink()
 assert state.is_dir()and state==out.parent/(out.name+'-state')and not state.is_symlink()
 assert sha(P)==PIN
 sys.path.insert(0,str(D))
 from dec28_cold_mathutils_probe_driver_v1 import module_identity
 from preflight_dec28_system_mathutils_full_after_probe_v1 import actual_probe_gate
 old_runtime,old_full=actual_probe_gate(sp,h)
 import reconstruct_archived_prior_wood_key_coordinates_v1 as source
 assert Path(source.__file__).resolve()==P
 import mathutils,numpy
 multi=importlib.import_module('numpy._core._multiarray_umath')if int(numpy.__version__.split('.')[0])>=2 else importlib.import_module('numpy.core._multiarray_umath')
 current=dict(actual_system_blender_sha256=sha(Path('/usr/bin/blender')),historical_official_runtime_sha256='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4',actual_python=sys.version,actual_numpy_version=numpy.__version__,actual_mathutils_module=module_identity(mathutils),actual_numpy_module=module_identity(numpy),actual_numpy_array_extension=module_identity(multi),exact_original_source_sha256=PIN,species=sp,original_native_master_recovered=False)
 # Never infer compatibility from the binary filename/version alone.
 assert all(old_runtime[key]==val for key,val in current.items()),'held: embedded current runtime differs from actual probe'
 result=dict(current,scope='Distinct current installed mathutils full original raw coordinate reconstruction; historical master not recovered.',actual_current_probe_compatibility_sha256=h,actual_expected_raw_archive_sha256=old_full['raw_reconstruction_archive_local_sha256'])
 try:source.execute(D.parents[1],sp,'full',out)
 finally:
  f=state/'current-runtime-observation.json';assert not f.exists()
  f.write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];assert len(a)==4
 main(a[0],Path(a[1]).resolve(),Path(a[2]).resolve(),a[3])
