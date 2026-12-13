# The local bend is one additional native shape per axis. The corresponding
# Bezier values and slopes are mapped onto the original pedicel sockets, so
# that a moving flower does not drift off its parent between keys.
def spline(fc,frame,y,dy):
 c=fc.keyframe_points;c.add(len(y))
 for j,(pt,f,v,vel) in enumerate(zip(c,frame,y,dy)):
  left=(f-frame[j-1])/3 if j else 1
  right=(frame[j+1]-f)/3 if j<len(frame)-1 else 1
  pt.co=(f,v);pt.interpolation='BEZIER';pt.handle_left_type='FREE';pt.handle_right_type='FREE'
  pt.handle_left=(f-left,v-left*vel);pt.handle_right=(f+right,v+right*vel)
 fc.update()
def smooth(o,lvl):
 mod=o.modifiers.new('Petal fold • non-destructive','SUBSURF');mod.levels=1;mod.render_levels=lvl;mod.quality=2;mod.show_only_control_edges=True;mod.show_viewport=False
def surface(o,fl):
 # Parameterise every flared standard and wing in the same local fan space.
 uv=o.data.attributes.new('Lamina','FLOAT_VECTOR','POINT')
 uv.data.foreach_set('vector',(whole_uv if fl else fan_uv).ravel())
fan_uv=np.array([[(i%5-2)/2,i//5*.25,0] for i in range(25)],'f')
whole_uv=np.tile(np.vstack([np.zeros((27,3),'f'),np.tile(fan_uv,(5,1))]),(2,1))
kids=defaultdict(list)
for o in flower.objects:kids[o.parent].append(o)
# Fixed envelope moves across the canopy; a load-dependent return pulse
# bends the tip after the shoulder has already begun to turn.
def drift(f,x,y,ph,lag):
 t=f-4.3*x-3.6*y-lag
 G=.19+.76*bell((t-693)/17)+.67*bell((t-723)/13)+.81*bell((t-756)/12)+.61*bell((t-1036)/19)+.91*bell((t-1075)/13)
 return G*(.69*sin(.125*t+.62)+.245*sin(.185*t+ph)+.136*sin(.057*t-.9)+.195*sin(.27*t+ph*.7))
front=set(sorted(rac.objects,key=lambda o:o.matrix_world.translation.y)[:46])
# Give the exposed tips soft silhouettes, avoiding dense subdivision on
# the occluded interior. Deformation and colour still affect every flower.
n_soft=0; blossoms=0
def objpath(fc,fs,vs):
 kps=fc.keyframe_points;kps.add(len(fs));kps.foreach_set('co',np.column_stack((fs,vs)).astype('f').ravel());fc.update()
for ro in rac.objects:
 rr=rng(ro.name);x,y,z=ro.matrix_world.translation;ph=rr.uniform(-pi,pi)
 geom=coords(ro.data.vertices).reshape(-1,5,3);sockets=geom[2:].mean(1)
 leng=sockets[0,2]-sockets[-1,2];span=float(leng*ro.scale.z)
 L=np.linspace(0,1,11)
 # Lift the last few buds slightly in still air: neither a rigid line nor a
 # repetitive sine. Carry that same change to all the original attachments.
 bow=rr.uniform(.011,.045);phase=rr.uniform(-pi,pi)
 lateral=leng*bow*(.6*np.sin(pi*L)*np.sin(4.1*L+phase)-L**3)
 geom[2:,:,0]+=lateral[:,None]
 geom[2:,:,1]+=(.014*leng*L**2*sin(phase))[:,None]
 write(ro.data.vertices,geom);ro.data.update()
 curve=leng*rr.uniform(.062,.097)*L**1.75
 ro.shape_key_add(name='Unloaded',from_mix=False)
 shape=ro.shape_key_add(name='Trailing breeze',from_mix=False);shape.slider_min=-1.2;shape.slider_max=1.2
 free=geom.copy();free[2:,:,0]+=curve[:,None];write(shape.data,free)
 lag=3.45+5.4*span;fs=np.array([*range(639,789,6),*range(995,1100,6)],float)
 strength=lambda t:drift(t,x,y,ph,lag)
 w=np.array([strength(f) for f in fs]);dw=np.array([(strength(f+.01)-strength(f-.01))/.02 for f in fs]);dw[[0,24,25,-1]]=0
 shape.keyframe_insert(data_path='value',frame=1)
 fc=action(ro.data.shape_keys).fcurves[0];fc.keyframe_points.clear()
 spline(fc,fs,w,dw)
 cluster=sorted(kids[ro],key=lambda o:o['Floret'])
 for idx,ob in enumerate(cluster):
  t=idx/max(1,len(cluster)-1);r=rng(ob.name)
  v=ob.location[:];q=float(np.clip((sockets[0,2]-v[2])/leng,0,1))
  axis1=geom[2:].mean(1)
  px,py,pz=[float(np.interp(q,L,axis1[:,j])) for j in range(3)]
  ob.location=(px,py,pz)
  amp=float(np.interp(q,L,curve))
  fc=action(ob).fcurves.new('location',index=0,action_group='Raceme • attached')
  spline(fc,fs,px+amp*w,amp*dw)
  assert len(ob.data.vertices)==304 and len(ob.data.shape_keys.key_blocks)==2
  # Work in each original petal's own anatomy. Retain both old shape keys,
  # tuck the lower lobes, ruffle the exposed banner, roll the point of the
  # keel, and vary the angle at which the opened floret faces the light.
  verts=coords(ob.data.vertices).reshape(2,152,3)
  shut=coords(ob.data.shape_keys.key_blocks[1].data).reshape(2,152,3)
  for i,(m,closed) in enumerate(zip(verts,shut)):
   start=m[:4].mean(0);bearing=m[8:12].mean(0)-start
   # Always join the two stalks, even as the bud shrinks. Old second-bearing
   # offset is retained at the knee, never as a disconnected endpoint.
   for a in (m,closed):
    a[:4]-=start;a[4:8]-=.505*start
   axis=bearing/np.linalg.norm(bearing[:2]);axis[2]=0
   side=np.array([-axis[1],axis[0],0])
   tip=m[22:27].mean(0);side0=(m[30]-m[28]);side0/=np.linalg.norm(side0)
   d=np.cross(axis,side0);d/=np.linalg.norm(d)
   length=np.linalg.norm(m[30]-m[28])/.072
   twirl=r.uniform(-.217,.214)
   # An airy, reflexed banner above the wings; variable notch and edges.
   at=m[27:52].reshape(5,5,3);u=np.linspace(-1,1,5)[None,:,None];a=np.linspace(0,1,5)[:,None,None]
   curl=r.uniform(-.035,.087);dr=r.uniform(-.35,.16)
   at+=length*(axis*((-.243+dr*.41)*a**2+.083*np.sin(1.73*pi*u+twirl)*a**2+.092*u**2*a)+
        d*(.147*a-.177*a**3*u**2+twirl*u*a**2+curl*np.cos(5*u)*a**3)+side0*(.057*u*a+.043*np.sin(3.81*a)*u**3))
   # Rounded outer edges and a shallow fold through the notch.
   at[-1,0:5:4]-=length*(.133*d+.106*axis)
   at[-1,2]-=length*(r.uniform(.063,.164)*d+.049*axis)
   for j in (1,2,3,4):
    wing=m[27+25*j:52+25*j].reshape(5,5,3);sign=1 if j%2==0 else -1
    wing+=length*(d*(.104*a-.13*u**2*a**2+.055*np.sin(pi*a))+
           side0*(sign*(.102*a**2-.11*a**3*u**2+.062*np.sin(2.95*a)))+axis*(-.089*a**2*u**2))
   # Tip buds taper more gently than the inherited hard triangular end.
   for a in (m,closed):
    p=a[22:27].mean(0)
    a[27:]=p+(a[27:]-p)*(r.uniform(.965,1.096)+.245*t**2)
   # Bearing variation is a rotation about the calyx, not a detached shape.
   delta=np.array(Q(V(side),.048+.115*t+r.uniform(-.14,.21)).to_matrix())
   m[27:]=tip+(m[27:]-tip)@delta.T
   blossoms+=1
  write(ob.data.vertices,verts);write(ob.data.shape_keys.key_blocks[0].data,verts)
  write(ob.data.shape_keys.key_blocks[1].data,shut)
  surface(ob,True)
  if ro in front or (span>.499 and t>.49):
   smooth(ob,1);n_soft+=1
  ob.data.update()
  # Bloom opens downward. The flower fades whilst attached. A blush of
  # pink and ivory precedes release rather than all sprays vanishing at once.
  color=np.array(ob.color[:3])
  soft_tint=np.array([1.12,.95,1.035])*(1+.073*sin(ph+6*t))
  middle=np.maximum(color*soft_tint,[.66,.481,.787])
  fade=middle*np.array([1.25,1.19,.92])
  buds0=middle*np.array([.421,.317,.714])
  a=action(ob.data.shape_keys).fcurves[0];starts=[];tones=[]
  for j in (0,4):
   f0,f1,f2,f3=[float(pt.co.x) for pt in a.keyframe_points[j:j+4]]
   if f2<f1+3:f1=f2-3
   starts.extend([f0,f1,f2,f3]);tones.extend([buds0,middle,fade,fade*.786])
  for i in range(3):objpath(action(ob).fcurves.new('color',index=i,action_group='Phenology • corolla'),starts,np.array(tones)[:,i])
log('Shaped flowers',blossoms,'softened carriers',n_soft)
# Resolve each loose banner from the correct evaluated mother and frame.
# The landing now persists, curling down to the surface, then fading by scale.
s.frame_set(725)
released=defaultdict(list)
for o in petals.objects:
 start=action(o).fcurves.find('location',index=0).keyframe_points[0].co.x
 released[int(start)].append(o)
for when,lst in sorted(released.items()):
 s.frame_set(when);dep=bpy.context.evaluated_depsgraph_get()
 for o in lst:
  r=rng(o.name);donor=D.objects[o['Mother']];tpl=donor.evaluated_get(dep)
  # Use the editable control cage of the mother, before Catmull–Clark smoothing.
  mix=donor.data.shape_keys.key_blocks[1].value
  a,b=[coords(k.data)[27:52] for k in donor.data.shape_keys.key_blocks]
  mat=tpl.matrix_world.copy();w=a*(1-mix)+b*mix;at=w.mean(0);start=mat@V(at)
  assert not tpl.hide_render and start.z>2
  shape=(w-at)@np.array(mat.to_3x3()).T
  write(o.data.vertices,shape);surface(o,False);smooth(o,1);o.data.update()
  clear(o,{'hide_render','hide_viewport','location','rotation_euler','scale'});o.color=donor.color[:]
  age=r.uniform(18,33);dry=r.uniform(824,882)
  sign=r.choice((-1,1));dx=r.uniform(.105,.369)*sign
  if start.x< -2.17:dx=abs(dx)
  if start.x>-.177:dx=-abs(dx)
  azimuth=r.uniform(-1.28,1.28);gust=r.uniform(.037,.108)
  e=V((V(np.cross(shape[4]-shape[0],shape[-3]-shape[2])).normalized().rotation_difference(Z)).to_euler())
  e.x+=sign*2*pi
  from mathutils import Euler
  landing=.0195-min((Euler(e).to_matrix()@V(pt)).z for pt in shape)
  loc=[];turn=[]
  for u in (0,.061,.141,.247,.355,.474,.582,.704,.818,.905,.98,1):
   offset=V((dx*u+gust*sin(3.37*pi*u)*sin(pi*u),-.217*u+.122*sin(3*pi*u),-(start.z-landing)*u**1.37))
   rot=u*e+V((sin(4*pi*u)*.32,.59*sin(3*pi*u),azimuth*sin(pi*u)))
   loc.append((when+age*u,start+offset));turn.append((when+age*u,rot))
  key(o,'location',loc);key(o,'rotation_euler',turn)
  sizes(o,[(when,.015),(when+2.6,1),(when+age,.95),(dry-8,.803),(dry,.001)])
  show(o,[(1,False),(when,True),(dry+.01,False)])
  o['Cast frame']=when;o['Land frame']=when+age;o['Dry frame']=dry
log('Petal fall',len(petals.objects))
