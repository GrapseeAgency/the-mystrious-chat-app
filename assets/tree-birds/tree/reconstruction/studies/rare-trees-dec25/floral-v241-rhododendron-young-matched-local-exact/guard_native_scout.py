#!/usr/bin/env python3
"""LOCAL ONLY exact V241 Rhododendron young-only matched optical scout. Prior mature render RSS refusal preserved; no mature/fork-reference retry.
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
B={'species': 'rhododendron-arboreum', 'taxon': 'Rhododendron arboreum Sm.', 'axis_count': 3446, 'shoot_count': 4618, 'flower_count': 524, 'root_count': 7, 'visible_rib_ids': [2, 3, 5, 6], 'embedded_ids': [1, 4, 7], 'dominant_root_id': 5, 'clean_name': 'Rhododendron-Arboreum-Crimson-Corymb-v2.4.1-Surface-Laterals.blend', 'clean': {'bytes': 38533535, 'sha256': '129e41578ab3ffe049113638a137e5f0328899eb0a50d1b954b845d665aaede5'}, 'original': {'bytes': 45551856, 'sha256': '74ecce96b59e895ad0ac205b01dd74930c5b9a3bdc3a4d65c5b65b3d71349cbf'}, 'author_receipt': {'bytes': 5461, 'sha256': '7dd6174e8c6ef22807c1759032bd173333f25ad680d517fbac0b8dd7a4ba4e4f'}, 'author_guard': {'bytes': 4311, 'sha256': '300d0c51c6cbd65e4a7e6ef888c7db605dea049c9629e8350a06f14873de4639'}, 'metadata_receipt': {'bytes': 1641, 'sha256': '054284888192f24ff9fde975ab9344e80c1068658a79fc810a5e1bd228d355e0'}, 'reopen': {'bytes': 41991, 'sha256': '0c88df2b90131fa4094be84cedb20bfe6638edad0c6679118977143c1c5a1d4c'}, 'reopen_guard': {'bytes': 4119, 'sha256': '3bbb6a16be80bbb90bcbd8d07a2e45bc5106ee9ffb25be8121df6c6f0a791700'}, 'permit': 'ROOT_COORDINATED_FLORAL_V241_RHODODENDRON_YOUNG_MATCHED_LOCAL_SCOUT_ONLY', 'local_art_only': True, 'remote_readback_verified': False, 'prior_mature_scout_failure': {'bytes': 1738, 'sha256': 'caa7ffa941d82155330cde42123ff5f908acef55fdc8d4ccb98e30e4ec0ada2f'}, 'mature_native_render_held': True}
SHOTS={'whole-young': ((1,85,180),'V241 actual whole young developmental stage'), 'upper-leader': ((140,180),'V241 actual advancing leader and measured pioneer leaves')}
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
 need(aa['file']==name and aa['sha256']==B['original']['sha256'] and aa['size_bytes']==B['original']['bytes'] and aa['editable_axes']==B['axis_count'] and aa['open_flower_instances']==B['flower_count'] and aa['v24_same_adult_crown_and_root_source'] and aa['v241_actual_surface_seat_source'] and aa['v241_native_surface_support_count']==6 and aa['v24_native_individual_attached_leaf_count']==aa['v24_native_individual_fallen_leaf_count']==135 and aa['connected_cambial_skin']['connected_components']==1 and aa['connected_cambial_skin']['boundary_edges']==0,'actual author geometry provenance mismatch')
 m=receipt(c/'metadata-neutralization-receipt.json',B['metadata_receipt'])
 need(m['source_sha256']==B['original']['sha256'] and m['source_bytes']==B['original']['bytes'] and m['derivative_sha256']==B['clean']['sha256'] and m['derivative_bytes']==B['clean']['bytes'] and m['source_raw_bytes']==m['derivative_raw_bytes']==154407325 and m['source_raw_sha256']=='f26a7ac812d5b2ba85c03884fd449e8589bd55a00a9d296438867c023399a073' and m['derivative_raw_sha256']=='04fe272184a6c900b09b1ec3c5f9aec2910d09f3717e2d46e8d750afb415937c' and m['raw_equal_outside_exact_value'] and m['private_path_scan_clear'] and m['original_retained'] and m['sdna_structure']=='FileSelectParams' and m['sdna_field']=='char dir[1090]' and m['cleared_value_bytes']==103 and m['local_only'] and not m['remote_readback_verified'] and m['original_author_receipt_sha256']==B['author_receipt']['sha256'] and m['original_author_guard_receipt_sha256']==B['author_guard']['sha256'] and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA,'original-retained local metadata proof mismatch')
 # The subsequent independent local guard, not the prior metadata receipt,
 # establishes actual reopen success. No parts or remote claim exists.
 rr=receipt(reopen,B['reopen']);rg=receipt(r/'guard-receipt.json',B['reopen_guard']);guard_proof(rg,'reopen',{'native-reopen-receipt.json':B['reopen']})
 wood=rr['native_evaluated_welded_skin'];roots=rr['v22_actual_root_terrain_contact'];j=rr['v24_native_juvenile_persistence'];jp=rr['v241_native_surface_seated_laterals'];w=jp['actual_subdivided_surface_contact_witnesses']
 need(rr['sha256']==B['clean']['sha256'] and rr['editor_native'] and rr['taxon']==B['taxon'] and rr['axis_count']==B['axis_count'] and rr['native_shoot_count']==B['shoot_count'] and rr['native_flower_count']==B['flower_count'] and wood['connected_components']==1 and wood['boundary_edges']==0 and len(roots)==7 and all(x['distal_ring_max_clearance_m']<0 for x in roots.values()) and rr['v22_actual_root_contact_grid_nodes']==129*129 and len(rr['v22_native_bark_evidence'])==2 and rr['v23_native_litter_shells']==251 and rr['v23_min_native_midrib_ground_contact_samples_per_leaf']>=3 and rr['v23_native_curved_local_grass_blades']==228,'local reopened actual anatomy/ground/bark proof mismatch')
 visible=sorted(int(k) for k,v in roots.items() if v['above_ground_ring_count']>0);embedded=sorted(int(k) for k,v in roots.items() if not v['above_ground_ring_count'])
 need(visible==B['visible_rib_ids'] and embedded==B['embedded_ids'] and max(visible,key=lambda i:roots[str(i)]['visible_outer_radius_m'])==B['dominant_root_id'] and max(roots[str(i)]['visible_outer_radius_m'] for i in visible)>1.45*min(roots[str(i)]['visible_outer_radius_m'] for i in visible),'genuine independently reopened root hierarchy mismatch')
 need(j['persistent_lower_wood_count']==6 and j['native_attached_leaf_count']==j['native_fallen_leaf_count']==135 and len(j['actual_ground_contacts'])==135 and len(j['actual_handoff_witnesses'])==2 and jp['exact_existing_source_face_plans']==6 and jp['actual_native_cambial_support_track_max_error_m']<3e-6 and all(x['actual_native_trunk_surface_witness'] and  .0001<=x['physical_inserted_depth_m']<=.018 and (x['frame']<180 or x['exterior_radial_tip_extension_m']>.045) for x in w) and sum(x['frame']==85 for x in w)==4 and all(sum(x['frame']==f for x in w)==6 for f in (180,365,720)),'actual V241 juvenile surface/reopen proof mismatch')
 # Exact independently reopened Rhododendron actual first-flower native morph
 # geometry plus genuine evergreen broad annual state; do NOT claim the Camellia
 # full winter per-site proof also exists for Rhododendron.
 morph=rr['native_opening_surface_evidence'];states=rr['states']
 need(set(morph)=={'359','389'} and morph['359']['actual_modifier_open_fraction']<.5 and morph['389']['actual_modifier_open_fraction']>.98 and all(v['authored_corolla_vertex_differences']==13300 and v['actual_geometry_vertex_count']==23826 and v['evaluated_shape_error_m']<3e-6 for v in morph.values()),'actual independent true bell surface unfolding proof absent')
 need(states['180']['open_corolla_instances']==states['180']['resting_buds']==0 and states['407']['evergreen_cohorts']==2971 and states['407']['open_corolla_instances']==524 and states['533']['fruit']==175 and states['648']['evergreen_cohorts']==2971 and states['648']['open_corolla_instances']==0 and states['648']['resting_buds']==524 and states['720']['evergreen_cohorts']==2971 and states['720']['open_corolla_instances']==524,'actual independent Rhododendron evergreen/macro-phenology proof missing')
 fpath=root/'v23-root-contact-local-scout-failure.json';prior=receipt(fpath,B['prior_mature_scout_failure'])
 need(prior['source_frame']==365 and prior['supervisor_exit_reported']==1 and 'RSS cap crossed' in prior['stop_reason_reported'] and prior['original_rss_cap_kib']==G.RSS and prior['accepted_native_frame_count']==0 and prior['native_retry'] is False and prior['remote_readback_verified'] is False and B['mature_native_render_held'],'prior actual mature RSS failure/hold provenance missing')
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
 else:raise RuntimeError('mature fork-reference or other unreviewed native scope held')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-%04d.png'%f},'wrong actual native frame output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-%04d.png'%f and qf.is_file() and not qf.is_symlink() and sha(qf)==v['sha256'] and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb') as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',h[16:24])==(360,640) and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=B['species'],mode='scout',shot=shot,source_sha256=B['clean']['sha256'],reopen_receipt_sha256=B['reopen']['sha256'],reopen_guard_receipt_sha256=B['reopen_guard']['sha256'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,metadata_neutralization_receipt_sha256=B['metadata_receipt']['sha256'],mature_native_render_held=True,prior_mature_failure_receipt_sha256=B['prior_mature_scout_failure']['sha256'],scope='LOCAL ONLY V241 one actual native young whole/apical frame. Earlier mature RSS refusal retained; no mature render. Direct pixel review still required, no remote readback, upload, film or app claim')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
