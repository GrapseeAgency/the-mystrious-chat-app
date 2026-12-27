"""Root-only bounded read-only independent R3d or exact R3d1 native stock
reopen. Uses original verified native supervisor caps, lock and no render."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
VER=D/'verify_r3d_native.py';VER_SHA='e9922605c418b0e5bd57f487c94d569a5edfe7673137ba75517f1e6634ff01f6'
VERS={
 'r3d':(R/'floral-v268r3d-woodland-shade-floor-source'/'prepared-shade-floor-source-hashes.json','df32416fbe9823d25cbd2cdcde71264dfe6a4503eae895fecf36a9ecfd5e0584','V268R3d'),
 'r3d1':(R/'floral-v268r3d1-shade-broad-phase-source'/'prepared-shade-query-hashes.json','421aba4083ca101580ba5f12f227c7d99d5b337b4b0363c9254cbaba3d090c8a','V268R3d1')}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source mismatch '+str(p))
def main():
 p=argparse.ArgumentParser();p.add_argument('--permit',required=True);p.add_argument('--revision',required=True,choices=VERS)
 p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica'])
 for n in 'engine','input','output','state':p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--sha256',required=True);p.add_argument('--author-receipt-sha256',required=True);p.add_argument('--guard-receipt',required=True,type=Path);p.add_argument('--guard-receipt-sha256',required=True);a=p.parse_args()
 need(a.permit=='ROOT_GRANTED_FLORAL_V268R3D_EXACT_READONLY_REOPEN_ONLY','root authorized only')
 e=a.engine.resolve(strict=True);src=a.input.resolve(strict=True);o=a.output.absolute();st=a.state.absolute()
 manifest,mp,rev=VERS[a.revision];name=('Rhododendron-Arboreum' if a.species.startswith('rho') else 'Camellia-Japonica')+'-Grounded-Young-'+rev+'.blend'
 need(src.name==name and not o.exists() and not st.exists() and o!=st and o.parent.is_dir() and st.parent.is_dir() and o not in st.parents and st not in o.parents and e not in o.parents and e not in st.parents and src.parent not in o.parents and src.parent not in st.parents,'fresh scope and exact candidate file required')
 receipt=src.parent/'native-source-receipt.json'
 def check():
  pin(OLD,OLD_SHA);pin(VER,VER_SHA);pin(manifest,mp);pin(src,a.sha256);pin(receipt,a.author_receipt_sha256);pin(a.guard_receipt,a.guard_receipt_sha256)
  for n,h in json.loads(manifest.read_text())['prepared_source_sha256'].items():pin(e/n,h)
 check();m=json.loads(manifest.read_text());ar=json.loads(receipt.read_text());gr=json.loads(a.guard_receipt.read_text())
 need(ar['sha256']==a.sha256 and ar['source_sha256']==m['prepared_source_sha256'] and gr['native_sha256']==a.sha256 and gr['native_receipt_sha256']==a.author_receipt_sha256 and gr['source_manifest_sha256']==mp and gr['species']==a.species,'actual native author proof binding differs')
 spec=importlib.util.spec_from_file_location('immutable_original_supervisor',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150} and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original guard mismatch')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(orig.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=400*1024**2,'host or disk floor')
  st.mkdir(mode=0o700)
  cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(VER),'--','--species',a.species,'--engine',str(e),'--input',str(src),'--sha256',a.sha256,'--manifest',str(manifest)]
  try:doc,proof=orig.run(cmd,'reopen',st)
  finally:check()
  need(doc['sha256']==a.sha256 and doc['source_sha256']==m['prepared_source_sha256'],'independent native reopen exact binding differs')
  o.mkdir(mode=0o700);out=o/'native-reopen-receipt.json';out.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
  guard=dict(scope='Independent exact native reopen only; no rendering or visual acceptance',species=a.species,revision=a.revision,native_sha256=a.sha256,native_author_receipt_sha256=a.author_receipt_sha256,native_reopen_receipt_sha256=sha(out),native_author_guard_sha256=a.guard_receipt_sha256,source_manifest_sha256=mp,verifier_sha256=VER_SHA,guard_proof=proof)
  (st/'V268R3d-native-reopen-guard.json').write_text(json.dumps(guard,indent=2,sort_keys=True)+'\n');print('SEALED_R3D_INDEPENDENT_REOPEN '+json.dumps(guard),flush=True)
if __name__=='__main__':main()
