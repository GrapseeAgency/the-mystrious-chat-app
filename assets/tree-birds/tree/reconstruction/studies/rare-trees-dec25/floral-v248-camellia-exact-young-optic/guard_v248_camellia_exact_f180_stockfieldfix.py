#!/usr/bin/env python3
"""Root-only Cam V248 exact native f180 art comparison, additive stock receipt field correction. No previous guard rerun.
Exact same actual V24731 Cam historical camera and unchanged original
woody geometry. Require actual observed exact new V248 local stock proof;
no predicted stock receipt, fallback, retry, scene save or transfer.
Original reviewed 420s CPU OIDN render supervisor and all resource caps.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent;ENGINE=ROOT/'floral-v24731-local-preserve-reopen-prep';LOCAL=ROOT/'floral-v248-local-preserve-reopen-prep'
RENDER=BASE/'render_v248_camellia_exact_whole_young_f180.py';OLD_GUARD=ROOT/'floral-v24731-camellia-exact-young-optic/guard_v24731_camellia_exact_f180.py'
RENDER_SHA='5b9b79011e082332d4b49dc22d64b409cffb0a1426df0f147195d47e4dc48b6c';OLD_GUARD_SHA='e08ee1c4f250623f1e793b76e3e3c48216a005d85d16d95139d53bf261f33b2d'
ORIGINAL_ENGINE_SHA='fe02d4ae73bdf7fd5f0d8a082554e8a873598f3b369780112c570b12a1b52ad5';NEW_STOCK_GUARD_SHA='4e1ac546f5cef6d4c4e0030163aabeef59e43c5dabd5fae7aad54598efe81a0c'
NATIVE_SHA='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
CAM_SIG='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96'
SPECIES='camellia-japonica';TAXON='Camellia japonica L.';NAME='Camellia-Japonica-Winter-Rose-v2.4.8-Living-Shade-Understory.blend';PERMIT='ROOT_COORDINATED_FLORAL_V248_CAMELLIA_F0180_STOCKFIELD_FIX_ONLY'
PREVIOUS='39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb';PREVIOUS_STOCK='d9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23';PREVIOUS_GUARD='a4d335ea0833b5331fa7ef293fcb3c514ffe069c19ab5c754dc4e2503bc307eb'
ORIGINAL='a5142cfb0a2b79b387f5ef25ce6f35b6f399ea62c770fb795cb2dc8c8e1b680a';AUTHOR='748597f54562970ba3971e32c98464f3bf2644e035ef00ed6f0491d51de97a67';AUTHOR_GUARD='92d7f68dc070d7b4adbcd8c05d9fb42bcadd34f0b97b156866f16b189a572b35'
CLEAN='41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128';META='b305ec9e17a82e82e262411268cf7df44b706b19c98f5057eec62fe13342e1a8'
CONTEXT='9f611610cff5988e50df677907559c898ef5eeb78206df1002f5e618db3c9216';CONTEXT_IMAGE='961b3b3fbaae03deabd239e50daf00b620b2811404da1133efb46a4129b3b0bd'
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(OLD_GUARD)==OLD_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(ENGINE/'guard_v24731_exact_local_reopen.py')==ORIGINAL_ENGINE_SHA and sha(LOCAL/'guard_v248_exact_local_reopen.py')==NEW_STOCK_GUARD_SHA,'exact prior reviewed optical/native source guard changed')
sys.path.insert(0,str(ENGINE));import guard_v24731_exact_local_reopen as G
sys.path.insert(0,str(LOCAL));from v248_actual_local_custody import actual_neutral,independent_stream_compare,exact_json
def pins(src,r,rsha,gsha):
 G.pins(ENGINE)
 need(sha(OLD_GUARD)==OLD_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(LOCAL/'guard_v248_exact_local_reopen.py')==NEW_STOCK_GUARD_SHA,'reviewed exact local native source/render changed')
 root=ROOT/SPECIES;expected=root/'native-v248-living-shade-understory-clean'/NAME;expectedr=root/'native-v248-living-shade-understory-clean-reopen'/'native-reopen-receipt.json'
 need(src==expected and r==expectedr and src.is_file()and not src.is_symlink()and sha(src)==CLEAN and src.stat().st_size==36505420,'exact current actual V248 neutral source required')
 need(rsha=='0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981' and gsha=='33d597af897cfe49f77c5facc2f13f48fb17db5dd96e50df6b2c9cf08b49747f','exact already observed actual current V248 native stock and guard receipts required')
 rr=exact_json(r,rsha);rg=exact_json(r.with_name('guard-receipt.json'),gsha)
 need(rg['species']==SPECIES and rg['mode']=='reopen'and rg['local_only']is True and rg['remote_readback_verified']is False and rg['native_binary_sha256']==NATIVE_SHA and rg['actual_neutral_master_sha256']==rr['sha256']==CLEAN and rg['actual_original_master_sha256']==ORIGINAL and rg['actual_author_receipt_sha256']==AUTHOR and rg['actual_author_guard_receipt_sha256']==AUTHOR_GUARD and rg['actual_metadata_receipt_sha256']==META and rg['actual_prior_stock_master_sha256']==PREVIOUS and rg['actual_prior_stock_receipt_sha256']==PREVIOUS_STOCK and rg['actual_prior_stock_guard_sha256']==rr['v248_actual_prior_native_stock_guard_receipt_sha256']==PREVIOUS_GUARD and rr['v248_actual_prior_native_source_sha256']==PREVIOUS and rr['v248_actual_prior_native_stock_receipt_sha256']==PREVIOUS_STOCK and rg['output_files']=={r.name:dict(bytes=r.stat().st_size,sha256=rsha)},'actual new independent native stock receipt/custody mismatch')
 p=rg['guard_proof'];w=p['guard'];need(p['rc']==0 and 0<p['seconds']<G.WALL['reopen'] and p['peak_rss_kib']<G.RSS and p['min_host_kib']>=G.FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==G.AS and w['file_bytes']==G.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual complete stock effective resource/network guard differs')
 orig,m=actual_neutral(SPECIES,ORIGINAL,AUTHOR,AUTHOR_GUARD,PREVIOUS,PREVIOUS_STOCK,PREVIOUS_GUARD,src,CLEAN,META);q=independent_stream_compare(SPECIES,orig,src,m)
 need(q==rr['actual_v248_local_original_vs_neutral_independent_decoded_byte_identity'],'original/native neutral source actual custody not exact prior stock proof')
 c=rr['v248_actual_new_native_groundcover_stock_proof'];need(rr['editor_native']and rr['taxon']==TAXON and rr['v248_actual_prior_all_original_full_native_verification_witnesses_match_exactly']and rr['v248_actual_prior_original_native_scene_inventory_match']and rg['actual_all_original_native_physical_witnesses_identical']and rg['actual_original_native_scene_inventory_identical']and rg['actual_new_real_ground_blade_count']==c['actual_native_new_true_blades']==8200 and rg['actual_new_native_shape_key_count']==6 and c['actual_native_all_six_shape_coordinate_bytes_match']and c['actual_native_source_shape_key_float32_hashes']==m['actual_new_rooted_grass_shape_key_hashes']and c['actual_native_selected_evaluated_physical_witnesses']['actual_native_intermediate_frame']==rg['actual_new_native_intermediate_frame']==132 and c['actual_original_rooted_soil_grass_objects_present']and c['actual_native_exact_growth_senescence_shape_key_times'],'exact actual all retained native original body and six new rooted true grass shape stages missing')
 ctx=root/'native-v24731-exact-local-whole-young-f0180';old=exact_json(ctx/'complete.json',CONTEXT);need(sha(ctx/'frame-0180.png')==CONTEXT_IMAGE and old['scene_sha256']==PREVIOUS and old['source_frame']==180 and old['composition']['camera_signature']==CAM_SIG and old['outputs'][0]['sha256']==CONTEXT_IMAGE,'actual previous V24731 exact matched camera and image source differs')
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=[PERMIT],required=True);p.add_argument('--species',choices=[SPECIES],required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','reopen-guard-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',type=int,choices=[180],required=True);p.add_argument('--shot',choices=['whole-young'],required=True)
 a=p.parse_args();src=Path(a.input).absolute();rp=Path(a.reopen_receipt).absolute();out=Path(a.output).absolute();state=Path(a.state).absolute();root=ROOT/SPECIES;prefix='native-v248-exact-local-whole-young-f0180-stockfieldfix'
 need(out==root/prefix and state==root/(prefix+'-state')and not out.exists()and not state.exists()and out.parent.is_dir()and state.parent.is_dir()and not out.is_symlink()and not state.is_symlink(),'exact separate fresh scope')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same existing source render host/disk floor')
 before=pins(src,rp,a.reopen_sha256,a.reopen_guard_sha256);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(src),'--sha256',CLEAN,'--stock-receipt',str(rp),'--stock-sha256',a.reopen_sha256,'--output',str(out),'--frames','180','--species',SPECIES,'--shot','whole-young','--samples','24']
 try:proof,count=run(cmd,state)
 finally:after=pins(src,rp,a.reopen_sha256,a.reopen_guard_sha256)
 need(before==after and count==1,'actual source custody changed or wrong frame count')
 rec=out/'complete.json';j=json.loads(rec.read_text());o=j['composition'];pr=o['projection'];need(j['scene_sha256']==CLEAN and j['original_local_stock_receipt_sha256']==a.reopen_sha256 and j['source_frame']==180 and j['species']==TAXON and j['shot']=='whole-young'and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE'and j['width']==360 and j['height']==640 and j['no_scene_save']and j['original_visibility_unchanged']and j['camera']=='V248 exact historical f180 Camellia whole young camera','genuine actual current source shot identity differs')
 need(o['exact_historical_camera_matched']and o['camera_signature']==o['old_expected_camera_signature']==CAM_SIG and o['old_contextual_actual_image_sha256']==CONTEXT_IMAGE and o['old_source_receipt_sha256']==CONTEXT and all(abs(v)<3e-6 for k in ('min_m','max_m')for v in o['actual_v248_minus_v24731_body_bounds_delta_m'][k])and pr['actual_fit_point_count']>20 and all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range')for x in pr[k])and pr['camera_lens_mm']==51.,'exact original tree full projection/camera/body unchanged')
 need(o['actual_young_organ_instances_in_fit']>0 and o['actual_minor_wood_meshes_in_fit']>0 and o['actual_exposed_connected_body_points_in_projection']>1000 and o['actual_live_body_wood_bounds']['max_m'][2]>0 and 0<o['native_bark_age']<=1 and abs(o['actual_local_cambial_clock']-180)<2e-5,'actual existing rooted whole young anatomy missing')
 leaf=o['actual_native_apical_individuals'];nb=o['actual_native_v245_branch_individuals'];need(o['actual_native_f180_individual_apical_count']==len(leaf)==len({x['node_id']for x in leaf})==27 and o['actual_native_f180_substantial_apical_count']==sum(x['actual_native_scale']>.45 for x in leaf)==25 and o['actual_native_f180_substantial_retimed_existing_branch_count']==396 and all(x['actual_native_scale']>.05 and .0001<=x['independent_stock_actual_wood_insertion_depth_m']<=.018 and x['independent_stock_actual_exterior_leaf_extent_m']>.0025 for x in leaf),'actual prior source true physically seated young leaves missing')
 need(o['actual_f180_visible_resting_buds']==0 and len(nb)==len({x['node_id']for x in nb})==o['actual_native_v245_branch_visible']==o['actual_native_v245_branch_substantial']==7 and all(.0001<=x['independent_stock_actual_wood_insertion_depth_m']<=.018 and x['independent_stock_actual_exterior_leaf_extent_m']>.0025 for x in nb),'actual old source fixed true branch foliage/bud chronology differs')
 c=o['actual_new_real_understory_in_matched_camera'];need(c['actual_native_new_real_blades']==8200 and c['actual_native_new_physical_vertices']==90200 and c['actual_native_new_real_faces']==41000 and c['actual_potential_new_grass_blade_count_in_camera_frustum_not_occlusion']>0 and c['actual_f180_true_average_blade_vertical_extent_m']>.025 and c['actual_no_grass_added_to_tree_projection_fit'],'actual real new native plant geometry absent in original historical camera')
 need(len(j['outputs'])==1 and set(x.name for x in out.iterdir())=={'complete.json','frame-0180.png'},'wrong actual native output roster')
 f=out/'frame-0180.png';v=j['outputs'][0];need(v['frame']==180 and v['file']==f.name and f.is_file()and not f.is_symlink()and sha(f)==v['sha256']and f.stat().st_size==v['size_bytes'],'actual PNG exact file receipt differs')
 with f.open('rb')as h:b=h.read(24)
 need(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',b[16:24])==(360,640)and f.stat().st_size<=MAX_OUTPUT_BYTES,'native actual raster/output limit mismatch')
 x=dict(species=SPECIES,mode='scout',shot='whole-young',source_sha256=CLEAN,reopen_receipt_sha256=a.reopen_sha256,reopen_guard_receipt_sha256=a.reopen_guard_sha256,frame_receipt_sha256=sha(rec),frames=[180],guard_proof=proof,bytes=f.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,actual_exact_historical_camera_matched=True,actual_same_original_v24731_body_bounds=True,actual_new_ground_plant_frustum_candidate_count=c['actual_potential_new_grass_blade_count_in_camera_frustum_not_occlusion'],camera_signature=CAM_SIG,scope='LOCAL ONLY actual V248 new genuine rooted undergrowth native whole-young f180 direct pixel art review, same accepted prior tree. No remote/app/final quality claim.')
 (state/'render-guard-receipt.json').write_text(json.dumps(x,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(x),flush=True)
if __name__=='__main__':main()
