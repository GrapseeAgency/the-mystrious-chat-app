"""Root-only bounded actual f188 Camellia native static diagnostic.
Do not launch independently. Existing immutable supervisor, native
runtime, security/resource bounds and shared lock are unchanged.
No binary publication, no render, fresh output only."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';M=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json';C=D/'ap3-dec29-camellia-typed-rooted28-140-native-source-contract.json';S=D/'floral_dec28_cold_native_supervisor.py';N=Path('/usr/bin/blender')
A=D/'ap3_dec29_camellia_typed_rooted28_140_artist_author.py';V=D/'ap3_dec29_camellia_typed_rooted28_140_artist_stock.py';P=D/'floral-ap3-camellia-typed-rooted-crown-f188-dec29-proof.json';Q=D/'floral-ap3-camellia-typed-crown140-native-adapter-dec29-proof.json';R=D/'floral-ap3-camellia-typed-crown140-compact-exact-dec29-proof.json'
M_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d';C_SHA='5a447e1d1fda00eca78e32c4ed8997c96a7e22ce79149e40aa2923c6bc3a721d';S_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899';N_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4';P_SHA='859aa85663f4f82e1820dfdf81686f318c1839a6f214236fa4c715764336f27d';Q_SHA='3a2f79b7c8f3fa7c58686ba78db9d85c506a59b71b45e3537767cfa4dbff2864';R_SHA='55a386d892760598cf541eab5aabe22bee7f379bbfcba360253889fc2bd99188'
GROUPS=('rooted14','parent100','parent163','parent193');NAME='camellia-japonica-AP3-dec29-rooted28-140-f188-diagnostic.blend'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact reviewed source/runtime mismatch '+str(p))
def check(pack_dir=None):
 for p,h in ((M,M_SHA),(C,C_SHA),(S,S_SHA),(N,N_SHA),(P,P_SHA),(Q,Q_SHA),(R,R_SHA)):pin(p,h)
 m=json.loads(M.read_text());c=json.loads(C.read_text());q=json.loads(Q.read_text());p=json.loads(P.read_text())
 need(c['engine_manifest_sha256']==M_SHA and c['actual_source_proof_sha256']==P_SHA and c['actual_native_adapter_source_proof_sha256']==Q_SHA and p['pass_local'] and not q['native_acceptance']and q['actual_actors']==140 and q['actual_original_blades']==172 and c['actual_extended_source_proof_sha256']==R_SHA,'actual qualified source diagnostic scope')
 need(set(m['prepared_source_sha256'])=={p.name for p in E.glob('*.py')},'exact complete original AP source roster')
 for n,h in m['prepared_source_sha256'].items():pin(E/n,h)
 for n,h in c['ordinary_files'].items():pin(D/n,h)
 if pack_dir is not None:
  for g in GROUPS:
   name=f'floral-ap3-camellia-typed-{g}-dec29-receipt.json';rr=pack_dir/name;pin(rr,c['pack_receipts'][g]);r=json.loads(rr.read_text());pin(pack_dir/r['pack_path'],r['pack_sha256']);need((pack_dir/r['pack_path']).stat().st_size==r['pack_bytes'],'exact temporary source bytes')
   name=f'floral-ap3-camellia-independent-{g}-dec29-proof.json';pin(pack_dir/name,c['ordinary_files'][name]);k=json.loads((pack_dir/name).read_text());need(k['all_actual_array_hashes_exact']and k['all_actual_actor_float64_and_faces_exact']and k['independent_archive_sha256']==r['pack_sha256'],'independent ordinary source reconstruction proof required')
 return p,q
def scope(r,p):
 return r['species']=='camellia-japonica'and r['source_frame']==188 and r['not_whole_tree_master']and r['not_animated_lifecycle']and r['actual_branch_patches']==28 and r['actual_visible_foliage_actors']==140 and r['actual_remaining_original_visible_actors']==169 and r['actual_remaining_original_visible_foliage']==168 and r['actual_remaining_original_visible_nonleaf']==1 and r['source_manifest_sha256']==M_SHA and r['artist_source_contract_sha256']==C_SHA
def actor_rows(rows,p):
 ext=json.loads(R.read_text());need(sha(R)==R_SHA and ext['actual_actor_count']==140 and ext['actual_source_world_sha256']==p['world_sha256'] and ext['actual_source_faces_sha256']==p['faces_sha256'],'exact larger physical source');by={x['name']:x for x in ext['actual_actors']};return len(rows)==140 and {x['name']for x in rows}==set(by)and all(x['actual_native_world_sha256']==by[x['name']]['world_sha256']and x['actual_native_faces_sha256']==by[x['name']]['faces_sha256']for x in rows)
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('check','author','reopen'),required=True);p.add_argument('--permit')
 for k in ('output','state','pack-dir','input','receipt','author-guard'):p.add_argument('--'+k,type=Path)
 for k in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+k)
 a=p.parse_args()
 if a.mode=='check':check(a.pack_dir);print('STATIC_ROOT_ONLY_SOURCE_CONTRACT_OK');return
 need(a.permit==('ROOT_COORDINATED_FLORAL_DEC29_CAM_TYPED_ROOTED28_140_AUTHOR_ONLY'if a.mode=='author'else'ROOT_COORDINATED_FLORAL_DEC29_CAM_TYPED_ROOTED28_140_REOPEN_ONLY'),'separate root permission required')
 need(all((a.output,a.state,a.pack_dir)),'explicit fresh output/state and independent temporary pack directory')
 out=a.output.absolute();state=a.state.absolute();pd=a.pack_dir.resolve();need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh disjoint output/state only')
 p,q=check(pd);spec=importlib.util.spec_from_file_location('dec28_immutable_cold_native_supervisor',S);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.NATIVE==N and g.NATIVE_SHA==N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}and g.RAW==8*1024**2,'unchanged original security/resource bounds')
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged host/disk preflight floor');check(pd);state.mkdir(mode=0o700)
  cmd=[str(N),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  common=['--','--engine',str(E),'--manifest',str(M),'--manifest-sha256',M_SHA,'--source-contract',str(C),'--source-contract-sha256',C_SHA,'--pack-dir',str(pd)]
  if a.mode=='author':
   need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fresh author only');cmd+=['--python',str(A)]+common+['--output',str(out)]
  else:
   need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact author binding')
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   prior=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text());need(scope(prior,p)and prior['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['artist_source_contract_sha256']==C_SHA and ag['scope']=='Camellia typed rooted28/140 native diagnostic author only'and ag['native_runtime_sha256']==N_SHA,'new author authenticity')
   cmd+=['--python',str(V)]+common+['--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
  try:r,proof=g.run(cmd,a.mode,state)
  finally:check(pd)
  need(scope(r,p),'actual native diagnostic scope')
  d=dict(species='camellia-japonica',source_manifest_sha256=M_SHA,artist_source_contract_sha256=C_SHA,candidate_source_proof_sha256=P_SHA,native_runtime_sha256=N_SHA,guard_proof=proof,not_whole_tree_master=True,not_animated_lifecycle=True)
  if a.mode=='author':
   f=out/NAME;rr=out/'artist-specimen-receipt.json';native=r['actual_native_source'];need(native['actual_native_wood_sha256']==p['world_sha256']and native['actual_native_faces_sha256']==p['faces_sha256']and actor_rows(native['actual_native_donors'],p),'exact native raw source')
   need(set(x.name for x in out.iterdir())=={f.name,rr.name}and 0<f.stat().st_size<g.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'exact new native bytes');d.update(native_sha256=sha(f),native_receipt_sha256=sha(rr),scope='Camellia typed rooted28/140 native diagnostic author only')
  else:
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   need(r['sha256']==a.input_sha256 and actor_rows(r['actual_native_source_actor_readback'],p)and r['actual_native_wood_fields_verified']and r['actual_native_material_fields_verified'],'independent stock exact source');out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');d.update(native_sha256=a.input_sha256,native_receipt_sha256=a.receipt_sha256,native_reopen_sha256=sha(rr),scope='Camellia typed rooted28/140 independent stock diagnostic only')
  path=state/('artist-author-guard.json'if a.mode=='author'else'artist-reopen-guard.json');path.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n');print('SEALED_DEC29_CAM_TYPED_ROOTED28_140 '+json.dumps(d),flush=True)
if __name__=='__main__':main()
