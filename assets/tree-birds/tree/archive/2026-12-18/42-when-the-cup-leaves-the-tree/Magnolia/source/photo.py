"""Matched temporary Cycles views of original sapling-scale litter and an actual settled mature donor."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
argv=sys.argv[sys.argv.index('--')+1:]; P=Path(argv[0]); kind=argv[1]
if bpy.data.node_groups.get('Flower • before leaves • When the Cup Leaves the Tree'):
 mode='exact' if Path(bpy.data.filepath).name=='Magnolia-When-the-Cup-Leaves-the-Tree.blend'else 'pilot'
else:mode='old'
if kind=='Carpet' and mode!='old':
 print('Skipping obstructed optional carpet camera, not part of the native proof.',flush=True)
 raise SystemExit(0)
T=json.loads((P/'rest-track.json').read_text())
R=next(z for z in T['01']['tracking']if z['start']==9633 and z['end']==9640)
seat=next(z for z in R['proof_instances']if 'Tepal 10.02' in z['donor'])
W=Matrix(seat['to_pose']['matrix']); m=kind=='Close'
S=next(s for s in bpy.data.scenes if s.name.startswith('01'));bpy.context.window.scene=S
frame=9640 if m else 9648
S.frame_set(frame)
if m:
 point=W@Vector((.063,0.,0.));
 side=W.to_3x3()@Vector((0.,1.,0.));side.z=0
 if side.length>0:side.normalize()
 aim=point;base=point+side*.110+Vector((0.,0.,.164)); lens=75;dim=(456,400)
else:
 aim=Vector((.315,.43,.038));base=Vector((.18,-.405,.36));lens=61;dim=(492,425)
dat=bpy.data.cameras.new('Temporary exact spring litter lens');dat.lens=lens;dat.clip_start=.003;dat.clip_end=180.;dat.sensor_width=36;dat.dof.use_dof=False
cam=bpy.data.objects.new(dat.name,dat);S.collection.objects.link(cam);S.camera=cam
cam.location=base;cam.rotation_euler=(aim-base).to_track_quat('-Z','Y').to_euler()
r=S.render;r.engine='CYCLES';c=S.cycles;c.samples=16;c.use_denoising=True;c.seed=29;c.use_animated_seed=False;c.device='CPU'
r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.file_format='PNG'
r.film_transparent=False;r.use_stamp=False;r.resolution_x,r.resolution_y=dim;r.resolution_percentage=100
out=P/f'{kind}-{mode}.png';assert not out.exists()
r.filepath=str(out)
bpy.context.view_layer.update()
print(mode,kind,frame,flush=True);bpy.ops.render.render(write_still=True)
with out.open('rb')as fp:d=hashlib.file_digest(fp,'sha256').hexdigest()
out.with_suffix('.json').write_text(json.dumps(dict(mode=mode,scene=S.name,frame=frame,original_site=seat['position']if m else None,donor=seat['donor']if m else None,
 lens=lens,dimensions=dim,native_camera_matrix=list(map(list,cam.matrix_world)),image_sha256=d),indent=2,ensure_ascii=False)+'\n')
