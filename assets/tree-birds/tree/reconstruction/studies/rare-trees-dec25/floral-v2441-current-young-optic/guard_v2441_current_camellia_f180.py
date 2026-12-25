#!/usr/bin/env python3
"""Distinct exact current Camellia V244.1 whole-young f180 after the
actual old camera could not contain current source geometry. No old camera
render retry, root-only permit, fresh output, unchanged resource safety.
No binary upload, edits, or matched historical optical claim.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent
ENGINE=ROOT/'floral-v2441-local-preserve-reopen-prep'
RENDER=BASE/'render_v2441_current_camellia_whole_young_f180.py'
FAILED=BASE/'actual-old-camera-coverage-failure.json';PREVIOUS=ROOT/'floral-v2441-exact-young-optic'
PRIOR=ROOT/'floral-v241-matched-optical-prep/render_v241_matched_scout.py'
OLD_RENDER=ROOT/'floral-v23-anatomy-scout-prep/render_v23_anatomy_scout.py'
REOPEN_GUARD_SHA='4707f46ded46770060eade20af693a2e2ce2f51228544a2e1488bcb34c035c90'
RENDER_SHA='c655ccf8189edc71143538441128ae72826fb4ca8c50ad8585939d6183c4937a'
FAIL_SHA='f2135ef458521393d6d081b62e6aa2f6f542b7d8a131f5179dbef2165471395e'
PREVIOUS_GUARD_SHA='ebf939ca898b558e318ef1a0b7a1b93c99f0bf03a097b2f0920d5f60b1108d72'
PREVIOUS_RENDER_SHA='10116afa83d93cc769a0f73ff87c8e65a4fd46e6168d47758d05353296b3aee4'
PRIOR_SHA='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e'
OLD_RENDER_SHA='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
CAM_PRIOR_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
B={'camellia-japonica': {'taxon': 'Camellia japonica L.', 'name': 'Camellia-Japonica-Winter-Rose-v2.4.4.1-Limit-Surface-Branch-Tissue-Floor.blend', 'nodes': 44, 'axes': 2608, 'sites': 3739, 'support_samples': 7255, 'apical': 27, 'substantial': 25, 'branches': 396, 'near': 663, 'ledger': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', 'original': {'bytes': 30786474, 'sha256': '7af66015ee21810073557a69b5a7d91904b1058b77f871ffe7201c243fddfb93'}, 'clean': {'bytes': 28876126, 'sha256': 'ad8001168de181f2e68ed6227d50794c405507fcbe7731b4107169d3f517e6ee'}, 'author': {'bytes': 8063, 'sha256': '37fecfb4b9de04a1875dfa0d22df31ae8b945bd2b6e3f749fe76b4ccb2c1f3da'}, 'author_guard': {'bytes': 12196, 'sha256': 'c57075538cecd10109c85e549469e14818062a1c4ad80efd896a8528d492b87e'}, 'metadata': {'bytes': 1869, 'sha256': 'a6c223b679a90fd08a64b7bb96372b9d4dfe97c5f45928a37ba14170bd3ad249'}, 'reopen': {'bytes': 79335, 'sha256': 'd766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1'}, 'reopen_guard': {'bytes': 13094, 'sha256': '3d5defb3d732ea9ebdb2e80845d1d1617b5d78531c82bb61f6eeeb01c330155f'}, 'context_dir': 'native-v241-matched-local-whole-young-f0180', 'context_receipt': {'bytes': 2142, 'sha256': 'cbb29aa78e6ba6434afd39b727e2b678c30623d4a97d5785f73af5b141d55b43'}, 'context_image': {'bytes': 370317, 'sha256': '1408a0cc68e7b307edc130b69439b7e06de68ddb363c1d19c40c7416eb027e2e'}, 'permit': 'ROOT_COORDINATED_FLORAL_V2441_CAMELLIA_F0180_CURRENT_WHOLE_YOUNG_SCOUT_ONLY', 'camera': 'V2441 distinct current f180 Camellia whole young camera', 'historical_matched': False}}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_v2441_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA and sha(FAILED)==FAIL_SHA and sha(PREVIOUS/'guard_v2441_exact_whole_young_f180.py')==PREVIOUS_GUARD_SHA and sha(PREVIOUS/'render_v2441_whole_young_f180.py')==PREVIOUS_RENDER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_v2441_exact_local_reopen as G
def exact(p,row):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'exact local source/receipt pin changed')
def receipt(p,row):
 exact(p,row);need(p.stat().st_size<512*1024,'bounded readable receipt');return json.loads(p.read_bytes())
def pins(slug,src,reopen):
 G.pins(ENGINE)
 need(sha(ENGINE/'guard_v2441_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA and sha(FAILED)==FAIL_SHA and sha(PREVIOUS/'guard_v2441_exact_whole_young_f180.py')==PREVIOUS_GUARD_SHA and sha(PREVIOUS/'render_v2441_whole_young_f180.py')==PREVIOUS_RENDER_SHA,'exact reviewed render/native source changed')
 b=B[slug];root=ROOT/slug;name=b['name'];a=root/'native-v2441-limit-surface-author';c=root/'native-v2441-limit-surface-clean';r=root/'native-v2441-limit-surface-clean-reopen'
 need(src.is_absolute() and reopen.is_absolute() and src.resolve(strict=True)==(c/name).resolve(strict=True) and reopen.resolve(strict=True)==(r/'native-reopen-receipt.json').resolve(strict=True),'only exact local independently stock verified source')
 exact(a/name,b['original']);exact(src,b['clean'])
 aa=receipt(a/'native-source-receipt.json',b['author']);ag=receipt(a/'guard-receipt.json',b['author_guard']);m=receipt(c/'metadata-neutralization-receipt.json',b['metadata'])
 rr=receipt(reopen,b['reopen']);rg=receipt(r/'guard-receipt.json',b['reopen_guard'])
 need(set(x.name for x in r.iterdir())=={'native-reopen-receipt.json','guard-receipt.json'},'actual independent stock artifact set changed')
 # Require the exact actual clean master and original author custody, plus
 # the actual prior independent decoded equality and its original receipt.
 from v2441_actual_custody import actual_neutral,independent_stream_compare
 orig,meta=actual_neutral(slug,b['original']['sha256'],b['author']['sha256'],b['author_guard']['sha256'],src,b['clean']['sha256'],b['metadata']['sha256'])
 q=independent_stream_compare(slug,orig,src,meta)
 need(q==rr['actual_local_original_vs_neutral_independent_decoded_byte_identity'],'exact actual original vs local-neutral stock proof identity differs')
 p=rg['guard_proof'];w=p['guard']
 need(rg['species']==slug and rg['mode']=='reopen' and rg['source_pins']==G.PINS and rg['native_binary_sha256']==G.NATIVE_SHA and rg['output_files']=={'native-reopen-receipt.json':b['reopen']} and rg['actual_original_master_sha256']==b['original']['sha256']and rg['actual_neutral_master_sha256']==b['clean']['sha256'] and rg['actual_original_author_receipt_sha256']==b['author']['sha256']and rg['actual_original_author_guard_receipt_sha256']==b['author_guard']['sha256']and rg['actual_neutral_metadata_receipt_sha256']==b['metadata']['sha256']and rg['actual_native_corrected_source_support_count']==b['support_samples']and rg['exact_accepted_calibrated_native_ledger_sha256']==b['ledger']and rg['local_only'] is True and rg['remote_readback_verified'] is False,'full exact guarded independent source lineage differs')
 need(p['rc']==0 and 0<p['seconds']<G.WALL['reopen'] and p['peak_rss_kib']<G.RSS and p['min_host_kib']>=G.FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==G.AS and w['file_bytes']==G.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'previous exact independent stock guard outside original limits')
 wood=rr['whole_connected_skin'];j=rr['v24_native_juvenile_persistence'];a=rr['v2421_native_apical_emergence'];track=rr['actual_native_corrected_limit_support_track_receipt'];field=rr['v243_native_local_material_ground_proof'];census=a['actual_visible_native_stage_counts']['180'];branch=a['actual_native_existing_branch_flush_stage_counts']['180']
 need(rr['sha256']==b['clean']['sha256']and rr['editor_native']and rr['taxon']==b['taxon']and rr['axis_count']==b['axes']and rr['native_shoot_count']==b['sites'] and wood['connected_components']==1 and wood['boundary_edges']==0 and j['persistent_lower_wood_count']==6 and rr['v244_actual_limit_surface_support_verification']is True and a['exact_apical_ledger_sha256']==b['ledger']and a['real_native_nodes']==b['nodes'],'actual independently verified young anatomy absent')
 need(track['actual_location_rows_per_axis_total']==b['support_samples']and track['actual_support_count']==b['nodes'] and track['actual_all_visible_integer_source_frames_verified']and track['actual_old_body_sample_key_times_preserved']and field['native_chronological_attribute_metadata_json_scalar_exact']is True and field['native_source_grass_float32_coordinates_exact']is True and field['actual_same_existing_near_blades_converted']==b['near'] and field['native_actual_source_tissue_clock']['180']==180.,'actual physical track/chronological material/ground stock gate absent')
 need(census['actual_individual_visible']==b['apical'] and census['actual_individual_substantial_count']==b['substantial'] and branch['actual_existing_substantial_native_branch_cohorts']==b['branches'],'actual independently verified young living plant cohort identity differs')
 w180=[u for u in a['actual_native_inserted_petiole_witnesses']if u['frame']==180]
 need(len(w180)==len({u['node_id']for u in w180})==b['apical'] and all(.0001<=u['native_inserted_depth_m']<=.018 and u['native_exterior_leaf_extent_m']>.0025 for u in w180),'actual physical f180 visible individual insertion absent')
 ctx=root/b['context_dir'];old=receipt(ctx/'complete.json',b['context_receipt']);exact(ctx/'frame-0180.png',b['context_image'])
 need(any(x['frame']==180 and x['sha256']==b['context_image']['sha256']for x in old['outputs']),'actual historical image/receipt identity changed')
 fail=json.loads(FAILED.read_text());need(old['composition']['camera_signature']==CAM_PRIOR_SIG and old['source_frame']==180 and fail['coverage_failed']and fail['native_render_executed']is False and fail['accepted_frame']is False and fail['old_exact_camera_signature']==CAM_PRIOR_SIG and fail['actual_old_projection_ranges']['y'][1]>.975 and fail['original_local_clean_sha256']==b['clean']['sha256']and fail['independent_stock_sha256']==b['reopen']['sha256'] and not (root/'native-v2441-exact-local-whole-young-f0180').exists(),'actual prior old camera failed, no accepted image or retry')
 need(sha(root/'native-v2441-exact-local-whole-young-f0180-state/native-render-private.log')==fail['existing_private_failure_log_sha256'],'original failed optical log preservation differs')
 return q
def run(cmd,state):
 cpus=sorted(os.sched_getaffinity(0))[:2];need(len(cpus)==2,"two coordinated CPUs unavailable")
 env=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC",PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="2",MKL_NUM_THREADS="1",MALLOC_ARENA_MAX="2")
 for var,n in dict(HOME="home",TMPDIR="tmp",XDG_CACHE_HOME="cache",XDG_CONFIG_HOME="config",XDG_DATA_HOME="data",BLENDER_USER_CONFIG="blender-config",BLENDER_USER_SCRIPTS="blender-scripts").items():
  q=state/n;q.mkdir(mode=0o700);env[var]=str(q)
 launcher=[str(Path(sys.executable).resolve()),"-I","-B",str(Path(__file__).resolve()),"--_worker",",".join(map(str,cpus))]+cmd
 buf=bytearray();t=time.monotonic();minhost=G.host();peak=0;failure=None
 p=subprocess.Popen(launcher,env=env,cwd=state,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,close_fds=True,start_new_session=True)
 with selectors.DefaultSelector() as sel:
  sel.register(p.stdout,selectors.EVENT_READ);os.set_blocking(p.stdout.fileno(),False);eof=False
  try:
   while not eof or p.poll() is None:
    peak=max(peak,G.rss_kb(p.pid));minhost=min(minhost,G.host());need(peak<G.RSS,"conservative RSS cap crossed; stop, no retry")
    need(minhost>=G.FLOOR,"host memory floor crossed; stop, no retry")
    need(time.monotonic()-t<WALL,"render wall cap crossed; stop, no retry")
    for key,_ in sel.select(.08):
     try:b=os.read(key.fd,32768)
     except BlockingIOError:continue
     if b:buf.extend(b);need(len(buf)<=RAW,"native log hard cap")
     else:sel.unregister(key.fileobj);eof=True
    if eof and p.poll() is None:time.sleep(.08)
  except BaseException as e:
   failure=e;G.stop(p)
  finally:
   (state/"native-render-private.log").write_bytes(bytes(buf) if len(buf)<=131072 else bytes(buf[:65536])+b"\n[bounded middle omitted]\n"+bytes(buf[-65536:]))
 if failure:raise failure
 need(p.returncode==0,"native process failed; private evidence preserved, no retry")
 logs=buf.decode("utf-8","replace").splitlines()
 gs=[json.loads(l[len("GUARD_NATIVE_AUTHOR "):]) for l in logs if l.startswith("GUARD_NATIVE_AUTHOR ")]
 done=[l for l in logs if l.startswith("SEALED_NATIVE_FRAMES ")]
 need(len(gs)==1 and len(done)==1,"missing effective native guard or complete marker")
 g=gs[0];need(g["cpus"]==cpus and g["as_bytes"]==G.AS and g["file_bytes"]==G.FILE and g["blocked_syscalls"]==21 and g["socket_eperm_proofs"]==3,"effective resource/network guard mismatch")
 return dict(rc=0,seconds=round(time.monotonic()-t,3),peak_rss_kib=peak,min_host_kib=minhost,guard=g),int(done[0].split()[-1])
def main():
 if len(sys.argv)>2 and sys.argv[1]=='--_worker':
  G.worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=[v['permit']for v in B.values()],required=True);p.add_argument('--species',choices=sorted(B),required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',type=int,choices=(180,),required=True);p.add_argument('--shot',choices=('whole-young',),required=True)
 a=p.parse_args();slug=a.species;b=B[slug];q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();f=a.frames;shot=a.shot
 need(a.permit==b['permit']and a.reopen_sha256==b['reopen']['sha256'],'one exact species and f180 permit only')
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir()and not out.is_symlink()and not state.is_symlink(),'fresh output/state paths required; no retries')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and ENGINE not in out.parents and ENGINE not in state.parents,'nonoverlapping paths')
 root=ROOT/slug;prefix='native-v2441-current-local-whole-young-f0180'
 need(out.resolve()==(root/prefix).resolve()and state.resolve()==(root/(prefix+'-state')).resolve(),'fresh exact local shot-specific paths')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor')
 before=pins(slug,q,r);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(q.resolve()),'--sha256',b['clean']['sha256'],'--stock-receipt',str(r.resolve()),'--output',str(out),'--frames',str(f),'--species',slug,'--shot',shot,'--samples',str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:after=pins(slug,q,r)
 need(before==after,'exact source neutral byte custody changed')
 rec=out/'complete.json';need(rec.is_file()and not rec.is_symlink()and n==1,'one requested actual native frame required')
 j=json.loads(rec.read_bytes());o=j['composition']
 need(j['scene_sha256']==b['clean']['sha256']and j['original_local_stock_receipt_sha256']==b['reopen']['sha256']and j['species']==b['taxon']and j['shot']==shot and j['source_frame']==f and j['samples']==SAMPLES and j['denoiser']=='OPENIMAGEDENOISE'and j['width']==360 and j['height']==640 and j['original_visibility_unchanged']is True and j['no_scene_save']is True and j['camera']==b['camera'],'source/shot/render identity mismatch')
 pr=o['projection']
 need(re.fullmatch('[a-f0-9]{64}',o['camera_signature'])and pr['actual_fit_point_count']>20 and all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range')for x in pr[k])and pr['camera_lens_mm']==51.,'actual source composition coverage mismatch')
 need(o['actual_young_organ_instances_in_fit']>0 and o['actual_minor_wood_meshes_in_fit']>0 and o['actual_exposed_connected_body_points_in_projection']>1000 and o['actual_live_body_wood_bounds']['max_m'][2]>0 and 0<o['native_bark_age']<=1 and abs(o['actual_local_cambial_clock']-180)<2e-5,'actual rooted whole young geometry/age missing')
 need(o['exact_historical_camera_matched']is b['historical_matched']and o['old_contextual_actual_image_sha256']==b['context_image']['sha256']and o['old_source_receipt_sha256']==b['context_receipt']['sha256'],'historical optical provenance claim differs')
 need(o['old_expected_camera_signature']==CAM_PRIOR_SIG and o['camera_signature']!=CAM_PRIOR_SIG and o['prior_actual_coverage_failed']is True and o['actual_prior_failure_receipt_sha256']==FAIL_SHA and o['nominal_current_fit_margin']==.10 and o['prior_camera_calculated_x_y_ranges'][3]>.975 and o['actual_prior_view_actor_outside_coverage_counts'] and o['prior_camera_calculated_projection_extrema']['max_y']['actor'],'distinct current fit must retain prior actual failure/source identity, not claim same camera')
 leaf=o['actual_native_apical_individuals']
 need(o['actual_native_f180_individual_apical_count']==len(leaf)==len({x['node_id']for x in leaf})==b['apical']and o['actual_native_f180_substantial_apical_count']==sum(x['actual_native_scale']>.45 for x in leaf)==b['substantial']and o['actual_native_f180_substantial_retimed_existing_branch_count']==b['branches']and all(x['actual_native_scale']>.05 and .0001<=x['independent_stock_actual_wood_insertion_depth_m']<=.018 and x['independent_stock_actual_exterior_leaf_extent_m']>.0025 for x in leaf),'actual whole-young physical leaf evidence differs')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-0180.png'},'wrong actual native output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-0180.png'and qf.is_file()and not qf.is_symlink()and sha(qf)==v['sha256']and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb')as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',h[16:24])==(360,640)and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=slug,mode='scout',shot=shot,source_sha256=b['clean']['sha256'],reopen_receipt_sha256=b['reopen']['sha256'],reopen_guard_receipt_sha256=b['reopen_guard']['sha256'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,metadata_neutralization_receipt_sha256=b['metadata']['sha256'],actual_exact_historical_camera_matched=b['historical_matched'],camera_signature=o['camera_signature'],scope='LOCAL ONLY distinct current-fit Camellia V244.1 genuine whole-young f180, not matched historical camera. Direct pixel review required; no remote asset readback, upload, full lifecycle, production or app claim.')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
