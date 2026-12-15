"""Optional final output lens for the mature portrait, Blender 4.3.2.

Run from Blender's text editor on scene 04 at its final four seasons to add
a static proof camera. No existing pose, material or lens is modified.
"""
import bpy
def fit(s):
 assert s.name.startswith('04') and s.frame_current>=9617
 lens=next(o for o in s.objects if o.name.startswith('Seedbed • full profile'))
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 loc=lens.evaluated_get(dg).matrix_world.copy()
 print('Seat',s.frame_current,list(loc.translation),flush=True)
 key='Orchard margin • final seasons'
 o=s.objects.get(key)
 if o is None:
  data=lens.data.copy();data.animation_data_clear()
  o=bpy.data.objects.new(key,data);s.collection.objects.link(o)
 o.matrix_world=loc
 o.data.ortho_scale=15.16
 o.data.shift_x=.0030
 o.data.shift_y=.0165
 s.camera=o
 return o
if __name__=='__main__':fit(bpy.context.scene)
