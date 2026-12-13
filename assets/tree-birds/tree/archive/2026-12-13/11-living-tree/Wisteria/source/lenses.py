"""Photographic studies of real nodes. Fixed views, no billboards."""
def lens(number,title,center,direction,distance,focal,stop,width,height):
 c=new('%02d · '%number+title,stage,D.cameras.new('Mizue • '+title));c['Width']=width;c['Height']=height
 n=V(direction).normalized();c.location=V(center)-n*distance;c.rotation_euler=n.to_track_quat('-Z','Y').to_euler()
 c.data.lens=focal;c.data.dof.use_dof=True;c.data.dof.focus_distance=distance;c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 return c
def locate(o,n):
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 a=coords(m.data.vertices)
 return m.matrix_world@V(a[:n].mean(0)) if n else m.matrix_world@V(a.mean(0))
s.frame_set(4);o=D.objects['Juvenile · 00']
pt=locate(o,0)
lens(34,'Paired pinnae | F4',pt,(-.254,.866,-.774),.652,82,12.4,1344,1008)
apex=D.objects['Hooked apex • 00']
s.frame_set(1);center=apex.location.copy()
lens(35,'Silky tip | F1',center+V((-.008,0,.001)),(-.307,1.,-.286),.272,92,14.6,960,1248)
# A retained lateral bud at the seam between first and second growth.
obj=D.objects['Leaf • young lateral 01.03']
n=next(v for v in block.objects if v.get('Mizue • leaf')==obj.name)
s.frame_set(151);axis=V(n.matrix_world.to_3x3().col[0]).normalized();p=n.location
lens(36,'Winter axil | F151',p,(-axis.x-.212,-axis.y+.146,-axis.z-.18),.245,83,14.7,1056,992)
f=json.loads(obj['Ibuki attachment intervals'])[1][0]+7;s.frame_set(f)
lens(37,'Returning green | F%d'%f,locate(obj,0),(-.11,1.,-.623),.569,88,12.68,1200,1184)
log('New lenses',f,pt[:],center[:])

