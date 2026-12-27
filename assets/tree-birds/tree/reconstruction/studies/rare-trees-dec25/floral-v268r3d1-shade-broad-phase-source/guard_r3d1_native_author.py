"""Root-only bounded R3d1 fresh author, exact source pins, unchanged original
reviewed native supervisor caps and lock. No retry or render."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
PACK=R/'floral-v268r3d-woodland-shade-floor-source';MANIFEST=D/'prepared-shade-query-hashes.json';PIN='421aba4083ca101580ba5f12f227c7d99d5b337b4b0363c9254cbaba3d090c8a'
ACCEL=D/'actual-exact-shade-acceleration.json';ACCEL_PIN='269c7b1fb316ca196a9e0858d1ed47d612042aa520772e0b83aca0d235ba5013'
R3B=R/'floral-v268r3b-live-upper-leaf-fixed-renewal-anthesis-source';R3C=R/'floral-v268r3c-root-contact-and-shade-source'
PINS={
 'rhododendron-arboreum':('Rhododendron-Arboreum-Grounded-Young-V268R3d1.blend','b8e8cc2f7a95b608ceab89f4f6cd91d079be1ca1c783e57a113e9b09a79e6464','839285557b7741803f70ee6cd85cc8e1b020ac74445002948def6c542dfb4eee','be8af693d648ef1e60c83e0854a6cd300a5586b866c148f2ed1dd1fefd9f6eb2'),
 'camellia-japonica':('Camellia-Japonica-Grounded-Young-V268R3d1.blend','baddd06b7594ba9911235dbf9a973dd6287b68cc04dba0e11c3ed1f4fd9b0ae7','ccdbae78b6c1bb3eba250004c76bed74449e0830b578f95d6ae32bc35aec1d31','a6e4432ddd7b8245b466a23039bd567dab65ae20a6e1bb0e9cde01618075c0f2')}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'immutable source hash differs: '+str(p))
def main():
 p=argparse.ArgumentParser();p.add_argument('--permit',required=True);p.add_argument('--species',required=True,choices=PINS)
 for n in 'engine','output','state':p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(a.permit=='ROOT_GRANTED_FLORAL_V268R3D1_EXACT_FRESH_AUTHOR_ONLY','root coordinated only')
 e=a.engine.resolve(strict=True);o=a.output.absolute();st=a.state.absolute()
 need(not o.exists() and not st.exists() and o.parent.is_dir() and st.parent.is_dir() and o!=st and o not in st.parents and st not in o.parents and e not in o.parents and e not in st.parents,'fresh disjoint directories only')
 prefix=a.species.split('-')[0];name,bp,cp,dp=PINS[a.species];bb=R3B/f'actual-{prefix}-r3b-botanical-source-audit.json';cc=R3C/f'r3c-{prefix}-root-transfer-audit.json';dd=PACK/f'{prefix}-shade-source-audit.json'
 def check():
  pin(OLD,OLD_SHA);pin(MANIFEST,PIN);pin(ACCEL,ACCEL_PIN);pin(bb,bp);pin(cc,cp);pin(dd,dp)
  for n,h in json.loads(MANIFEST.read_text())['prepared_source_sha256'].items():pin(e/n,h)
 check();manifest=json.loads(MANIFEST.read_text());leaf=json.loads(bb.read_text());root=json.loads(cc.read_text());shade=json.loads(dd.read_text())
 need(not leaf['actual_source_radial_leaf_holds'] and leaf['old_owner_tracks_exact'],'actual previous petiole source hold')
 need(all(x['trunk_coordinates_exact'] and x['ring_xy_and_cross_section_exact'] and (x['frame']<263 or x['changed_root_vertices']==0) for x in root['root_grade_transfer']),'actual juvenile root transfer hold')
 need(shade['actual_minimum_root_corridor_clearance_m']>=.002 and shade['actual_new_blades']>5000,'actual source shade root corridor hold')
 accel=next(x for x in json.loads(ACCEL.read_text()) if x['species']==a.species);need(accel['actual_all_blade_rows_equal'] and accel['count']==shade['actual_new_blades'],'exact actual source acceleration proof differs')
 spec=importlib.util.spec_from_file_location('immutable_original_supervisor',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150} and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original guard mismatch')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(orig.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=400*1024**2,'host or disk floor')
  st.mkdir(mode=0o700)
  cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(e/'author.py'),'--','--species',a.species,'--output',str(o)]
  try:receipt,proof=orig.run(cmd,'author',st)
  finally:check()
  native=o/name;rr=o/'native-source-receipt.json'
  need(set(x.name for x in o.iterdir())=={name,rr.name} and native.stat().st_size<orig.FILE and receipt['size_bytes']==native.stat().st_size and receipt['sha256']==sha(native) and json.loads(rr.read_text())==receipt,'native author output mismatch')
  need(receipt['source_sha256']==manifest['prepared_source_sha256'] and receipt['connected_cambial_skin']==root['topology'] and receipt['new_shade_real_blades']==shade['actual_new_blades'] and receipt['new_shade_real_tufts']==shade['actual_tufts'],'native author source binding mismatch')
  record=dict(scope='Actual bounded fresh native author only, not optical acceptance',species=a.species,native_sha256=sha(native),native_receipt_sha256=sha(rr),runtime_sha256=orig.NATIVE_SHA,original_guard_sha256=OLD_SHA,source_manifest_sha256=PIN,source_botanical_audit_sha256=bp,source_root_transfer_sha256=cp,source_shade_audit_sha256=dp,guard_proof=proof)
  (st/'V268R3d1-native-guard-receipt.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED_V268R3D1_GUARDED_NATIVE '+json.dumps(record),flush=True)
if __name__=='__main__':main()
