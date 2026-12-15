"""Demonstrate editable linked Scene strips with native Cycles renders."""
import bpy,sys,os,json,hashlib
from pathlib import Path
D=bpy.data
source=next(s for s in D.scenes if s.name.startswith('Hibiki •'))
review=next(s for s in D.scenes if s.name.startswith('Hibiki |'))
print('REPLAY STATE',len(review.objects),review.render.use_sequencer,source.sequence_editor,flush=True)
assert len(review.objects)==0 and review.render.use_sequencer
assert source.sequence_editor is None or not len(source.sequence_editor.sequences)
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]);folder.mkdir(exist_ok=True)
nx,ny=map(int,args[1].split('x'))
spp=int(args[2])
for s in (source,review):
 s.render.resolution_percentage=100
 s.render.resolution_x=nx;s.render.resolution_y=ny
 s.render.use_file_extension=True;s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.render.use_stamp_filename=False
 s.render.use_persistent_data=False
 s.cycles.use_denoising=True;s.cycles.samples=spp
 s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_adaptive_sampling=False
 if hasattr(s.cycles,'denoising_quality'):s.cycles.denoising_quality='FAST'
 if s==review:s.render.use_sequencer=True
D.batch_remove(ids=list(next(c for c in D.collections if c.name.startswith('90  /')).all_objects))
out=[]
for flag in args[3:]:
 tag,num=flag.split(':');num=int(num)
 if tag=='source':s=source
 elif tag=='calendar':s=review
 else:raise ValueError(tag)
 if tag=='calendar':
  strip=next(o for o in review.sequence_editor.sequences if o.frame_final_start<=num<o.frame_final_end)
  mapped=int(num-strip.frame_start+source.frame_start)
  assert strip.scene==source and strip.scene_camera==source.camera
  print('CALENDAR_FRAME',num,mapped,strip.name,flush=True)
 else: mapped=num
 p=folder/('%s-%04d.png'%(tag,num))
 if p.exists():continue
 if bpy.context.window is not None:bpy.context.window.scene=s
 s.frame_set(num)
 print('RENDER_CONTEXT',bpy.context.scene.name,s.name,s.frame_current,source.frame_current,flush=True)
 s.render.filepath=str(p.resolve())
 with bpy.context.temp_override(scene=s):
  bpy.ops.render.render(write_still=True)
 assert p.is_file()
 print('WROTE',tag,num,mapped,flush=True)
