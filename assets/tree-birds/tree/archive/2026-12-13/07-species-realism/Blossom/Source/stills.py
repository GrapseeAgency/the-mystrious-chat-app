"""Additional Blender camera studies. All subjects are evaluated tree geometry, not mounted duplicate organs."""
from pathlib import Path
from mathutils import Vector as V
import bpy,sys
args=sys.argv[sys.argv.index('--')+1:]
dest=Path(args[0]).resolve();dest.mkdir(exist_ok=True,parents=True)
S=bpy.context.scene;wide=S.camera;S.frame_set(440)
m=wide.matrix_world.copy();Q=m.to_quaternion();view=m.inverted();out=Q@V((0,0,1));up=Q@V((0,1,0));right=Q@V((1,0,0))
crop=wide.copy();crop.data=wide.data.copy();wide.users_collection[0].objects.link(crop)
S.render.resolution_percentage=100;S.render.use_persistent_data=True;S.cycles.use_denoising=True;S.cycles.max_bounces=2
def take(name,f,w,h,samples,focus=None,flight=None,lens=100):
 if args[1:]and name not in args[1:]:return
 S.frame_set(f);S.camera=wide
 if focus:
  S.camera=crop
  if isinstance(focus,str):
   # Look for the nearest foreground blade or flowering truss within the new western spray.
   candidates=[]
   for k in bpy.context.evaluated_depsgraph_get().object_instances:
    if not k.is_instance or not k.object.name.startswith(focus):continue
    t=k.matrix_world;p=t@V((0.,0.,.042 if focus=='Cluster'else .060))
    x,y,z=view@p
    if not(-2.9<x<-1.22 and .73<y<2.43):continue
    normal=t.to_quaternion()@V((0,0,1)if focus=='Cluster'else (0,1,0))
    face=out.dot(normal)if focus=='Cluster'else abs(out.dot(normal))
    candidates.append((z+.321*face-.048*abs(x+2),tuple(p)))
   focus=V(max(candidates)[1])
  crop.data.type='PERSP';crop.data.lens=lens;crop.data.clip_start=.005
  crop.location=focus+out*flight;crop.data.dof.use_dof=True;crop.data.dof.focus_distance=flight;crop.data.dof.aperture_fstop=18
  print('FOCUS',name,tuple(focus),flush=True)
 S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=samples;S.render.filepath=str(dest/(name+'.png'))
 bpy.ops.render.render(write_still=True)
take('01-Whole-tree',440,1000,1200,10)
take('02-Petals',440,820,640,12,'Cluster',.61,103)
take('03-Serrated-leaves',514,820,640,12,'Blade',.79,104)
take('04-Bark',514,820,640,10,V((-.139,.035,2.02)),2.32,91)
take('05-Young',111,560,672,6)
take('06-Summer',514,560,672,7)
take('07-Autumn',580,560,672,7)
take('08-Winter',625,680,816,11)
take('09-Returning-blossom',681,560,672,6)
take('10-Petal-snow',461,560,672,7)
take('11-Bare-shoulders',625,820,640,10,V((.205,.205,4.515)),6.86,75)
take('12-Early-bloom',195,540,648,7)
