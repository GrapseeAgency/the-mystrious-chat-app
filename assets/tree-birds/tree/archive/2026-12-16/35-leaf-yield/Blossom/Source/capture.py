"""Render direct Blender exposures for temporary review, with matched positions."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
Z=Path(args[0]);Z.mkdir(parents=True,exist_ok=True)
D=bpy.data;S=bpy.context.scene
base=Path(D.filepath)
with base.open('rb') as a:source=hashlib.file_digest(a,'sha256').hexdigest()
S.render.engine='CYCLES'
S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
CAM={'wall':'Yoshino | at the garden wall','phone':'Profile | 390 × 844','shoot':'Yoshino | from a single bud',
     'stem':'Yoshino | out into the light','bud':'Yoshino | the early lateral','near':'Yoshino | two summers'}
# A single unsaved matched loupe, with both sides derived from the original,
# unaffected upper scion rings. All named existing lenses remain unchanged.
lens=D.cameras.new('Temporary study loupe');cam=D.objects.new('Temporary study loupe',lens);S.collection.objects.link(cam)
lens.lens=49;lens.clip_start=.001;lens.clip_end=200.;lens.dof.use_dof=False
rows=[]
for spec in args[1:]:
    view,fr=spec.split('@');frame=float(fr);a=int(frame);s=frame-a
    if view.startswith('loupe'):
        assert view in ('loupe','loupe-back')
    else:S.camera=D.objects[CAM[view]]
    S.frame_set(a,subframe=s);bpy.context.view_layer.update()
    if view.startswith('loupe'):
        e=D.objects['Scion | extending apical tip'].evaluated_get(bpy.context.evaluated_depsgraph_get())
        P=[sum((e.matrix_world@v.co for v in e.data.vertices[k*11:(k+1)*11]),Vector())/11 for k in range(1,3)]
        base_est=P[0]-(P[1]-P[0])*.86
        direction=Vector((.79,-.49,.055) if view=='loupe' else (-.75,.54,-.035)).normalized()
        cam.location=base_est+direction*.05;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
        S.camera=cam;bpy.context.view_layer.update()
    x,y,samples=(390,844,6) if view=='phone' else ((408,488,6) if view=='wall'else (536,402,8))
    S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=samples
    ref=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());opt=ref.data
    camera=[list(q)for q in ref.matrix_world]
    out=Z/f'{view}-{frame:07.2f}.png';S.render.filepath=str(out.resolve())
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    rows.append(dict(view=view,frame=frame,filename=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
      width=x,height=y,samples=samples,matrix=camera,optics=[opt.lens,opt.sensor_width,opt.sensor_height,opt.shift_x,opt.shift_y,
      opt.dof.use_dof,opt.dof.focus_distance,opt.dof.aperture_fstop]))
    (Z/('native-'+args[1].replace('@','-')+'.json')).write_text(json.dumps(dict(source_sha256=source,rows=rows),indent=2)+'\n')
    print('NATIVE EXPOSURE',view,frame,out.name,flush=True)
