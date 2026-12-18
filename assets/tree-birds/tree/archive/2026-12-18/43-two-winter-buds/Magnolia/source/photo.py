"""Photograph the same native bud, with the same exact lighting and optics; never save a blend."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];P=Path(A[0]);MODE=A[1];F=int(A[2])
S=next(s for s in bpy.data.scenes if s.name.startswith('01'));bpy.context.window.scene=S
T=json.loads((P/'pilot-01-test.json').read_text())['matched_photo_anchors'][str(F)]
M=Matrix(T['matrix'])
if MODE=='pilot':
 old=sys.argv[:];sys.argv=[sys.argv[0],str(P)]
 x=P/'pilot.py';exec(compile(x.read_bytes(),str(x),'exec'),{'__file__':str(x),'__name__':'__main__'})
 sys.argv=old
S.frame_set(F)
bud=M@Vector((.001,0,.019))
axis=M.to_3x3()@Vector((0,0,1));long=axis.length;axis.normalize()
toward=S.camera.matrix_world.translation-bud;toward.normalize()
side=axis.cross(toward).cross(axis)
if side.length<.01:side=axis.cross(Vector((1,0,0)))
side.normalize()
radius=max(.047,long*.148)
aim=bud-axis*.004
loc=aim+side*radius+axis*.12*radius
dat=bpy.data.cameras.new('Temporal microscopy only');dat.lens=54.;dat.clip_start=.0009;dat.clip_end=180.;dat.dof.use_dof=False
cam=bpy.data.objects.new(dat.name,dat);S.collection.objects.link(cam);S.camera=cam
cam.location=loc;cam.rotation_euler=(aim-loc).to_track_quat('-Z','Y').to_euler()
r=S.render;r.engine='CYCLES';c=S.cycles;c.samples=20;c.use_denoising=True;c.seed=29;c.use_animated_seed=False;c.device='CPU'
r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.file_format='PNG'
r.film_transparent=False;r.use_stamp=False;r.resolution_x,r.resolution_y=472,444;r.resolution_percentage=100
out=P/f'Bud-{F}-{MODE}.png';assert not out.exists()
r.filepath=str(out)
bpy.context.view_layer.update();G=bpy.context.evaluated_depsgraph_get()
def plant(q):
 n=q.object.name
 return q.is_instance and q.parent.name==T['owner'] and (n.startswith('Bud '+T['donor'])or n.startswith('Vegetative '+T['donor']))and (q.matrix_world.translation-M.translation).length<.0000001
actual=[i.object.name for i in G.object_instances if plant(i)]
assert len(actual)==1 and actual[0].startswith('Bud 'if MODE=='old'else 'Vegetative '),(MODE,F,T,actual)
bpy.ops.render.render(write_still=True)
sha=hashlib.sha256(out.read_bytes()).hexdigest()
out.with_suffix('.json').write_text(json.dumps(dict(mode=MODE,scene=S.name,frame=F,native_donor_name=actual[0],camera=list(map(list,cam.matrix_world)),lens=dat.lens,original_station=T,sha256=sha),indent=2,ensure_ascii=False)+'\n')
