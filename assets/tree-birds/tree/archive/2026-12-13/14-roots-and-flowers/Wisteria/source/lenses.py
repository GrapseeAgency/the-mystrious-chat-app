def lens(i,label,goal,view,dist,mm,stop,w,h):
 v=V(view).normalized();c=new('%02d · '%i+label,stage,D.cameras.new('Nebari • '+label))
 c['Width']=w;c['Height']=h
 c.location=V(goal)+v*dist;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.lens=mm;c.data.dof.use_dof=True;c.data.dof.focus_distance=dist
 c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 return c
lens(49,'Where wood meets earth',(.012,-.031,.119),(.254,-1.,.254),1.842,85,18,1060,784)
lens(50,'Below the collar',(.007,-.025,-.045),(.287,-1.,.203),2.706,80,25,1120,784)
lens(51,'The rooted cutting',(.011,.002,-.057),(-.413,-1.,.188),.734,85,28,1056,768)
lens(52,'The side branches of a root',(-.16,-.057,-.052),(-.42,-1.,.542),1.037,87,22,1060,784)
lens(53,'The shoulder settles',(-.021,-.064,.081),(-.427,-1.,.306),1.142,76,18,1060,784)
lens(54,'At the soil line',(.016,.012,.105),(-.235,-1.,.114),1.964,82,18,1120,784)
for f,label in [(1,'A rooted cutting'),(55,'First principal root'),(219,'Roots beneath the crown'),(265,'First shoulder'),(383,'Branching below'),(526,'Last separate roots'),(527,'Joined collar')]:s.timeline_markers.new(label,frame=f)
