# A renewal whip spirals up the actual bark rings of the returning leader.
# Every leaf comes from the existing species library. One growing tip, with
# a held internode under each leaf, remains after the autumn leaf drop.
s.frame_set(726)
climb=D.collections.new('15  /  Returning whip • clockwise')
P.children.link(climb)
mother=D.objects['New leader · return to post']
liana=coords(mother.data.vertices).reshape(-1,14,3)
assert np.max(abs(np.eye(4)-np.array(mother.matrix_world)))<.00001
center=liana.mean(1);N=150;turns=2.74
pts=[];rads=[];rays=[];seeds=[]
for k in range(N+1):
 t=k/N;z0=25.3+112.4*t
 j=int(z0);u=z0-j
 origin=V(center[j])*(1-u)+V(center[j+1])*u
 T=V(center[j+2]-center[j-1]).normalized()
 A=Y.cross(T).normalized();B=T.cross(A)
 a=1.73-2*pi*turns*t-.147*sin(4.3*pi*t)-.045*sin(14*t)
 ray=cos(a)*A+sin(a)*B;rays.append(ray)
 w=np.max((liana[j]-center[j])@np.array(ray))
 grip=soft(t/.034);gap=.045*bell((t-.25)/.062)+.013*bell((t-.54)/.036)+.052*bell((t-.806)/.044)+.052*soft((t-.913)/.087)
 p=origin+ray*(w+.0048+gap)*grip+T*.006*sin(t*39)
 p+=V((-.058,-.105,.086))*soft((t-.89)/.11)
 pts.append(p);rads.append(.00062+.0061*(1-t)**.734*(1+.084*sin(33*t)))
def tube(pts,radii,n):
 vs=[];fs=[];U=Y
 for j,p in enumerate(pts):
  T=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  if abs(T.dot(U))>.98:U=T.orthogonal()
  U=(U-T*U.dot(T)).normalized();B=T.cross(U)
  for k in range(n):
   a=2*pi*k/n;vs.append(p+(cos(a)*U+sin(a)*B)*radii[j]*(1+.052*sin(a*3+.177*j)))
   if j>0:
    x=(j-1)*n+k;y=(j-1)*n+(k+1)%n;fs.append((x,y,y+n,x+n))
 fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
 return vs,fs
o=new('Renewal • tracing the return cane',climb)
o['Supporting wood']=mother.name;o['Clockwise turns (local frame)']=turns
verts,fcs=tube(pts,rads,9)
o.data.from_pydata(verts,[],fcs);o.data.materials.append(member('01B'))
o.data.polygons.foreach_set('use_smooth',np.ones(len(fcs),bool));o.data.update()
show(o,[(1,False),(644,True)])
key(o,'color',[(644,(.197,.289,.042,1)),(701,(.123,.239,.031,1)),(821,(.096,.127,.023,1)),(944,(.14,.097,.043,1))])
o.shape_key_add(name='Hardened',from_mix=False)
d=np.array(verts).reshape(N+1,-1,3)-np.array(pts)[:,None,:]
t=np.arange(N+1)
stages=[(644+6*k,6*k) for k in range(26)]+[(843,150)]
for i,(f,h) in enumerate(stages[:-1]):
 sk=o.shape_key_add(name='Internodes %03d'%h,from_mix=False)
 p=np.array(pts)[np.minimum(h,t)]
 size=(.039+.961*np.clip((h-t)/6,0,1))*(.613+.387*(h/N))
 age=np.clip((t-h+17)/17,0,1)
 # A small hook leads the climbing tip as it searches for the support.
 p+=np.array([(-.027*sin(f*.076),-.024*cos(f*.13),.031)])*age[:,None]**2*(1-soft((h-127)/23))*soft(h/7)
 write(sk.data,p[:,None,:]+d*size[:,None,None])
 key(sk,'value',[(f,1),(stages[i+1][0],0)]+([(stages[i-1][0],0)] if i>0 else []))
for fc in action(o.data.shape_keys).fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
donors=[q for q in leaf.objects if 'arm' in q.name and q.get('Leaflets') in (15,17,19) and not q.hide_render]
for j,station in enumerate([7,18,28,39,49,58,67,83,94,103,117,123,135,144]):
 rr=rng('new growth '+str(j));f=644+station+18
 tpl=rr.choice(donors);L=tpl['Leaflets'];ob=new('Pinna • %02d'%j,climb,tpl.data)
 ob['Leaflets']=L;ob['From']=tpl.name;ob['Station']=station;ob['Expansion']=f
 ob.parent=o;ob.location=pts[station];q=coords(tpl.data.vertices)
 base=V(q[:5].mean(0));end=V(q[len(q)-61*L-5:len(q)-61*L].mean(0))
 raw=(end-base).normalized()
 aim=V((-.54+.67*rays[station].x,-.61+.62*rays[station].y,rr.uniform(-.63,.54)))
 if pts[station].x>.085:aim.x=-abs(aim.x)
 aim.normalize();e=V((Q(aim,rr.uniform(-.49,.49))@raw.rotation_difference(aim)).to_euler())
 sz=rr.uniform(.59,.938)*(1-.36*(station/N)**2)
 unfurl=rr.uniform(15,25);shed=894+rr.uniform(4,45);back=1011+rr.uniform(0,31)
 show(ob,[(1,False),(f,True),(shed+21,False),(back,True)])
 sizes(ob,[(f,.001),(f+unfurl,sz),(shed,sz),(shed+18,.872*sz),(shed+21,.001),(back,.002),(back+32,.982*sz)])
 spring=(.121,.233,.022,1);green=(rr.uniform(.038,.068),rr.uniform(.149,.26),.021,1)
 key(ob,'color',[(f,spring),(f+unfurl+9,green),(shed-27,green),(shed-3,(.587,.343,.037,1)),(back,spring),(back+32,green)])
 pin=pts[station];motion=[];delta=[];phase=rr.uniform(-pi,pi)
 for begin,stop in [(f,shed),(back,1103)]:
  for j0 in np.linspace(begin,stop,1+int((stop-begin)/8)):
   r=soft((j0-begin)/unfurl)
   motion.append((j0,e+V((.085*sin(j0*.135+phase),-.49*(1-r)+.082*sin(.087*j0+phase),.043*sin(.174*j0+phase)))))
 delta.append((shed,pin))
 for a in (.11,.26,.47,.67,.84,1):
  q=pin+V((-.251*a-.128*sin(.97*pi*a)-.019*sin(4*pi*a),-.25*a,-(pin.z-.058)*a**1.52))
  delta.append((shed+20.99*a,q))
  motion.append((shed+20.99*a,e+V((3.44*a,.59*sin(1.29*pi*a),.99*a))))
 delta.append((shed+23,pin))
 key(ob,'location',delta);key(ob,'rotation_euler',sorted(motion))
log('New growth from',mother.name,len(climb.objects))
