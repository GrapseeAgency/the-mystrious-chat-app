"""Root-only separate AP4 compact rooted artist native author/reopen.
Original native lock, host/disk/resource/wall limits unchanged, no retries."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source mismatch '+str(p))
p=argparse.ArgumentParser();p.add_argument('--mode',required=True,choices=('author','reopen'));p.add_argument('--permit',required=True)
p.add_argument('--species',required=True,choices=('camellia-japonica',))
for k in ('engine','manifest','output','state','artist-contract'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--manifest-sha256',required=True);p.add_argument('--artist-contract-sha256',required=True)
for k in ('input','receipt','author-guard'):p.add_argument('--'+k,type=Path)
for k in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+k)
a=p.parse_args()
need(a.permit==('ROOT_GRANTED_FLORAL_AP4_F115_ARTIST_SPECIMEN_AUTHOR_ONLY'if a.mode=='author'else 'ROOT_GRANTED_FLORAL_AP4_F115_ARTIST_SPECIMEN_REOPEN_ONLY'),'root single-scope permit only')
engine=a.engine.resolve(strict=True);out=a.output.absolute();state=a.state.absolute()
need(not out.exists()and not state.exists()and out!=state and out.parent.is_dir()and state.parent.is_dir()and out not in state.parents and state not in out.parents and engine not in out.parents and engine not in state.parents,'fresh disjoint scopes required')
pin(a.manifest,a.manifest_sha256);m=json.loads(a.manifest.read_text());src=m['prepared_source_sha256'];support=m['support_sha256']
pin(a.artist_contract,a.artist_contract_sha256);contract=json.loads(a.artist_contract.read_text());need(contract['AP_engine_manifest_sha256']==a.manifest_sha256,'exact unchanged AP geometry/source contract')
author=D/'ap4_rooted_f115_artist_specimen_author.py';verify=D/'verify_ap4_rooted_f115_artist_specimen.py'
def check():
 pin(OLD,OLD_SHA);pin(a.manifest,a.manifest_sha256);pin(a.artist_contract,a.artist_contract_sha256)
 for n,h in contract['compact_source_sha256'].items():pin(D/n,h)
 for n,h in src.items():pin(engine/n,h)
 for n,h in support.items():pin(D/n,h)
check()
spec=importlib.util.spec_from_file_location('original_guard',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150}and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original native limit mismatch')
with open('/tmp/anuxeve-native.lock','a')as lock:
 fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 need(orig.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'host or disk floor')
 state.mkdir(mode=0o700)
 cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
 if a.mode=='author':
  need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fresh native author never opens a prior file')
  cmd+=['--python',str(author),'--','--species',a.species,'--engine',str(engine),'--manifest',str(a.manifest),'--manifest-sha256',a.manifest_sha256,'--artist-contract',str(a.artist_contract),'--artist-contract-sha256',a.artist_contract_sha256,'--output',str(out)]
 else:
  need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact prior author binding required')
  pin(a.input,a.input_sha256);pin(a.receipt,a.receipt_sha256);pin(a.author_guard,a.author_guard_sha256)
  ar=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text())
  need(ar['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['source_manifest_sha256']==a.manifest_sha256 and ar['species']==a.species and ar['artist_source_contract_sha256']==a.artist_contract_sha256 and ag['artist_source_contract_sha256']==a.artist_contract_sha256,'exact AP author binding required')
  cmd+=['--python',str(verify),'--','--engine',str(engine),'--manifest',str(a.manifest),'--manifest-sha256',a.manifest_sha256,'--artist-contract',str(a.artist_contract),'--artist-contract-sha256',a.artist_contract_sha256,'--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
 try:receipt,proof=orig.run(cmd,a.mode,state)
 finally:check()
 if a.mode=='author':
  f=out/(a.species+'-AP4-rooted-f115-artist-specimen.blend');rr=out/'artist-specimen-receipt.json'
  need(set(q.name for q in out.iterdir())=={f.name,rr.name}and f.stat().st_size<orig.FILE and json.loads(rr.read_text())==receipt and receipt['sha256']==sha(f)and receipt['source_manifest_sha256']==a.manifest_sha256 and receipt['artist_source_contract_sha256']==a.artist_contract_sha256,'actual native specimen output mismatch')
  need(receipt['original_raw_wood_sha256']==contract['original_raw_wood_sha256'] and receipt['actual_raw_wood_sha256']==contract['inset_raw_wood_sha256'] and receipt['actual_raw_faces_sha256']==contract['inset_raw_faces_sha256'] and receipt['inset_topology']==contract['inset_topology'] and receipt['inset_collars']==contract['inset_collars'],'exact seven physical patch source identities');need(receipt['actual_visible_source_site_count']==(54 if a.species.startswith('rho')else 55)and receipt['actual_upper_count']==41 and receipt['not_whole_tree_master']and receipt['not_animated_lifecycle'],'actual source actor scope')
  record={'species':a.species,'source_manifest_sha256':a.manifest_sha256,'artist_source_contract_sha256':a.artist_contract_sha256,'native_sha256':sha(f),'native_receipt_sha256':sha(rr),'guard_proof':proof,'scope':'actual compact rooted AP f115 artist author; not full master, not optical acceptance'}
 else:
  pin(a.input,a.input_sha256);pin(a.receipt,a.receipt_sha256);pin(a.author_guard,a.author_guard_sha256)
  need(receipt['original_raw_wood_sha256']==contract['original_raw_wood_sha256'] and receipt['actual_raw_wood_sha256']==contract['inset_raw_wood_sha256'] and receipt['inset_topology']==contract['inset_topology'] and receipt['inset_collars']==contract['inset_collars'],'independent exact physical patch source identities');need(receipt['sha256']==a.input_sha256 and receipt['source_manifest_sha256']==a.manifest_sha256 and receipt['artist_source_contract_sha256']==a.artist_contract_sha256 and len(receipt['actual_source_site_ids'])==(54 if a.species.startswith('rho')else 55),'actual independent reopen scope')
  out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
  record={'species':a.species,'source_manifest_sha256':a.manifest_sha256,'artist_source_contract_sha256':a.artist_contract_sha256,'native_sha256':a.input_sha256,'native_receipt_sha256':a.receipt_sha256,'native_reopen_sha256':sha(rr),'guard_proof':proof,'scope':'actual independent read-only reopen; not optical acceptance'}
 f=state/('artist-author-guard.json'if a.mode=='author'else 'artist-reopen-guard.json');f.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
 print('SEALED_AP4_ARTIST_SPECIMEN '+json.dumps(record),flush=True)
