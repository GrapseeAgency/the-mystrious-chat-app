"""The heel of the cutting meets the floor, and the new whip carries foliage."""
# An irregular cambial collar at the cutting base and four young root shoulders
# disappear into the mature radial expansion. The earlier sub-grade roots remain.
def lowmesh(name,pts,radii,n):
 vs=[];fs=[];U=X;ob=new(name,block);m=ob.data
 for j,p in enumerate(pts):
  tang=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  if abs(tang.dot(U))>.962:U=tang.orthogonal()
  U=(U-tang*tang.dot(U)).normalized();B=tang.cross(U)
  for k in range(n):
   phase=2*pi*k/n
   vs.append(p+radii[j]*(1+.091*cos(phase*3+.21*j)+.062*sin(5*phase-.07*j))*(U*cos(phase)+B*sin(phase)))
   if j>0:
    x=(j-1)*n+k;y=(j-1)*n+(k+1)%n;fs.append((x,y,y+n,x+n))
 fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
 m.from_pydata(vs,[],fs);m.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));m.materials.append(member('01B'));m.update()
 return ob
base=along(.018,1)
for i in range(5):
 pts=[];radii=[];q=rng('heel'+str(i))
 angle=[0.,1.77,3.29,4.666,5.874][i]
 lateral=V((cos(angle),sin(angle),0))
 tangent=Z.cross(lateral);r=q.uniform(.019,.032)
 for j in range(18):
  t=j/17
  if i==0:
   pts.append(along(.005+.043*t,1)-base);radii.append(.003+.0042*(1-t)**1.83)
  else:
   p=along(.032-.026*t,1)-base+r*t**1.39*lateral+.0011*tangent*sin(7*t)
   p.z+=.00121*sin(t*7.47)
   pts.append(p);radii.append(.00027+.0029*(1-t)**1.18)
 heel=lowmesh('Heel • %02d'%i,pts,radii,11)
 heel.location=base
 show(heel,[(1,True),(188,False)])
 sizes(heel,[(1,.914 if i==0 else .74),(39,1.23),(96,1.82),(123,2.02),(153,1.27),(187,.001)])
 key(heel,'color',[(1,(.103,.063,.027,1)),(56,(.092,.073,.031,1)),(171,(.057,.038,.022,1))])
# Preserve all fixed cameras; make room in the moving 25 for bowed first leaves.
zoom=next(q for q in D.objects if q.name.startswith('25 ·'))
fx=ch(zoom,'location',0);offsets=[-.033,-.022,-.005]
for j,v in enumerate(offsets):
 k=fx.keyframe_points[j];k.co.y+=v;k.handle_left.y+=v;k.handle_right.y+=v
fx.update()
cam=next(q for q in D.objects if q.name.startswith('20 ·'))
def optics(name,poi,direction,span,w,h):
 c=new(name,stage,cam.data.copy());c['Width']=w;c['Height']=h
 c.location=poi+direction.normalized()*10;c.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
 c.data.ortho_scale=span;c.data.dof.use_dof=False
 return c
optics('31 · Petiole and silk',V((.061,-.02,.245)),V((.164,-1,.434)),.463,960,1080)
optics('32 · After the fall',V((-.076,-.13,.044)),V((.16,-1,.611)),.726,1080,720)
optics('33 · Searching lead',V((-.018,.051,1.185)),V((-.194,-1,.25)),.736,826,1040)
# The original extension and its leaves used to multiply two long ease-in
# curves. Reveal each node as it unfolds instead of leaving a bare long pole.
for i in range(28):
 o=D.objects['Tip · %02d'%i];t=flushtimes(o)[1][0];q=rng('term'+str(i))
 end=ch(o,'scale',0).keyframe_points[-1].co.x
 sizes(o,[(t+5,.31),(t+13,.667),(t+24,.879)])
 rest=V(o.rotation_euler[:]);phase=q.uniform(-pi,pi)
 for f in list(range(t,421,6))+[430]:
  k=(1.-soft((f-385)/45))
  key(o,'rotation_euler',[(f,rest+k*V((.064*impulse(f),.085*sin(.156*f+phase),.086*cos(f*.137+phase))))])
 for j in (7,14):
  item=D.objects['Terminal leaf · %02d / %02d'%(i,j)]
  peak=ch(item,'scale',0).keyframe_points[1].co.y
  bud=t+q.randint(4,7)+(2 if j==14 else 0);top=bud+q.randint(14,19)
  for n in ('hide_render','hide_viewport','scale'):
   for fc in action(item).fcurves:
    if fc.data_path==n:
     fc.keyframe_points[1 if n.startswith('hide') else 0].co.x=bud
     if n=='scale':fc.keyframe_points[1].co.x=top
     fc.update()
  key(item,'color',[(bud,(.291,.162,.063,1)),(top-2,(.193,.317,.052,1)),(top+8,(.059,.195,.026,1))])
  fold=item.data.shape_keys.key_blocks['Folded primordium']
  f=ch(item.data.shape_keys,fold.path_from_id('value'))
  f.keyframe_points[0].co.x=bud;f.keyframe_points[1].co.x=top-2;f.update()
  # Do not disturb adult foliage or inherited release keys.
  rest1=V(item.rotation_euler[:]);sm=q.uniform(.9,1.21)
  for f in list(range(bud,424,5))+[433]:
   k=1.-soft((f-385)/48)
   key(item,'rotation_euler',[(f,rest1+k*V((.086*sin(.202*f+phase),.142*impulse(f-2.2),.105*sin(.182*f+phase))))])
log('New root heel and tip deployment')
