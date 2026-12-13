"""Stagger single leaves along the true moving shoots. One continuous release path."""
def flushtimes(o):
 return [(math.ceil(k.co.x-1.e-4),k.co.y<.5) for k in ch(o,'hide_render').keyframe_points]
def timed(q,p,seq):
 # Chronological unique native keys.
 key(q,p,sorted(dict(seq).items()))
def motion(o,i,j,lateral):
 q=rng(o.name);vis=flushtimes(o);births=[f for f,v in vis if v]
 t0=births[0];falls=t0<125
 active2=births[1] if len(births)>1 else None
 end=next((f for f,v in vis if not v and f>births[-1]),None)
 if end and end>416:raise ValueError((o.name,t0,end))
 n=lamina(o);a=coords(o.data.vertices)
 # Fit a local plane through the pinnae so the midrib can yield with each gust.
 base=V(a[:5].mean(0));tip=V(a[n-5:n].mean(0));axis=(tip-base).normalized()
 normal=V(np.linalg.eigh(np.cov(a.T))[1][:,0]);normal=normal if normal.z>=0 else -normal
 side=normal.cross(axis).normalized();normal=axis.cross(side)
 level=Matrix((axis,side,normal)).to_quaternion()
 ray=rot(o,t0+8)@axis
 angle=math.atan2(ray.y,ray.x);r=at(o,'location',1).z
 if lateral:
  count=(6,6,7,4,8,7,8,7)[i];u=(.67+j)/(count+.13)
  def socket(f,node=u):return station(i,node,f)
  o['Ibuki station']=float(u)
 else:
  def socket(f):return along(r,f)
  o['Ibuki stem height']=float(r)
 assert base.length<1.e-4,(o.name,base)
 size=max(k.co.y for k in ch(o,'scale',0).keyframe_points)
 if not lateral and r<.1:size*=.76
 if lateral:size*=q.uniform(1.0,1.12)
 dur=q.randint(11,18);phase=q.uniform(-pi,pi)
 lift=q.uniform(-.22,.317)+(.14 if lateral else 0)
 if not lateral and r<.1:angle=-.64;lift=.233
 if not lateral and j in (5,6,7):angle=[2.245,-.811,2.394][j-5];lift=[.29,.19,.36][j-5]
 # Keep these leaves inside the three original phone gates without changing
 # the plant's scale or moving its root. Rest against the light, not on edge.
 pos=socket(t0+13)
 if pos.x>.095 and cos(angle)>.36 and pos.x+size*(tip.length+.095)*cos(angle)>.307:
  angle=math.copysign(1.39,angle)
 if not lateral and r<.315 and j in (5,6,7):size*=[.83,1.02,.86][j-5]
 roll=q.uniform(-.505,.541);lean=q.uniform(-.23,.23)
 if t0==1:pre=t0-[14,11,13,9][[0,5,6,7].index(j)]
 else:pre=t0
 green=(q.uniform(.034,.081),q.uniform(.164,.271),q.uniform(.014,.036),1.)
 green2=(green[0]*1.08,green[1]*.945,green[2]*.84,1)
 bronze=(q.uniform(.216,.386),q.uniform(.112,.183),q.uniform(.035,.068),1)
 citrine=(q.uniform(.141,.236),q.uniform(.242,.337),q.uniform(.036,.073),1.)
 gold=(q.uniform(.533,.741),q.uniform(.265,.414),q.uniform(.018,.039),1.)
 ox=(q.uniform(.187,.315),q.uniform(.098,.159),q.uniform(.017,.038),1.)
 rotseq=[];locseq=[];sizesq=[];fold=[];flex=[];colors=[];showkeys=[];windows=[]
 sk=o.data.shape_keys
 assert sk.key_blocks.get('Folded primordium')
 sk.animation_data_clear()
 for b in list(sk.key_blocks)[1:]:b.value=0
 if falls:
  # Separate by exposure. Keep the most sheltered yellow leaves until the end.
  release=min(126,max(t0+11,round(107+q.uniform(0,14)+1.87*pos.z)))
  windows.append((t0,release,True))
  if active2:windows.append((active2,end-1,False))
 else:windows.append((t0,end-1,False))
 if t0>1:showkeys.append((1,False))
 for nflush,(start,last,cast) in enumerate(windows):
  birth=start if nflush else pre
  mat=min(last-2,birth+dur)
  s0=size if not nflush else size*q.uniform(1.01,1.139)
  tint=green if not nflush else green2
  showkeys.append((start,True))
  sizesq.extend([(birth,.001),(birth+(mat-birth)*.571,s0*.589),(mat,s0)])
  fold.extend([(birth,1),(birth+(mat-birth)*.393,.77),(mat,0.)])
  colors.extend([(birth,bronze),(birth+(mat-birth)*.71,citrine),(mat+3,tint)])
  if cast:
   colors.extend([(max(mat,last-19),tint),(last-4,gold)])
   sizesq.append((last,s0))
  else:
   colors.extend([(last-8,tint),(last,(.247,.205,.045,1))])
   sizesq.extend([(last-5,s0),(last,.001)])
  for f in range(start,last+1):
   release_age=soft((f-last+13)/13) if cast else 0.
   shift=soft((f-birth)/max(1,mat-birth));t=f+.451*phase
   yaw=angle+lean*(1-shift)+.047*impulse(t+4)+.025*sin(.199*t+phase)
   pitch=lift+(.97-lift)*(1.-shift)-.173*release_age+.079*impulse(t)+.054*sin(.193*t+phase)
   bend=roll+.134*sin(.219*t+phase)+.123*impulse(t-2)+.027*cos(.319*t+phase)
   orient=Q(Z,yaw)@Q(Y,-pitch)@Q(X,bend)@level
   locseq.append((f,socket(f)))
   if (f-start)%3==0 or f==last:
    rotseq.append((f,unwind(orient,rotseq[-1][1] if rotseq else None)))
    flex.append((f,(.44*impulse(t-4)+.18*sin(.329*t+phase))*shift*(1-soft((f-last+4)/4))))
  if not cast:showkeys.append((last+1,False));continue
  # The actual leaf, not a duplicate. A compliant landing folds the lamina
  # towards the local support plane; the midrib keeps a slight uneven arch.
  p=locseq[-1][1];durfall=int(8+math.sqrt(p.z)*7+q.uniform(0,3));touch=last+durfall
  settle=min(162,round(touch+q.uniform(10,26)))
  endpos=p+V((q.uniform(-.22,-.037),q.uniform(-.32,.094),0))
  tumble=q.choice([-1.,1.])
  yaw0=q.uniform(1.64,4.69) if endpos.x>-.03 else q.uniform(-pi,pi)
  if endpos.x<-.334:yaw0=q.uniform(-1.17,1.17)
  qend=Q(Z,yaw0)@level;local=a@np.array(level.to_matrix()).T
  local[:,2]=.019*local[:,2]+.0026*np.sin(local[:,0]*32.+phase)+.0029*np.sin(local[:,1]*48.)
  local[:,2]-=local[:,2].min()
  land=local@np.array(level.to_matrix())
  b=o.shape_key_add(name='Ibuki • fallen leaf',from_mix=False);write(b.data,land)
  timed(b,'value',[(touch-3,0),(touch,1),(settle,1),(settle+1,0)])
  floor=.01823+q.uniform(.00001,.00193);endpos.z=floor
  for f in range(last+1,touch+1):
   t=(f-last)/durfall;u=soft(t)
   ori=Q(X,tumble*1.53*sin(pi*t)+.473*sin(2*pi*t))@orient.slerp(qend,u)
   pos0=p.lerp(endpos,u)
   pos0.x+=.049*sin(2.72*pi*t+phase)*sin(pi*t);pos0.y+=.057*sin(2*pi*t)*sin(pi*t)
   pos0.z=floor+(p.z-floor)*(1.-t**1.375)
   fac=soft((f-touch+3)/3);bottom=min(((1-fac)*a+land*fac)@np.array(ori.to_matrix())[2])
   pos0.z=max(pos0.z,floor-s0*bottom)
   locseq.append((f,pos0));rotseq.append((f,unwind(ori,rotseq[-1][1])))
  locseq.append((settle,endpos));rotseq.append((settle,rotseq[-1][1]))
  sizesq.extend([(touch,s0),(settle-5,s0*.938),(settle,.001)])
  colors.extend([(touch,gold),(settle-4,ox)])
  showkeys.append((settle+1,False));o['Ibuki release']=last;o['Ibuki contact']=touch;o['Ibuki litter clears']=settle+1
  if active2:fold.append((active2-2,0.))
 o['Ibuki attachment intervals']=json.dumps([[f,t] for f,t,_ in windows])
 path(o,'location',locseq);path(o,'rotation_euler',rotseq)
 clear(o,{'color','hide_viewport','hide_render','scale'})
 sizes(o,sorted(dict(sizesq).items()));show(o,sorted(showkeys));timed(o,'color',colors)
 timed(sk.key_blocks['Folded primordium'],'value',fold)
 ff=sk.key_blocks.get('Air · distal flex')
 if ff:timed(ff,'value',flex)
for j,o in enumerate(primary):
 if o.name=='A · stem__n4__leaf__9':
  # The only leader leaf kept into the adult scene. Preserve its own season.
  for f in range(102,111):key(o,'location',[(f,along(2.087245,f))])
  continue
 motion(o,0,j,False)
for o in secondary:motion(o,o['On lateral'],int(o.name.split('.')[-1]),True)
log('Young leaves',len(primary)+len(secondary)-1)
