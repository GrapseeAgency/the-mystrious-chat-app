"""Read-only static gate parity and exact original full receipts custody.
No probe, numeric archive generation or native scene execution.
"""
from pathlib import Path
import ast,json,hashlib,sys
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def calls(t,name):return [ast.dump(x,include_attributes=False)for x in ast.walk(t)if isinstance(x,ast.Call)and ast.unparse(x.func)==name]
def deny(t):
 for n in ast.walk(t):
  if isinstance(n,ast.For)and isinstance(n.iter,ast.Tuple)and all(isinstance(x,ast.Constant) and isinstance(x.value,str)for x in n.iter.elts):
   z=ast.literal_eval(n.iter)
   if 'socket' in z:return z
 raise AssertionError('missing historical deny list')
def main(out):
 assert not out.exists()
 old=ROOT/'no_network_official_blender_432_exec.py';A=ast.parse(old.read_bytes())
 assert sha(old)=='63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd'
 checks={}
 for name in ('no_network_dec28_system_mathutils_full_exec_v1.py','no_network_dec28_pure_numeric_archive_chain_exec_v1.py'):
  p=D/name;T=ast.parse(p.read_bytes());assert deny(A)==deny(T)
  for k in ('resource.setrlimit','os.closerange','libc.prctl','sec.seccomp_init','sec.seccomp_rule_add','sec.seccomp_load','sec.seccomp_release'):
   assert calls(A,k)==calls(T,k) and calls(A,k),k
  checks[name]=True
 oldsh=D/'run_stock_mathutils_coordinate_full_guarded_v1.sh'
 assert sha(oldsh)=='44de5c236036612baddb44980cb025c9af33bc497d7bf7cc2d5f7ac4bee63454'
 for name in ('run_stock_mathutils_coordinate_full_guarded_v1.sh','run_dec28_system_mathutils_full_after_probe_guarded_v1.sh','run_dec28_pure_numeric_archive_chain_guarded_v1.sh'):
  s=(D/name).read_text();assert 'timeout --kill-after=6s 150s' in s and 'flock -n -x 9' in s and 'umask 077' in s
 roster=['preflight_dec28_system_mathutils_full_after_probe_v1.py','dec28_cold_mathutils_full_driver_v1.py','no_network_dec28_system_mathutils_full_exec_v1.py','verify_dec28_system_mathutils_full_compatibility_v1.py','run_dec28_system_mathutils_full_after_probe_guarded_v1.sh','verify_dec28_numeric_archive_chain_v1.py','no_network_dec28_pure_numeric_archive_chain_exec_v1.py','run_dec28_pure_numeric_archive_chain_guarded_v1.sh']
 rows=[]
 for f in roster:
  p=D/f
  if p.suffix=='.py':ast.parse(p.read_bytes())
  rows.append(dict(path=f,sha256=sha(p),bytes=p.stat().st_size))
 prior=[]
 for sp,pin,rsha,size in [('jac','75b5f9574f55d7fa5f57ffbe764ba177f526c109db635d3620b9c76441b6298e','3a90241427b189fde12f43c9c9b321691753b0c858cbb6ee2772ac549108ab0f',25881062),('silk','efcaf7792ead96e8f89d174111d38aa34e2e4ee97f78b06827e914ea62aa3f25','f3e25d88fd66e76d753cca04336eff43d95bcac31f1ca0cfdda62ac93cd531f5',19016638)]:
  p=D/f'actual-stock-mathutils-recipe-coordinate-full-{sp}-v1'/'coordinate-reconstruction-receipt.json'
  assert sha(p)==pin
  j=json.loads(p.read_bytes());assert j['raw_reconstruction_archive_local_sha256']==rsha and j['raw_reconstruction_archive_local_bytes']==size
  prior.append(dict(species=sp,path=str(p.relative_to(D)),sha256=pin,actual_historical_raw_archive_sha=rsha,bytes_expected=size,current_raw_archive_not_yet_reconstructed=True))
 result=dict(scope='Distinct full raw and pure numeric correction/owner guard static source parity. Original historical source and guard untouched. Full stages held on actual current exact probe/full/corrected predecessor receipts.',same_exact_network_resource_call_AST=checks,same_wall_cap_s=150,original_internal_correction_cap_s=125,actual_current_numeric_archive_runtime_pinned=True,old_full_historical_receipt_inputs=prior,ordinary_new_files=rows,actual_native_job_run=False,actual_numeric_full_run=False)
 out.write_text(json.dumps(result,indent=2)+'\n');print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
