#!/usr/bin/env python3
"""LOCAL ONLY actual exact V241 Camellia matched young/fork optical scout.
One individually authorized shot/frame. Keep all original source and privacy
restrictions. No binary transfer or remote readback, no native retry, no
geometry/camera bake back to saved master. Requires explicit root grant.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
ENGINE=BASE.parent/'floral-v241-juvenile-surface-seats'
RENDER=BASE.parent/'floral-v241-matched-optical-prep'/'render_v241_matched_scout.py'
OLD_RENDER=BASE.parent/'floral-v23-anatomy-scout-prep'/'render_v23_anatomy_scout.py'
AUTHOR_GUARD_SHA='974a28433f1e19f9cb5f1da1165b3b88f3d034b672688a81eaa69fb2f68eeb62'
RENDER_SHA='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e'
OLD_RENDER_SHA='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
B={'species': 'camellia-japonica', 'taxon': 'Camellia japonica L.', 'axis_count': 2608, 'shoot_count': 3739, 'flower_count': 559, 'root_count': 6, 'visible_rib_ids': [3, 4, 6], 'embedded_ids': [1, 2, 5], 'dominant_root_id': 4, 'clean_name': 'Camellia-Japonica-Winter-Rose-v2.4.1-Surface-Laterals.blend', 'clean': {'bytes': 27647294, 'sha256': '79b875e561a7c7ea0356d0f176e940e7a53a2a301930e6d400280acbcfb1ac9c'}, 'original': {'bytes': 29500639, 'sha256': 'ceb30c1eee77948310964418723332765a5c57da427254c8296d7c6e9d8ab2ba'}, 'author_receipt': {'bytes': 5427, 'sha256': 'e07aba6f11db32bb0da5b23bde7c6593b77a6d55705fcd8fc1f24f3e9d2d1157'}, 'author_guard': {'bytes': 4300, 'sha256': '484536c8b0a70da4f80a3640c020f8509d33d4eb0c07eab71bb9638ad8c31c4a'}, 'metadata_receipt': {'bytes': 1622, 'sha256': '9d8b6a9f55de177a75b1d85bb94912d4721239bcf16a8483784d11600f5b7f00'}, 'reopen': {'bytes': 35305, 'sha256': '987d36c22c33f033a201463b9257a86d610b94066a5b13ff8dbe5667c5807e63'}, 'reopen_guard': {'bytes': 4114, 'sha256': '3e705e9185d191e4b71f0f517b984590a8d2d6ce75f67cd20887ea027dadc3ea'}, 'permit': 'ROOT_COORDINATED_FLORAL_V241_CAMELLIA_MATCHED_LOCAL_SCOUT_ONLY', 'local_art_only': True, 'remote_readback_verified': False}
SHOTS={'whole-young': ((1,85,180),'V241 actual whole young developmental stage'), 'upper-leader': ((140,180,205),'V241 actual advancing leader and measured pioneer leaves'), 'matched-lower-fork': ((140,180,365),'V241 matched fixed lower welded fork')}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_native_v241.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_native_v241 as G

def exact(p,row):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'exact local source/receipt pin changed')
def receipt(p,row):
 exact(p,row);need(p.stat().st_size<512*1024,'bounded readable receipt');return json.loads(p.read_bytes())
def guard_proof(g,mode,outputs):
 p=g['guard_proof'];w=p['guard']
 need(g['species']==B['species'] and g['mode']==mode and g['source_pins']==G.PINS and g['native_binary_sha256']==G.NATIVE_SHA and g['output_files']==outputs,'native provenance mismatch')
 need(p['rc']==0 and 0<p['seconds']<G.WALL[mode] and p['peak_rss_kib']<G.RSS and p['min_host_kib']>=G.FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==G.AS and w['file_bytes']==G.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'previous exact guard outside bounds')
def pins(src,reopen):
 G.pins(ENGINE)
 need(sha(ENGINE/'guard_native_v241.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(OLD_RENDER)==OLD_RENDER_SHA,'reviewed render or native source changed')
 root=BASE.parent/B['species'];name=B['clean_name'];a=root/'native-v241-surface-laterals-author';c=root/'native-v241-surface-laterals-clean';r=root/'native-v241-surface-laterals-clean-reopen'
 need(src.resolve()==(c/name).resolve() and reopen.resolve()==(r/'native-reopen-receipt.json').resolve(),'only actual exact local input and reopen paths')
 exact(a/name,B['original']);exact(src,B['clean'])
 aa=receipt(a/'native-source-receipt.json',B['author_receipt']);ag=receipt(a/'guard-receipt.json',B['author_guard'])
 guard_proof(ag,'author',{name:B['original'],'native-source-receipt.json':B['author_receipt']})
 need(aa['file']==name and aa['sha256']==B['original']['sha256'] and aa['size_bytes']==B['original']['bytes'] and aa['editable_axes']==B['axis_count'] and aa['open_flower_instances']==B['flower_count'] and aa['v24_same_adult_crown_and_root_source'] and aa['v241_actual_surface_seat_source'] and aa['v241_native_surface_support_count']==6 and aa['v24_native_individual_attached_leaf_count']==aa['v24_native_individual_fallen_leaf_count']==56 and aa['connected_cambial_skin']['connected_components']==1 and aa['connected_cambial_skin']['boundary_edges']==0,'actual author geometry provenance mismatch')
 m=receipt(c/'metadata-neutralization-receipt.json',B['metadata_receipt'])
 need(m['source_sha256']==B['original']['sha256'] and m['source_bytes']==B['original']['bytes'] and m['derivative_sha256']==B['clean']['sha256'] and m['derivative_bytes']==B['clean']['bytes'] and m['source_raw_bytes']==m['derivative_raw_bytes']==112444080 and m['source_raw_sha256']=='9c27ad59d56c1e032d01fb5a7beae765143b026ae61d31245e8eb03e7b33eacf' and m['derivative_raw_sha256']=='ae34503b40106ccb9c75bc14c375022491756a3282fe03a852cc87176b8d5356' and m['raw_equal_outside_exact_value'] and m['private_path_scan_clear'] and m['original_retained'] and m['sdna_structure']=='FileSelectParams' and m['sdna_field']=='char dir[1090]' and m['cleared_value_bytes']==99 and m['local_only'] and not m['remote_readback_verified'] and m['original_author_receipt_sha256']==B['author_receipt']['sha256'] and m['original_author_guard_receipt_sha256']==B['author_guard']['sha256'] and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA,'original-retained local metadata proof mismatch')
 # The subsequent independent local guard, not the prior metadata receipt,
 # establishes actual reopen success. No parts or remote claim exists.
 rr=receipt(reopen,B['reopen']);rg=receipt(r/'guard-receipt.json',B['reopen_guard']);guard_proof(rg,'reopen',{'native-reopen-receipt.json':B['reopen']})
 wood=rr['native_evaluated_welded_skin'];roots=rr['v22_actual_root_terrain_contact'];j=rr['v24_native_juvenile_persistence'];jp=rr['v241_native_surface_seated_laterals'];w=jp['actual_subdivided_surface_contact_witnesses']
 need(rr['sha256']==B['clean']['sha256'] and rr['editor_native'] and rr['taxon']==B['taxon'] and rr['axis_count']==B['axis_count'] and rr['native_shoot_count']==B['shoot_count'] and rr['native_flower_count']==B['flower_count'] and wood['connected_components']==1 and wood['boundary_edges']==0 and len(roots)==6 and all(x['distal_ring_max_clearance_m']<0 for x in roots.values()) and rr['v22_actual_root_contact_grid_nodes']==129*129 and len(rr['v22_native_bark_evidence'])==2 and rr['v23_native_litter_shells']==250 and rr['v23_min_native_midrib_ground_contact_samples_per_leaf']>=3 and rr['v23_native_curved_local_grass_blades']==255,'local reopened actual anatomy/ground/bark proof mismatch')
 visible=sorted(int(k) for k,v in roots.items() if v['above_ground_ring_count']>0);embedded=sorted(int(k) for k,v in roots.items() if not v['above_ground_ring_count'])
 need(visible==B['visible_rib_ids'] and embedded==B['embedded_ids'] and max(visible,key=lambda i:roots[str(i)]['visible_outer_radius_m'])==B['dominant_root_id'] and max(roots[str(i)]['visible_outer_radius_m'] for i in visible)>1.45*min(roots[str(i)]['visible_outer_radius_m'] for i in visible),'genuine independently reopened root hierarchy mismatch')
 need(j['persistent_lower_wood_count']==6 and j['native_attached_leaf_count']==j['native_fallen_leaf_count']==56 and len(j['actual_ground_contacts'])==56 and len(j['actual_handoff_witnesses'])==2 and jp['exact_existing_source_face_plans']==6 and jp['actual_native_cambial_support_track_max_error_m']<3e-6 and all(x['actual_native_trunk_surface_witness'] and  .0001<=x['physical_inserted_depth_m']<=.018 and (x['frame']<180 or x['exterior_radial_tip_extension_m']>.045) for x in w) and sum(x['frame']==85 for x in w)==4 and all(sum(x['frame']==f for x in w)==6 for f in (180,365,720)),'actual V241 juvenile surface/reopen proof mismatch')
 need(rr['camellia_winter_native_cohorts']['648']['complete_per_site_native_comparison'] and rr['camellia_winter_native_cohorts']['720']['complete_per_site_native_comparison'],'independent winter phenology gates missing')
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
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=[B['permit']],required=True);p.add_argument('--species',choices=[B['species']],required=True);p.add_argument('--mode',choices=['scout'],required=True)
 for n in ('input','reopen-receipt','reopen-sha256','output','state'):p.add_argument('--'+n,required=True)
 p.add_argument('--frames',type=int,required=True);p.add_argument('--shot',choices=sorted(SHOTS),required=True)
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();f=a.frames;shot=a.shot
 need(f in SHOTS[shot][0] and a.reopen_sha256==B['reopen']['sha256'],'exact one approved shot/frame/receipt only')
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),'fresh output/state paths required')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and ENGINE not in out.parents and ENGINE not in state.parents,'nonoverlapping paths')
 root=BASE.parent/B['species'];prefix='native-v241-matched-local-%s-f%04d'%(shot,f)
 need(out.resolve()==(root/prefix).resolve() and state.resolve()==(root/(prefix+'-state')).resolve(),'fresh exact shot-specific local paths only')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor');pins(q,r);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(q.resolve()),'--sha256',B['clean']['sha256'],'--output',str(out),'--frames',str(f),'--species',B['species'],'--shot',shot,'--samples',str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,r)
 rec=out/'complete.json';need(rec.is_file() and n==1,'one requested actual native frame required');j=json.loads(rec.read_bytes());o=j['composition']
 need(j['scene_sha256']==B['clean']['sha256'] and j['species']==B['taxon'] and j['shot']==shot and j['source_frame']==f and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE' and j['width']==360 and j['height']==640 and j['original_visibility_unchanged'] and j['no_scene_save'] and j['camera']==SHOTS[shot][1],'source/shot/render identity mismatch')
 need(re.fullmatch('[a-f0-9]{64}',o['camera_signature']) and o['projection']['actual_fit_point_count']>20 and all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range') for x in o['projection'][k]),'actual source composition coverage mismatch')
 if shot=='whole-young':
  need(o['actual_young_organ_instances_in_fit']>0 and o['actual_live_body_wood_bounds']['max_m'][2]>0 and 0<o['native_bark_age']<=1,'actual whole young geometry missing')
 elif shot=='upper-leader':
  need(o['actual_apex_world_m'][2]>0 and len(o['actual_visible_nearby_pioneer_sites'])>0 and all(v['actual_native_scale']>.05 for v in o['actual_visible_nearby_pioneer_sites']),'native apex/pioneer geometry absent')
 else:
  need(o['same_camera_frames']==[140,180,365] and o['source_branch_axis']==7 and o['source_branch_birth']==94 and o['source_branch_end']==141 and o['actual_target_branch_surface_hits']>=1 and o['actual_target_trunk_surface_hits']>=2,'actual matched fork visible geometry missing')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-%04d.png'%f},'wrong actual native frame output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-%04d.png'%f and qf.is_file() and not qf.is_symlink() and sha(qf)==v['sha256'] and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb') as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',h[16:24])==(360,640) and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=B['species'],mode='scout',shot=shot,source_sha256=B['clean']['sha256'],reopen_receipt_sha256=B['reopen']['sha256'],reopen_guard_receipt_sha256=B['reopen_guard']['sha256'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,metadata_neutralization_receipt_sha256=B['metadata_receipt']['sha256'],scope='LOCAL ONLY V241 one actual native matched young/apical/fork frame; direct pixel review still required, no remote readback, upload, film or app claim')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
