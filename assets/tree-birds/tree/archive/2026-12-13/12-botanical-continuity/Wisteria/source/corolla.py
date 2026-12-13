"""Separate the original 304-vertex disjoint controls into their two
152-vertex petals-and-stalk islands. Retain the material groups and petal UVs."""
sampleleaf=next(iter(flower.objects)).data
F=[tuple(p.vertices[:]) for p in sampleleaf.polygons[:102]]
index=[p.material_index for p in sampleleaf.polygons[:102]]
assert len(F)==102 and all(max(f)<152 for f in F) and len(F[21])==5
assert [tuple(j-152 for j in p.vertices[:]) for p in sampleleaf.polygons[102:]]==F
baseAttr=np.zeros((304,3),'f');sampleleaf.attributes['Lamina'].data.foreach_get('vector',baseAttr.ravel())
assert np.allclose(baseAttr[:152],baseAttr[152:])
attrs=np.concatenate([baseAttr[:152],np.zeros((5,3),'f')])
F.extend([(22+j,22+(j+1)%5,152+j)for j in range(5)]);index+=5*[1]
U=np.linspace(-1.,1.,5)[None,:,None]
T=np.array([0.,.21,.538,.821,1.])[:,None,None]
sn=np.sin(pi*T)
def sculpt(verts,shut,global_scale,r,rank):
 # The axis of the original pedicel, the twist at the base of the standard,
 # and the resistance of the existing wing folds give each blossom its own frame.
 v=verts.copy().astype('d');c=shut.copy().astype('d')
 root=v[8:12].mean(0);cal=v[22:27].mean(0)
 back=c[22:27].mean(0);D1=unit(root*np.array([1,1,0]))
 side=unit(v[30]-v[28]);Y1=unit(side-D1*np.dot(D1,side));up=unit(np.cross(D1,Y1))
 assert up[2]>.61
 bend=r.uniform(.72,1.24);tr=r.uniform(-.121,.086)
 # Taper the most oversized flowers, retaining a little extra width for recognition at phone size.
 breadth=np.linalg.norm(v[46]-v[42])*global_scale
 desired=(.0107+.022*(1.-exp(-max(.001,breadth-.006)/.029)))*r.uniform(.94,1.07)
 fac=min(1.051,desired/breadth)
 L=np.linalg.norm(v[46]-v[42])*.519*fac
 # A short claw seats each banner, wing and keel inside its original calyx.
 for m,neck in ((v,cal),(c,back)):
  m[4:8]+=(m[8:12].mean(0)*.5-m[4:8].mean(0))*.249
  m[12:27]=neck+(m[12:27]-neck)*(.405+.595*fac)
  m[27:]=neck+(m[27:]-neck)*fac
 # Short, acute sepals extend past the rim. Their centres follow the old cup
 # instead of the world Z axis. Shoulder and apex become rounder on opening.
 def lip(m):
  collar=m[12:27].reshape((3,5,3));centers=collar.mean(1)
  throat=unit(centers[-1]-centers[0]);collar[1]=centers[1]+(collar[1]-centers[1])*1.09
  cup=collar[-1]
  tooth=(cup+np.roll(cup,-1,axis=0))*.5
  tooth+=L*throat*np.array([.106,.09,.134,.152,.121])[:,None]
  tooth+=(tooth-centers[-1])*.21
  return np.concatenate([m,tooth],axis=0)
 tip=cal-.038*L*D1
 # Preserve the source folds, augment the fan shape, the rim sinus, the
 # curved clasp at the base and the interlocking pair of keel petals.
 for k,p in enumerate(v[27:].reshape(5,5,5,3)):
  h=1 if k%2==0 else -1
  if not k:
   wid=(.057+.925*np.sin(pi*.784*T)**.874)
   rise=T*1.057+(.094*sn)-(.319*U**2+.072*np.exp(-U*U*13))*T**2.85
   reach=.421*sn+.102*T-.381*T**3+.311*U**2*T+.102*np.cos(pi*U)*T
   sidepos=U*wid+r.uniform(-.099,.089)*T**1.8
   offset=D1*(reach+.084*np.sin(6.6*U+tr)*T*T)+Y1*sidepos+up*(rise+tr*U*T)
   p[:]=.413*p+.587*(tip+L*offset)
   p[-1,2]+=(-.073*D1+.031*up)*L
   p[0]=tip+U.reshape(5,1)*.083*L*Y1
  elif k<=2:
   width=.107+sn**.728*.178
   claw=.25*np.exp(-((T-.21)/.072)**2)*np.maximum(0,U)**2
   along=T*(.977-.237*U**2)+.091*sn-.083*claw
   sidepos=h*(.039+.159*T+.296*sn+.061*U+.072*U*sn)
   vertical=-.485*T+.161*np.sin(T*2*pi)-.071*sn+width*U+claw
   shape=tip+L*(D1*along+Y1*sidepos+up*vertical)
   p[:]=.314*p+.686*shape
   p[0]=tip+L*(Y1*(h*.052)+up*U.reshape(5,1)*.047)
  else:
   # Unite the lower seam. The rounded blade bends upward at the free tip.
   reach=T*(.896-.121*U*U)+.031*sn
   sidepos=h*(U+1)*.5*(.075+sn*.163)
   vertical=-.026-.458*T-.392*sn+U*(.056+.173*sn)
   shape=tip+L*(D1*reach+Y1*sidepos+up*vertical)
   p[:]=.221*p+.779*shape
   p[:,0]=shape[:,0]
   p[0]=tip+L*(Y1*h*(1+U.reshape(5,1))*.023+up*U.reshape(5,1)*.052)
  cp=c[27+k*25:52+k*25].reshape(5,5,3)
  w,arc,center=[(.314,1.88,.05),(.242,.989,-1.917),(.242,.989,1.917),(.179,.701,-2.644),(.179,.701,2.644)][k]
  turn=center+U*arc+.229*T*tr
  radius=w*(.401*(1.-T)+.099+.783*sn**.823)
  bud=back+L*((.473*D1-.812*up)*(T*(1.-k*.047)-.042)
               +radius*(Y1*np.sin(turn)+(.812*D1+.473*up)*np.cos(turn)))
  cp[:]=.089*cp+.911*bud
  cp[0]=(back-.031*L*D1)+L*(.062*Y1*U.reshape(5,1)+.019*up*k)
 # Give the cup a longer neck in bud and shorten the most extended stalks.
 mx=np.linalg.norm(root)*global_scale
 shorten=min(.066,(mx-.024)*.37) if mx>.024 else 0.
 v[4:8]-=root*shorten*.62;v[8:]-=root*shorten
 return lip(v),lip(c),Y1
def snap(a):
 # New floral controls only, at a consistent local drafting grid,<1 µm per
 # coordinate away from the analytic target. No archived point is compressed.
 out=np.rint(a*524288.)*(1/524288.)
 out[:4]=a[:4]-a[:4].mean(0)
 return out.astype('f')
def form(o,v,q):
 m=D.meshes.new('Corolla • '+o.name)
 m.from_pydata(v.tolist(),[],F);m.update()
 for mat in o.data.materials:m.materials.append(mat)
 m.polygons.foreach_set('material_index',np.asarray(index,dtype='i'))
 m.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
 m.attributes.new('Lamina','FLOAT_VECTOR','POINT').data.foreach_set('vector',attrs.ravel())
 o.data=m
 o.shape_key_add(name='Full form',from_mix=False)
 closed=o.shape_key_add(name='In bud',from_mix=False)
 write(closed.data,q)
 m.update()
 return m.shape_keys
def curves(o,keys,old,when,portion,y1,r,sk):
 action2=keys.copy()
 sk.animation_data_create();sk.animation_data.action=action2
 curve=action2.fcurves[0];tempo=r.uniform(.843,1.153)
 # Independent unfolding. Retain the original later-season phenology, but let
 # the standard wilt by tilting about the actual socket rather than re-closing.
 shade=np.array([r.uniform(.939,1.033),r.uniform(.898,1.045),r.uniform(.97,1.116)])
 rk=[fc(o,'color',i) for i in range(3)]
 o.rotation_mode='AXIS_ANGLE'
 o.rotation_axis_angle=(0,*y1)
 lean=action(o).fcurves.new('rotation_axis_angle',index=0,action_group='Head weight')
 lean.keyframe_points.add(10)
 for z in range(2):
  k=z*4;mid=when[z]
  start,end=[float(t) for t in old[z,2:]]
  end=max(end,mid+2.1);start=max(start,mid+1.77)
  d=min((old[z,1]-old[z,0])*tempo*.5,start-mid-1.,.64*(end-mid))
  times=[mid-d,mid+d,start,end];assert d>0.
  for j,(x,v) in enumerate(zip(times,[1.,0.,0.,0.])):
   p=curve.keyframe_points[k+j];p.co=(x,v);p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED';p.interpolation='BEZIER'
   for ii,color in enumerate(rk):
    a=color.keyframe_points[k+j];a.co=(x,a.co.y*shade[ii]);a.handle_left_type='AUTO_CLAMPED';a.handle_right_type='AUTO_CLAMPED'
  for j,(t,v) in enumerate([(mid-d,-.088),(mid+d,.013),((mid+d+start)*.5,-.038),(start,.07),(end,.389)]):
   p=lean.keyframe_points[z*5+j];p.co=(t,v*r.uniform(.67,1.372))
   p.interpolation='BEZIER';p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
 curve.update();lean.update()
 for c in rk:c.update()
 # Reduce the scale change at the start of a flower's life. The existing
 # shape holds its clasped wings until that actual station's turn.
 for i in range(3):
  c=fc(o,'scale',i)
  for z in range(2):
   j=z*5
   for a,delta in [(1,-10.),(2,8.)]:
    kp=c.keyframe_points[j+a]
    v=when[z]+delta
    v=max(c.keyframe_points[j].co.x+1.,min(c.keyframe_points[j+3].co.x-1.,v))
    kp.co=(v,kp.co.y);kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
  c.update()
stored=[];prep=[];i0=0
for ax,bunch in pairs.items():
 bunch.sort(key=lambda o:o['Floret']);base,bent,cl=clocks(ax,bunch)
 for j,mother in enumerate(bunch):
  old_mesh=mother.data
  ov=coords(old_mesh.shape_keys.key_blocks[0].data).reshape(2,152,3)
  oc=coords(old_mesh.shape_keys.key_blocks[1].data).reshape(2,152,3)
  keyact=action(old_mesh.shape_keys)
  child=mother.copy();child.animation_data.action=action(mother).copy()
  if 'V10' in child:del child['V10']
  child.name='K • %03d.%02d'%(front.index(ax),j)
  flower.objects.link(child)
  for half,o in enumerate([mother,child]):
   slot,when,old,t=cl[2*j+half]
   r=rng(mother.name+' • '+str(half))
   bind(o,ax,slot,base,bent)
   o['Kasumi pair']=mother.name;o['Island']=half;o['Floret']=2*j+half
   v,c,y1=sculpt(ov[half],oc[half],float(ax.scale.z),r,t)
   sk=form(o,snap(v),snap(c))
   curves(o,keyact,old,when,t,y1,r,sk)
   if ax in front[:9]:smooth(o,2)
   if ax in front[:49] and not o.modifiers:smooth(o,1)
   i0+=1
  stored.append(old_mesh)
 if i0//500>len(prep):prep.append(i0);log('Unpaired',i0)
# The superseded paired containers are not extra invisible duplicates. Both islands
# have been retained as editable flowers; older versions remain in the main archive.
assert len(flower.objects)==6306 and all(m.users==0 for m in stored)
D.batch_remove(ids=stored)
s.frame_set(726)
log('Unpaired',len(flower.objects))

