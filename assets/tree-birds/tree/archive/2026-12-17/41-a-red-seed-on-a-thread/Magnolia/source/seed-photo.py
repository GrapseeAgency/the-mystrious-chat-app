"""Matched native seed and lip closeup on one pre-existing orchard fruit seat."""
import bpy,sys,hashlib,json
from mathutils import Vector
from pathlib import Path
P=Path(sys.argv[-1]);mode='before' if not bpy.data.node_groups.get('Fruit 00 · a fine seed thread') else 'pilot'
if Path(bpy.data.filepath).name=='Magnolia-A-Red-Seed-on-a-Thread.blend':mode='reopened'
model=P/'seed-pilot-protected-geometry.json'
if not model.is_file():model=P/'seed-pilot-geometry.json'
S=json.loads(model.read_text())
s=next(r for r in bpy.data.scenes if r.name.startswith('01')); bpy.context.window.scene=s
s.frame_set(9822);g=bpy.context.evaluated_depsgraph_get()
o=None;W=None
for q in g.object_instances:
 if q.is_instance and q.parent.name=='Field / Fruit set' and q.persistent_id[0]==2:
  o=q.object.name;W=q.matrix_world.copy();break
assert 'Fruit 00' in o,(o,W)
r=S[o]
local=Vector(r['opened_source_seed_center']); target=W @ (local+Vector(r['candidate_shift_m'])*.55)
out=W.to_3x3()@Vector((local.x,local.y,0.))
out.normalize()
up=W.to_3x3()@Vector((0.,0.,1.));up.normalize()
side=out.cross(up).normalized()
dat=bpy.data.cameras.new('Temporary exact seed lens');dat.lens=66;dat.sensor_width=36;dat.clip_start=.003;dat.clip_end=160.;dat.dof.use_dof=False
cam=bpy.data.objects.new(dat.name,dat);s.collection.objects.link(cam);s.camera=cam
cam.location=target+out*.19+up*.068+side*.07
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
r0=s.render;r0.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=20;s.cycles.seed=27;s.cycles.use_animated_seed=False;s.cycles.use_denoising=True
r0.film_transparent=False;r0.resolution_x=448;r0.resolution_y=420;r0.resolution_percentage=100;r0.use_stamp=False
r0.image_settings.file_format='PNG';r0.image_settings.color_depth='8';r0.image_settings.color_mode='RGB'
r0.filepath=str(P/f'seed-native-{mode}.png')
print('Temporary seed photo',mode,o,flush=True);bpy.ops.render.render(write_still=True)
(P/f'seed-native-{mode}.json').write_text(json.dumps(dict(mode=mode,original_plant='orchard',scene=s.name,frame=s.frame_current,existing_seat_id=2,donor=o,camera_matrix=list(map(list,cam.matrix_world)),size=(448,420),pngSHA=hashlib.file_digest(Path(r0.filepath).open('rb'),'sha256').hexdigest()),indent=2))
