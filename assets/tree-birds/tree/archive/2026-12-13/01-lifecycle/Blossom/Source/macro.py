"""Camera-only crop from the reopened project. Never writes back to the .blend."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V
root=Path(bpy.data.filepath).parent
S=bpy.context.scene;S.frame_set(440)
camera=S.camera
C=camera.matrix_world.copy();Q=C.to_quaternion();view=C.inverted()
out=Q@V((0,0,1));up=Q@V((0,1,0));rt=Q@V((1,0,0))
candidates=[]
for ob in bpy.context.evaluated_depsgraph_get().object_instances:
 if not ob.is_instance or not ob.object.name.startswith('Cluster'):continue
 m=ob.matrix_world; p=m@V((.0,.0,.033))
 x,y,z=view@p
 if not(-1.95<x<-.71 and .18<y<1.5):continue
 # Pick a forward-bearing, camera-facing cluster on the sunlit side.
 score=z+.27*out.dot(m.to_quaternion()@V((0,0,1)))-.14*abs(x+1.19)
 candidates.append((score,tuple(p)))
aim=V(max(candidates)[1])
camera.animation_data_clear();camera.data.animation_data_clear()
camera.data.type='PERSP';camera.data.lens=105.;camera.data.clip_start=.005
camera.location=aim+out*.61
camera.data.dof.use_dof=True;camera.data.dof.focus_distance=.61;camera.data.dof.aperture_fstop=17
S.render.resolution_x=800;S.render.resolution_y=640;S.render.resolution_percentage=100
S.cycles.samples=12;S.cycles.use_denoising=True;S.render.filepath=str(root/'Renders/440-Flower-detail.png')
print('Raw cluster centre',aim,flush=True)
bpy.ops.render.render(write_still=True)
