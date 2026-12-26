#!/usr/bin/env python3
"""Exact local current V24731 Camellia f180 matched prior actual V245.
Actual accepted native cambial-age/owner physical proof required, exact
historical camera only, no source edits/refit/crop, no retry or transfer.
Original reviewed optical resource supervisor unchanged. Root-only.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent
ENGINE=ROOT/'floral-v24731-local-preserve-reopen-prep'
RENDER=BASE/'render_v24731_camellia_exact_whole_young_f180.py'
PRIOR=ROOT/'floral-v241-matched-optical-prep/render_v241_matched_scout.py'
OLD_RENDER=ROOT/'floral-v23-anatomy-scout-prep/render_v23_anatomy_scout.py'
REOPEN_GUARD_SHA='fe02d4ae73bdf7fd5f0d8a082554e8a873598f3b369780112c570b12a1b52ad5'
RENDER_SHA='83e6e56d76f76070a40c4852b826e10abd78e4abc8df4a11f5069724a302e318'
PRIOR_SHA='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e'
OLD_RENDER_SHA='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
CAM_PRIOR_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
B={'camellia-japonica': {'taxon': 'Camellia japonica L.', 'name': 'Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend', 'nodes': 44, 'axes': 2608, 'sites': 3739, 'support_samples': 7255, 'apical': 27, 'substantial': 25, 'branches': 396, 'near': 663, 'ledger': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', 'original': {'bytes': 31125158, 'sha256': '420db835f00587b0c1673456cef85d23ef6d50364274a38c07d67f19d14eb14e'}, 'clean': {'bytes': 29247343, 'sha256': '39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb'}, 'author': {'bytes': 18778, 'sha256': '1496241ae92f7e1365faba8eda15e6596c4a94a135a5a33a35ef67eaba84e01a'}, 'author_guard': {'bytes': 23247, 'sha256': 'e013b954152b2ffabcf70edd8eb99248979f75e3d5fa2d34f75f639290305be8'}, 'metadata': {'bytes': 2708, 'sha256': '22cb392fdfbcf8b1aa155f49f2326fb3146e867d9fa725079360d4388cbabd2a'}, 'reopen': {'bytes': 220425, 'sha256': 'd9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23'}, 'reopen_guard': {'bytes': 25794, 'sha256': 'a4d335ea0833b5331fa7ef293fcb3c514ffe069c19ab5c754dc4e2503bc307eb'}, 'context_dir': 'native-v245-exact-local-whole-young-f0180', 'context_receipt': {'bytes': 27301, 'sha256': 'fd0c46b082b7204a5d20189a3e5644e967716b6bd0fe1282bcf99b5c629538d8'}, 'context_image': {'bytes': 383663, 'sha256': '7203f6f8cf011196760cc8466c842cd30945bb784d0f02775d9cdd0c687816a3'}, 'permit': 'ROOT_COORDINATED_FLORAL_V24731_CAMELLIA_F0180_EXACT_HISTORICAL_WHOLE_YOUNG_ONLY', 'camera': 'V24731 exact historical f180 Camellia whole young camera', 'historical_matched': True, 'new_branch_nodes': 17, 'new_branch_keys': 2935, 'new_branch_ledger': '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174', 'new_visible': 7, 'new_substantial': 7}}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_v24731_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_v24731_exact_local_reopen as G
def exact(p,row):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'exact local source/receipt pin changed')
def receipt(p,row):
 exact(p,row);need(p.stat().st_size<512*1024,'bounded readable receipt');return json.loads(p.read_bytes())
def pins(slug,src,reopen):
 G.pins(ENGINE)
 need(sha(ENGINE/'guard_v24731_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'exact reviewed render/native source changed')
 b=B[slug];root=ROOT/slug;name=b['name'];a=root/'native-v24731-living-cambium-owner-author';c=root/'native-v24731-living-cambium-owner-clean';r=root/'native-v24731-living-cambium-owner-clean-reopen'
 need(src.is_absolute() and reopen.is_absolute() and src.resolve(strict=True)==(c/name).resolve(strict=True) and reopen.resolve(strict=True)==(r/'native-reopen-receipt.json').resolve(strict=True),'only exact local independently stock verified source')
 exact(a/name,b['original']);exact(src,b['clean'])
 aa=receipt(a/'native-source-receipt.json',b['author']);ag=receipt(a/'guard-receipt.json',b['author_guard']);m=receipt(c/'metadata-neutralization-receipt.json',b['metadata'])
 rr=receipt(reopen,b['reopen']);rg=receipt(r/'guard-receipt.json',b['reopen_guard'])
 need(set(x.name for x in r.iterdir())=={'native-reopen-receipt.json','guard-receipt.json'},'actual independent stock artifact set changed')
 # Require the exact actual clean master and original author custody, plus
 # the actual prior independent decoded equality and its original receipt.
 from v24731_actual_custody import actual_neutral,independent_stream_compare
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
 need(rg['actual_v245_fixed_branch_source_ledger_sha256']==b['new_branch_ledger']and rg['actual_v245_branch_source_nodes']==b['new_branch_nodes']and rg['actual_v245_branch_support_keys']==b['new_branch_keys']and rg['actual_v245_f180_visible_future_buds']==0,'actual complete current V245 independently physical source receipt differs')
 cb=rr['v245_actual_native_chronological_bud_proof'];br=rr['v245_actual_native_branch_leaf_proof'];bt=rr['actual_native_v245_branch_support_full_track_receipt']
 need(cb['actual_native_young_bud_census']['180']['actual_visible_buds']==0 and cb['actual_native_young_bud_census']['180']['actual_before_birth_visible_buds']==0 and cb['actual_original_corolla_fruit_and_unfold_key_tracks_exact']and br['exact_actual_branch_source_ledger_sha256']==b['new_branch_ledger']and bt['actual_location_rows_per_axis_total']==b['new_branch_keys']and br['actual_native_young_branch_leaf_counts']['180']=={'actual_visible_branch_leaves':b['new_visible'],'actual_substantial_branch_leaves':b['new_substantial']},'actual current source zero ghost buds/new fixed branch leaves absent')
 actual=rr['v24731_actual_native_independent_body_and_owner_motion'];body=actual['actual_independent_native_all_body_float32_keys_verified'];need(rr['v24731_actual_native_source_mature_root_identity'] and rr['v24731_actual_new_early_pose_overlay_count']==rg['actual_v24731_extra_native_early_pose_witness_count']==5 and body['actual_native_all_shape_coord_bytes_equal_exact_source'] and body['actual_native_full_body_shape_frame_count']==rg['actual_v24731_independent_full_native_float32_body_key_count']==56 and actual['actual_native_unique_owner_track_count']==rg['actual_v24731_native_owner_group_count']==60 and actual['actual_native_original_source_axes_count']==122 and actual['actual_native_original_curve_actor_count']==65 and actual['actual_native_original_shoot_seat_actor_count']==79 and actual['actual_exact_mature_zero_translation_verified'],'exact actual new accepted age-local body/owner evidence missing')
 ctx=root/b['context_dir'];old=receipt(ctx/'complete.json',b['context_receipt']);exact(ctx/'frame-0180.png',b['context_image'])
 need(old['scene_sha256']=='aaf211f59651730a5a6433d4c3ad7050ad92e95dfe9a3bbd7fd8f290a83f2f57' and old['composition']['exact_historical_camera_matched'],'actual previous V245 comparison source/camera differs')
 need(any(x['frame']==180 and x['sha256']==b['context_image']['sha256']for x in old['outputs']),'actual historical image/receipt identity changed')
 if b['historical_matched']:need(old['composition']['camera_signature']==CAM_PRIOR_SIG and old['source_frame']==180,'exact same historical Cam optical view missing')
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
 root=ROOT/slug;prefix='native-v24731-exact-local-whole-young-f0180'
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
 if b['historical_matched']:need(o['old_expected_camera_signature']==o['camera_signature']==CAM_PRIOR_SIG,'exact previous same-age Cam camera mismatch')
 else:need(o['old_expected_camera_signature']is None,'Rhodo historical context cannot be labelled exact camera match')
 need(o['prior_actual_v245_live_body_wood_bounds']==json.loads((ROOT/slug/b['context_dir']/'complete.json').read_text())['composition']['actual_live_body_wood_bounds'] and all(abs(v-(a-b0))<1e-9 for k in ('min_m','max_m')for v,a,b0 in zip(o['actual_v24731_minus_v245_body_bounds_delta_m'][k],o['actual_live_body_wood_bounds'][k],o['prior_actual_v245_live_body_wood_bounds'][k])),'actual changed young body measured comparison missing')
 leaf=o['actual_native_apical_individuals']
 need(o['actual_native_f180_individual_apical_count']==len(leaf)==len({x['node_id']for x in leaf})==b['apical']and o['actual_native_f180_substantial_apical_count']==sum(x['actual_native_scale']>.45 for x in leaf)==b['substantial']and o['actual_native_f180_substantial_retimed_existing_branch_count']==b['branches']and all(x['actual_native_scale']>.05 and .0001<=x['independent_stock_actual_wood_insertion_depth_m']<=.018 and x['independent_stock_actual_exterior_leaf_extent_m']>.0025 for x in leaf),'actual whole-young physical leaf evidence differs')
 nb=o['actual_native_v245_branch_individuals']
 need(o['actual_f180_visible_resting_buds']==0 and o['actual_native_v245_branch_visible']==len(nb)==len({x['node_id']for x in nb})==b['new_visible']and o['actual_native_v245_branch_substantial']==sum(x['actual_native_scale']>.45 for x in nb)==b['new_substantial']and all(.0001<=x['independent_stock_actual_wood_insertion_depth_m']<=.018 and x['independent_stock_actual_exterior_leaf_extent_m']>.0025 for x in nb),'actual optical new source fixed branch individuals / zero false future buds differ')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-0180.png'},'wrong actual native output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-0180.png'and qf.is_file()and not qf.is_symlink()and sha(qf)==v['sha256']and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb')as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',h[16:24])==(360,640)and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=slug,mode='scout',shot=shot,source_sha256=b['clean']['sha256'],reopen_receipt_sha256=b['reopen']['sha256'],reopen_guard_receipt_sha256=b['reopen_guard']['sha256'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,metadata_neutralization_receipt_sha256=b['metadata']['sha256'],actual_exact_historical_camera_matched=b['historical_matched'],camera_signature=o['camera_signature'],scope='LOCAL ONLY V24731 single actual native whole-young f180 exact prior V245 historical-camera optical evidence; direct pixel review still required. No remote source/asset readback, upload, full lifecycle, production or app claim.')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
