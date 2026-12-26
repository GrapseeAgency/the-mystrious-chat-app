#!/usr/bin/env python3
"""Root-only independently reopened distinct original Rhodo V24731
stock scope (NOT retry of old all-in-one execution). Uses byte-identical
old bounded supervisor and isolation, all old source pins; no limit
変更, no save/render/author, fresh scope paths, no retry.
"""
import argparse,hashlib,json,sys,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
NEW={'exact_stock_scope_plan.py':'448c30ad38ce7f689ad0d257ac901c626181c395e98fd22bed335f34d48f8d38','native_exact_stock_scope.py':'7864f58891baf0afd90fca3a5458fa3528568e7c86c97903ec94937465789c28','transparent-exact-stock-scope-coverage.json':'a1769ff7c81e3142dfd474bac66ec5a1e08d86e6315374589d2fa7862c39bae4'}
OLD=ROOT/'floral-v24731-local-preserve-reopen-prep';OLD_G='fe02d4ae73bdf7fd5f0d8a082554e8a873598f3b369780112c570b12a1b52ad5'
O='b6dacba9a25cd56945a115bc4a823c04d455dea227c7a829451328d37663ded1';A='dd7b15dfc88ca0ca9bfa3af40bbddb713fef9ef4068ec2c2dc2e41755d18f891';G='089e4c7801fbba6aae3c9ad82f2c57262679c2945f200ce9b834bf5b773b8b73';C='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';M='0da66c924be880f24d615cbce824a076b030fbc72ce644d19705cd4ff4426883'
SPEC='rhododendron-arboreum';R=ROOT/SPEC;STEM='native-v24731-living-cambium-owner-clean';FAILED_LOG=R/(STEM+'-reopen-state')/'native-bounded-private.log';FAILED_LOG_SHA='57715c258e9c76cdecd5c88997cc7fdf1b3b86fae97bfe7b8cefdffafc4257ee';N='Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend'
def pins():
 for n,h in NEW.items():need((D/n).is_file()and not(D/n).is_symlink()and sha(D/n)==h,'new exact immutable source pin differs: '+n)
 for n,h in {'guard_v24731_exact_local_reopen.py':OLD_G,'v24731_actual_custody.py':'a2c9524de7e60203781f6f2943dc08f0bc701c63d15714f662fedfcc74af9c34','verify_actual_v24731_complete_readback.py':'262589fdf135104aa31fd132c388d103326dd59df424f658067653421a23bb01'}.items():need((OLD/n).is_file()and not (OLD/n).is_symlink()and sha(OLD/n)==h,'prior exact old supervisor/custody/source pin differs')
 need(sha(FAILED_LOG)==FAILED_LOG_SHA and FAILED_LOG.stat().st_size==136,'previous exact stopped stock proof changed')
 # Old original timed-out output must remain empty. No retry or source mutation.
 need(not any((R/(STEM+'-reopen')).iterdir()),'prior stopped all-in-one no-success proof differs')
pins();sys.path.insert(0,str(OLD));import guard_v24731_exact_local_reopen as old
from v24731_actual_custody import actual_author,actual_neutral,independent_stream_compare
sys.path.insert(0,str(D));from exact_stock_scope_plan import coverage_plan,SCOPES,EXTRA,dig
def custody():
 orig,meta=actual_neutral(SPEC,O,A,G,R/STEM/N,C,M);return independent_stream_compare(SPEC,orig,R/STEM/N,meta)
def exact_paths(scope):return R/(STEM+'-scope-'+scope),R/(STEM+'-scope-'+scope+'-state')
def prepare():
 pins();old.pins(OLD);plan=coverage_plan();need(dig(json.loads((D/'transparent-exact-stock-scope-coverage.json').read_text()))==dig(plan),'scope coverage differs');need(old.WALL['reopen']==150 and old.AS==6*1024**3 and old.RSS==2800*1024 and old.FILE==96*1024**2 and old.FLOOR==4608*1024,'old exact guards unexpectedly differ');need(old.host()>=6*1024**2 and shutil.disk_usage(R).free>=400*1024**2,'old host/output floor');return plan
def guard_proof(proof):
 w=proof['guard'];need(proof['rc']==0 and 0<proof['seconds']<150 and proof['peak_rss_kib']<2800*1024 and proof['min_host_kib']>=4608*1024 and len(w['cpus'])==len(set(w['cpus']))==2 and w['as_bytes']==old.AS and w['file_bytes']==old.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual exact old bounded supervisor scope proof differs')
def validate_partial(receipt,scope,row):
 need(receipt['species']==SPEC and receipt['source_sha256']==C and receipt['scope']==scope and receipt['partial_only']is True and receipt['actual_original_exact_ast_scope_proof_sha256']==dig(row)and receipt['actual_source_unchanged']is True and set(receipt['actual_original_scope_fields'])==set(row['exact_original_receipt_fields'])|set(row['extra_wrapper_receipt_fields']),'actual exact independent stock scope receipt fields/source differ')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',required=True,choices=['ROOT_COORDINATED_RHODO_V24731_DISTINCT_STOCK_SCOPE_ONLY']);p.add_argument('--scope',required=True,choices=sorted(SCOPES));a=p.parse_args()
 plan=prepare();q=a.scope;row=next(x for x in plan['scope_rows']if x['scope']==q);out,state=exact_paths(q);need(out.parent==state.parent==R and not out.exists()and not state.exists() and not out.is_symlink()and not state.is_symlink(),'fresh exact distinct stock scope paths; no retry')
 before=custody();state.mkdir(mode=0o700);out.mkdir(mode=0o700)
 cmd=[str(old.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(D/'native_exact_stock_scope.py'),'--','--input',str(R/STEM/N),'--sha256',C,'--scope',q]
 try:receipt,proof=old.run(cmd,'reopen',state)
 finally:pins();old.pins(OLD);after=custody()
 need(before==after and sha(R/STEM/N)==C and not any(out.iterdir()),'same untouched actual neutral custody after scoped native readback differs')
 guard_proof(proof);validate_partial(receipt,q,row)
 rp=out/'native-reopen-scope.json';rp.write_text(json.dumps(receipt,indent=2)+'\n')
 g=dict(species=SPEC,scope=q,scope_partial_only=True,actual_exact_native_scope_receipt_sha256=sha(rp),actual_exact_native_scope_receipt_bytes=rp.stat().st_size,actual_source_scope_plan_sha256=dig(row),original_guard_sha256=OLD_G,actual_exact_old_source_pins_sha256=dig(old.PINS),new_source_pins=NEW,actual_original_master_sha256=O,actual_original_author_receipt_sha256=A,actual_original_author_guard_receipt_sha256=G,actual_neutral_master_sha256=C,actual_neutral_metadata_receipt_sha256=M,actual_local_original_vs_neutral_independent_decoded_byte_identity=after,guard_proof=proof,actual_native_binary_sha256=old.NATIVE_SHA,prior_stopped_all_in_one_log_sha256=FAILED_LOG_SHA,local_only=True,remote_readback_verified=False)
 gp=out/'guard-receipt.json';gp.write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_DISTINCT_RHODO_STOCK_PARTIAL_SCOPE '+json.dumps(dict(scope=q,native_receipt_sha256=sha(rp),guard_receipt_sha256=sha(gp),native_scope_only=True)),flush=True)
if __name__=='__main__':main()
