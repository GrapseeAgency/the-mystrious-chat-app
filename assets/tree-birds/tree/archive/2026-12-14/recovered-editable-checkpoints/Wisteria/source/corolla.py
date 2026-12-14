"""A flexible banner, paired wings and a dark cupped keel in existing control cages.
Keep axes, sockets, object transforms, insertion times and release clocks."""
U=np.linspace(-1.,1.,5)[None,:,None]
T=np.array([0.,.204,.491,.805,1.])[:,None,None]
arc=np.sin(T*pi)
def at(a,start):return a[start:start+5].mean(0)
def fan(a,start):return a[27+25*start:52+25*start].reshape(5,5,3)
def fit(a):
 # Seat the stalk inside the first half of the cup. Socket vertices
 # 0–3 are never touched. Keep the inherited drafting precision.
 lo=at(a,12);hi=at(a,17)
 assert np.linalg.norm(hi-lo)>.00003
 end=a[8:12];shift=lo+.455*(hi-lo)-end.mean(0)
 end+=shift;a[4:8]+=.213*shift
 a[4:12]=np.rint(a[4:12]*524288.)/524288.
def plane(a):
 d=unit((a[8:12].mean(0))*[1,1,0])
 y=a[30]-a[28];y=unit(y-d*np.dot(d,y));z=unit(np.cross(d,y))
 return d,y,z
def spend(o,v,b,donor):
 r=rng(o.name)
 d,y,z=plane(v);L=np.linalg.norm(v[46]-v[42])*.525
 assert L>.001 and z[2]>.55
 bias=r.uniform(-.103,.136);crown=r.uniform(.82,1.19)
 for a in (v,b):
  lam=a[152:157];lip=a[22:27];base=.5*(lip+np.roll(lip,-1,axis=0))
  C=at(a,22);D=unit(C-at(a,17));shoulder=base-C
  f=((shoulder@z)/(L*.168))[:,None];amp=1.-.236*np.clip(f,-1,1)
  lam[:]=base+(lam-base)*amp+D*.044*amp*L+shoulder*.112
 # The two right-hand plies had reversed bud rows. Match their
 # winding before animation, keeping their outline and stems intact.
 for k in range(5):
  p=fan(b,k)
  if k in (2,4):p[:]=p[:,::-1].copy()
  l=p.mean(1,keepdims=True)
  p[:]=l+(p-l)*(1.-(.289 if not k else .383)*T**3)
  p+=y*L*(bias*.27*T*T)
  p[0]=p[0].mean(0)+(p[1]-p[1].mean(0))*.177
  if k:p[4]=p[4].mean(0)+(p[3]-p[3].mean(0))*.167
 if not donor:
  # A shallow notch between lobes, with unequal recurved edges.
  p=fan(v,0)
  p+=L*((-.104*arc+.107*T**2*(1.-U*U)+.086*U*arc)*d +
        (.071*arc+.127*T*T-.063*U*U*T)*z +(.035*U*T+T**3*bias*.22)*y)
  p+=L*T**2*(.054*np.cos(2.6*pi*U+bias*7)*d+.077*U*bias*z)
  p[4,2]+=L*(-.179*z+.114*d)
  p[4,1]+=L*(.058*crown*z-.073*d);p[4,3]+=L*(.082*z-.027*d)
  p[4,0]+=L*(.045*z+.054*d);p[4,4]+=L*(.086*z+.048*d)
  for edge,near in ((0,1),(4,3)):
   p[4,edge]=.469*p[4,edge]+.531*(p[4,near]+.579*(p[3,edge]-p[3,near]))
  p[1,1:4:2]+=.041*L*d
 for k in (1,2):
  p=fan(v,k);h=1. if k==2 else -1.
  if np.dot(p[2,2]-v[29],y)*h<0:h=-h
  collar=p[0,2].copy();width=.029+.232*arc**.68+.102*T
  distal=T*(1.042-.095*U*U)+.033*arc-.018*T*T*U
  lateral=h*(.052+.314*T+.214*arc+.084*U*arc+.027*U*T-.079*U**2*arc)
  ridge=-.604*T+.109*np.sin(T*1.73*pi)+width*U-.068*T*T*U*U
  ridge+=.105*arc*U+.115*bias*T*h
  goal=collar+L*(d*distal+y*lateral+z*ridge)
  p[1:]=p[1:]*.355+goal[1:]*.645
  p[1,4]+=L*(.105*z-.073*d+h*.033*y)
  p[4,2]+=L*(.038*d-.037*z)
  p[4,1:4]+=L*(h*.012*y+.026*crown*z)
  p[0]=p[0].mean(0)+(p[1]-p[1].mean(0))*.187
  p[4]=.514*p[4]+.486*(p[4].mean(0)+.474*(p[3]-p[3].mean(0)))
 for k in (3,4):
  p=fan(v,k);h=1. if k==4 else -1.
  p+=L*((.071*arc+.092*T**2)*(1.-U*U)*d-.078*arc*z+
      .083*arc*(U+1.)*.5*h*y+.073*T**3*z)
 lhs=fan(v,3);rhs=fan(v,4)
 seam=.5*(lhs[:,0]+rhs[:,0]);lhs[:,0]=seam;rhs[:,0]=seam
 # Rotate the centre of each row in the flower's sagittal plane.
 # The simple linear halfway pose pinched the banner to a quarter
 # of the mean reach of the bud and the open flower.
 mid=(v+b)*.5
 h=fan(mid,0);a=fan(v,0);c=fan(b,0)
 for i in range(1,5):
  f=i/4.;av=a[i,2]-a[0,2];bv=c[i,2]-c[0,2]
  A=np.array([av@d,av@z]);B=np.array([bv@d,bv@z])
  ang=np.arctan2(A[1],A[0]);budang=np.arctan2(B[1],B[0])
  t=.57+.085*(1.-f)+bias*.106
  theta=(1.-t)*budang+t*ang
  R=(np.linalg.norm(A)+np.linalg.norm(B))*.5
  axis=d*cos(theta)+z*sin(theta);normal=d*(-sin(theta))+z*cos(theta)
  target=h[0,2]+R*axis+y*((av+bv)@y)*.5
  w=h[i].copy()-h[i,2]
  along=np.outer(w@axis,axis);share=np.outer(w@normal,normal);span=np.outer(w@y,y)
  h[i]=target+along*.87+share*.52+span*1.04
  h[i]-=L*(f**.63)*(.148+.044*crown)*(U[0]**2)*normal
  h[i]+=L*(f**1.4)*.043*U[0]*axis
 for k in range(1,5):
  w=.368+.32*bias if k<=2 else .272-.15*bias
  q=fan(mid,k);q[:]=w*fan(v,k)+(1.-w)*fan(b,k)
  q+=L*arc*(.058*d-.031*z)
 # The older blossom bends down. Keep donor banner sheets exactly
 # as inherited to hand over to the original cast geometry.
 faded=v.copy()
 for k in range(5):
  if not k and donor:continue
  p=fan(faded,k);side=1. if k%2==0 else -1.
  if not k:
   p+=L*(T**1.71)*(.346*d+.024*bias*y-.173*z+U*U*(.081*d-.203*z))
   p+=L*(.127*U*T**2*crown)*z
  elif k<3:p+=L*T**1.3*(-.179*z-.094*d+.054*side*y+.047*U*d)
  else:p+=L*T**1.3*(-.088*z-.019*d)
 return [b,mid,v,faded]
def addkey(o,kind,a,points):
 sk=o.data.shape_keys
 k=o.shape_key_add(name=kind,from_mix=False)
 write(k.data,a);each(sk,k,points)
def phase_clock(o):
 sk=o.data.shape_keys
 curve=fc(sk,sk.key_blocks['In bud'].path_from_id('value'))
 pulse=[];age=[]
 for half in (0,4):
  t=[curve.keyframe_points[i+half].co.x for i in range(4)]
  for k in range(13):
   f=t[0]+(t[1]-t[0])*k/12.
   w=min(1.,max(0.,curve.evaluate(f)))
   pulse.append((f,4.*w*(1.-w)))
  start=min(t[1]+max(1.,(t[2]-t[1])*.54),t[2]-.21)
  age.extend([(start,0.),(t[2],.41),(t[3],1.),(t[3]+9,0.)])
 return pulse,age
def forms(o):
 bk=o.data.shape_keys.key_blocks
 assert len(bk)in(2,3)
 v=coords(bk[0].data).astype('d');b=coords(bk[1].data).astype('d')
 fit(v);fit(b);return v,b,len(bk)==3
def replace(o,v,b,is_cast):
 bk=o.data.shape_keys.key_blocks
 write(o.data.vertices,v);write(bk[0].data,v);write(bk[1].data,b)
 if is_cast:
  out=v.copy();out[27:52]=v[29];write(bk['Standard released'].data,out)
 o.data.update()
detail=set(guides);models=[];locks=[]
for o in flower.objects:
 if o not in detail:replace(o,*forms(o))
for o in guides:
 v,b,is_cast=forms(o);models.append(spend(o,v,b,is_cast));locks.append(is_cast)
relaxed=relax(np.array(models),np.array(locks))
for o,(b,mid,v,dry),locked in zip(guides,relaxed,locks):
 pulse,age=phase_clock(o)
 replace(o,v,b,locked)
 addkey(o,'Fuji • unfurling turn',v+mid-.5*(v+b),pulse)
 addkey(o,'Fuji • tired silk',dry,age)
 o['Fuji • curtain']=axes.index(o.parent)
 mod=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
 if mod:mod.render_levels=max(2,mod.render_levels)
 o.data.update()
log('Cup and petal edits',len(flower.objects),len(detail))
