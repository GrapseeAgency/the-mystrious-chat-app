"""Optional Winter Wood camera take. Run inside a copy of the studio project.
The lens pulls back through the fastest part of the second extension.
No file is saved. No tree data or original focus curves are changed.
"""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
name="Yoshino | winter terminal"
def ramp(f,lo,hi):
    q=max(0.,min(1.,(f-lo)/(hi-lo)))
    return q*q*(3.-2.*q)

def width_factor(frame):
    return 1.0+.78*ramp(frame,1637,1649)*(1.-ramp(frame,1660,1687))

def install():
    s=bpy.context.scene
    camera=s.camera=bpy.data.objects[name]
    start=s.frame_current
    for frame in range(1567,1703):
        camera.data.lens=110./width_factor(frame)
        camera.data.keyframe_insert(data_path='lens',frame=frame,group="Winter Wood | field of view")
    s.frame_set(start)

def measure():
    s=bpy.context.scene
    g=bpy.context.evaluated_depsgraph_get()
    camera=s.camera.evaluated_get(g)
    twig=bpy.data.objects['Renewal | wood retained over winter'].evaluated_get(g)
    pts=twig.data.vertices
    def project(ring):
        centre=sum((pts[n].co for n in range(6*ring,6*ring+6)),Vector((0.,0.,0.)))/6.
        v=world_to_camera_view(s,camera,twig.matrix_world @ centre)
        assert v.z>0.
        return [round(v.x,6),round(v.y,6)]
    return dict(frame=s.frame_current,lens_mm=round(camera.data.lens,6),
                last_summer=project(7),new_tip=project(13))

if __name__=='__main__':
    install()
