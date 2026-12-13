def lens(i,label,goal,view,dist,mm,stop,w,h):
 v=V(view).normalized();c=new('%02d · '%i+label,stage,D.cameras.new('Hikari • '+label))
 c['Width']=w;c['Height']=h
 c.location=V(goal)+v*dist;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.lens=mm;c.data.dof.use_dof=True;c.data.dof.focus_distance=dist
 c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 return c
lens(55,'One shoot in daylight',(-.104,-.164,.252),(.214,-1.,.29),1.842,83,20,1120,820)
lens(56,'At a single joint',(-.105,-.21,.246),(-.54,-1.,.416),.903,95,16,1024,760)
lens(57,'Two metres up',(-.09,-.126,2.174),(-.413,-1.,.412),1.531,78,19,1060,784)
lens(58,'Inside the braid',(.078,.153,3.321),(.356,1.,.274),1.714,78,20,1060,784)
lens(59,'Uppermost runner',(-.132,-.143,3.841),(-.294,-1.,.425),1.712,75,20,1060,784)
for f,label in [(405,'First green cane'),(416,'Leaf 1'),(467,'Soft apex'),(527,'First green flush'),(583,'Gold, then a bare node'),(685,'Bronze return')]:s.timeline_markers.new(label,frame=f)
