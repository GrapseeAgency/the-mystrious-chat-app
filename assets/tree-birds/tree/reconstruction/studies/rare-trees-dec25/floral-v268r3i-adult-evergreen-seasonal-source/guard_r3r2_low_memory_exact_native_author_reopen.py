"""Root-coordinated one exact H-series native author or independent reopen.
Contract SHA explicitly pinned. Original limits, same native runtime and
lock; no auto retry. This source prepares, does not launch by itself."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
VER=D/'verify_r3r1_native_full_source.py';VER_SHA='bc8cd134c95b7d33b1b8ea4346bf7e7de68086204a38780c1b51ebab528a1d1d'
PY_NATIVE=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11');PY_NATIVE_SHA='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact source mismatch '+str(p))
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['author','reopen'],required=True);p.add_argument('--permit',required=True);p.add_argument('--species',choices=['rhododendron-arboreum','camellia-japonica'],required=True)
 for n in 'contract','engine','output','state':p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--contract-sha256',required=True);p.add_argument('--metric-cache',required=True,type=Path);p.add_argument('--metric-cache-sha256',required=True);p.add_argument('--input',type=Path);p.add_argument('--sha256');p.add_argument('--author-receipt-sha256');p.add_argument('--author-guard',type=Path);p.add_argument('--author-guard-sha256')
 a=p.parse_args();need(a.permit==('ROOT_GRANTED_FLORAL_R2_NATIVEPY_CACHE_EXACT_FRESH_AUTHOR_ONLY' if a.mode=='author' else 'ROOT_GRANTED_FLORAL_R2_NATIVEPY_CACHE_EXACT_READONLY_REOPEN_ONLY'),'root single scope only')
 e=a.engine.resolve(strict=True);o=a.output.absolute();st=a.state.absolute()
 need(not o.exists() and not st.exists() and o!=st and o.parent.is_dir() and st.parent.is_dir() and o not in st.parents and st not in o.parents and e not in o.parents and e not in st.parents,'fresh disjoint scope')
 pin(a.contract,a.contract_sha256);contract=json.loads(a.contract.read_text());revision=contract['revision']
 expected=contract['per_species'][a.species];name=('Rhododendron-Arboreum' if a.species.startswith('rho') else 'Camellia-Japonica')+'-Grounded-Young-'+revision+'.blend'
 manifest=R/contract['source_manifest_relative'];mp=contract['source_manifest_sha256']
 cache=a.metric_cache.resolve(strict=True);cm=cache/'source-cache-manifest.json'
 need(cache not in o.parents and cache not in st.parents and contract['metric_cache_manifest_sha256']==a.metric_cache_sha256,'exact cache scope/pin mismatch')
 pin(cm,a.metric_cache_sha256);c=json.loads(cm.read_text());need(c['species']==a.species and c['source_manifest_sha256']==mp and c['source_sha256']==json.loads(manifest.read_text())['prepared_source_sha256'],'metric cache wrong source')
 pin(PY_NATIVE,PY_NATIVE_SHA);need(c['producer_python_version']==[3,11,9] and c['producer_python_sha256']==PY_NATIVE_SHA,'metric cache wrong native Python arithmetic')
 def check():
  pin(OLD,OLD_SHA);pin(VER,VER_SHA);pin(a.contract,a.contract_sha256);pin(manifest,mp)
  for n,h in contract['per_species'][a.species]['source_audit_sha256'].items():pin(R/n,h)
  for n,h in json.loads(manifest.read_text())['prepared_source_sha256'].items():pin(e/n,h)
  pin(cm,a.metric_cache_sha256);pin(PY_NATIVE,PY_NATIVE_SHA)
  for n,v in c['files'].items():
   pin(cache/n,v['sha256']);need((cache/n).stat().st_size==v['bytes'],'metric cache byte mismatch')
 check();m=json.loads(manifest.read_text());raw=json.loads((R/expected['raw_triangle_audit_relative']).read_text())
 roots=json.loads((R/expected['interpolated_root_audit_relative']).read_text());table=json.loads((R/expected['root_table_relative']).read_text())
 branch=json.loads((R/expected['branch_audit_relative']).read_text())
 need(not raw['raw_triangle_holds'] and roots['actual_strict_hold_count']==0 and all(x['actual_unresolved_parent_only_samples']==0 and x['after_outside_grade_max_m']<=1e-8 and x['max_extra_ring_burial_m']<=.020 for x in table['root_face_constraint_receipts']),'actual raw geometry source holds')
 need(branch['old_axes_and_sites_exact'] and branch['topology']['fallback_overlapping_collars']==0 and branch['topology']['connected_components']==1,'actual early branch topology held')
 spec=importlib.util.spec_from_file_location('immutable_original_supervisor',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
 need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150} and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original guard mismatch')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(orig.host()>=6*1024**2 and shutil.disk_usage(o.parent).free>=400*1024**2,'host or disk floor')
  st.mkdir(mode=0o700)
  cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  if a.mode=='author':
   need(not any((a.input,a.sha256,a.author_receipt_sha256,a.author_guard,a.author_guard_sha256)),'fresh author must not open older file')
   cmd+=['--python',str(e/'author.py'),'--','--species',a.species,'--output',str(o),'--metric-cache',str(cache),'--metric-cache-sha256',a.metric_cache_sha256]
  else:
   need(all((a.input,a.sha256,a.author_receipt_sha256,a.author_guard,a.author_guard_sha256)),'native actual prior author binding required')
   src=a.input.resolve(strict=True);need(src.name==name and src.parent not in o.parents and src.parent not in st.parents,'native candidate exact name')
   ar=src.parent/'native-source-receipt.json';pin(src,a.sha256);pin(ar,a.author_receipt_sha256);pin(a.author_guard,a.author_guard_sha256)
   ag=json.loads(a.author_guard.read_text());aa=json.loads(ar.read_text())
   need(ag['native_sha256']==aa['sha256']==a.sha256 and ag['native_receipt_sha256']==a.author_receipt_sha256 and ag['source_contract_sha256']==a.contract_sha256 and aa['source_sha256']==m['prepared_source_sha256'],'native author exact binding')
   cmd+=['--python',str(VER),'--','--species',a.species,'--engine',str(e),'--input',str(src),'--sha256',a.sha256,'--manifest',str(manifest),'--metric-cache',str(cache),'--metric-cache-sha256',a.metric_cache_sha256,'--author-receipt',str(ar)]
  try:receipt,proof=orig.run(cmd,a.mode,st)
  finally:check()
  if a.mode=='author':
   src=o/name;rr=o/'native-source-receipt.json'
   need(set(x.name for x in o.iterdir())=={name,rr.name} and src.stat().st_size<orig.FILE and receipt['size_bytes']==src.stat().st_size and receipt['sha256']==sha(src) and json.loads(rr.read_text())==receipt,'native output mismatch')
   need(receipt['actual_metric_source_cache_sha256']==a.metric_cache_sha256 and receipt['source_sha256']==m['prepared_source_sha256'] and receipt['connected_cambial_skin']==branch['topology'] and receipt['new_shade_real_blades']==expected['shade_blade_count'],'native source/geometry mismatch')
   need(receipt['actual_author_release_dependency_subset_count']==(31 if a.species.startswith('rho')else 33) and receipt['actual_initial_saved_lifecycle_frame']==1 and receipt['actual_all_final_native_objects_count']==receipt['total_objects'] and receipt['actual_viewport_only_mirrored_objects']>0 and receipt['actual_viewport_only_mirrored_actions']>0 and receipt['actual_initial_native_curve_scalars']==2*receipt['editable_axes'] and receipt['actual_initial_native_shape_values']==141 and receipt['actual_initial_native_object_scalars']>0,'lower-memory exact full source actor proof')
   scalar=receipt['actual_native_scalar_author_checks'];need([q['frame']for q in scalar]==[1,180,365] and scalar[1]['actual_native_pioneer_scalar_count']==(80 if a.species.startswith('rho')else 118) and scalar[2]['actual_native_full_evergreen_scalar_count']==(2974 if a.species.startswith('rho')else 2163),'original actual native scalar state predicate')
   if not a.species.startswith('rho'):need(receipt['total_objects']==15125,'full Cam actor count changed from observed 15109 plus 16 detached actors')
   record=dict(species=a.species,revision=revision,native_sha256=sha(src),native_receipt_sha256=sha(rr),source_contract_sha256=a.contract_sha256,source_manifest_sha256=mp,metric_source_cache_sha256=a.metric_cache_sha256,runtime_sha256=orig.NATIVE_SHA,guard_proof=proof,scope='Actual native author only; no visual approval')
  else:
   pin(src,a.sha256);pin(ar,a.author_receipt_sha256);pin(a.author_guard,a.author_guard_sha256)
   need(receipt['actual_metric_cache_sha256']==a.metric_cache_sha256 and receipt['actual_full_native_owner_key_samples']==84*61*3 and len(receipt['actual_full_native_shape_f32_sha256'])==61 and receipt['actual_full_native_object_count']==aa['total_objects'] and receipt['actual_viewport_mirror_objects']==aa['actual_viewport_only_mirrored_objects'] and receipt['actual_viewport_mirror_actions']==aa['actual_viewport_only_mirrored_actions'] and receipt['source_sha256']==m['prepared_source_sha256'] and receipt['sha256']==a.sha256 and receipt['actual_true_juvenile_reproductive_bud_count_f115']==0,'native independent stock exact source mismatch')
   o.mkdir(mode=0o700);rr=o/'native-reopen-receipt.json';rr.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
   record=dict(species=a.species,revision=revision,native_sha256=a.sha256,native_author_receipt_sha256=a.author_receipt_sha256,native_author_guard_sha256=a.author_guard_sha256,native_reopen_receipt_sha256=sha(rr),source_contract_sha256=a.contract_sha256,source_manifest_sha256=mp,metric_source_cache_sha256=a.metric_cache_sha256,runtime_sha256=orig.NATIVE_SHA,guard_proof=proof,scope='Actual independent native reopen only; no optic acceptance')
  p=st/('native-H-author-guard.json' if a.mode=='author' else 'native-H-reopen-guard.json');p.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
  print('SEALED H SERIES NATIVE '+json.dumps(record),flush=True)
if __name__=='__main__':main()
