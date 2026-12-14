"""A whole spent floret, not a bright dot vanishing into a stem.
Use the same linked Blender mesh and relative keys on either side.
The old falling standards are unaffected; they are not whole flowers.
This is an authored, compressed season, not a rigid body integrator."""
from collections import defaultdict
from random import Random
from mathutils import Matrix, Quaternion, Euler, Vector as V
import numpy as np,math
def world_at(o,f):
 def vector(prop):
  return [cv.evaluate(f) if (cv:=fc(o,prop,i)) else value for i,value in enumerate(getattr(o,prop))]
 mode=o.rotation_mode
 if mode=='QUATERNION':r=Quaternion(tuple(vector('rotation_quaternion'))).normalized()
 elif mode=='AXIS_ANGLE':
  a,*axis=vector('rotation_axis_angle')
  r=Quaternion(V(axis),a)
 else:r=Euler(tuple(vector('rotation_euler')),mode)
 rel=Matrix.LocRotScale(V(vector('location')),r,V(vector('scale')))
 return rel if not o.parent else world_at(o.parent,f)@o.matrix_parent_inverse@rel
def loose_geom(o):
 sk=o.data.shape_keys
 v=coords(sk.reference_key.data)
 blocks=[(coords(k.data)-v,fc(sk,k.path_from_id('value')))for k in list(sk.key_blocks)[1:]]
 return lambda f:v+sum(d*c.evaluate(f) for d,c in blocks)
def flag(o,f,on):
 for name in ('hide_render','hide_viewport'):
  setattr(o,name,not on);o.keyframe_insert(data_path=name,frame=f,group='Aoba • on the air')
def hold(c):
 # Already-drawn tired pose lingers on the linked mesh while in the air.
 # Only the reset between springs moves; the two opening times are unchanged.
 a=c.keyframe_points;index=next(i for i,p in enumerate(a) if p.co.y>.999)
 p,q=a[index],a[index+1]
 assert p.co.x<800 and q.co.y==0.
 p.interpolation='CONSTANT';q.co.x=p.co.x+84.
 c.update()
def adjust_life(o):
 sk=o.data.shape_keys
 p=sk.key_blocks['In bud'];t=fc(sk,p.path_from_id('value')).keyframe_points
 f=min(math.ceil(t[3].co.x),int(fc(o.parent,'scale',0).keyframe_points[4].co.x),
       math.floor(fc(o,'hide_render').keyframe_points[2].co.x-.5))
 # Only the hidden reset used to start re-closing an old flower on
 # the ground. Keep the open basis under the tired-silk key until
 # the next cycle. The original eight calendar points never move.
 t[3].interpolation='CONSTANT'
 fc(sk,p.path_from_id('value')).update()
 assert f>=t[1].co.x and f>726 and f<790,(o.name,f)
 for attr in ('hide_render','hide_viewport'):
  track=fc(o,attr);pk=track.keyframe_points
  assert pk[2].co.y>.5
  pk[2].co.x=f+.5;track.update()
 for axis in range(3):
  track=fc(o,'scale',axis);pk=track.keyframe_points
  assert pk[3].co.y==1 and pk[4].co.y<.01
  pk[4].co.y=1.;track.update()
 hold(fc(o,'["silk_age"]'))
 hold(fc(sk,sk.key_blocks['Fuji • tired silk'].path_from_id('value')))
 o['Aoba · launch']=f
 return f
def emit(c,f):
 pts=c.keyframe_points
 pts.add(len(f))
 pts.foreach_set('co',np.asarray(f,dtype='f').ravel())
 for k in pts:k.interpolation='LINEAR'
 c.update()
def path(o,q,launch):
 # Axis-angle on the attached floret, quaternions once it breaks free.
 # First frame in air is one step after the last attached pose.
 rnd=Random('Aoba '+o.name)
 length=rnd.randint(31,40);land=launch+length;clear=land+rnd.randint(14,25)
 q['Aoba · landing']=land;q['Aoba · clears']=clear
 origin,R,scale=world_at(o,launch).decompose()
 assert max(scale)-min(scale)<.0001 and min(scale)>.12,(o.name,tuple(scale))
 q.scale=scale
 q.rotation_mode='QUATERNION'
 q.color=tuple(fc(o,'color',i).evaluate(launch) for i in range(3))+(1.,)
 q['silk_age']=1.
 q['Aoba · tone']=float(o['Aoba · tone'])
 flag(q,1,False);flag(q,launch+.5,True);flag(q,clear-.5,False)
 for curve in q.animation_data.action.fcurves:
  for k in curve.keyframe_points:k.interpolation='CONSTANT'
 for i,amount in enumerate(q.color[:3]):
  q.keyframe_insert(data_path='color',index=i,frame=launch)
  q.color[i]=amount*(.722,.604,.557)[i]
  q.keyframe_insert(data_path='color',index=i,frame=land)
  q.color[i]=amount*(.487,.378,.254)[i]
  q.keyframe_insert(data_path='color',index=i,frame=clear)
 curve=q.animation_data.action.fcurves
 geo=loose_geom(o)
 local=geo(launch)*np.array(scale)
 centre=V(local[27:152].mean(0))
 first=origin+R@centre
 # Drift is in the garden's horizontal plane. The neighbouring flowers
 # agree about the wind but not about the moment it catches them.
 phase=rnd.uniform(-math.pi,math.pi)
 gust=rnd.uniform(.054,.176);side=rnd.uniform(-.26,.052)
 flutter=rnd.uniform(1.1,1.96);sweep=rnd.uniform(.48,1.18)
 axis=V((rnd.uniform(-1.,1.),rnd.uniform(-1.,1.),rnd.uniform(-.4,.4))).normalized()
 roll=V((1.,rnd.uniform(.03,.66),rnd.uniform(-.37,.31))).normalized()
 up=V((0.,0.,1.))
 # The floret settles on its side with a modest roll; the lowest
 # position is measured in the transformed coordinates of all 157 points.
 v=geo(land)*np.array(scale)
 norm=V(np.linalg.svd(v-v.mean(0),full_matrices=False)[2][-1])
 rest=(R@norm).rotation_difference(up if (R@norm).z>0 else -up)@R
 rest=Quaternion(up,rnd.uniform(-math.pi,math.pi))@rest
 rest=Quaternion(roll,rnd.uniform(-.126,.126))@rest
 zlast=.01831-(v@np.asarray(rest.to_matrix())[2]).min()
 centre_last=zlast+(rest@centre).z
 t_end=first.z-centre_last
 assert t_end>1.
 # Viewport-safe wind: a broad, mostly rightward current above the
 # profile's text area, carrying on down the open trailing edge.
 c=portrait_cam;ppu=c['Height']/c.data.ortho_scale
 cx=(c.matrix_world.inverted()@first).x*ppu+.5*c['Width']
 wind=V(c.matrix_world.to_3x3().col[0]);wind.z=0.;wind.normalize()
 drawn=max(.0,(306.-cx)/ppu)
 drag=min(.84,drawn)+rnd.uniform(.072,.319)
 drag=min(drag,(701.-cx)/ppu)
 jolt=rnd.uniform(-.075,.085)
 phases=sorted({0,1,2,3,5,7,9,*range(12,length-4,3),length-4,length-2,length-1,length})
 route=[];prev=R
 for step in phases:
  t=step/length
  # Smoothly accelerate into the prevailing current. The swaying
  # reference point is the flower centre, not the heel of the stalk.
  tx=1-(1.-t)**2.12
  sx=jolt*math.sin(math.pi*t)+.047*t*(math.sin(2.*math.pi*t+phase)-math.sin(phase))
  sy=side*t+gust*t*math.sin(math.pi*t*2.4+phase)
  C=first+wind*(drag*tx+sx)+V((0.,sy,-t_end*(t**1.66)))
  rot=Quaternion(axis,t*math.tau*sweep)@R
  rot=Quaternion(roll,(math.sin(phase+t*math.tau*flutter)-math.sin(phase))*.409)@rot
  w=max(.0,min(1.,(t-.683)/.317))
  rot=rot.slerp(rest,w*w*(3.-2.*w))
  if rot.dot(prev)<0:rot.negate()
  prev=rot
  loc=C-rot@centre
  if step==0:loc=origin;rot=R
  if step==length:loc.z=zlast
  # A mildly contrary breeze at the far edge. It remains one wind path,
  # not a camera-dependent visibility switch.
  projx=(c.matrix_world.inverted()@C).x*ppu+.5*c['Width']
  if step>0 and projx>712:loc-=wind*((projx-712)/ppu)
  route.append((launch+step,tuple(loc)+tuple(rot)))
 for m in range(1,clear-land):
  support=.01831-((geo(land+m)*np.array(scale))@np.asarray(rest.to_matrix())[2]).min()
  if m%4==0 or m==clear-land-1:
   x=list(route[-1][1]);x[2]=float(support);route.append((land+m,tuple(x)))
 for i in range(7):
  name='location' if i<3 else 'rotation_quaternion';idx=i if i<3 else i-3
  cv=curve.new(data_path=name,index=idx,action_group='Aoba • drift')
  emit(cv,[(t,x[i]) for t,x in route if t<=land or i==2])
 return launch,land,clear
# One linked air control per original floret. No donor is duplicated.
release=D.collections.new('21  /  Aoba • whole spent flowers')
plant.children.link(release)
newly_free={}
portrait_cam=cam(21)
for o in guides:
 if 'Standard released' in o.data.shape_keys.key_blocks:continue
 assert np.abs(np.array(world_at(o,726))-np.array(o.matrix_world)).max()<.000004,o.name
 f=adjust_life(o)
 q=D.objects.new('Aoba • on air %03d'%(len(newly_free)+1),o.data)
 release.objects.link(q);q['Aoba · flower']=o.name
 q['Aoba · launch']=f;q['Aoba · source spray']=o.parent.name
 sub=q.modifiers.new('Aoba • same folds','SUBSURF')
 sub.show_viewport=False;sub.render_levels=next(k.render_levels for k in o.modifiers if k.type=='SUBSURF')
 newly_free[o.name]=q
 path(o,q,f)
assert len(newly_free)==296
log('Release paths',len(newly_free),min(q['Aoba · launch']for q in newly_free.values()),max(q['Aoba · launch']for q in newly_free.values()))
