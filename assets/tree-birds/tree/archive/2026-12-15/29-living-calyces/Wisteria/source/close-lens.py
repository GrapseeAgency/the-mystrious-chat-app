"""A closer native botanical lens; does not move or replace previous cameras."""
import bpy
from mathutils import Vector as V
D=bpy.data;s=bpy.context.scene
old=next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith('84 ·'))
actor=D.objects['A · arm2.side2.shoot1__n6__raceme__9__fl0']
name='85 · One nearly open flower'
def new_lens():
 assert name not in D.objects
 keep=s.frame_current;s.frame_set(668)
 C=actor.data.shape_keys
 pts=[v.co.copy() for v in actor.data.vertices]
 for b in list(C.key_blocks)[1:]:
  for j in (*range(8,12),*range(17,22)):
   pts[j]+=float(b.value)*(b.data[j].co-b.relative_key.data[j].co)
 m=actor.matrix_world
 eye=m@(sum(pts[17:22],V((0,0,0)))/5.)
 seat=m@(sum(pts[8:12],V((0,0,0)))/4.)
 aim=eye+(.21*(seat-eye))
 world=old.matrix_world.copy();local=world.inverted()@aim
 assert local.z<-.02
 world.translation+=world.to_3x3()@V((local.x,local.y,0.))
 cd=old.data.copy();cd.name=name
 lens=D.objects.new(name,cd);s.collection.objects.link(lens)
 lens.matrix_world=world
 lens['Width']=940;lens['Height']=752;lens['Cast frame']=668
 lens.data.shift_x=0;lens.data.shift_y=0;lens.data.lens*=2.35
 lens.data.dof.focus_object=None;lens.data.dof.focus_distance=float(-local.z)
 lens.data.dof.aperture_fstop=10.
 s.frame_set(keep)
 return lens
