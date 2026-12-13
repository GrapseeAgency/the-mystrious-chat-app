import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
arg=sys.argv[sys.argv.index('--')+1:]
S=bpy.context.scene
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(arg[0]);S.cycles.samples=int(arg[1]);S.cycles.use_denoising=True; S.cycles.denoiser="OPENIMAGEDENOISE"
S.render.use_persistent_data=False
for key in arg[2:]:
 k,*q=key.split(':');S.frame_set(int(k))
 cam=S.camera;old=cam.matrix_world.copy();oldscale=cam.data.ortho_scale
 if q:
  aim=V(tuple(map(float,q[:3])));cam.location=aim+cam.matrix_world.to_quaternion()@V((0,0,13));cam.data.ortho_scale=float(q[3])
 S.render.filepath=str(root/'evidence'/('Yoshino-'+k+('-detail' if q else '')+'-'+arg[0]+'.png'));bpy.ops.render.render(write_still=True)
 cam.matrix_world=old;cam.data.ortho_scale=oldscale
