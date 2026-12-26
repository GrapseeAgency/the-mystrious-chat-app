#!/usr/bin/env python3
"""Exact actual V246 Camellia single selected growing floral seat macro scout.
Distinct physical source with true chronological ghost-bud removal,
exact prior historical camera only, no source edits/fallback or native
retry. Same previous renderer worker/resources. Root-only explicit permit.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent
ENGINE=ROOT/'floral-v246-local-preserve-reopen-prep'
ZOOM=BASE/'render_v246_camellia_flower_seat_zoom.py'
PRIOR=ROOT/'floral-v241-matched-optical-prep/render_v241_matched_scout.py'
OLD_RENDER=ROOT/'floral-v23-anatomy-scout-prep/render_v23_anatomy_scout.py'
REOPEN_GUARD_SHA='2e1c9b6305f395a172b59606d3b281e65853b218b60a8884d5cd6271bb5cde55'
ZOOM_SHA='4b32c4a82ea38af051e04471530cf63cdf0fb945c989501b0767e44130fc5b6d'
PRIOR_SHA='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e'
OLD_RENDER_SHA='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
CAM_PRIOR_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
B={'camellia-japonica': {'taxon': 'Camellia japonica L.', 'name': 'Camellia-Japonica-Winter-Rose-v2.4.6-Cambial-Unions-Growing-Flower-Seats.blend', 'nodes': 44, 'axes': 2608, 'sites': 3739, 'support_samples': 7255, 'apical': 27, 'substantial': 25, 'branches': 396, 'near': 663, 'ledger': '1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644', 'original': {'bytes': 30980106, 'sha256': 'db253447e169514db180b6526b4b96a30cd8770971e11d7ed15c8a4b2122e37d'}, 'clean': {'bytes': 29109710, 'sha256': '19bf280710d2b1c3602df9f773940b4ff5e69191c02f210cd40ca0cac1318cb5'}, 'author': {'bytes': 12321, 'sha256': '7672c456fdb07ac402bb2955acc6d1622854ad492e6ecd0c08b7fef233f09922'}, 'author_guard': {'bytes': 18809, 'sha256': '26865722635f0b2b4ef0a9ea731a17a162cab4a3ad0d1504ed4c51d89fd49197'}, 'metadata': {'bytes': 2342, 'sha256': '397de5b3e40a70e4bae815f35780c0dd0fd7b005e9d41626565f882712ddc899'}, 'reopen': {'bytes': 211746, 'sha256': '217f2b4e3bc23d4e4bcd388f5b9e9f0f71b3e285fa7cfc6dfce6da074a837988'}, 'reopen_guard': {'bytes': 20887, 'sha256': '8dea7035c456e453000bff17b9a0b07a9948cf44b04600e2b4a97335688b9804'}, 'context_dir': 'native-v245-exact-local-whole-young-f0180', 'context_receipt': {'bytes': 27301, 'sha256': 'fd0c46b082b7204a5d20189a3e5644e967716b6bd0fe1282bcf99b5c629538d8'}, 'context_image': {'bytes': 383663, 'sha256': '7203f6f8cf011196760cc8466c842cd30945bb784d0f02775d9cdd0c687816a3'}, 'historical_matched': False, 'new_branch_nodes': 17, 'new_branch_keys': 2935, 'new_branch_ledger': '35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174', 'new_visible': 7, 'new_substantial': 7, 'actual_v246_growing_bud_support_actor_count': 199, 'actual_v246_optimized_mixed_seam_source_count': 20}}
PERMITS={308: 'ROOT_COORDINATED_FLORAL_V246_CAMELLIA_FLOWER_SEAT_F0308_ONLY', 315: 'ROOT_COORDINATED_FLORAL_V246_CAMELLIA_FLOWER_SEAT_F0315_ONLY', 333: 'ROOT_COORDINATED_FLORAL_V246_CAMELLIA_FLOWER_SEAT_F0333_ONLY'}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_v246_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(ZOOM)==ZOOM_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_v246_exact_local_reopen as G
def exact(p,row):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'exact local source/receipt pin changed')
def receipt(p,row):
 exact(p,row);need(p.stat().st_size<512*1024,'bounded readable receipt');return json.loads(p.read_bytes())
def pins(slug,src,reopen):
 G.pins(ENGINE)
 need(sha(ENGINE/'guard_v246_exact_local_reopen.py')==REOPEN_GUARD_SHA and sha(ZOOM)==ZOOM_SHA and sha(PRIOR)==PRIOR_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'exact reviewed render/native source changed')
 b=B[slug];root=ROOT/slug;name=b['name'];a=root/'native-v246-cambial-union-growing-flower-author';c=root/'native-v246-cambial-union-growing-flower-clean';r=root/'native-v246-cambial-union-growing-flower-clean-reopen'
 need(src.is_absolute() and reopen.is_absolute() and src.resolve(strict=True)==(c/name).resolve(strict=True) and reopen.resolve(strict=True)==(r/'native-reopen-receipt.json').resolve(strict=True),'only exact local independently stock verified source')
 exact(a/name,b['original']);exact(src,b['clean'])
 aa=receipt(a/'native-source-receipt.json',b['author']);ag=receipt(a/'guard-receipt.json',b['author_guard']);m=receipt(c/'metadata-neutralization-receipt.json',b['metadata'])
 rr=receipt(reopen,b['reopen']);rg=receipt(r/'guard-receipt.json',b['reopen_guard'])
 need(set(x.name for x in r.iterdir())=={'native-reopen-receipt.json','guard-receipt.json'},'actual independent stock artifact set changed')
 # Require the exact actual clean master and original author custody, plus
 # the actual prior independent decoded equality and its original receipt.
 from v246_actual_custody import actual_neutral,independent_stream_compare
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
 ctx=root/b['context_dir'];old=receipt(ctx/'complete.json',b['context_receipt']);exact(ctx/'frame-0180.png',b['context_image'])
 need(any(x['frame']==180 and x['sha256']==b['context_image']['sha256']for x in old['outputs']),'actual historical image/receipt identity changed')
 if b['historical_matched']:need(old['composition']['camera_signature']==CAM_PRIOR_SIG and old['source_frame']==180,'exact same historical Cam optical view missing')
 need(rr['v246_actual_optimized_mixed_seam_count']==rg['actual_v246_exact_new_mixed_seam_source_count']==20 and rr['v246_independent_actual_native_full_control_mesh_topology']and rg['actual_v246_growing_bud_physical_actor_count']==rr['v246_actual_native_growing_floral_bud_proof']['actual_native_dynamic_support_actor_count']==199 and rr['v246_actual_native_growing_floral_bud_proof']['actual_source_requested_site']==1726 and rr['v246_actual_native_growing_floral_bud_proof']['actual_max_source_bud_attachment_position_error_m']<3e-6,'actual independently accepted new V246 physical source missing')
 w=rr['v246_actual_native_growing_floral_bud_proof']['actual_native_physical_contact_witnesses']
 need([v['actual_source_frame']for v in w]==[308,315,333]and all(v['actual_native_axial_gap_beyond_true_donor_tip_m']<.0005 and v['actual_native_bud_radial_position_m']<=v['actual_native_current_donor_radius_m']+.0005 for v in w),'actual requested three real native physical zoom witnesses absent')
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
  G.worker([int(x)for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--permit',choices=list(PERMITS.values()),required=True);p.add_argument('--species',choices=sorted(B),required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',type=int,choices=tuple(PERMITS),required=True);p.add_argument('--shot',choices=('flower-seat',),required=True)
 args=p.parse_args();slug=args.species;b=B[slug];src=Path(args.input);r=Path(args.reopen_receipt);out=Path(args.output).absolute();state=Path(args.state).absolute();f=args.frames;shot=args.shot
 need(args.permit==PERMITS[f] and args.reopen_sha256==b['reopen']['sha256'],'exact one species and selected one-frame scope required')
 need(not out.exists() and not state.exists() and out.parent.is_dir()and state.parent.is_dir()and not out.is_symlink()and not state.is_symlink(),'fresh output/state paths required; no retries')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and ENGINE not in out.parents and ENGINE not in state.parents,'nonoverlapping paths')
 root=ROOT/slug;prefix='native-v246-local-flower-seat-1726-f%04d'%f
 need(out.resolve()==(root/prefix).resolve() and state.resolve()==(root/(prefix+'-state')).resolve(),'exact fresh selected local optics path')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor')
 before=pins(slug,src,r);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(ZOOM),'--','--input',str(src.resolve()),'--sha256',b['clean']['sha256'],'--stock-receipt',str(r.resolve()),'--output',str(out),'--frames',str(f),'--species',slug]
 cmd+=['--stock-sha256',b['reopen']['sha256'],'--revision','v246']
 try:proof,n=run(cmd,state)
 finally:after=pins(slug,src,r)
 need(before==after,'exact local source neutral byte custody changed')
 rec=out/'complete.json';need(rec.is_file()and not rec.is_symlink()and n==1,'exact one selected native frame required')
 j=json.loads(rec.read_bytes());need(j['scene_sha256']==b['clean']['sha256'] and j['source_frame']==f and j['samples']==SAMPLES and j['denoiser']=='OPENIMAGEDENOISE' and j['width']==360 and j['height']==640 and j['original_visibility_unchanged'] and j['no_scene_save'],'actual exact single local optical scene/output source differs')
 need(j['actual_stock_receipt_sha256']==b['reopen']['sha256'] and j['species']==slug and j['revision']=='v246'and j['actual_site_index']==1726 and j['actual_axis_id']==2087 and j['source_same_age_reference_frame']==333,'actual requested selected existing source flower donor site differs')
 pr=j['projection'];signature=j['camera_signature'];need(re.fullmatch('[a-f0-9]{64}',signature) and pr['actual_fit_point_count']>20 and all(.025<=v<=.975 for k in ('projected_x_range','projected_y_range')for v in pr[k])and pr['camera_lens_mm']==61. and 0<=j['same_site_camera_reference_view_index']<12 and len(j['same_site_reference_ray_hits'])==3 and j['same_site_reference_ray_hits'][0]>=1 and sum(j['same_site_reference_ray_hits'][1:])>=2,'actual genuine fixed-site reference visible composition coverage differs')
 o=j['actual_current_source_contact'];w=j['independent_stock_same_native_source_contact_witness']
 stock=json.loads(r.read_bytes());expected=next(x for x in stock['v246_actual_native_growing_floral_bud_proof']['actual_native_physical_contact_witnesses']if x['actual_source_frame']==f)
 need(w==expected and o['actual_frame']==f and o['actual_site_axis']==2087 and o['actual_native_bud_visible'] and 0<o['actual_visible_bud_scale']<=1.00001 and o['actual_native_axial_gap_beyond_true_wood_tip_m']<.0005 and o['actual_native_radial_position_m']<=o['actual_native_true_wood_interpolated_radius_m']+.0005 and abs(o['actual_native_current_wood_extent_m']-w['actual_native_current_wood_length_m'])<3e-6 and abs(o['actual_native_axial_gap_beyond_true_wood_tip_m']-w['actual_native_axial_gap_beyond_true_donor_tip_m'])<3e-6 and abs(o['actual_native_radial_position_m']-w['actual_native_bud_radial_position_m'])<3e-6 and abs(o['actual_visible_bud_scale']-w['actual_native_bud_scale'])<3e-6,'actual real selected swelling-bud donor pose disagrees with independent native physical contact')
 need(0<=j['actual_source_fold_fraction']<=1.00001 and (j['actual_source_fold_fraction']<1e-5 if f<333 else abs(j['actual_source_fold_fraction']-.06)<3e-6),'actual true closed-to-starting corolla morph differs')
 png='frame-%04d.png'%f
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json',png},'wrong exact single native optical output set')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name==png and qf.is_file()and not qf.is_symlink() and sha(qf)==v['sha256']and qf.stat().st_size==v['size_bytes'],'actual native PNG byte seal mismatch')
 with qf.open('rb')as handle:h=handle.read(24)
 need(h[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack('>2I',h[16:24])==(360,640)and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual native raster/output cap mismatch')
 g=dict(species=slug,mode='scout',shot=shot,frames=[f],source_sha256=b['clean']['sha256'],reopen_receipt_sha256=b['reopen']['sha256'],reopen_guard_receipt_sha256=b['reopen_guard']['sha256'],frame_receipt_sha256=sha(rec),guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,metadata_neutralization_receipt_sha256=b['metadata']['sha256'],actual_exact_historical_camera_matched=False,camera_signature=signature,scope='Exact V246 LOCAL ONLY one actual selected native optical image; direct pixel review still required. No remote source/asset readback, upload, full lifecycle, production or app claim.')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+chr(10));print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
