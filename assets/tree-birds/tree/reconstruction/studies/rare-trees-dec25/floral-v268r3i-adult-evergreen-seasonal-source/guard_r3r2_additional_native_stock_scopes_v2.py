"""Root-only exact read-only adult, second-year and bark native scopes.
Same original native supervisor, 150s reopen, 6GiB AS and shared lock.
Distinct scopes avoid sacrificing any previously accepted stock predicate."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
SCOPES={
 'adult':('verify_r3r2_native_full_scene_release_equivalence_scope.py','9e15ff5d9ae7f7fcbe6d7b942202602b95cae6e69a8d5a59254fce841d0c2c96'),
 'second-annual':('verify_r3n21_native_second_annual_scope.py','38d880c7ab79cbded90a7f5075390a93558cf6822ba69098a23953abf37e0281'),
 'bark':('verify_r3r2_native_visible_bark_scope.py','de67ae4aa1d728479394ab8ee35853a57e1b8d428b8e606261cde1f8b5665eef')}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'source byte mismatch '+str(p))
p=argparse.ArgumentParser();p.add_argument('--scope',choices=list(SCOPES),required=True);p.add_argument('--permit',required=True)
p.add_argument('--species',choices=['rhododendron-arboreum','camellia-japonica'],required=True)
for k in ('contract','engine','metric-cache','input','author-guard','output','state'):p.add_argument('--'+k,type=Path,required=True)
for k in ('contract-sha256','metric-cache-sha256','sha256','author-receipt-sha256','author-guard-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args();need(a.permit=='ROOT_GRANTED_FLORAL_R2_EXACT_'+a.scope.upper().replace('-','_')+'_STOCK_ONLY','root exact scope permit')
out=a.output.absolute();state=a.state.absolute();engine=a.engine.resolve(strict=True);cache=a.metric_cache.resolve(strict=True);src=a.input.resolve(strict=True)
need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir() and out!=state and out not in state.parents and state not in out.parents and engine not in out.parents and cache not in out.parents and src.parent not in out.parents and engine not in state.parents and cache not in state.parents and src.parent not in state.parents,'fresh disjoint stock')
pin(a.contract,a.contract_sha256);contract=json.loads(a.contract.read_text());need(contract['metric_cache_manifest_sha256']==a.metric_cache_sha256,'wrong metric cache')
mp=R/contract['source_manifest_relative'];ms=contract['source_manifest_sha256'];pin(mp,ms);m=json.loads(mp.read_text())
ar=src.parent/'native-source-receipt.json';pin(ar,a.author_receipt_sha256);pin(a.author_guard,a.author_guard_sha256);pin(src,a.sha256)
aa=json.loads(ar.read_text());ag=json.loads(a.author_guard.read_text());need(aa['sha256']==ag['native_sha256']==a.sha256 and ag['native_receipt_sha256']==a.author_receipt_sha256 and ag['source_contract_sha256']==a.contract_sha256 and aa['source_sha256']==m['prepared_source_sha256'] and aa['actual_metric_source_cache_sha256']==a.metric_cache_sha256,'exact previous native author binding')
vname,vsha=SCOPES[a.scope];ver=D/vname
cm=cache/'source-cache-manifest.json';pin(cm,a.metric_cache_sha256);c=json.loads(cm.read_text())
def check():
 pin(OLD,OLD_SHA);pin(ver,vsha);pin(a.contract,a.contract_sha256);pin(mp,ms);pin(src,a.sha256);pin(ar,a.author_receipt_sha256);pin(a.author_guard,a.author_guard_sha256);pin(cm,a.metric_cache_sha256)
 for n,h in m['prepared_source_sha256'].items():pin(engine/n,h)
 for n,v in c['files'].items():pin(cache/n,v['sha256']);need((cache/n).stat().st_size==v['bytes'],'cache byte count')
check();spec=importlib.util.spec_from_file_location('original_guard_supervisor',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150} and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original caps mismatch')
with open('/tmp/anuxeve-native.lock','a') as lock:
 fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);need(orig.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'host/disk floor')
 state.mkdir(mode=0o700)
 cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(ver),'--','--engine',str(engine),'--input',str(src),'--sha256',a.sha256,'--species',a.species,'--manifest',str(mp)]
 if a.scope=='adult':cmd+=['--author-receipt',str(ar)]
 if a.scope=='bark':cmd+=['--metric-cache',str(cache),'--metric-cache-sha256',a.metric_cache_sha256]
 try:receipt,proof=orig.run(cmd,'reopen',state)
 finally:check()
 need(receipt['sha256']==a.sha256 and receipt['source_sha256']==m['prepared_source_sha256'],'actual stock source mismatch')
 if a.scope=='adult':need(len(receipt['actual_native_original_member_landings'])==16 and len(receipt['actual_full_scene_original_member_release_equivalence'])==16,'actual adult member landing and full scene release equivalence counts')
 if a.scope=='second-annual':need(receipt['actual_new_source_site_count']==(305 if a.species.startswith('rho')else 352),'actual second annual count')
 if a.scope=='bark':need(receipt['actual_native_closed_shell_count']==(115 if a.species.startswith('rho')else 31) and len(receipt['actual_full_native_bark_shape_f32_sha256'])==82,'actual bark shell count/dates')
 out.mkdir(mode=0o700);rr=out/'native-reopen-receipt.json';rr.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 record=dict(species=a.species,scope=a.scope,native_sha256=a.sha256,native_author_receipt_sha256=a.author_receipt_sha256,native_author_guard_sha256=a.author_guard_sha256,native_reopen_receipt_sha256=sha(rr),source_contract_sha256=a.contract_sha256,semantic_scope='Independent actual native stock, no optical acceptance',guard_proof=proof)
 p=state/'native-additional-stock-guard.json';p.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print('SEALED N21 ADDITIONAL NATIVE STOCK '+json.dumps(record),flush=True)
