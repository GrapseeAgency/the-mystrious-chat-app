"""Study the same live plant. The close camera follows the selected node in
world space, with no change to focal length or image framing across bloom."""
def lens(number,title,center,direction,distance,focal,stop,w,h):
 cam=new('%02d · '%number+title,stage,D.cameras.new('Kasumi • '+title))
 cam['Width']=w;cam['Height']=h
 ray=V(direction).normalized()
 cam.location=V(center)-distance*ray;cam.rotation_euler=ray.to_track_quat('-Z','Y').to_euler()
 cam.data.lens=focal;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=distance
 cam.data.dof.aperture_fstop=stop;cam.data.dof.aperture_blades=9
 return cam
s.frame_set(726);series=defaultdict(list)
for o in flower.objects:series[o.parent].append(o)
for ax in series:series[ax].sort(key=lambda o:o['Floret'])
def pt(o):
 return o.matrix_world@V(coords(o.data.shape_keys.reference_key.data)[27:52].mean(0))
def chosen(ax):
 bunch=series[ax];w=bunch[int(.3*len(bunch)):int(.84*len(bunch))]
 return min(w,key=lambda o:pt(o).y*.76+(pt(o)-o.matrix_world.translation).y*1.27)
hero=chosen(front[0]);hero2=chosen(front[5]);spot=pt(hero);anchor=hero.matrix_world.translation
cam=lens(38,'By the petal | F726',spot,(.072,1.,.131),.367,102,15.37,1136,1256)
cam['Focus flower']=hero.name
# Camera winch follows only the station, never a global scale change.
cam.location-=anchor
c=cam.constraints.new('COPY_LOCATION');c.target=hero;c.use_offset=True
cam1=lens(39,'Lilac rain | F712',pt(hero2),(-.042,1.,.074),1.309,94,6.174,896,1280)
cam1['Focus flower']=hero2.name
lens(40,'The last to open | F732',front[0].matrix_world@V(coords(front[0].data.vertices)[-10:].mean(0)),(.12,.96,.057),.579,112,12.,1136,1120)
# The drop study keeps a petal and its own mother framed together.
def score(n):
 o=D.objects[n];p=pt(o)
 return p.y-.31*(p-o.matrix_world.translation).length
candidate=min(casts,key=score);t0=casts[candidate]['Cast frame']
s.frame_set(int(t0));donor=D.objects[candidate];world=pt(donor)
release=lens(41,'Casting a standard | F%d'%t0,world-V((0,0,.062)),(.077,1.,.064),.826,94,10.,896,1256)
release['Focus flower']=candidate;release['Cast frame']=t0
log('Study frames:',hero.name,hero['Floret'],hero2.name,hero2['Floret'],candidate,t0)

