#!/usr/bin/env python3
"""LOCAL ONLY Rhododendron V2.3 root contact optical anatomy linked-corolla scout. Actual local
metadata-neutralization and native reopen passed. Binary remote transfer
was denied; no remote readback or transfer is attempted or implied. Root
must separately grant this exact native guard. No auto-retry.
"""
import argparse,hashlib,json,os,re,selectors,shutil,struct,subprocess,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
ENGINE=BASE.parent/'floral-pair-engine-v2.3-root-ribs'
RENDER=BASE/'render_linked_corolla_scout.py'
OPTIMIZER=BASE/'static_corolla_instances.py'
AUTHOR_GUARD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
RENDER_SHA='269fc262c3bbb35e6a3bf6d3496f610504940a4f1e0ceb00079c19c441e9eb33'
OPTIMIZER_SHA='b7f73026fa73ab5a9b06f76d7aa780bb3e798355b911c11a1c352938794c9d40'
B={'species': 'rhododendron-arboreum', 'taxon': 'Rhododendron arboreum Sm.', 'axis_count': 3446, 'shoot_count': 4618, 'flower_count': 524, 'root_count': 7, 'visible_rib_count': 4, 'visible_rib_ids': [2, 3, 5, 6], 'embedded_ids': [1, 4, 7], 'dominant_root_id': 5, 'clean_name': 'Rhododendron-Arboreum-Crimson-Corymb-v2.3-Root-Ribs.blend', 'clean_bytes': 36423064, 'clean_sha': '73bc30f363a4efe5cd6734b6175c37d7a0c52933607c2ea83744e2ebbc1dacd0', 'original': {'bytes': 43224280, 'sha256': 'e78ff4033693ceeb1d58381a468e196074d1f6d9d778bbb0666b35e9bada908d'}, 'author_receipt': {'bytes': 4778, 'sha256': 'd8d639c02e3fef9a7265d2d3c5b83499b0978116bc68f3a9e1dfbb90bdc53f1b'}, 'author_guard': {'bytes': 2235, 'sha256': 'e4dac4b8534fae3a7acd623ad2803c01afcbe780e742a3403948aad866e2d726'}, 'metadata_receipt': {'bytes': 1217, 'sha256': 'ee8b495650310e78daa1cfa3bd8a13e547d8052b105677b2e330634fba3e64a3'}, 'parts_manifest': {'bytes': 2042, 'sha256': '15c613059769f920dbfbaa4277577df1a24651e0a8e576aa3c8afd5b74b7c9eb'}, 'local_preservation_manifest': {'bytes': 2565, 'sha256': '7d18dc06abe67086c850ed0282122e8d3d3ef9b8df4e19ae09333b8268c80af2'}, 'reopen_bytes': 8257, 'reopen_sha': '410d73d91b6f1f4f1c2e68c1a4a36e32a40bd94dcf67f21d7a29be0b60c51d05', 'reopen_guard_bytes': 2051, 'reopen_guard_sha': 'a2ed761a2dd07da9ac2eb649a301c212a43ab9f2c7a852569c0c7dbb0655906c', 'shot': 'root-contact', 'frame': 365, 'camera_name': 'V23 native living root contact', 'permit': 'ROOT_COORDINATED_FLORAL_V23_RHODODENDRON_LINKED_COROLLA_LOCAL_SCOUT_ONLY', 'local_art_only': True, 'remote_readback_verified': False, 'prior_failed_scout_guard_sha256': 'e48958e80b2f2946f5162363b025ca2afa89616432424c6971f3f2e5c2b28d00', 'prior_failed_scout_failure_receipt_sha256': 'caa7ffa941d82155330cde42123ff5f908acef55fdc8d4ccb98e30e4ec0ada2f', 'exact_linked_corolla_candidate': True}
WALL=420;RAW=16*1024**2;MAX_OUTPUT_BYTES=120*1024**2;SAMPLES=24
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
need(sha(ENGINE/'guard_native_author.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(OPTIMIZER)==OPTIMIZER_SHA,'exact reviewed native guard/render source changed')
sys.path.insert(0,str(ENGINE));import guard_native_author as G

def local_preservation(src,reopen):
 # Local-only source custody proof; no network, additional packaging, or output
 # repair. Keep the denied remote transfer separate from local artistic review.
 root=BASE.parent/B['species'];name=B['clean_name'];author=root/'native-v23-root-ribs';clean=root/'native-v23-root-ribs-clean';parts=root/'native-v23-root-ribs-clean-parts'
 need(src.resolve()==(clean/name).resolve() and reopen.resolve()==(root/'native-v23-root-ribs-clean-reopen/native-reopen-receipt.json').resolve(),'local exact source and local reopen only')
 def exact(p,row):
  need(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'original/local source custody pin changed')
 def receipt(p,row):
  exact(p,row);need(p.stat().st_size<512*1024,'receipt bound');return json.loads(p.read_bytes())
 exact(author/name,B['original']);ar=receipt(author/'native-source-receipt.json',B['author_receipt']);ag=receipt(author/'guard-receipt.json',B['author_guard'])
 m=receipt(clean/'metadata-neutralization-receipt.json',B['metadata_receipt']);pm=receipt(parts/'scene-parts.manifest.json',B['parts_manifest']);lm=receipt(root/'v23-native-portable-preservation-manifest.json',B['local_preservation_manifest'])
 ap=ag['guard_proof'];aw=ap['guard']
 need(ag['species']==B['species'] and ag['mode']=='author' and ag['source_pins']==G.PINS and ag['native_binary_sha256']==G.NATIVE_SHA and ag['output_files'][name]==B['original'] and ag['output_files']['native-source-receipt.json']==B['author_receipt'] and ap['rc']==0 and 0<ap['seconds']<240 and ap['peak_rss_kib']<G.RSS and ap['min_host_kib']>=G.FLOOR and len(set(aw['cpus']))==2 and aw['as_bytes']==G.AS and aw['file_bytes']==G.FILE and aw['blocked_syscalls']==21 and aw['socket_eperm_proofs']==3,'exact local native author guard provenance mismatch')
 need(ar['file']==name and ar['size_bytes']==B['original']['bytes'] and ar['sha256']==B['original']['sha256'] and ar['v23_root_rib_source'] and ar['editable_axes']==B['axis_count'] and ar['open_flower_instances']==B['flower_count'] and ar['connected_cambial_skin']['connected_components']==1 and ar['connected_cambial_skin']['boundary_edges']==0,'local native author scene proof mismatch')
 need(m['source_sha256']==B['original']['sha256'] and m['source_bytes']==B['original']['bytes'] and m['derivative_sha256']==B['clean_sha'] and m['derivative_bytes']==B['clean_bytes'] and m['raw_equal_outside_exact_value'] and m['private_path_scan_clear'] and m['original_retained'] and m['sdna_structure']=='FileSelectParams' and m['sdna_field']=='char dir[1090]' and m['source_raw_bytes']==m['derivative_raw_bytes'],'exact metadata-only local preservation proof mismatch')
 need(pm['species']==B['species'] and pm['file']==name and pm['size_bytes']==B['clean_bytes'] and pm['sha256']==B['clean_sha'] and pm['local_reassembly_sha256']==B['clean_sha'] and pm['reassembled_decoded_bytes']==m['derivative_raw_bytes'] and pm['reassembled_decoded_sha256']==m['derivative_raw_sha256'] and pm['reassembled_decode_matches_exact_clean_derivative'] is True,'local part manifest mismatch')
 rows=pm['parts'];need(len(rows)==6 and [r['file'] for r in rows]==[name+'.part-%03d'%i for i in range(1,7)],'exact local part order');need(set(p.name for p in parts.iterdir())=={'scene-parts.manifest.json',*[r['file'] for r in rows]},'unexpected local part entries')
 # Reread real local ordered parts and authenticate continuity, without writing
 # or sending any binary. The master itself is hash-pinned again below.
 h=hashlib.sha256();total=0
 for r in rows:
  p=parts/r['file'];need(0<r['size_bytes']<=6*1024**2,'local part bound');exact(p,{'bytes':r['size_bytes'],'sha256':r['sha256']});b=p.read_bytes();h.update(b);total+=len(b)
 need(total==B['clean_bytes'] and h.hexdigest()==B['clean_sha'],'local exact part concatenation mismatch')
 expected=[(author/'native-source-receipt.json',B['author_receipt']),(author/'guard-receipt.json',B['author_guard']),(clean/'metadata-neutralization-receipt.json',B['metadata_receipt'])]+[(parts/r['file'],{'bytes':r['size_bytes'],'sha256':r['sha256']}) for r in rows]+[(parts/'scene-parts.manifest.json',B['parts_manifest'])]
 need(lm['files']==[dict(file=p.relative_to(BASE.parent).as_posix(),**v) for p,v in expected],'local preservation receipt path or hash mismatch')

def pins(src,reopen):
 local_preservation(src,reopen)
 failure=BASE.parent/B['species']/'v23-root-contact-local-scout-failure.json';need(failure.is_file() and sha(failure)==B['prior_failed_scout_failure_receipt_sha256'],'prior actual failed scout receipt retained')
 G.pins(ENGINE);need(sha(ENGINE/'guard_native_author.py')==AUTHOR_GUARD_SHA and sha(RENDER)==RENDER_SHA and sha(OPTIMIZER)==OPTIMIZER_SHA,'pinned source changed')
 need(src.is_file() and not src.is_symlink() and src.name==B['clean_name'] and src.stat().st_size==B['clean_bytes'] and sha(src)==B['clean_sha'],'exact clean master mismatch')
 need(reopen.is_file() and not reopen.is_symlink() and reopen.stat().st_size==B['reopen_bytes'] and sha(reopen)==B['reopen_sha'],'exact independent native reopen receipt mismatch')
 gpath=reopen.with_name('guard-receipt.json');need(gpath.is_file() and not gpath.is_symlink() and gpath.stat().st_size==B['reopen_guard_bytes'] and sha(gpath)==B['reopen_guard_sha'],'exact independent native guard receipt mismatch')
 g=json.loads(gpath.read_bytes());rr=json.loads(reopen.read_bytes());proof=g['guard_proof'];w=proof['guard'];wood=rr['native_evaluated_welded_skin'];roots=rr['v22_actual_root_terrain_contact']
 need(g['species']==B['species'] and g['mode']=='reopen' and g['native_binary_sha256']==G.NATIVE_SHA and g['source_pins']==G.PINS and g['output_files']['native-reopen-receipt.json']=={'bytes':B['reopen_bytes'],'sha256':B['reopen_sha']},'native reopen provenance mismatch')
 need(proof['rc']==0 and proof['seconds']<150 and proof['peak_rss_kib']<G.RSS and proof['min_host_kib']>=G.FLOOR and len(w['cpus'])==2 and w['as_bytes']==G.AS and w['file_bytes']==G.FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'prior reopen guard out of bounds')
 need(rr['sha256']==B['clean_sha'] and rr['editor_native'] and rr['taxon']==B['taxon'] and rr['axis_count']==B['axis_count'] and rr['native_shoot_count']==B['shoot_count'] and rr['native_flower_count']==B['flower_count'] and wood['connected_components']==1 and wood['boundary_edges']==0 and len(roots)==B['root_count'] and all(x['distal_ring_max_clearance_m']<0 for x in roots.values()) and rr['v22_actual_root_contact_grid_nodes']==129*129 and len(rr['v22_native_bark_evidence'])==2 and sum(x['above_ground_ring_count']>0 for x in roots.values())==B['visible_rib_count'] and rr['v23_native_litter_shells']>0 and rr['v23_min_native_midrib_ground_contact_samples_per_leaf']>=3 and rr['v23_native_curved_local_grass_blades']>0,'actual native V2.3 anatomy/root/soil/bark verification required')
 visible=sorted(int(k) for k,v in roots.items() if v['above_ground_ring_count']>0)
 embedded=sorted(int(k) for k,v in roots.items() if not v['above_ground_ring_count'])
 need(visible==B['visible_rib_ids'] and embedded==B['embedded_ids'] and max(visible,key=lambda i:roots[str(i)]['visible_outer_radius_m'])==B['dominant_root_id'] and max(roots[str(i)]['visible_outer_radius_m'] for i in visible)>1.45*min(roots[str(i)]['visible_outer_radius_m'] for i in visible),'exact actual stock root hierarchy mismatch')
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
 p.add_argument('--frames',choices=[str(B['frame'])],required=True);p.add_argument('--camera',choices=[B['shot']],required=True)
 a=p.parse_args();q=Path(a.input);r=Path(a.reopen_receipt);out=Path(a.output).absolute();state=Path(a.state).absolute();f=B['frame'];need(a.reopen_sha256==B['reopen_sha'],'exact independent receipt pin required')
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),'fresh output/state paths required')
 need(out!=state and out not in state.parents and state not in out.parents and BASE not in out.parents and BASE not in state.parents and ENGINE not in out.parents and ENGINE not in state.parents,'nonoverlapping paths')
 root=BASE.parent/B['species'];need(out.resolve()==(root/'native-v23-linked-corolla-local-scout').resolve() and state.resolve()==(root/'native-v23-linked-corolla-local-scout-state').resolve(),'fresh exact local-only output/state required')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'host/disk safety floor');pins(q,r);state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(RENDER),'--','--input',str(q.resolve()),'--sha256',B['clean_sha'],'--output',str(out),'--frames',str(f),'--species',B['species'],'--camera',B['shot'],'--samples',str(SAMPLES)]
 try:proof,n=run(cmd,state)
 finally:pins(q,r)
 rec=out/'complete.json';need(rec.is_file() and n==1,'one requested actual native frame required');j=json.loads(rec.read_bytes());need(j['scene_sha256']==B['clean_sha'] and j['species']==B['taxon'] and j['shot']==B['shot'] and j['source_frame']==f and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE' and j['width']==360 and j['height']==640 and j['original_visibility_unchanged'] and j['no_scene_save'] and j['camera']==B['camera_name'] and j['v23_metric_micro_albedo'] is True,'source/shot/render identity mismatch')
 if B['shot'] in ('root-contact','root-union'):need(j['composition']['root_axes_with_visible_surface_witness']>=2 and len(j['composition']['actual_above_soil_surface_rib_ids'])==B['visible_rib_count'] and j['composition']['dominant_root_distal_visible_ray_hits']>0 and len(j['composition']['root_ground_witnesses'])==B['root_count'],'actual native root visual witness failure')
 lp=j['exact_linked_corolla_proof'];need(lp['source_frame']==365 and lp['original_native_corolla_objects']==524 and lp['original_visible_corollas']==186 and lp['original_hidden_corollas']==338 and lp['verified_actual_collection_instances']==524 and lp['exact_native_corolla_groups']==lp['exact_native_geometries_verified'] and 0<lp['exact_native_corolla_groups']<=120 and lp['exact_visible_native_corolla_groups']<186*.66 and lp['exact_world_matrices'] and lp['original_visibility_unchanged'] and lp['source_geometry_and_modifier_inputs_unchanged'] and lp['original_material_slots_and_coordinate_sources_unchanged'] and lp['no_vertex_reduction'] and lp['no_culling'] and lp['no_scene_save'],'actual distinct linked-corolla geometry/visibility proof missing')
 need(len(lp['groups'])==lp['exact_native_corolla_groups'] and sum(x['instances'] for x in lp['groups'])==524 and sum(x['visible_instances'] for x in lp['groups'])==186 and hashlib.sha256(json.dumps(lp['groups'],sort_keys=True,separators=(',',':')).encode()).hexdigest()==lp['group_fingerprints_sha256'],'actual per group surface evidence mismatch')
 need(sorted(j['composition']['actual_above_soil_surface_rib_ids'])==B['visible_rib_ids'] and sorted(j['composition']['actual_embedded_structural_root_ids'])==B['embedded_ids'] and j['composition']['dominant_surface_root_axis']==B['dominant_root_id'],'actual evaluated root identities differing from independently reopened master')
 if B['shot'] in ('root-union','branch-collar'):need(j['composition']['branch_visibility_ray_hits']>=2,'actual native collar visible witness failure')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==f and set(x.name for x in out.iterdir())=={'complete.json','frame-%04d.png'%f},'wrong actual native frame output')
 v=j['outputs'][0];qf=out/v['file'];need(qf.name=='frame-%04d.png'%f and qf.is_file() and not qf.is_symlink() and sha(qf)==v['sha256'] and qf.stat().st_size==v['size_bytes'],'actual PNG hash mismatch')
 with qf.open('rb') as handle:h=handle.read(24)
 need(h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',h[16:24])==(360,640) and qf.stat().st_size<=MAX_OUTPUT_BYTES,'actual raster/output cap mismatch')
 g=dict(species=B['species'],mode='scout',shot=B['shot'],source_sha256=B['clean_sha'],reopen_receipt_sha256=B['reopen_sha'],reopen_guard_receipt_sha256=B['reopen_guard_sha'],frame_receipt_sha256=sha(rec),frames=[f],guard_proof=proof,bytes=qf.stat().st_size,native_binary_sha256=G.NATIVE_SHA,samples=SAMPLES,local_art_only=True,remote_readback_verified=False,local_preservation_manifest_sha256=B['local_preservation_manifest']['sha256'],local_parts_manifest_sha256=B['parts_manifest']['sha256'],metadata_neutralization_receipt_sha256=B['metadata_receipt']['sha256'],exact_linked_corolla_geometry_proof_sha256=lp['group_fingerprints_sha256'],actual_native_corolla_groups=lp['exact_native_corolla_groups'],actual_native_corolla_instances=lp['verified_actual_collection_instances'],prior_failed_scout_guard_sha256=B['prior_failed_scout_guard_sha256'],scope='LOCAL ONLY distinct exact linked-corolla V2.3 actual native anatomy scout; remote transfer denied, no remote readback or upload; direct visual review pending, no film/app claim')
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_REAL_FRAME_CHUNK '+json.dumps(g),flush=True)
if __name__=='__main__':main()
