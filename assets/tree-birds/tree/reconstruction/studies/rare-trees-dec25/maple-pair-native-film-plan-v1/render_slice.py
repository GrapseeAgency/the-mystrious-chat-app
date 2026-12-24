"""Bounded native-only real frame exposure writer. Load exact authorized .blend; no save or download."""
import bpy,hashlib,json,time,sys,math,struct,os
from pathlib import Path
P,key,mode,lo,hi,out=sys.argv[sys.argv.index('--')+1:];P=Path(P);out=Path(out);lo,hi=int(lo),int(hi)
plan=json.loads(P.read_text());spec=plan['species'][key];timeline=plan['plans'][mode];frames=timeline['frames']
assert bpy.app.version_string=='4.3.2' and 0<=lo<hi<=len(frames) and hi-lo<=plan['render_slots']['max_exposures_per_slot']
source=Path(bpy.data.filepath);assert source.name==spec['native_file'] and source.stat().st_size==spec['native_clean_bytes']
assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==spec['native_clean_sha']
assert out.is_dir() and not any(out.glob('exposure_*.png')) and not (out/'native-exposures.jsonl').exists()
assert not bpy.utils.blend_paths(absolute=False,packed=False)
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];cam=bpy.data.objects.get(plan['profile_camera'])
assert cam and S.camera==cam and S.frame_start==1 and S.frame_end==696 and S.render.engine=='CYCLES'
assert S.render.resolution_x==540 and S.render.resolution_y==1040
# Only render settings are adjusted in ephemeral loaded memory; the exact editable is never saved.
S.render.resolution_x=timeline['width'];S.render.resolution_y=timeline['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
S.cycles.device='CPU';S.cycles.samples=timeline['cycles_samples'];S.cycles.use_denoising=False
S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
with (out/'native-exposures.jsonl').open('x') as receipt:
 def write(row):receipt.write(json.dumps(row,separators=(',',':'))+'\n');receipt.flush();os.fsync(receipt.fileno())
 write(dict(kind='header',species=key,mode=mode,plan_sha=hashlib.file_digest(P.open('rb'),'sha256').hexdigest(),native_clean_sha=spec['native_clean_sha'],source_manifest=spec['source_manifest'],native_version=bpy.app.version_string,start=lo,end_exclusive=hi,camera=cam.name,width=timeline['width'],height=timeline['height'],samples=timeline['cycles_samples'],renderer='Cycles CPU 2 threads; file opened with autoexec disabled; no native master save'))
 for row in frames[lo:hi]:
  t=time.monotonic();i=row['index'];f=row['source_frame'];sn=row['source_subframe_numerator'];sd=row['source_subframe_denominator'];S.frame_set(f,subframe=sn/sd)
  assert S.frame_current==f and abs(S.frame_subframe-sn/sd)<1e-6 and S.camera==cam
  dg=bpy.context.evaluated_depsgraph_get();cl=C.evaluated_get(dg);state={z:float(cl[z])for z in ('Years','Day','Wind')};assert all(math.isfinite(v)for v in state.values())
  image=out/f'exposure_{i:04d}.png';assert not image.exists();S.render.filepath=str(image)
  print('NATIVE EXPOSE',key,mode,i,f,sn,sd,flush=True)
  bpy.ops.render.render(write_still=True)
  d=image.read_bytes();assert d[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',d,16)==(timeline['width'],timeline['height'])
  write(dict(kind='exposure',index=i,source_frame=f,source_subframe_numerator=sn,source_subframe_denominator=sd,observed_blender_subframe=S.frame_subframe,age_day_wind=state,filename=image.name,bytes=len(d),sha256=hashlib.sha256(d).hexdigest(),elapsed_seconds=round(time.monotonic()-t,3)))
 assert hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==spec['native_clean_sha']
 write(dict(kind='footer',complete=True,source_unchanged=True,frame_count=hi-lo))
