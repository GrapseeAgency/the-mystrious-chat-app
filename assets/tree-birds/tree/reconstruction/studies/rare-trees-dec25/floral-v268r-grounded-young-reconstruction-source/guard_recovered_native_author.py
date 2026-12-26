"""Root-coordinated only. Exact fresh recovery author, no old native input or
renderer. Reuses the immutable reviewed V2.3 supervisor and identical native
CPU/AS/RSS/host/file/network/wall restraints. No native run from this module
except an explicitly authorized root call. A failed run is preserved; no retry.
"""
import argparse,fcntl,hashlib,importlib.util,json,os,re,shutil
from pathlib import Path

D=Path(__file__).resolve().parent
ROOT=D.parent
OLD=ROOT/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
SOURCE_MANIFEST_SHA='ef7a8b6f2eef9e53d5d84ac3941c06fb38ac61fc49ec83ed4ea7fdbd5b62fc3e'
PERMIT='ROOT_GRANTED_FLORAL_V268R_FRESH_RECOVERY_AUTHOR_ONLY'
NAME={'rhododendron-arboreum':'Rhododendron-Arboreum-Grounded-Young-V268R.blend',
 'camellia-japonica':'Camellia-Japonica-Grounded-Young-V268R.blend'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,msg):
 if not x:raise RuntimeError(msg)
def path_pin(p,h):
 need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact immutable source SHA mismatch: '+str(p))

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--permit',required=True,choices=[PERMIT]);p.add_argument('--species',required=True,choices=sorted(NAME))
 for label in ('engine','audit','output','state'):
  p.add_argument('--'+label,required=True,type=Path)
 p.add_argument('--audit-sha256',required=True)
 a=p.parse_args()
 e=a.engine.resolve(strict=True);o=a.output.absolute();state=a.state.absolute()
 need(e.is_dir() and not o.exists() and not state.exists(),'new source output and state only')
 need(o.parent.is_dir() and state.parent.is_dir() and o!=state and o not in state.parents and state not in o.parents and e not in o.parents and e not in state.parents,'distinct existing parent directories only')
 path_pin(OLD,OLD_SHA);q=D/'prepared-source-hashes.json';path_pin(q,SOURCE_MANIFEST_SHA)
 doc=json.loads(q.read_text());pins=doc['prepared_source_sha256']
 def check():
  path_pin(OLD,OLD_SHA);path_pin(q,SOURCE_MANIFEST_SHA)
  for n,h in pins.items():path_pin(e/n,h)
  path_pin(a.audit,a.audit_sha256)
 check()
 audit=json.loads(a.audit.read_text())
 need(audit['actual_species']==a.species and audit['engine_sha256']==pins and audit['source_only'] and not audit['native_validated'],'species-specific pure source audit mismatch')
 need(audit['all_sampled_root_terminal_rings_below_source_lower_grade'] and not audit['sampled_new_distal_root_grade_hold'],'source root tip grade hold must be corrected first')
 need(audit['actual_reconstructed_integrated_welded_topology']['fallback_overlapping_collars']==0 and audit['actual_reconstructed_integrated_welded_topology']['connected_components']==1,'source geometry held')
 spec=importlib.util.spec_from_file_location('immutable_previous_native_supervisor',OLD)
 orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL['author']==240 and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'exact native supervisor/binary policy mismatch')
 # One shared nonblocking native lane, not another worker's process.
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(orig.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=400*1024**2,'original host or output floor')
  state.mkdir(mode=0o700)
  cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2',
   '--python-exit-code','17','--python',str(e/'author.py'),'--','--species',a.species,'--output',str(o)]
  try:
   receipt,proof=orig.run(cmd,'author',state)
  finally:check()
  target=o/NAME[a.species];rr=o/'native-source-receipt.json'
  need(set(p.name for p in o.iterdir())=={target.name,rr.name} and target.is_file() and rr.is_file(),'unexpected native author output')
  need(target.stat().st_size<orig.FILE and receipt['size_bytes']==target.stat().st_size and receipt['sha256']==sha(target) and json.loads(rr.read_text())==receipt,'actual native byte seal mismatch')
  need(receipt['source_sha256']==pins and receipt['connected_cambial_skin']==audit['actual_reconstructed_integrated_welded_topology'],'actual native author source or topology identity mismatch')
  record=dict(scope='New actual native author only if completed; independent reopen and ocular acceptance remain required',species=a.species,exact_fresh_native_sha256=sha(target),native_runtime_sha256=orig.NATIVE_SHA,
   original_guard_sha256=OLD_SHA,prepared_engine_source_sha256=pins,source_audit_sha256=a.audit_sha256,
   exact_native_author_receipt_sha256=sha(rr),guard_proof=proof)
  (state/'V268R-fresh-author-guard-receipt.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED_V268R_FRESH_NATIVE_AUTHOR '+json.dumps(record),flush=True)
if __name__=='__main__':main()
