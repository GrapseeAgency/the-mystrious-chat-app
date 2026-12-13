"""Fixed magnification to show actual secondary growth rather than zooming."""
def lens(i,label,goal,view,dist,mm,stop,w,h):
 v=V(view).normalized();c=new('%02d · '%i+label,stage,D.cameras.new('Kioku • '+label))
 c['Width']=w;c['Height']=h
 c.location=V(goal)+v*dist;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.lens=mm;c.data.dof.use_dof=True;c.data.dof.focus_distance=dist
 c.data.dof.aperture_fstop=stop;c.data.dof.aperture_blades=9
 return c
for num,ix in [(42,1),(45,0),(46,3)]:
 cl,vs,cut,half,N=cuts[ix];p0=cut[9].mean(0);p1=half[9].mean(0)
 az=np.cross(np.array((0.,0.,1.)),N)
 Ray=N+.293*az+np.array((.0,.0,.15))
 lens(num,'Branch %02d • then and now'%ix,p0*.62+p1*.38,Ray,.233,108.,27.,864,1072)
cl,vs,cut,half,N=cuts[1];p0=cut[9].mean(0)
lens(43,'The bole thickens',(.018,-.032,.401),(.21,-1.,.087),2.458,92.,12.9,896,1194)
lens(44,'A handspan of braid',(-.027,-.049,.736),(-.28,-1.,.098),1.433,83.,12.,928,1154)
lens(47,'A year of training',p0+.001*N,(.39,-1.,.179),1.14,94.,14.,912,1216)
lens(48,'Old and new',(.014,-.051,1.343),(.47,-1.,.081),2.595,68.,14.,896,1228)
for f,label in [(146,'Before the winter cut'),(150,'First branch mark'),(232,'Second temporary lateral'),(233,'The exposed cut'),(261,'The rim rolls inward'),(335,'Woundwood'),(415,'Coils thicken'),(527,'Joined wood')]:
 s.timeline_markers.new(label,frame=f)
log('Seven fixed lenses')
