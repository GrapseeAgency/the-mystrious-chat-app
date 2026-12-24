"""Exact native pose rendering under the pinned official CPU OIDN runtime; never saves the source."""
import bpy,hashlib,json,sys,os,struct,time,math
from pathlib import Path
P,mode,start,count,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);start=int(start);count=int(count);slot=Path(slot)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();plan=json.loads(P.read_text());plan_sha=sha(P);spec=plan['source'];cfg=plan['settings'];rt=plan['official_runtime']
assert bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
master=Path(bpy.data.filepath);assert master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256'] and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
for rel,h in plan['provenance'].items():assert sha(P.parent/'provenance'/rel)==h
pr=P.parent/'provenance';reopen=json.loads((pr/'clean-native-reopen.json').read_text());meta=json.loads((pr/'metadata-derivative-receipt.json').read_text());prev=[json.loads(z)for z in (pr/'stock-scout-native-exposure.jsonl').read_text().splitlines()];pixel=json.loads((pr/'stock-scout-f423-pixel-proof.json').read_text())
assert reopen['verified'] and reopen['sha256']==spec['native_sha256'] and reopen['bark_ribbon_visibility']['exact_visibility_comparisons']==1144 and reopen['isolated_native_observations'][-1]['active_distal_sites']==2055
assert meta['target_sha256']==spec['native_sha256'] and meta['all_other_decoded_bytes_equal']
assert prev[0]['native_clean_sha']==spec['native_sha256'] and prev[1]['source_frame']==423 and prev[1]['sha256']==pixel['raw_sha256'] and pixel['clean_sha256']==sha(pr/'stock-scout-f423-clean.png') and pixel['decoded_native_pixels_identical']
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];cam=S.camera
assert cam.name==spec['camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,696,24) and S.render.engine=='CYCLES'
assert S.render.resolution_x==540 and S.render.resolution_y==1040 and S.view_settings.view_transform==cfg['source_view_transform'] and S.view_settings.look==cfg['source_look']
assert abs(S.view_settings.exposure-cfg['source_exposure_ev'])<1e-6
# Presentation-only render settings. No camera, material, light, source geometry, clock or scene file save/change.
S.view_settings.exposure=cfg['film_only_exposure_ev'];S.render.resolution_x=cfg['width'];S.render.resolution_y=cfg['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=cfg['cycles_samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=cfg['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE';S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
if mode=='scout':
 assert start in plan['scout']['frames'] and count==1;rows=[(None,start,f'scout-{start:04d}.png')]
else:
 assert mode=='film' and 1<=count<=plan['guard']['film_max_frames_per_slot'] and 0<=start<start+count<=len(plan['film']['frame_map'])
 rows=[(i,plan['film']['frame_map'][i],f'frame-{i:04d}.png')for i in range(start,start+count)]
assert slot.is_dir()and not (slot/'native-exposures.jsonl').exists()
with (slot/'native-exposures.jsonl').open('x')as f:
 def write(q):f.write(json.dumps(q,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
 write(dict(kind='header',mode=mode,start=start,count=count,plan_sha256=plan_sha,source_clean_sha256=spec['native_sha256'],source_manifest_sha256=spec['source_manifest_sha256'],official_binary_sha256=rt['binary_sha256'],blender=bpy.app.version_string,build=bpy.app.build_hash.decode('ascii'),denoising='OPENIMAGEDENOISE CPU',samples=cfg['cycles_samples'],width=cfg['width'],height=cfg['height'],source_exposure_ev=cfg['source_exposure_ev'],film_only_exposure_ev=cfg['film_only_exposure_ev'],native_source_camera=cam.name,no_model_or_camera_edit=True,prior_native_reopen_sha256=plan['provenance']['clean-native-reopen.json'],prior_stock_scout_receipt_sha256=plan['provenance']['stock-scout-native-exposure.jsonl']))
 for idx,frame,name in rows:
  t=time.monotonic();S.frame_set(frame);assert S.frame_current==frame and S.frame_subframe==0 and S.camera==cam
  dg=bpy.context.evaluated_depsgraph_get();clock=C.evaluated_get(dg);state={z:float(clock[z])for z in ('Years','Day','Wind')};camera=cam.evaluated_get(dg);assert all(math.isfinite(v)for v in state.values())
  out=slot/name;assert not out.exists();S.render.filepath=str(out);print('NATIVE OIDN EXPOSURE',mode,idx,frame,flush=True);bpy.ops.render.render(write_still=True)
  data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',data,16)==(cfg['width'],cfg['height'])
  write(dict(kind='exposure',mode=mode,index=idx,source_frame=frame,native_camera=cam.name,camera_matrix=[list(v)for v in camera.matrix_world],ortho_scale_m=camera.data.ortho_scale,age_day_wind=state,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),elapsed_seconds=round(time.monotonic()-t,3),real_native_pose=True,synthetic_interpolation=False,added_static_filler=False))
 assert sha(master)==spec['native_sha256'];write(dict(kind='footer',source_unchanged=True,complete=True,exposures=len(rows)))
