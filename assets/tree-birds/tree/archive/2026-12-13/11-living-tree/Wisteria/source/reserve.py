"""At a node a leaf is expendable. The bud beside it and the wood below are not."""
from functools import lru_cache
def shootpath(o,n):
 a=axiscurves(o,n)
 @lru_cache(None)
 def p(f):return axispos(a,f)
 return p
core=shootpath(A,24);run=shootpath(E,18)
laterals=[shootpath(o,9) for o in armatures]
@lru_cache(None)
def line(f):
 if at(E,'hide_render',f)<.5:return np.vstack((core(f),run(f)[1:]))
 return core(f)
def along(z,f):
 a=line(f);idx=np.nonzero(a[:,2]>=z-1.e-6)[0]
 if not len(idx):return V(a[-1])
 j=int(idx[0])
 if not j:return V(a[0])
 return V(a[j-1]).lerp(V(a[j]),max(0,min(1,float((z-a[j-1,2])/max(1.e-8,a[j,2]-a[j-1,2])))))
def lateral(i,u,f):
 o=armatures[i]
 return at(o,'location',f)+rot(o,f)@sample(laterals[i](f),u)
# Small overlapping scales. All offsets are local to the axil. The first ring
# remains centred on the mother stem even after the leaf itself has fallen.
def swatch(title,a,b):
 m=member('05').copy();m.name=title
 c=next(o for o in m.node_tree.nodes if o.type=='VALTORGB')
 for it,col in zip(c.color_ramp.elements[:2],(a,b)):it.color=(*col,1.)
 return m
cork=swatch('18 · Scar below bud',(.159,.075,.024),(.318,.147,.047))
rust=swatch('19 · Tips of bud scales',(.113,.044,.019),(.259,.078,.023))
pith=swatch('20 · Vascular marks',(.302,.155,.053),(.494,.374,.139))
def geo():
 global vs,fs,mats
 vs=[];fs=[];mats=[]
def cane(pts,radii,n,aspect,slot):
 start=len(vs);last=len(pts)-1
 axis=Y
 for j,p in enumerate(pts):
  d=(pts[min(j+1,last)]-pts[max(0,j-1)]).normalized()
  if abs(axis.dot(d))>.974:axis=d.orthogonal()
  axis=(axis-d*axis.dot(d)).normalized();ex=d.cross(axis)
  for i in range(n):
   t=2*pi*i/n
   v=p+radii[j]*(axis*cos(t)+ex*aspect*sin(t))
   vs.append(v)
   if not j:continue
   left=start+(j-1)*n+i;right=start+(j-1)*n+(i+1)%n
   fs.append((left,right,right+n,left+n));mats.append(slot)
 fs.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(len(vs)-n,len(vs)))])
 mats.extend([slot,slot])
def formed(name):
 ob=new(name,block);m=ob.data
 m.from_pydata(vs,[],fs)
 for ma in [member('01B'),rust,cork,pith,member('07')]:m.materials.append(ma)
 m.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
 m.polygons.foreach_set('material_index',np.asarray(mats,dtype='i'))
 m.update()
 return ob
def seat(scale,thick,off):
 geo()
 a=.001*scale
 reach=thick
 # Knuckle and exposed crescent of the old leaf base.
 p=reach*X
 points=[reach*t*X+(t*t*.00207-.00134)*Z*scale for t in [0.,.345,.699,.942,1.]]
 cane(points,[a*v for v in (1.7,2.69,2.794,2.454,1.934)],9,.771,0)
 cane([p-.00015*X,p+.00005*X,p+.00023*X],[a*v for v in (1.95,2.19,1.81)],10,.626,2)
 for k in (-1,0,1):
  u=p+a*(.124*X+1.012*k*Y+(.26*abs(k)-.13)*Z)
  cane([u,u+.00019*X,u+.00023*X],[a*v for v in (.261,.273,.14)],6,.676,3)
 # The compressed spring shoot sits just above the scar with offset red edges.
 for j in range(4):
  az=j*2.399+off;side=X*cos(az)+Y*sin(az);wt=[1.,.877,.732,.554][j]
  pts=[];rr=[]
  for i in range(8):
   u=i/7;fac=sin(pi*u)
   t=p*.754+a*((1.+u*(6.+.432*j))*Z+(.224+u*.529)*X)
   t+=a*side*wt*(.661+1.634*fac**.86-.446*u)
   pts.append(t);rr.append(a*(.097+1.467*fac**.635)*wt)
  cane(pts,rr,6,.61,(1 if j in (0,2) else 0))
 return formed('Bud retained • '+offname)
shoots=sorted([o for o in leaves if 'Ibuki attachment intervals' in o],key=lambda o:o.name)
assert len(shoots)==77
for idx,o in enumerate(shoots):
 onset=json.loads(o['Ibuki attachment intervals']);start=onset[0][0];last=onset[-1][-1]
 fmid=min(start+12,onset[0][1])
 axis=coords(o.data.vertices)[5:10].mean(0)
 side=(rot(o,fmid)@V(axis)).normalized()
 if 'On lateral' in o:
  i=o['On lateral'];u=o['Ibuki station'];arm=armatures[i]
  pos=lambda f:lateral(i,u,f)
  direction=lambda f:(lateral(i,u+.043,f)-lateral(i,u-.043,f)).normalized()
  cease=min(398,int(arm['Head back'])-1)
  sc=.629+.184*(1.-u);distance=.00336*(1.-.458*u)
 else:
  z=o['Ibuki stem height'];pos=lambda f:along(z,f)
  direction=lambda f:(along(z+.006,f)-along(z-.011,f)).normalized()
  cease=min(398,max(238,last+5));sc=.972 if z<.34 else .827
  distance=.00487 if z<.34 else .00384
 q=rng(o.name)
 offname=o.name
 kn=seat(sc,distance,q.uniform(-.82,.86));kn['Mizue • leaf']=o.name
 kn['Mizue • times']=[start,cease]
 path(kn,'location',[(f,pos(f)) for f in range(start,cease+1)])
 axes=[]
 for f in sorted(set([start,fmid,cease]+list(range(start,cease+1,3)))):
  up=direction(f)
  if up.length<.5:up=Z.copy()
  lateral0=up.cross(side).normalized()
  if lateral0.length<.01:lateral0=up.orthogonal().normalized()
  az=lateral0.cross(up)
  r=Matrix((az,lateral0,up)).transposed().to_quaternion()
  axes.append((f,unwind(r,axes[-1][1] if axes else None)))
 path(kn,'rotation_euler',axes)
 show(kn,([] if start==1 else [(1,False)])+[(start,True),(cease+1,False)])
 size=[(start,1. if start==1 else .059),(min(cease-4,start+9),1.)]
 tone=[(start,(.186,.247,.037,1)),(min(cease-1,start+22),(.113,.169,.022,1))]
 if 'Ibuki release' in o:
  fall=o['Ibuki release']
  size+=[(fall,1.169),(min(cease-3,fall+14),1.313)]
  tone+=[(fall-6,(.15,.132,.026,1)),(fall+3,(.216,.09,.024,1))]
 if len(onset)>1:
  opening=onset[1][0]
  size+=[(opening-3,1.646),(opening+8,1.076)]
  tone+=[(opening-5,(.218,.136,.054,1)),(opening+3,(.247,.261,.057,1)),(opening+19,(.107,.147,.041,1))]
 size+=[(cease-2,1.056),(cease,.009)]
 sizes(kn,sorted(dict(size).items()));key(kn,'color',sorted(dict(tone).items()))
 # The small pair of inherited stipules flanks the departing petiole instead
 # of both pointing in the same preset compass direction.
 if o in primary:
  j=primary.index(o)
  turn=math.atan2(side.y,side.x)-2.399963*j
  for k in (-1,1):
   b=D.objects['Bud scale • node %02d / %d'%(j,k)]
   b.rotation_euler.z+=turn
   for fc in action(b).fcurves:
    if fc.data_path=='scale':
     for pt in fc.keyframe_points:pt.co.y*=.765;pt.handle_left.y*=.765;pt.handle_right.y*=.765
     fc.update()
log('Buds and point scars',len(shoots))
# The four inherited axes of the leading bud thicken at their joint with
# the stem; folded young pinnae cling to two of those axes.
for j in range(4):
 item=D.objects['Hooked apex • %02d'%j]
 p=coords(item.data.vertices).reshape(-1,7,3);ax=p.mean(1)
 t=np.linspace(0,1,len(p))
 mat=1.+.867*np.exp(-t*7)
 p=ax[:,None,:]+(p-ax[:,None,:])*mat[:,None,None]
 if j in (1,2,3):
  outward=unit(ax[-1]*np.array([1.,1.,0.]))
  tangent=np.cross([0.,0.,1.],outward)
  p+=((p-ax[:,None,:])@tangent)[:,:,None]*tangent*(np.sin(pi*t)*1.811)[:,None,None]
 write(item.data.vertices,p);item.data.update()
 key(item,'color',[(1,(.279,.243,.047,1)),(32,(.227,.163,.054,1)),(78,(.164,.218,.032,1)),(112,(.139,.204,.026,1)),(151,(.222,.087,.019,1)),(179,(.316,.212,.076,1)),(212,(.196,.227,.034,1))])
 if j not in [0,2]:continue
 geo()
 axis=V(ax[-1]).normalized();tangent=Z.cross(axis).normalized();out=tangent.cross(axis)
 for i in range(6):
  for sign in (-1,1):
   if i==5 and sign==1:continue
   pts=[];rr=[]
   phi=.427*i+j*.13
   r=V(ax[4+i*2]);curl=out*cos(phi)+tangent*sin(phi)
   for a in range(9):
    u=a/8;hang=sin(pi*u);p0=axis*u*(.0084-.00086*i)
    if i!=5:p0+=tangent*sign*(.0014*u+.00082*hang)
    p0+=curl*(.0012*hang+.0013*u**2)
    pts.append(r+p0);rr.append(.00002+.00091*hang**.761)
   cane(pts,rr,7,.246,0)
 ob=formed('Bronze primordium • %02d'%j)
 ob.parent=item
 key(ob,'color',[(1,(.298,.157,.043,1)),(29,(.201,.182,.067,1)),(68,(.154,.21,.053,1)),(94,(.168,.199,.036,1)),(179,(.277,.138,.057,1)),(216,(.198,.207,.039,1))])
 show(ob,[(1,True),(130,False),(171,True),(254,False)])
 ob.shape_key_add(name='Bud opens',from_mix=False)
 shut=ob.shape_key_add(name='The first rest',from_mix=False)
 p=coords(shut.data).reshape(-1,63,3)
 nodes=np.repeat([4,6,8,10,12,14],2)[:-1];c=ax[nodes]
 write(shut.data,c[:,None,:]+.014*(p-c[:,None,:]))
 key(shut,'value',[(1,0),(96,0),(129,1),(171,1),(176,0),(253,0)])
log('Cupped growth terminals')

# A short, skinned neck bridges the taper below the four folding scales.
# At the first station the original stem terminates in subpixel rings.
# Keep the new organ attached at both ends on the real stem instead of
# hovering on the point of the last, vanishingly thin ring.
geo()
pts=[V((0,0,t*.001)) for t in (0.,2.4,5.3,8.6,10.8,12.,13.)]
cane(pts,[v*.001 for v in (.79,1.11,1.16,.98,.91,1.09,.866)],12,.92,0)
neck=formed('Collar • growing apex')
tip=D.objects['Hooked apex • 00']
pin=[];turn=[];length=[]
for f in range(1,254):
 a=line(f);end=V(a[-1]);sc=at(tip,'scale',f)[0]
 start=along(end.z-.011,f)
 vec=end-start;z=vec.normalized()
 pin.append((f,start));turn.append((f,unwind(Z.rotation_difference(z),turn[-1][1] if turn else None)))
 length.append((f,(min(1.,sc*1.22),min(1.,sc*1.22),vec.length/.012)))
path(neck,'location',pin);path(neck,'rotation_euler',turn);path(neck,'scale',length)
show(neck,[(1,True),(254,False)])
key(neck,'color',[(1,(.111,.215,.019,1)),(51,(.123,.204,.037,1)),(111,(.176,.198,.052,1)),(145,(.189,.111,.053,1)),(183,(.131,.224,.032,1)),(219,(.139,.204,.029,1))])

