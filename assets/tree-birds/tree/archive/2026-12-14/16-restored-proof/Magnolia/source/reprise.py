"""Matched-lens prior-state renders. Use on the unmodified Anthesis. No save."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Matrix
D=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='ea1d767cc315953d346a68600853d1778547c4e9d37617abfa7d16da0398327b'
assert s['Edition'].startswith('Anthesis')
assert not s.camera.constraints and s.name.startswith('01')
cam=s.camera.copy();cam.data=s.camera.data.copy();cam.animation_data_clear();cam.data.animation_data_clear();s.collection.objects.link(cam)
s.camera=cam;cam.data.type='PERSP';cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36.;cam.data.clip_start=.001;cam.data.clip_end=200.
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_persistent_data=True;s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=256
s.cycles.use_auto_tile=False;s.cycles.use_denoising=True
for name in ('NewLeaf','WinterNode','Fork14'):
    a=json.loads((D/'optics'/(name+'.json')).read_text());fr=a['frame']
    s.frame_set(int(fr),subframe=fr-int(fr));s.render.resolution_x=s.render.resolution_y=a['width']
    s.cycles.samples=a['samples'];s.cycles.denoising_prefilter='FAST' if s.cycles.samples<6 else 'ACCURATE'
    cam.data.lens=a['lens'];cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9;cam.data.dof.aperture_fstop=a['stop'];cam.data.dof.focus_distance=a['focus'];cam.matrix_world=Matrix(a['matrix'])
    s.render.filepath=str((D/'baseline'/(name+'.png')).resolve());bpy.context.view_layer.update()
    assert max(abs(x-y)for v,w in zip(cam.matrix_world,Matrix(a['matrix']))for x,y in zip(v,w))<.00001
    bpy.ops.render.render(write_still=True)
    print('BASELINE',name,fr,flush=True)

