"""The same focal length, target, location and aperture on both masters."""
s.frame_set(726)
def observer(i):
 return D.objects[next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(str(i)+' ·'))['Focus flower']]
def lens(num,what,hero,view,l,m,aperture,w,h,offset=(0,0,0)):
 o=observer(hero);v=V(view).normalized()
 here=o.matrix_world @ (sum((p.co for p in o.data.vertices[27:52]),V())/25)
 goal=here+V(offset)
 c=new('%02d · '%num+what,stage,D.cameras.new('Fuji • '+what))
 c['Width']=w;c['Height']=h;c['Focus flower']=o.name
 c.location=goal-o.matrix_world.translation+v*l
 c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.lens=m;c.data.dof.use_dof=True;c.data.dof.focus_distance=l
 c.data.dof.aperture_fstop=aperture;c.data.dof.aperture_blades=9
 track=c.constraints.new('COPY_LOCATION');track.target=o;track.use_offset=True
def fixed_lens():
 hero=observer(38)
 e=new('60 · One flower | high spring',stage,D.cameras.new('Fuji • silk'))
 e['Width']=1064;e['Height']=950;e['Focus flower']=hero.name
 v=V((.167,-1.,.126)).normalized();d=.201
 e.location=V((.007,-.031,-.022))+v*d
 e.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 e.data.lens=111;e.data.dof.use_dof=True;e.data.dof.focus_distance=d
 e.data.dof.aperture_fstop=27;e.data.dof.aperture_blades=9
 a=e.constraints.new('COPY_LOCATION');a.target=hero;a.use_offset=True
fixed_lens()
if 'log' in globals():
 lens(61,'From the side',38,(-.88,-1.,.195),.262,115,27,1032,932,(.001,.001,-.009))
 lens(62,'After the first flowers fade',41,(.22,-1.,-.074),.605,128,16,858,1120,(.012,.003,-.031))
 lens(63,'Front of the second spray',39,(.107,-1.,.181),.333,102,19,890,1086,(0,.002,-.004))
 for f,label in [(681,'Rolled silk'),(689,'The banner lifts'),(699,'Unfurled wings'),(739,'Tired wings'),(753,'The banner falls')]:
  s.timeline_markers.new(label,frame=f)
