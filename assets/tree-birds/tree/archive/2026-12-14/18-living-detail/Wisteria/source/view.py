"""Attach two new studies to the same garden. No object is made
transparent, moved or pruned to obtain an unobstructed shot."""
from mathutils import Vector as V
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
def camera(idx,title,lens,stop):
 dat=D.cameras.new('Aoba • '+title)
 o=D.objects.new(str(idx)+' · '+title,dat);stage.objects.link(o)
 o['Width']=1120;o['Height']=944
 dat.lens=lens;dat.clip_start=.001;dat.clip_end=150.
 dat.dof.use_dof=True;dat.dof.aperture_fstop=stop
 dat.dof.aperture_blades=9
 return o
def focus(o,look,offset):
 o.location=look+offset
 o.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
 o.data.dof.focus_distance=offset.length
def shoot(c,f):
 c.keyframe_insert(data_path='location',frame=f)
 c.keyframe_insert(data_path='rotation_euler',frame=f)
 c.data.keyframe_insert(data_path='dof.focus_distance',frame=f)
s.frame_set(755)
dep=bpy.context.evaluated_depsgraph_get()
C=cam(41)
proj=np.array(C.calc_matrix_camera(dep,x=C['Width'],y=C['Height'])@C.matrix_world.inverted())
def project(x):
 w=np.concatenate([x,np.ones((len(x),1))],axis=1)@proj.T
 return w[:,:2]/w[:,3,None]*.5+.5,w[:,3]
# Find a real, occupied pinna in the foreground of the previous frame 755.
# Select once; no switching to another more convenient leaf as it develops.
candidates=[]
height={}
for o in leaves:
 if o.hide_render or o.data in skip:continue
 lifecycle=fc(o,'hide_render')
 if lifecycle and (lifecycle.evaluate(723)>.5 or lifecycle.evaluate(770)>.5):continue
 g=o.evaluated_get(dep);n=o['Leaflets'];m=np.array(g.matrix_world)
 points=coords(g.data.vertices)@m[:3,:3].T+m[:3,3]
 x=points[-61*n:].reshape(n,61,3)[:,:40].reshape(n,8,5,3)
 centre=x[:,4,2];p,z=project(centre)
 heel,h=project(x[:,0,2]);tip,t=project(x[:,7,2]);size=np.linalg.norm(tip-heel,axis=1)
 view=unit(centre-np.array(C.location))
 norm=unit(np.cross(x[:,5,2]-x[:,3,2],x[:,4,4]-x[:,4,0]))
 front=np.abs((norm*view).sum(1))
 for i in range(n):
  if .105<z[i]<1.53 and .02<p[i,0]<.92 and .5<p[i,1]<.98 and front[i]>.19 and size[i]>.046:
   score=np.linalg.norm((p[i]-[.419,.786])*[.67,1.])-.427*min(.238,size[i])-.058*front[i]+.053*z[i]
   candidates.append((score,o.name,i,x[i].copy(),p[i],z[i]))
 height[o]=np.linalg.norm(centre-np.array(C.location),axis=1).min()
assert candidates
score,name,index,points,pixel,distance=min(candidates,key=lambda x:(x[0],x[1],x[2]))
subject=D.objects[name]
log('Subject',name,index,pixel.tolist(),distance,'candidates',len(candidates))
c66=camera(66,'Into the foliage',98.,28.)
c66['Pinna']=name;c66['Index']=int(index)
center=V(.63*points[4,2]+.37*points[7,2])
along=V(points[6,2]-points[3,2]).normalized()
up=V(np.cross(points[5,2]-points[3,2],points[4,4]-points[4,0])).normalized()
eye=(C.location-center).normalized()
if eye.dot(up)<0:up=-up
ward=(.35*eye+.65*up).normalized();reach=V(points[7,2]-points[0,2]).length
delta=ward*max(.159,min(.312,reach*4.64))
# The camera drifts more slowly than the blade laterally. In depth its
# focus follows the actual terminal vein, preserving the background breeze.
def follow_pinna(lens,look,offset,w):
 # Read the deformed object, including its inherited training pose.
 for t in (722,728,733,738,741,745,749,752,755,759,763,769):
  s.frame_set(t);g=subject.evaluated_get(bpy.context.evaluated_depsgraph_get())
  local=coords(g.data.vertices)[-61*subject['Leaflets']:].reshape(-1,61,3)[index]
  q=g.matrix_world@V(w*local[22]+(1.-w)*local[37])
  direct=look.lerp(q,.83)
  if t==755:log('Aim delta mm',1000.*(look-q).length,tuple(look),tuple(q),'reach',reach,'offset',tuple(offset))
  focus(lens,direct,offset)
  lens.data.dof.focus_distance=offset.length+offset.normalized().dot(direct-q)
  shoot(lens,t)
follow_pinna(c66,center,delta,.63)
s.frame_set(755)
# Add a gentler second view along this precise leaflet, not a duplicate.
c69=camera(69,'Taper in a breeze',108.,29.)
c69['Pinna']=name;c69['Index']=int(index)
focus(c69,V(.55*points[5,2]+.45*points[7,2]),delta*.636)
# Smooth the outline where it enters the close views. No subdivision
# replaces a shape key or changes any control point of a runner.
near=sorted(height,key=lambda o:(height[o],o.name))
primary=set(near[:26]);secondary=set(near[:148]);primary.add(subject)
chosen=set(primary)|secondary
for o in leaves:
 if 'Ibuki attachment intervals'in o:primary.add(o);chosen.add(o)
for o in sorted(chosen,key=lambda a:a.name):
 mod=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
 if mod is None:mod=o.modifiers.new('Aoba • waterline','SUBSURF')
 mod.show_render=True;mod.show_viewport=False
 mod.render_levels=2 if o in primary else 1
log('Smoothed near leaves',len(primary),len(chosen))
hero=D.objects['K • 000.06'];flight=newly_free[hero.name]
c67=camera(67,'The spent flower',103.,21.)
c68=camera(68,'Touchdown',96.,27.)
f=int(flight['Aoba · launch']);landing=int(flight['Aoba · landing'])
for c in (c67,c68):
 c['Flower']=hero.name;c['Air control']=flight.name
 c['Cast frame']=f;c['Land frame']=landing
shape=loose_geom(hero)
def whereabouts(t):
 v=shape(t)
 return world_at(hero if t<=f else flight,t)@V(v[27:152].mean(0))
for t in range(f-16,landing+7):
 # The background travels while the flower tumbles. A gentle lift of
 # the camera near the end reveals the real studio floor.
 u=max(.0,min(1.,(t-f)/(landing-f)))
 eye=V((-.028-.02*sin(u*pi),-.257-.016*sin(u*pi),.067+.093*u*u))
 focus(c67,whereabouts(t),eye)
 shoot(c67,t)
for a in (c67,c67.data):
 for curve in a.animation_data.action.fcurves:
  for pt in curve.keyframe_points:pt.interpolation='LINEAR'
focus(c68,whereabouts(landing)+V((.0,.0,.018)),V((.077,-.327,.167)))
log('Flower lens launch',f,'landing',landing,flight.name)
