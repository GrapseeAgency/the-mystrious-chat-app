"""Root-coordinated native author OR independent reopen, one bounded lane.
Exact V268R3 fresh recovery after actual coupled support and raw ring
mount source proofs. Reuse the same verified original V2.3 native
supervisor, no cap change or external network. No automatic retry."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
OLD=ROOT/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
MANIFEST_SHA='bb028c868f6f17fb2270277c25543248bfb1b5e8ce7d2760deafb838d7f8f1b2'
REPAIR=D/'actual-r3a-native-bark-owner-diagnosis-source-proof.json'
REPAIR_SHA='effa880be036e1fd597db15aa271be5c3882a71916e2039c09c235a5538a6a2f'
VERIFY_SHA='366f5c896aa0a9cfd5b52bd3838e61916f54e0489fbf33ffcdf335865964400b'
NAME={'rhododendron-arboreum':'Rhododendron-Arboreum-Grounded-Young-V268R3a.blend','camellia-japonica':'Camellia-Japonica-Grounded-Young-V268R3a.blend'}
BASE_ROOT={'rhododendron-arboreum':'49d59964bd23d5785d78fd7e24f767b03d946a93d34d16a80f6554d963819505','camellia-japonica':'2544e4bb5c129871478f99baed5d642f1c2ac232ab804a48b6e5afbfd743c056'}
PARENT_SUPPORT={'rhododendron-arboreum':'5bb7b63fcac9a3ac2a36e3675a0329d22d74d945b0223e83d78b1f313dbf931b','camellia-japonica':'fd997144f5356b21aa908e84c3550460576bc01e67861a8c797dbe4c673ca565'}
PERMIT={'author':'ROOT_GRANTED_FLORAL_V268R3A_EXACT_FRESH_AUTHOR_ONLY','reopen':'ROOT_GRANTED_FLORAL_V268R3A_EXACT_READONLY_REOPEN_ONLY'}

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'immutable source SHA differs: '+str(p))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mode',required=True,choices=sorted(PERMIT));p.add_argument('--permit',required=True);p.add_argument('--species',required=True,choices=sorted(NAME))
 for k in ('engine','output','state','mount-audit'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--mount-audit-sha256',required=True);p.add_argument('--input',type=Path);p.add_argument('--sha256');p.add_argument('--author-receipt-sha256')
 a=p.parse_args()
 need(a.permit==PERMIT[a.mode],'explicit root authorized single scope only')
 species=a.species;prefix=species.split('-')[0]
 e=a.engine.resolve(strict=True);o=a.output.absolute();state=a.state.absolute()
 need(e.is_dir() and not o.exists() and not state.exists(),'distinct new source output and state only')
 need(o.parent.is_dir() and state.parent.is_dir() and o!=state and o not in state.parents and state not in o.parents and e not in o.parents and e not in state.parents,'new disjoint existing parent paths')
 manifest=D/'prepared-source-hashes.json';pin(manifest,MANIFEST_SHA);doc=json.loads(manifest.read_text());pins=doc['prepared_source_sha256']
 root=ROOT/'floral-v268r-grounded-young-reconstruction-source'/f'actual-{prefix}-v268r-pure-geometry-audit.json'
 support=ROOT/'floral-v268r1-coupled-young-support-source'/f'actual-{prefix}-v268r1-support-audit.json'
 def check():
  pin(OLD,OLD_SHA);pin(manifest,MANIFEST_SHA);pin(REPAIR,REPAIR_SHA);pin(D/'verify_recovered_native.py',VERIFY_SHA);pin(root,BASE_ROOT[species]);pin(support,PARENT_SUPPORT[species]);pin(a.mount_audit,a.mount_audit_sha256)
  for n,h in pins.items():pin(e/n,h)
 check()
 ro=json.loads(root.read_text());su=json.loads(support.read_text());mo=json.loads(a.mount_audit.read_text());fix=json.loads(REPAIR.read_text())
 need(fix['new_prepared_source_sha256']==pins and fix['actual_previous_output_empty'] and fix['actual_author_only_identity_names_changed'] and len(fix['actual_exact_unchanged_11_ordinary_geometry_clock_source_files'])==11 and not fix['rerun_native'],'actual source owner diagnostic binding missing')
 need(ro['actual_species']==species and ro['all_sampled_root_terminal_rings_below_source_lower_grade'],'pure root grade hold')
 need(su['species']==species and su['actual_source_relative_active_face_normal_hold']==0 and su['all_original_and_adult_sampled_source_vertices_exact'] and su['actual_graph_and_organ_clock_source_identity'] and all(x['new_peak_ratio']<=.46000000001 for x in su['actual_young_lateral_support_ratio']),'physical cambial support hold')
 need(mo['species']==species and mo['prepared_engine_source_sha256']==fix['old_native_source_sha256'] and mo['previous_support_audit_sha256']==PARENT_SUPPORT[species] and not mo['source_ring_center_hold'] and mo['all_mature_source_mounts_zero'] and mo['source_mount_count']==24 and mo['source_mount_recovery_new_count']==12,'actual source ring leaf mount hold')
 spec=importlib.util.spec_from_file_location('immutable_older_native_supervisor',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150} and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'exact original reviewed native supervisor policy mismatch')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(orig.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=400*1024**2,'original host or output floor')
  state.mkdir(mode=0o700)
  cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  if a.mode=='author':
   need(a.input is None and not a.sha256 and not a.author_receipt_sha256,'fresh author does not open prior native')
   cmd+=['--python',str(e/'author.py'),'--','--species',species,'--output',str(o)]
  else:
   need(a.input and a.sha256 and a.author_receipt_sha256,'exact actual native author binding required')
   native=a.input.resolve(strict=True);pin(native,a.sha256);need(native.name==NAME[species],'old or wrong native candidate')
   receipt_path=native.parent/'native-source-receipt.json';pin(receipt_path,a.author_receipt_sha256)
   rd=json.loads(receipt_path.read_text());need(rd['sha256']==a.sha256 and rd['source_sha256']==pins,'actual exact author proof mismatch')
   cmd+=['--python',str(D/'verify_recovered_native.py'),'--','--species',species,'--engine',str(e),'--input',str(native),'--sha256',a.sha256]
  try:receipt,proof=orig.run(cmd,a.mode,state)
  finally:check()
  if a.mode=='author':
   native=o/NAME[species];rr=o/'native-source-receipt.json'
   need(set(x.name for x in o.iterdir())=={native.name,rr.name} and native.stat().st_size<orig.FILE and receipt['size_bytes']==native.stat().st_size and receipt['sha256']==sha(native) and json.loads(rr.read_text())==receipt,'actual native fresh author output mismatch')
   need(receipt['source_sha256']==pins and receipt['connected_cambial_skin']==su['actual_topology_closed'],'actual native source or topology differs')
   actual_receipt=sha(rr)
  else:
   pin(native,a.sha256);pin(receipt_path,a.author_receipt_sha256)
   need(receipt['sha256']==a.sha256 and receipt['source_sha256']==pins,'actual independent reopen receipt differs')
   o.mkdir(mode=0o700);rr=o/'native-reopen-receipt.json';rr.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');actual_receipt=sha(rr)
  record=dict(scope='Actual native '+a.mode+' only if completed; no optical approval',species=species,mode=a.mode,native_sha256=sha(native),actual_native_receipt_sha256=actual_receipt,runtime_sha256=orig.NATIVE_SHA,original_guard_sha256=OLD_SHA,
   actual_bark_owner_fix_source_proof_sha256=REPAIR_SHA,source_mount_audit_sha256=a.mount_audit_sha256,source_parent_support_sha256=PARENT_SUPPORT[species],source_root_audit_sha256=BASE_ROOT[species],prepared_source_sha256=pins,guard_proof=proof)
  (state/'V268R3a-native-guard-receipt.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED_V268R3A_GUARDED_NATIVE '+json.dumps(record),flush=True)
if __name__=='__main__':main()
