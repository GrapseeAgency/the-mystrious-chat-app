"""Private native review of both exact referenced masters under the same original optics."""
from pathlib import Path
from mathutils import Matrix
import bpy,sys,json,hashlib
D,R,expected,*shots=sys.argv[sys.argv.index('--')+1:];D=Path(D);R=Path(R)
def hashfile(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert hashfile(bpy.data.filepath)==expected
D.mkdir(parents=True,exist_ok=True)
for key in shots:
 phone=key=='Phone';tag='04'if phone else'01'
 s=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=s
 f={'Winter':9904,'Spring':9617,'Phone':9721}[key]
 s.frame_set(f);bpy.context.view_layer.update()
 if phone:
  camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('Grove • full profile'));s.camera=camera
 else:
  record=json.loads((R/('Winter-ground.json'if key=='Winter'else'Mature-bloom-ground.json')).read_text())
  assert record['frame']==f and record['input_SHA256']=='0825f34d2b37da193d482f3b0e9da09aa706a8937dbc961bba40e41d3f66a92a'
  q=bpy.data.cameras.new('Reproduced • pinned Afterlight lens');q.type=record['projection'];q.lens=record['lens'];q.sensor_width=36;q.sensor_fit='HORIZONTAL'
  q.shift_x,q.shift_y=record['shift'];q.clip_start=.001;q.clip_end=200.
  q.dof.use_dof=record['dof'];q.dof.focus_distance=record['focus'];q.dof.aperture_fstop=record['aperture_fstop']
  camera=bpy.data.objects.new(q.name,q);s.collection.objects.link(camera);camera.matrix_world=Matrix(record['matrix']);s.camera=camera
 c=s.cycles;r=s.render;r.engine='CYCLES';c.device='CPU';c.use_denoising=False;c.samples=22
 c.seed=61;c.use_animated_seed=False;c.adaptive_threshold=.04;c.adaptive_min_samples=6
 r.film_transparent=phone;r.use_stamp=False;r.use_persistent_data=False;r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGBA'if phone else'RGB'
 r.resolution_x=376;r.resolution_y=741 if phone else 376
 bpy.context.view_layer.update();e=camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
 info=dict(scene=s.name,frame=f,lens=e.data.lens,orthographic=e.data.ortho_scale,translation_matrix=[list(row)for row in e.matrix_world],
  shift=[e.data.shift_x,e.data.shift_y],projection=e.data.type,focus=e.data.dof.focus_distance,aperture=e.data.dof.aperture_fstop,
  dof=e.data.dof.use_dof,dimensions=[r.resolution_x,r.resolution_y],alpha=phone,samples=c.samples)
 p=D/(key+'.png');r.filepath=str(p)
 print('Pinned small native proof:',key,f,expected,flush=True);bpy.ops.render.render(write_still=True)
 (D/(key+'.json')).write_text(json.dumps(dict(master_SHA256=expected,image_SHA256=hashfile(p),optics=info),indent=2,ensure_ascii=False)+'\n')
