"""Native temporary optical comparisons; no source changes, no outside maps."""
import bpy,sys,math,hashlib,json
from pathlib import Path
from mathutils import Matrix,Vector
D,P,H,*shots=sys.argv[sys.argv.index('--')+1:];D=Path(D);P=Path(P)
with open(bpy.data.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
opts=json.loads(P.read_text());D.mkdir(parents=True,exist_ok=True)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
for key in shots:
 v=opts[key]; s=next(a for a in bpy.data.scenes if a.name.startswith(v['tag']));bpy.context.window.scene=s
 f=v['frame'];s.frame_set(int(f),subframe=f-int(f))
 if 'stock' in v:o=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(v['stock']))
 else:
  a=bpy.data.cameras.new('Temporary matched botanical lens');a.lens=v['lens'];a.clip_start=.008;a.clip_end=220.0;a.sensor_fit='HORIZONTAL';a.sensor_width=36.
  a.dof.use_dof=False;o=bpy.data.objects.new(a.name,a);s.collection.objects.link(o);o.location=v['origin'];o.rotation_euler=(Vector(v['aim'])-o.location).to_track_quat('-Z','Y').to_euler()
 s.camera=o;bpy.context.view_layer.update();camera=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 r=s.render;c=s.cycles;r.engine='CYCLES';c.device='CPU';c.use_denoising=True;c.samples=v['samples'];c.seed=61;c.use_animated_seed=False
 r.use_stamp=False;r.use_persistent_data=False;r.film_transparent='stock' in v
 r.resolution_x,r.resolution_y=v['size'];r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGBA' if r.film_transparent else 'RGB'
 outfile=D/(key+'.png');r.filepath=str(outfile)
 rec=dict(scene=s.name,frame=f,lens=camera.data.lens,camera_matrix=[list(row) for row in camera.matrix_world],extra_only_for_review='stock' not in v,camera_source=v.get('stock'),dimensions=v['size'],samples=c.samples)
 print(key,f,v.get('instance_focus'),flush=True);bpy.ops.render.render(write_still=True)
 (D/(key+'.json')).write_text(json.dumps(dict(parent_or_candidate_SHA256=H,image_SHA256=sha(outfile),optics=rec),indent=2,ensure_ascii=False)+'\n')
