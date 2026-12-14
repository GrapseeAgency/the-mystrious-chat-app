"""Five extra native cameras on the inherited shoot and flower seats."""
from first_green_utils import *
from close_focus import cam
from mathutils import Euler,Matrix
import json
def make(s,folder):
    s.frame_set(2486)
    hero=D.objects['Calyx 07/00'];seat=hero.parent;stalk=seat.parent
    axis=(hero.matrix_world.to_quaternion()@V((0.,0.,1.))).normalized()
    sides=V((-.965,-.16,-.229))
    front=(sides-axis*sides.dot(axis)).normalized()
    for code,label,eye,offset,obj,width,focal,fstop in [
          ('AQ','Beneath the pollen ring',(front-axis*.357).normalized(),axis*.00076,seat,.0123,95.,191.),
          ('AR','Where the stalk meets the wood',V((-.922,.227,-.109)).normalized(),V((.00061,-.0015,-.0034)),stalk,.0186,99.,139.),
          ('AS','Below a flowering spray',V((-.901,.215,-.445)).normalized(),V((-.004,.001,.008)),seat,.0739,91.,64.)]:
        o=cam(folder,code+' · '+label,eye,offset,width,focal,fstop)
        h=o.constraints.new('COPY_LOCATION');h.target=obj;h.use_offset=True
        o['pb_station']=obj.name;o['pb_center']=list(offset)
    s.frame_set(2772)
    stem=D.objects['First green | extending wood']
    field=D.objects['First green | four pairs to a shoot']
    e=stem.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pts=np.empty(len(e.data.vertices)*3,'f');e.data.vertices.foreach_get('co',pts)
    pts=pts.reshape(-1,15,8,3).astype(float)
    C=pts.mean(2)
    line=s['fg_line'];q=read(field,'bud_facing')
    for code,name,k,index,width,fstop in [('AO','In the leaf axil',6,2,.0107,195.),('AP','The paired tips',14,6,.015,177.)]:
        ix=120*line+8*k
        z=V(C[line,k]-C[line,k-1]).normalized()
        base=V(C[line,k]);a=Euler(q[line*8+index]).to_matrix()@V((0.,0.,1.))
        x=(a-z*a.dot(z)).normalized();y=z.cross(x).normalized()
        if y.dot(base)<0.:y.negate()
        eye=(y+x*(.117 if k<14 else -.187)+z*(.096 if k<14 else -.081)).normalized()
        aim=base-V(pts[line,k,0])+z*(.00084 if k<14 else .00131)
        o=cam(folder,code+' · '+name,eye,aim,width,97.,fstop)
        o.parent=stem;o.parent_type='VERTEX';o.parent_vertices=(ix,0,0);o.matrix_parent_inverse=Matrix.Identity(4)
        o['shoot']=line;o['ring']=k;o['surface_point']=ix;o['pb_center']=list(aim)
    s.frame_set(1)

