"""Optional additional camera positions for inspecting the existing tree.
Run in the native scene if these narrower field-of-view views are needed. This
only creates cameras; it does not move any geometry or change the lighting.
"""
import bpy
from math import cos,sin
from mathutils import Vector as V
def inspect(scene):
    def lens(obj,name,dir,aim,width,ap,mm):
        if name in scene.objects:return
        c=obj.copy();c.data=obj.data.copy();obj.users_collection[0].objects.link(c)
        c.name=c.data.name=name
        c.data.dof.use_dof=True
        c.data.dof.aperture_fstop=ap;c.data.lens=mm
        c.data.dof.focus_distance=width*mm/36.
        v=V(dir).normalized()
        c.location=V(aim)+v*c.data.dof.focus_distance
        c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        c['Fixed field width (m)']=width
    for j in (4,):
        o=next(a for a in scene.objects if a.type=='CAMERA' and a.name.startswith('Split %02d'%j))
        site=scene.objects['Field / Nursery flush']
        p=site.matrix_world@site.data.shape_keys.key_blocks[0].data[j].co
        az=site.data.attributes['axis'].data[j].vector.z
        u=V((-cos(az),-sin(az),0.))
        v=V((-sin(az),cos(az),.25))
        side=v
        lens(o,'Scale %02d'%j,side+u*.34,p+u*.0028+V((.0,.0,.0054)),.045,72.,89.)
    main=next(a for a in scene.objects if a.type=='CAMERA' and a.name.startswith('First frost'))
    lens(main,'Above the meadow',(.16,-.425,1.),(-.056,-.034,.067),.502,33.,121.)
if __name__=='__main__':inspect(bpy.context.scene)
