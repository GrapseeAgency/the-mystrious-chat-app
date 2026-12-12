"""Motion reel from the actual Blender-imported GLB actions, keyed by real clip times (not a still montage)."""
import bpy,pathlib,json,math,sys
from mathutils import Vector
ROOT=pathlib.Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:];samples='--samples' in args;large='--hero' in args;args=[a for a in args if not a.startswith('--')]
receipts={}
for k in args:
 d=ROOT/'art'/k; bpy.ops.wm.open_mainfile(filepath=str(d/'editable.blend'))
 sc=bpy.context.scene;cam=sc.camera;orig=cam.location.copy();mesh=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys);rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
 sc.render.resolution_x,sc.render.resolution_y=((460,306) if large else (272,176))
 sc.cycles.samples=20 if large else 12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=4
 sc.render.film_transparent=True;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.27;sc.render.image_settings.compression=18; sc.render.use_persistent_data=True
 fdir=ROOT/'temp'/('heroFrames' if large else 'frames')/k;fdir.mkdir(parents=True,exist_ok=True)
 cam.data.ortho_scale*=1.57; report=[];N=0
 for clip,total,cut in [('arrive',1.55,1.55),('perch_idle',5.60,2.5),('depart',1.15,1.15)]:
  for owner in [rig,mesh.data.shape_keys]:
   for tr in owner.animation_data.nla_tracks:tr.mute=(tr.name!=clip)
  count=round(cut*24)
  for i in ([0,count//2,count-1] if samples else range(count)):
   f=1.+24*(i/(count-1)*cut);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
   root=rig.matrix_world@rig.pose.bones['Mount'].head;cam.location=orig+root*.46
   if i in (0,count//2,count-1):report.append({'clip':clip,'s':round((f-1)/24,5),'rootXYZ':[round(x,6) for x in root],'open':round(mesh.data.shape_keys.key_blocks['wing_spread.L'].value,4)})
   sc.render.filepath=str(fdir/('%04d.png'%N));bpy.ops.render.render(write_still=True);N+=1
 (fdir/'trajectory.json').write_text(json.dumps(report,indent=2))
 if samples:
  assert report[1]['open']>.5 and report[2]['open']==0 and report[-1]['open']>.5
  assert all(abs(z)<.00001 for frame in report[2:7] for z in frame['rootXYZ'])
  receipts[k]=report
 print('ACTUAL RECEIPT' ,k,N,flush=True)


if samples and set(receipts)=={p.parent.name for p in (ROOT/'art').glob('*/art.json')}:
 (ROOT/'docs'/'render-receipt.json').write_text(json.dumps({
  'engine':'Blender '+bpy.app.version_string+' Cycles',
  'sampleSpace':'Z up, +Y forward, metres. First, middle and last rendered frame of each cut.',
  'frames':sum(map(len,receipts.values())), 'subjects':receipts}, indent=2))
