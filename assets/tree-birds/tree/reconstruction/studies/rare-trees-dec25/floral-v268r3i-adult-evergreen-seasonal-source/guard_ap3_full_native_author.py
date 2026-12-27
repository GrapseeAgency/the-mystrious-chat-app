"""Root-only AP full editable lifecycle author from fresh sealed metric cache.
No reopen/render/stock claim. Original native host/resource/wall limits,
same shared nonblocking lock, no automatic retry or stale cache.
"""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
OLD=R/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py';OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
AP_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
PROVENANCE_SHA='12c45e4662835b9fd77586685c68960f50309227002145a4a0d5524a7b957bf0'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source mismatch '+str(p))
p=argparse.ArgumentParser();p.add_argument('--permit',required=True);p.add_argument('--species',required=True,choices=('camellia-japonica','rhododendron-arboreum'))
for k in ('engine','manifest','provenance','metric-cache','cache-seal','output','state'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--metric-cache-sha256',required=True);p.add_argument('--cache-seal-sha256',required=True)
a=p.parse_args();need(a.permit=='ROOT_GRANTED_FLORAL_AP3_FULL_NATIVE_AUTHOR_ONLY','root one exact author permit')
engine=a.engine.resolve(strict=True);cache=a.metric_cache.resolve(strict=True);out=a.output.absolute();state=a.state.absolute()
need(not out.exists()and not state.exists()and out!=state and out.parent.is_dir()and state.parent.is_dir()and out not in state.parents and state not in out.parents and all(q not in out.parents and q not in state.parents for q in (engine,cache)),'fresh disjoint scopes required')
def check():
 pin(OLD,OLD_SHA);pin(a.manifest,AP_SHA);pin(a.provenance,PROVENANCE_SHA);pin(a.cache_seal,a.cache_seal_sha256)
 m=json.loads(a.manifest.read_text());q=json.loads(a.provenance.read_text());seal=json.loads(a.cache_seal.read_text());src=m['prepared_source_sha256']
 need(len(src)==33 and set(src)=={p.name for p in engine.glob('*.py')}and q['prepared_source_sha256']==src,'actual AP ordinary closure')
 for n,v in src.items():pin(engine/n,v)
 for n,v in m['support_sha256'].items():pin(a.manifest.parent/n,v)
 need(seal['source_manifest_sha256']==AP_SHA and seal['dependency_provenance_sha256']==PROVENANCE_SHA and seal['species']==a.species and seal['actual_fresh_metric_cache_manifest_sha256']==a.metric_cache_sha256 and seal['actual_frame_byte_verification']['wood']==61 and seal['actual_frame_byte_verification']['bark']==82,'fresh sealed AP metric cache required')
 cm=cache/'source-cache-manifest.json';pin(cm,a.metric_cache_sha256);c=json.loads(cm.read_text())
 need(c['species']==a.species and c['source_manifest_sha256']==AP_SHA and c['source_sha256']==src and 'previous_metric_cache_manifest_sha256'not in c and c['files']==seal['actual_full_cache_files'],'exact fresh AP cache lineage')
 need(c['graph_text_proof']==q['per_species'][a.species]['graph_text_proof']and c['topology']==q['per_species'][a.species]['actual_core_topology'],'actual current graph and topology')
 for n,v in c['files'].items():pin(cache/n,v['sha256']);need((cache/n).stat().st_size==v['bytes'],'exact cache bytes')
 return m,q['per_species'][a.species],c
m,expected,c=check()
spec=importlib.util.spec_from_file_location('original_guard',OLD);orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
need(sha(orig.NATIVE)==orig.NATIVE_SHA and orig.WALL=={'author':240,'reopen':150}and orig.AS==6*1024**3 and orig.FILE==96*1024**2,'original native limits unchanged')
with open('/tmp/anuxeve-native.lock','a')as lock:
 fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
 need(orig.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'host or disk floor')
 state.mkdir(mode=0o700)
 cmd=[str(orig.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(engine/'author.py'),'--','--species',a.species,'--output',str(out),'--metric-cache',str(cache),'--metric-cache-sha256',a.metric_cache_sha256]
 try:r,proof=orig.run(cmd,'author',state)
 finally:check()
 name=('Rhododendron-Arboreum'if a.species.startswith('rho')else 'Camellia-Japonica')+'-Grounded-Young-V268R3ap3.blend'
 f=out/name;rr=out/'native-source-receipt.json'
 need(set(x.name for x in out.iterdir())=={name,rr.name}and f.stat().st_size<orig.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'actual AP native output mismatch')
 need(r['source_sha256']==m['prepared_source_sha256']and r['actual_metric_source_cache_sha256']==a.metric_cache_sha256 and r['connected_cambial_skin']==expected['actual_core_topology'],'full exact AP source and topology')
 need(r['actual_author_release_dependency_subset_count']==expected['actual_expected_source_release_dependency_actor_count']and r['actual_initial_saved_lifecycle_frame']==1 and r['actual_all_final_native_objects_count']==r['total_objects']==expected['actual_expected_full_AP_native_actor_count'] and r['actual_viewport_only_mirrored_objects']>0 and r['actual_viewport_only_mirrored_actions']>0,'original actor and native initialization predicates')
 need(r['editable_axes']==expected['axes']and r['actual_initial_native_curve_scalars']==2*expected['axes']and r['actual_initial_native_shape_values']==141 and r['actual_initial_native_object_scalars']>0,'complete original native source scalar channels')
 need(r['open_flower_instances']==r['bud_instances']==r['fruit_instances']==expected['actual_original_flower_sites'] and r['actual_adult_turnover_actors']==expected['actual_adult_turnover_sites'],'exact actual source cohort counts')
 scalar=r['actual_native_scalar_author_checks']
 need([q['frame']for q in scalar]==[1,180,365]and scalar[1]['actual_native_pioneer_scalar_count']==expected['actual_pioneer_count_f180']and scalar[2]['actual_native_full_evergreen_scalar_count']==expected['actual_full_evergreen_count_f365'],'actual source native scalar date predicates')
 fall=r['actual_original_member_fall_receipts'];need(len(fall)==16 and sorted(q['source_site_id']for q in fall if q['kind']=='leaf')==sorted(expected['actual_representative_leaf_release_ids'])and sorted(q['source_site_id']for q in fall if q['kind']=='corolla')==sorted(expected['actual_representative_corolla_release_ids']),'actual original detached source actor closure')
 fit=r['actual_f115_artist_portrait_fit'];need(fit['actual_active_source_sites']==sum(expected['actual_f115_active_site_census'].values())and fit['resolution']==[384,682]and fit['lens_mm']==43. and fit['max_normalized_horizontal']<=.840001 and fit['max_normalized_vertical']<=.840001,'actual fit camera native source scope')
 need(r['external_image_count']==0 and r['root_contact_grid_nodes']==16641 and r['new_shade_real_blades']>0 and r['grounded_litter_shells']>0,'actual integrated rooted floor and no external image dependencies')
 result={'revision':'V268R3ap3','species':a.species,'native_sha256':sha(f),'native_receipt_sha256':sha(rr),'source_manifest_sha256':AP_SHA,'source_provenance_sha256':PROVENANCE_SHA,'metric_cache_manifest_sha256':a.metric_cache_sha256,'metric_cache_seal_sha256':a.cache_seal_sha256,'runtime_sha256':orig.NATIVE_SHA,'guard_proof':proof,'scope':'Full actual AP editable lifecycle native author only; independent complete reopen and optical acceptance still pending'}
 q=state/'ap-full-native-author-guard.json';q.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print('SEALED_AP3_FULL_NATIVE_AUTHOR '+json.dumps(result),flush=True)
