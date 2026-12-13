# Juvenile alternating shoots and the first winter. These are expendable young
# laterals on the training leader, distinct from its long-lived overhead framework.
juvenile=groupnew('14  /  Young laterals and their first winter')
youngtissue=member('01B')
spring=(.157,.241,.053,1.)
def breath(f,u):return .055*sin(f*.139+u)+.033*sin(.063*f-.4*u)+.017*sin(.403*f+.7*u)
def pinnate(o,f0,phase,release,return_f,prune=None,custom=None):
 # First autumn: leaves can fall, while each bud keeps its place for spring.
 j=randoms('colour'+str(phase))
 loc=o.location.copy();rot=V(o.rotation_euler[:]);size=o.scale.x
 if custom:
  loc,rot,size=custom
 ripen=(j.uniform(.043,.096),j.uniform(.198,.299),j.uniform(.015,.053),1)
 gold=(j.uniform(.558,.774),j.uniform(.314,.506),j.uniform(.024,.045),1)
 if custom:
  show(o,[(1,False),(f0,True)])
  sizes(o,[(f0,.01),(f0+11,size)])
  key(o,'color',[(f0,spring),(min(f0+13,release-3 if release else f0+13),ripen)])
 if release:
  # Retain the Noda deployment keyframes, not its premature summer pinching.
  if not custom:
   for fc in action(o).fcurves:
    if fc.data_path not in ['scale','hide_render','hide_viewport','color']:continue
    for p in list(fc.keyframe_points)[::-1]:
     if 105<p.co.x<163:fc.keyframe_points.remove(p,fast=True)
    fc.update()
  key(o,'color',[(max(f0+5,release-17),ripen),(release-2,gold)])
  duration=11+2.3*min(2,o.location.z)
  if custom:duration=14
  orient=1 if j.random()<.5 else -1
  # The cast lies to the left of the bank. Never exit the narrow right margin.
  dx=-.09-j.random()*.1 if loc.x>.0 else .093*orient
  for t in [0,.22,.42,.66,.82,1]:
   delta=V((dx*t+.034*sin(2*pi*t)*t,-.11*t,-max(.003,abs(loc.z)-.027)*(t**1.64)))
   key(o,'location',[(release+t*duration,loc+delta)])
   key(o,'rotation_euler',[(release+t*duration,rot+V((orient*t*3.03,.49*sin(pi*t),orient*.64*t)))])
  key(o,'rotation_euler',[(release+duration+3,rot)])
  key(o,'location',[(release+duration+3,loc)])
  sizes(o,[(release,size),(release+duration*.81,.91*size),(release+duration,.001)])
  show(o,[(release+duration+.03,False)])
 if return_f is not None:
  show(o,[(return_f,True)])
  key(o,'color',[(return_f,spring),(return_f+17,ripen)])
  sizes(o,[(return_f,.004),(return_f+14,size)])
  block=o.data.shape_keys.key_blocks.get('Folded primordium')
  if block:key(block,'value',[(return_f-8,.01),(return_f,1),(return_f+8,.61),(return_f+17,0)])
 if prune:
  off=prune-1
  key(o,'color',[(off-7,ripen),(off,(.28,.226,.05,1.))])
  sizes(o,[(off-6,size),(off,.001)]);show(o,[(off+.1,False)])
# Existing stem-borne first leaves. Natural loss in winter instead of perpetual green.
for i,o in enumerate([o for o in leaf.objects if o.name.startswith(('A · stem__n','Juvenile ·'))]):
 fc=action(o).fcurves.find('hide_render')
 lf=[k.co.x for k in fc.keyframe_points if k.co.y<.5][0]
 stop=next((p.co.x for p in fc.keyframe_points if p.co.y>.5 and p.co.x>lf),620)
 # Late-season buds stay sealed until after the first rest.
 if lf>107:
  for fc in action(o).fcurves:
   if fc.data_path in ['hide_viewport','hide_render','scale','color']:
    for p in fc.keyframe_points:
     if lf-.1<p.co.x<180:p.co.x=169+(p.co.x-lf)*.32+i%9
    fc.update()
  continue
 sz=max(k.co.y for k in action(o).fcurves.find('scale').keyframe_points)
 r=randoms(o.name)
 t=107+19*r.random()
 regrow=167+r.uniform(0,10) if stop>205 else None
 if regrow is None:
  clear(o,{'hide_viewport','hide_render'})
  show(o,[(1,False),(lf,True)] if lf>1 else [(1,True)])
 o.scale=(sz,)*3
 pinnate(o,lf,i,t,regrow)
 if regrow is None:show(o,[(150,False)])
# A climbing vine can lose temporary laterals during training. Leave its proximal
# wood behind as a short, tapered spur that is later enveloped by the mature bole.
# (axis station, start, duration, arm, curvature, internodes, prune, final thickness)
flights=[
 (.308,26,43,(-.313,-.083,.234),(.011,.022,.092),6,150,.0036),
 (.650,45,46,(.081,-.242,.31),(.068,-.029,.039),6,233,.0037),
 (1.029,61,42,(-.489,-.148,.326),(.036,.109,.082),7,249,.0048),
 (1.516,83,25,(.19,-.193,.163),(.031,.028,.075),4,148,.0031),
 (1.755,177,51,(-.435,.071,.409),(-.018,.068,.109),8,307,.0044),
 (2.153,199,47,(.079,-.328,.499),(.096,.006,.042),7,342,.0048),
 (2.624,239,55,(-.54,-.05,.353),(.104,-.05,.142),8,367,.0059),
 (3.034,260,62,(-.235,-.272,.349),(-.046,.027,.098),7,398,.0056)]
for i,(z,start,length,dest,arch,count,prune,width) in enumerate(flights):
 q=randoms('training'+str(z));origin=axial(z);d=V(dest);arc=V(arch)
 side=Z.cross(d.normalized()).normalized();phase=q.uniform(-1.1,1.1)
 def line(u):
  return d*u+arc*sin(pi*u)+u*(.011*sin(13*u+phase)*side+.014*sin(10*u)*Z)+.009*u*u*sin(19*u)*Y
 pts=[line(j/44) for j in range(45)]
 radii=[.0006+width*(1-j/44)**.82 for j in range(45)]
 vs,fs=tube(pts,radii,9);o=mesh('Training lateral • %02d'%i,juvenile,vs,fs,youngtissue)
 o.location=origin;o['Attachment height (m)']=z;o['Emerge']=start;o['Head back']=prune
 show(o,[(1,False),(start,True),(min(prune+58,489),False)])
 key(o,'color',[(start,(.11,.227,.017,1)),(start+length,(.125,.164,.028,1)),(prune-1,(.13,.098,.05,1))])
 o.shape_key_add(name='Seasoned cane',from_mix=False)
 v=np.array(vs).reshape(-1,9,3);p=np.array(pts)[:,None,:]
 def shorten(top,thick,name):
  b=o.shape_key_add(name=name,from_mix=False)
  u=np.arange(45)/44
  c=np.array([sample(pts,min(top,t)) for t in u])[:,None,:]
  r=thick*np.clip((top-u)*25+.05,.0001,1)[:,None,None]
  write(b,c+(v-p)*r);return b
 times=[start+length*j/11 for j in range(12)]
 for j,f in enumerate(times):
  b=shorten(max(.001,j/11),.24+.4*j/11,'Internode %02d'%j)
  key(b,'value',[(f,1),(times[j+1] if j<11 else prune-2,0)]+([(times[j-1],0)] if j else []))
 b=shorten(.034,1,'Dormant cut');key(b,'value',[(prune-.52,0),(prune,1)])
 for fc in action(o.data.shape_keys).fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 # Leaf movement independent of the fixed base of each twig.
 key(o,'rotation_euler',[(f,(.19*breath(f,phase),.27*breath(f-.4,i+.5),.18*breath(f,i))) for f in range(start,prune,7)])
 for j in range(count):
  u=(.67+j)/(count+.13);node=sample(pts,u)
  tpl=q.choice(donors);data=tpl.data.copy()
  sk=data.shape_keys;sk.animation_data_clear()
  for b in sk.key_blocks:b.value=0.
  ob=new('Leaf • young lateral %02d.%02d'%(i,j),juvenile,data)
  ob['Leaflets']=tpl['Leaflets'];ob['Mother leaf']=tpl.name;ob['On lateral']=i
  v0=points(tpl);N=len(v0)-61*tpl['Leaflets']
  tip=V(v0[N-5:N].mean(axis=0));base=V(v0[:5].mean(axis=0))
  az=atan2(d.y,d.x)+(-1 if j%2 else 1)*q.uniform(.62,1.57)
  if origin.x+node.x>.049 and cos(az)>.17:az=-1.82-.19*sin(i+j)
  ray=V((cos(az),sin(az),q.uniform(-.52,.45)+u*.43))
  orient=Q(ray.normalized(),q.uniform(-.77,.77))@(tip-base).normalized().rotation_difference(ray.normalized())
  rot=V(orient.to_euler())
  size=q.uniform(.61,.96)*(1-.54*u*u)
  t0=start+u*length+1.11
  key(sk.key_blocks['Folded primordium'],'value',[(t0,1),(t0+5,.51),(t0+13,0)])
  # World-space attachment follows the exact node until separation.
  ob.location=origin+node;ob.rotation_euler=rot
  release=107+q.uniform(0,16) if i<4 else None
  first=171+q.uniform(0,11) if i in (1,2) else None
  # Laterals with leaves released in autumn are wind-free after the first drop.
  for f in range(int(t0),prune-2,2):
   if release and f>=release-1.4 and (not first or f<first):continue
   w=[action(o).fcurves.find('rotation_euler',index=k).evaluate(f) for k in range(3)]
   from mathutils import Euler
   loc=origin+Euler(w).to_matrix()@node
   key(ob,'location',[(f,loc)])
   key(ob,'rotation_euler',[(f,rot+V((breath(f,j),.42*breath(f,i),.47*breath(f+1,j))))])
  pinnate(ob,t0,i*12+j+99,release,first,prune if first or release is None else None,(origin+node,rot,size))
# A jointed, growing terminal bud and an individual unfurling leaflet pair
# ride the moving apical station instead of emerging from a pre-scaled canopy.
tips=[]
for b,f in poses(leader):
 if f<185:tips.append((round(f,3),V(vals(b.data).reshape(-1,24,3).mean(axis=1)[-1])))
for b,f in poses(ext):
 if f<262:tips.append((round(f,3),V(vals(b.data).reshape(-1,18,3).mean(axis=1)[-1])))
tips=sorted(dict(tips).items())
for i in range(4):
 a=i*2.39996;ray=V((cos(a),sin(a),0));r=.0015 if not i else .0009
 ps=[(Z*.022+ray*(.004+.003*i))*(j/15)+ray*.003*sin(pi*j/15) for j in range(16)]
 vert,faces=tube(ps,[r*(.07+.94*sin(pi*(.04+.96*j/15))**.62) for j in range(16)],7,.41 if i else 1.)
 bud=mesh('Hooked apex • %02d'%i,juvenile,vert,faces,youngtissue)
 key(bud,'location',tips)
 key(bud,'color',[(1,(.142,.307,.039,1)),(111,(.102,.263,.041,1)),(137,(.211,.082,.017,1)),(161,(.185,.079,.019,1)),(180,(.14,.296,.026,1))])
 sizes(bud,[(1,1),(113,1.18),(137,.54),(160,.54),(182,1.19),(242,1.2),(253,.001)])
 show(bud,[(1,True),(254,False)])
 for fc in action(bud).fcurves:
  if fc.data_path=='location':
   for k in fc.keyframe_points:k.interpolation='LINEAR'
log('Youth',len(juvenile.objects),'new objects')
# Pairs of stipules cradle lateral buds. The shoot above stays slender; these
# sit at the actual petiole bases and disappear into the wood as it broadens.
for i,ob in enumerate([o for o in leaf.objects if o.name.startswith(('A · stem__n','Juvenile ·'))]):
 a=action(ob).fcurves.find('hide_render')
 t=next(k.co.x for k in a.keyframe_points if k.co.y<.5)
 node=ob.location.copy();node=axial(node.z)
 phase=i*2.399963
 for side in [-1,1]:
  beta=phase+.28*side
  ray=V((cos(beta),sin(beta),0));dv=V((-.19*sin(beta),.19*cos(beta),.81))
  ps=[(dv+ray*.52)*.012*j/10+.003*ray*sin(pi*j/10) for j in range(11)]
  v,fa=tube(ps,[.00153*(.03+sin(pi*j/10)**.71) for j in range(11)],6,.51)
  obk=mesh('Bud scale • node %02d / %d'%(i,side),juvenile,v,fa,youngtissue)
  obk.location=node
  show(obk,[(1,False),(t,True),(326,False)] if t>1 else [(1,True),(326,False)])
  sizes(obk,[(t,.16 if t>1 else .93),(t+8,1.11),(t+53,1.28),(288,1.34),(325,.001)])
  key(obk,'color',[(t,(.182,.219,.049,1)),(t+29,(.221,.11,.033,1)),(210,(.138,.096,.047,1))])
