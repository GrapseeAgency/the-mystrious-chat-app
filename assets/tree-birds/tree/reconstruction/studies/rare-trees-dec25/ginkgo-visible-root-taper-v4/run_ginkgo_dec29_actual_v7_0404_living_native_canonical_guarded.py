"""Root-only actual static author/reopen supervisor. No command issued by this source draft.
Fresh outputs, exact installed runtime, same no-network and tighter original
Sweetgum caps. Preserve held state and never retry or silently change limits."""
import argparse,fcntl,hashlib,json,os,shutil,signal,subprocess,time
from pathlib import Path
D=Path(__file__).resolve().parent
G=D/'no_network_ginkgo_dec29_actual_v7_0404_living_native_canonical_exec.py'
GH='74d160c7532c3f93f404364d8623487134eebcf2ab1f69bd60b59de573867bbf'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def available():
 return int(next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')).split()[1])
def rss(pid):
 p=Path('/proc')/str(pid)/'status'
 try:return int(next(x for x in p.read_text().splitlines() if x.startswith('VmRSS:')).split()[1])
 except (FileNotFoundError,ProcessLookupError,StopIteration):return 0
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','reopen'));p.add_argument('permit',choices=('ROOT_COORDINATED_GINKGO_DEC29_ACTUAL_V7_0404_LIVING_NATIVE_CANONICAL_ONLY',));p.add_argument('workspace',type=Path);a=p.parse_args()
 w=a.workspace.resolve(strict=True);need(w.is_dir() and not a.workspace.is_symlink(),'authorized actual workspace')
 work=w/f'ginkgo-dec29-actual-v7-0404-living-native-canonical-{a.mode}';need(not work.exists() and sha(G)==GH,'exact source, new state only')
 prior_hold=w/'ginkgo-dec28-actual-native-larger-0345-retirement-author'
 need(all(sha(prior_hold/n)==h for n,h in {'guard.json': 'e9a7ec0cae7ddcc399b2633ad5a906e1b8f4074b54be3b75f92740efc2ff36c5', 'native.log': '18df030b68255493d5e5b1e5abab85484926cf22b57e9a080cd4b9554bfac6dc'}.items()) and not (prior_hold/'receipt.json').exists() and not (prior_hold/'actual-autumn-gold-larger-0345.blend').exists(),'actual previous held native preserved')
 master=w/'ginkgo-dec29-actual-v7-0404-living-native-canonical-author'/'actual-autumn-gold-v7-0404-living-canonical.blend'
 prior=w/'ginkgo-dec28-young236-native-author'/'actual-autumn-gold-young236.blend'
 need(sha(prior)=='4f0ea6fe7ebd0357cfb81cfca529b698630a3d6b410f14a815261c96f0656068' and sha(w/'Ginkgo-Dec28-Actual-Young236-Initial-Native-Custody.json')=='417252e3a3175e06ed8a8e5980297f19b8d55a693e831e557fac707a37b4fae3','actual prior native custody')
 # Comparison draft must remain separately completed and preserved before
 # the V2 guard may start; root inspects visual evidence before permit.
 draft=w/'ginkgo-dec28-young236-native-initial-draft-whole'
 dg=json.loads((draft/'guard.json').read_bytes());dr=json.loads((draft/'receipt.json').read_bytes())
 need(dg['result']=='success' and dg['master_unchanged'] and dg['receipt_sha256']==sha(draft/'receipt.json') and dg['image_sha256']==dr['image_sha256']==sha(draft/'draft.png') and dr['master_sha256']==sha(prior),'actual initial whole optics captured and preserved')
 prior_v2=w/'ginkgo-dec28-young236-native-v2-author'/'actual-autumn-gold-young236-v2.blend';prior_v2_sha=sha(prior_v2) if prior_v2.is_file() else None
 need(dg['image_sha256']=='944f6c20c5c326e56f67b913e83de1c55142271c4c7cc640271ee0e58e92cbec','actual initial rejected comparison image exact')
 need(all(sha(w/rel)==h for rel,h in {'ginkgo-dec28-young236-native-v3-author/actual-autumn-gold-young236-v3.blend': 'ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3', 'ginkgo-dec28-young236-native-v3-author/guard.json': 'f8a046df67c0a2c905bb3f1c484a4130544d2a74d4abed95d11c9b1685d7cbd9', 'ginkgo-dec28-young236-native-v3-author/receipt.json': '3f4a95b99282fda39dfd5aa38c1e390d275e11d5b0fd453ece476dbe98a5cac5', 'ginkgo-dec28-young236-native-v3-reopen/guard.json': 'ab11bedd4f29e61e1fdf3475dc38366e97dd5998bb2526609c57216bb073f7e2', 'ginkgo-dec28-young236-native-v3-reopen/receipt.json': '000b0906f1e7c21586bbea675a7d82b9716501a14b2332b67148e3ce7a0e85a6', 'ginkgo-dec28-young236-native-v3-draft-whole/draft.png': '717a0687127201a2b7011a129cf5e54e028cb6352403053833ea0a1f1188d78f'}.items()),'actual immutable prior V3 master/stock/rejected optics')
 need(all(sha(w/rel)==h for rel,h in {'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/actual-autumn-gold-larger-0345.blend': '491c43fbc4cf64359802001da9c2e2727f1ad052c526bdb5f17a786dd223f65e', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/guard.json': '9f0fe1709a825912006afbb36904c21c60769ab0c72fbbde10fa4632ce9ab663', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-author/receipt.json': 'b80565551b8bce56b50a7c9328f6f8aeddafb14eb1c3598c7e0f9371b96d6113', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-reopen/guard.json': 'b70fdbfb23bf8ce6772b187cb3f36a3bfa9e904e22c221842d99b114c5291043', 'ginkgo-dec28-actual-native-larger-0345-retirement-explicit-source-import-reopen/receipt.json': 'e7952796c38810986bfd5ddff483b9fea31c0df9fb279aa96d5be341a390837c', 'ginkgo-dec28-actual-native-larger-0345-retirement-draft-whole/draft.png': '9c9a11b91fca817b99adef7bcb307b1410ca664d52b2b2a409b4043d956ae228', 'ginkgo-dec28-actual-native-larger-0345-retirement-draft-whole/receipt.json': '76fdfd26ee3b5d71a74e0fcf778db9405cada88314703c3cd6f70980e3127663'}.items()),'actual earlier .345 master/stock/rejected optics immutable')
 need(all(sha(w/rel)==h for rel,h in {'ginkgo-dec28-actual-v6-0345-native-subset-author/actual-autumn-gold-v6-0345-subset.blend': 'cbf667b069ae7450a194c79ef4fdd2d2ba799bc6d5b1d5f22ea9ef4a43a1ec09', 'ginkgo-dec28-actual-v6-0345-native-subset-author/guard.json': '59c6a933470d3774f5b7d9644042f5d83e1bc280b0b458c667da7edaa2bf670a', 'ginkgo-dec28-actual-v6-0345-native-subset-author/receipt.json': 'ad3cd591e128ec8abcab304ce79e926a99cea3437ca6b09a39317e1b20b30f6c', 'ginkgo-dec28-actual-v6-0345-native-subset-reopen/guard.json': '26dbbd3091dcb875e0c708b0254f2db0fd8559510d18945b008c15a4a7a98cd2', 'ginkgo-dec28-actual-v6-0345-native-subset-reopen/receipt.json': '37ac5e770b34ea595a5cf876be1885a0e785d8f53a9f74a8cd6ad019fb32abc5', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/guard.json': 'fbe14474b56f1a5393bffa520f5555a341156252577b6e17738ab4cb09840128', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/receipt.json': '92bc108047dd8fad50fd8aee1a296c93ac75f14fde2cedee85dc3e97f55f961c', 'ginkgo-dec29-actual-v6-0345-native-subset-draft-whole/draft.png': '25a1f8db0555f43ec8585bff56d51332360893502167846ac361497c7ebcdca2'}.items()),'actual prior V6 native/stock/rejected optics preserved')
 held0=w/'ginkgo-dec29-actual-v7-0404-living-native-author'
 need(sha(held0/'guard.json')=='19ac1731e2e74f656b26b6487ab0abd7e2d925b36892f234f90de4bb96b3b7d8' and sha(held0/'native.log')=='0d5eae45c079b5300b81197fcceb9e1ddce332861956ae929912cfc1ed0e5f1a' and not (held0/'receipt.json').exists() and not (held0/'actual-autumn-gold-v7-0404-living.blend').exists(),'actual prior held source mismatch immutable')
 if a.mode=='author':need(not master.exists(),'never replace any prior scene')
 else:
  ar=json.loads(master.with_name('receipt.json').read_bytes());ga=json.loads(master.with_name('guard.json').read_bytes())
  need(ar['master_sha256']==sha(master)==ga['master_sha256'] and ga['result']=='success','actual earlier guarded exact master')
 with open('/tmp/anuxeve-native.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(available()>=8*1024**2 and shutil.disk_usage(w).free>=400*1024**2,'unchanged-or-stricter actual host and disk floor')
  work.mkdir(mode=0o700)
  for n in ('home','tmp','config','cache'):(work/n).mkdir(mode=0o700)
  env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(work/'home'),'TMPDIR':str(work/'tmp'),'BLENDER_USER_CONFIG':str(work/'config'),'XDG_CACHE_HOME':str(work/'cache'),'SDL_AUDIODRIVER':'dummy','OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
  wall=210 if a.mode=='author' else 135
  start=time.monotonic();peak=0;held=None
  with (work/'native.log').open('xb') as log:
   job=subprocess.Popen(['/usr/bin/python3','-B',str(G),a.mode,str(w),str(work),a.permit],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   while job.poll() is None:
    peak=max(peak,rss(job.pid))
    if time.monotonic()-start>wall:held='wall cap'
    elif peak>2368*1024:held='original early RSS cap'
    elif available()<6*1024**2:held='original host memory floor'
    if held:
     os.killpg(job.pid,signal.SIGTERM)
     try:job.wait(timeout=5)
     except subprocess.TimeoutExpired:os.killpg(job.pid,signal.SIGKILL);job.wait()
     break
    time.sleep(.5)
   rc=job.wait()
  receipt=work/'receipt.json';r={'schema':'anuxeve.ginkgo.dec29.actual-v7-0404-living-native-canonical-static-specimen-guard','mode':a.mode,'result':'success' if rc==0 and held is None and receipt.is_file() else 'held','exit':rc,'wall_s':round(time.monotonic()-start,3),'sampled_peak_rss_kib':peak,'held_reason':held,'native_log_sha256':sha(work/'native.log')}
  if r['result']=='success':
   j=json.loads(receipt.read_bytes());need(j['mode']==a.mode and j['master_sha256']==sha(master) and j['master_bytes']==master.stat().st_size,'actual author/independent reopen receipt')
   if a.mode=='reopen':need(j['proof']==ar['proof'],'independent actual static geometry and soil grade proof equality')
   need(j['schema']=='anuxeve.ginkgo.dec29.actual_v7_0404.living_native_canonical_static_specimen' and j['actual_current_source_composition_sha256']=='124714e4adf2c5488b1a69f4f24b7ec3b0ad43801f6fa95a046a874b25e75f44' and j['actual_held_original_axillary_actor_ids']==[83130,83131] and j['proof']['actual_native_source_leaf_count']==306 and j['proof']['actual_native_fullsize_retirement_target_count']==12 and j['proof']['actual_scoped_physical_target_count']==41 and j['proof']['actual_other_source_peers_not_globally_certified']==265 and j['proof']['actual_native_root_grade_rays']==1622 and j['proof']['actual_original_native_grass_blades']==2428 and j['proof']['actual_native_grass_base_rays']==4856 and j['proof']['actual_native_grain_projector_graph_verified'] and j['proof']['actual_native_full_portrait_camera_verified'] and j['proof']['actual_wood_key_sha256']=='e82473bf3e96f2ffed2752b9e863c2aaba4758403df19515b10183e7d4fd0d08' and j['actual_prior_native_master_sha256']==sha(prior) and dg['image_sha256']==sha(draft/'draft.png'),'actual original Ginkgo native geometry/grade and leaf source evidence')
   need((sha(prior_v2)if prior_v2.is_file()else None)==prior_v2_sha,'previous distinct V2 native preserved if it existed')
   r.update(master_sha256=sha(master),receipt_sha256=sha(receipt),prior_v2_master_if_present_sha256=prior_v2_sha)
  with (work/'guard.json').open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
  print(sha(work/'guard.json'),r['result'],flush=True)
  need(r['result']=='success','held native lane; preserve all files and stop')
if __name__=='__main__':main()
