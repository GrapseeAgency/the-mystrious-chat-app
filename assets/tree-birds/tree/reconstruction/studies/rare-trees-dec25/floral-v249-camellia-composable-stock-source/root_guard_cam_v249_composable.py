"""Root-only exact independently reopened original Cam V249 stock scope.
Original two failed stock attempts preserved; new actual source scopes
under original byte-identical native supervisor 150s/2CPU/6GiB/etc.
No source/guard weakening, no full verification claim per partial.
"""
import argparse,json,sys,hashlib,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-v249-camellia-local-preserve-reopen-prep';FIX=ROOT/'floral-v249-camellia-stock-importfix-source';DIA=ROOT/'floral-v24731-rhododendron-composable-stock-dialect-source'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(OLD/'guard_v249_camellia_exact_local_reopen.py')=='2fde9b97407d05dce4b084dbcb5db2877e5168897b1e90d5762e040421459493'and sha(FIX/'guard_v249_exact_importfix_reopen.py')=='ff279b90fbc21dbe2c372b384022641f091d40106b17f1d6e42c44d677b32294'and sha(DIA/'exact_native_dialect_scope_binding.py')=='eed376c53058b181836c93da33b512d37d75026c6643e0593af808bc565eafe9','exact previous source supervisors/original coverage changed')
sys.path.insert(0,str(OLD));import guard_v249_camellia_exact_local_reopen as old
sys.path.insert(0,str(FIX));import guard_v249_exact_importfix_reopen as fix
sys.path.insert(0,str(DIA));from exact_native_dialect_scope_binding import dialect_plans,SCOPES,EXTRA,EXPECTED,dig
sys.path.insert(0,str(D));from coverage_cam_v249_composition import plan_coverage
NEW={'native_cam_original_stock_scope.py':'ff042d1c168142598b6be114817a4fdda93f4617b0471f687a0f586ec82c52a5','native_cam_new_three_leaves_and_inventory_scope.py':'5b3ac21b26bcb5bb7e9b7d9b5ad58b2e74744d526944ccce50369a6bc78c15f5','coverage_cam_v249_composition.py':'212b2f5576a729d898ea0052f4466c4289c79db4310666470ce52e71d5412e8b','v249-exact-original-outer-guard-coverage.json':'6e3de13539764ff65b2799255b012b1e5052096123ed6410160720e3ddec5f9a'}
# Originals exact guarded author and UI-neutral derivative observed.
SPEC=old.SPECIES;R=ROOT/SPEC;STEM=old.NEW_STEM;N=old.NEW_NAME
O='76bd6833d55aefa8e8174300a76cce7a5263fad167f7145b8884fa3c65916150';A='86f7dfa1a61a330166be7f5ee72b91cda545f861cf8fddacd99915e36966c190';G='8d291f27712dbfbf9f8bd46744cc3bc18ceba32d85f1d04851152b2881577370';C='93e4081c21b1e8341c67cb816466e0566e413686cd0eaf9213d1bd96abfe693d';M='125dc9911e9c770fcdcb0b10aac46b738ab570d874c9f92fc664062265ef739a'
SRC=R/(STEM+'-clean')/N;FAILED=R/(STEM+'-clean-reopen-importfix-state')/'native-bounded-private.log';FSHA='c472aa3c330c551fd80e1a1f508f1173469b1d64643dd752136bab12c4abd529';ALL=[*SCOPES,'06-new-three-and-original-inventory']
def pins():
 fix.pins()
 for n,h in NEW.items():need((D/n).is_file()and not(D/n).is_symlink()and sha(D/n)==h,'new exact composed Cam source pin changed: '+n)
 need(sha(FAILED)==FSHA and FAILED.stat().st_size==189,'previous actual timed-out corrected import stock evidence changed')
 prior=R/(STEM+'-clean-reopen-importfix');need(not prior.exists()or not any(prior.iterdir()),'previous stopped stock must not have accepted output')
 h,n=dialect_plans();p=plan_coverage();need(dig(json.loads((D/'v249-exact-original-outer-guard-coverage.json').read_text()))==dig(p),'original V249 whole physical/guard source coverage changed');return h,n,p
def custody():
 orig,meta=old.actual_neutral(O,A,G,SRC,C,M);before=old.independent_stream_compare(SPEC,orig,SRC,meta);return orig,meta,before
def scope_paths(q):return R/(STEM+'-clean-scope-'+q),R/(STEM+'-clean-scope-'+q+'-state')
def exact_guard_proof(p,m):
 w=p['guard'];need(p['rc']==0 and 0<p['seconds']<150 and p['peak_rss_kib']<2800*1024 and p['min_host_kib']>=4608*1024 and len(w['cpus'])==len(set(w['cpus']))==2 and w['as_bytes']==6*1024**3 and w['file_bytes']==96*1024**2 and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual old native scope resource/network proof invalid')
def scope_receipt(rec,q,h,n,p):
 need(rec['species']==SPEC and rec['source_sha256']==C and rec['scope']==q and rec['partial_only']is True and rec['actual_source_unchanged']is True,'actual original exact current native scope identity differs')
 if q in SCOPES:
  a=next(x for x in h['scope_rows']if x['scope']==q);b=next(x for x in n['scope_rows']if x['scope']==q);need(rec['actual_original_exact_ast_scope_proof_sha256']==dig(b)==EXPECTED[q] and set(rec['actual_original_scope_fields'])==set(a['exact_original_receipt_fields'])|set(a['extra_wrapper_receipt_fields']),'actual original old physical scoped receipt field/AST digest differs');return dict(source_host_scope_row_digest=dig(a),same_bundled_native_scope_row_digest=dig(b))
 need(rec['actual_new_scope_original_source_sha256']==p['original_outer_verifier_sha256']and rec['actual_new_scope_original_source_statement_indices']==p['original_outer_native_specific_statement_indices']and set(rec['actual_new_scope_original_source_fields'])==set(p['original_new_specific_exact_receipt_fields']),'actual exact V249 newly attached physical leaves/inventory original source scope differs');return dict(source_exact_original_V249_new_scope_plan_digest=dig(p),source_old_tree_comparison_deferred_to_actual_prior_scopes=True)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=['ROOT_COORDINATED_CAM_V249_DISTINCT_STOCK_SCOPE_ONLY'],required=True);p.add_argument('--scope',choices=ALL,required=True);a=p.parse_args();h,n,cov=pins();m=old.supervisor();need(m.host()>=6*1024**2 and shutil.disk_usage(R).free>=400*1024**2,'unchanged exact previous host/output floor');q=a.scope;out,state=scope_paths(q);need(not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh unattempted distinct scope only')
 orig,meta,before=custody();state.mkdir(mode=0o700);out.mkdir(mode=0o700)
 cmd=[str(m.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python']
 if q in SCOPES:cmd.extend([str(D/'native_cam_original_stock_scope.py'),'--','--input',str(SRC),'--sha256',C,'--scope',q])
 else:cmd.extend([str(D/'native_cam_new_three_leaves_and_inventory_scope.py'),'--','--species',SPEC,'--input',str(SRC),'--sha256',C,'--author-receipt-sha256',A])
 try:rec,proof=m.run(cmd,'reopen',state)
 finally:pins();m.pins(Path(m.__file__).resolve().parent)
 exact_guard_proof(proof,m);print('ACTUAL_OLD_NATIVE_EXACT_CAM_SCOPE_SUPERVISOR_PROOF '+json.dumps(dict(scope=q,guard_proof=proof),separators=(',',':')),flush=True)
 orig1,meta1,after=custody();need(before==after and meta==meta1 and orig==orig1 and not any(out.iterdir()),'actual distinct stock native input changed')
 bound=scope_receipt(rec,q,h,n,cov);rp=out/'native-reopen-scope.json';rp.write_text(json.dumps(rec,indent=2)+'\n')
 g=dict(species=SPEC,scope=q,partial_only=True,guard_proof=proof,native_binary_sha256=m.NATIVE_SHA,actual_exact_native_current_scope_receipt_sha256=sha(rp),actual_exact_native_current_scope_receipt_bytes=rp.stat().st_size,actual_exact_scope_binding=bound,actual_original_master_sha256=O,actual_neutral_master_sha256=C,actual_author_receipt_sha256=A,actual_author_guard_sha256=G,actual_metadata_receipt_sha256=M,actual_local_original_vs_neutral_independent_decoded_byte_identity=after,exact_current_source_pins=NEW,prior_original_import_failed_and_corrected_scope_stopped_unchanged=True,local_only=True,remote_readback_verified=False)
 gp=out/'guard-receipt.json';gp.write_text(json.dumps(g,indent=2)+'\n');print('SEALED_CAM_V249_DISTINCT_ACTUAL_STOCK_PARTIAL_SCOPE '+json.dumps(dict(scope=q,native_sha256=sha(rp),guard_sha256=sha(gp),partial_only=True)),flush=True)
if __name__=='__main__':main()
