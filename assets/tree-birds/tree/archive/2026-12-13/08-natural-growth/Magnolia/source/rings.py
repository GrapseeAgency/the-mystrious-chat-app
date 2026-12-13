"""Repose the existing Orchard cages, never recreate the tree.
Blender 4.3.2, read the pinned Blender file as input. See README.md."""
import bpy,numpy as np, math,sys,time,json,hashlib,collections
from math import pi, sin, cos
from mathutils import Vector as V, kdtree
from pathlib import Path
start=time.time()
def log(*x): print('RINGS',round(time.time()-start,1),*x,flush=True)
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
OLD='acbb7f048ce68231a1be3ca9f65e6431f0b59035aa6221495b109e8a9a2bc992'
REF='3fa80e41baf05438e63d9dae99458c1aba51af5e'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==OLD
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
orchard=bpy.context.scene
phone=next(s for s in bpy.data.scenes if s.name.startswith('04'))
oldindex=json.loads(bpy.data.texts['Station index • JSON'].as_string())
years=np.arange(2,26,dtype='d')
def ar(v,field='co'):
 a=np.empty(len(v)*3,dtype='f');v.foreach_get(field,a);return a.reshape(-1,3).astype('d')
def put(v,a,field='co'):
 assert np.all(np.isfinite(a));v.foreach_set(field,np.asarray(a,dtype='f').ravel())
def attr(o,name):
 d=o.data.attributes[name].data;a=np.empty(len(d),dtype='f');d.foreach_get('value',a);return a.astype('d')
def add(o,name,a):
 vec=np.ndim(a)==2
 if name not in o.data.attributes:o.data.attributes.new(name,'FLOAT_VECTOR' if vec else 'FLOAT','POINT')
 o.data.attributes[name].data.foreach_set('vector' if vec else 'value',np.asarray(a,dtype='f').ravel())
def clamp(t):return np.clip(t,0.,1.)
def ease(t):
 u=clamp(t);return u*u*(3.-2.*u)
def dur(x):return 1-(1-clamp(x))**1.17
def lng(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(1.e-13,lng(v))[...,None]
def key_age(ob,poses,first=None):
 # Adjacent cages and attachment carriers use the same annual interpolation.
 ks=ob.data.shape_keys
 n=len(ks.key_blocks) if ks else 0
 if first is None:first=2
 n_new=26-first
 if n<n_new:
  for i in range(n,n_new):ob.shape_key_add(name='Seed%02d'%i,from_mix=False)
  ks=ob.data.shape_keys;ks.use_relative=False
  for i,k in enumerate(ks.key_blocks):k.name='Phase %02d'%i
  for i,k in enumerate(ks.key_blocks):k.name='Year %02d'%(first+i);k.interpolation='KEY_LINEAR'
  ks.animation_data_clear()
  for i,k in enumerate(ks.key_blocks):
   ks.eval_time=k.frame;ks.keyframe_insert('eval_time',frame=1+10*(first-2+i))
  fc=ks.animation_data.action.fcurves[0]
  for k in fc.keyframe_points:
   f,y=k.co[:];slope=.81 if f>1.0 and f<231.0 else 0.
   k.interpolation='BEZIER';k.handle_left_type='FREE';k.handle_right_type='FREE'
   k.handle_left=(f-10/3,y-slope*10/3);k.handle_right=(f+10/3,y+slope*10/3)
  fc.update()
 assert not ks.use_relative
 for k in ks.key_blocks:
  i=int(k.name[-2:])-2;put(k.data,poses[i])
 put(ob.data.vertices,poses[-1]);ob.data.update()
def arc(path):return np.r_[0.,np.cumsum(lng(np.diff(path,axis=0)))]
def station(points,path):
 # Return the continuous inherited knot index, not a nearest world-space branch.
 v=np.diff(path,axis=0);delta=points[:,None,:]-path[None,:-1,:]
 u=clamp((delta*v).sum(2)/np.maximum(1.e-15,(v*v).sum(1)))
 resid=lng(delta-u[:,:,None]*v)
 j=resid.argmin(1);return j+u[np.arange(len(j)),j]
def weights(x,n,smooth):
 x=np.asarray(x).reshape(-1);i=np.minimum(n-2,np.maximum(0,np.floor(x).astype(int)));u=x-i
 K=np.zeros((len(i),n));a=np.arange(len(i))
 if smooth:
  cols=[(1.-u)**3,4.-6.*u*u+3.*u**3,1.+3.*u+3.*u*u-3.*u**3,u**3]
  for d,v in zip((-1,0,1,2),cols):K[a,np.clip(i+d,0,n-1)]+=v/6.
 else:K[a,i]=1.-u;K[a,i+1]=u
 return K
def evaluate(c,x,smooth=False):
 W=weights(x,c.shape[1],smooth);return W@c
def slope(c):return unit(np.gradient(c,axis=1))
def reorient(q,src,dst):
 v=np.cross(src,dst)[:,:,None];k=np.sum(src*dst,axis=2)[:,:,None,None]
 d=np.cross(v,q);return q+d+np.cross(v,d)/np.maximum(1.e-5,1+k)
def along(q,tip,burst=.24):
 # New internodes extend at the tip. Nodes behind the unlignified zone are fixed.
 t=arc(q);d=t/t[-1];length=np.minimum(t[None,:],tip[:,None]*(1-burst+burst*d))
 return np.stack([np.interp(length,t,col) for col in q.T],axis=-1),length
def matmix():
 # Olive and reddish new twigs gradually acquire the pre-existing lichen shader.
 for mat in ['Bark • silver umber','Wound • callus','Wound • old heartwood','Wound • receding seam']:
  ma=bpy.data.materials[mat];nt=ma.node_tree;bs=nt.nodes['Principled BSDF']
  old=bs.inputs['Base Color'].links[0].from_socket
  v=nt.nodes.new('ShaderNodeValue');v.name=v.label='Periderm • first summers';v.location=(674,1175)
  for frame,f in [(1,.0),(21,.14),(51,.52),(91,.85),(141,1.)]:
   v.outputs[0].default_value=f;v.outputs[0].keyframe_insert('default_value',frame=frame)
  bark=nt.nodes.new('ShaderNodeMixRGB');bark.name=bark.label='Green twig to old silver';bark.location=(942,1331);bark.inputs[1].default_value=(.134,.109,.041,1.)
  nt.links.new(v.outputs[0],bark.inputs[0]);nt.links.new(old,bark.inputs[2]);nt.links.new(bark.outputs[0],bs.inputs['Base Color'])
  for k,u in [('Near-surface relief',.47),('Near-surface relief.001',.46)]:
   node=nt.nodes.get(k)
   if node:
    for frame,x in [(1,.025),(50,.12),(101,.35),(149,u)]:
     node.inputs['Strength'].default_value=x;node.inputs['Strength'].keyframe_insert('default_value',frame=frame)
def process(s):
 trained=(s==phone);prefix='Profile / 'if trained else 'Field / ';stem='P / 'if trained else ''
 ob={o['V67 ID']:o for o in s.objects if o.get('V67 ID')};assert len(ob)==1016
 oldage={k:o['first sampled age']for k,o in ob.items()}
 sec=(28,16,11,8,6);order={k:o['branch order']for k,o in ob.items()}
 rec=json.loads(bpy.data.texts[prefix+'Spur index'].as_string())
 mature={k:ar(o.data.shape_keys.key_blocks[-1].data).reshape(-1,sec[order[k]],3) for k,o in ob.items()}
 previous={k:v.mean(1) for k,v in mature.items()}
 T={};R={};L={};first={};radii={}
 rng=np.random.default_rng(30891+int(trained));r=rng.uniform
 # In this authored time lapse the trained tree favours the leader for longer.
 ext=np.array([.53,1.12,1.76,2.41,3.07,3.71,4.35,4.96,5.53,6.07,6.6]) if not trained else np.array([.546,1.19,1.97,2.86,3.83,4.85,5.82,6.78,7.71,8.53,9.28,9.97,10.56])
 ext=np.minimum(arc(previous['trunk'])[-1],np.pad(ext,(0,24-len(ext)),mode='edge'))
 # Annual cambial increments, independent of leader elongation.
 girth=np.array([.011,.019,.029,.043,.058,.076,.095,.116,.139,.165,.192,.219,.246,.274,.302,.329,.353,.377,.398,.418,.437,.454,.469,.482])/.482
 if trained:girth=girth**1.056
 def at(k,t):return evaluate(T[k],t,order.get(k,9)<=2)
 def onaxis(p,q):
  # Sample the mature insertion on the wood, and follow its distance from
  # the collar rather than a stretching fraction of an immature axis.
  if p not in ob:raise ValueError(p)
  t=at(p,q)[:,0];a=arc(previous[p])
  if p=='trunk':
   z=t[-1,2];t=trunk_at(z)
   hit=int(np.argmax(T[p][:,-1,2]>=z+.024))+2
  else:
   dst=float(np.interp(q,np.arange(len(a)),a));hit=int(np.argmax(L[p]>=dst-.014))+2
   # Closest point on the established parent, allowing only the growing tip
   # to move. Cubic centerline for Catmull–Clark parents, linear for twigs.
   if p not in dense:dense[p]=evaluate(T[p],np.linspace(0,len(a)-1,8*(len(a)-1)+1),order[p]<=2)
   close=dense[p];dv=np.diff(close,axis=1);delta=t[-1]-close[:,:-1,:]
   frac=clamp((delta*dv).sum(-1)/np.maximum(1.e-12,(dv*dv).sum(-1)))
   ix=lng(delta-dv*frac[:,:,None]).argmin(1);rows=np.arange(24)
   t=close[rows,ix]+dv[rows,ix]*frac[rows,ix,None]
  return t,hit
 dense={}
 def trunk_at(z):
  if 'trunk' not in dense:dense['trunk']=evaluate(T['trunk'],np.linspace(0,11,281),True)
  return np.array([[np.interp(z,p[:,2],c)for c in p.T]for p in dense['trunk']])
 def newtime(k,p,q,kind,hit):
  settled=hit
  if p=='trunk':
   # Hold the previous fork location. Lower natural arms emerge first, not last.
   b=settled+1
   if k in ('trunk-lateBasal','trunk-1','trunk-3','trunk-lateCrownB'):b+=1
  else:
   b=max(first[p]+1,settled+int(r(.53,2.35)))
   if '-late' in k.split(p,1)[1]:b=max(b,oldage.get(k,0)-1)
  endby=[25,19,21,23,25][kind] if not trained else [25,20,22,23,25][kind]
  b=min(endby,b);return int(b)
 for k,o in sorted(ob.items(),key=lambda z: (z[0].count('-'),z[1]['branch order'],z[0])):
  n=order[k];p=o['support'];old=previous[k];D=arc(old);length=D[-1];v=mature[k]-old[:,None,:];ref=lng(v).mean(1)
  if k=='trunk':
   b=2;parent=np.broadcast_to(old[0],(24,3));u=0.;tip=ext
   if trained:
    # Remove the waist above the first major fork while keeping the approved outline.
    target=ref.copy()
    target[3:8]=[.339,.290,.267,.253,.235]
   else:target=ref.copy()
  else:
   u=float(station(old[:1],previous[p])[0]);parent,hit=onaxis(p,u);b=newtime(k,p,u,n,hit)
   endby=[25,19,21,23,25][n] if not trained else [25,20,22,24,25][n]
   rate=[0.,.595,.60,.49,.38][n]*r(.81,1.2)*(1.22 if trained else 1.)
   span=min(endby-b+1,max(1,length/rate))
   tip=length*dur((years-(b-1))/span)
   # Constrain the diameter of the newborn daughter to the wood that supports it.
   limit=(.79,.84,.81,.82,.91)[n]*float(weights([u],len(radii[p]),order[p]<=2)[0]@radii[p])
   ratio=np.clip(limit/ref[0],.29,1.)
   target=ref*(ratio+(1-ratio)*.31*(D/length)**1.3)
   target=np.maximum(.00179,target)
  first[k]=b;P,dist=along(old-old[0],tip,.29 if n==0 else .38)
  P+=parent[:,None,:]
  if n==0:
   # Unfurl a supple whip. By the first permanent fork this lean has settled.
   sway=(1.-ease((years-2)/4.))[:,None]*dist/np.maximum(.1,tip[:,None])
   t=dist/np.maximum(tip[:,None],.1)
   P[:,:,0]+=sway*(.033*np.sin(5*t+1)-.070);P[:,:,1]+=sway*(.032*np.sin(5*t)-.169)
   # Very early growth follows a slender straight stem, not a scaled mature buttress.
   u0=(1.-ease((years-2)/4.))[:,None,None]
   P[:,:,:2]=(1-u0)*P[:,:,:2]+u0*(np.stack([.05*t-.013*np.sin(t*6.4),.049*t-.023*np.sin(t*5.3)],2))
   frac=girth[:,None]
   heft=0.0021 + (target[None,:]-.0021)*frac
   # Suppress mature basal flare while the tree is a whip.
   flare=(1.-ease((years-3)/13))[:,None]*np.exp(-D/.35)
   heft*=1-.31*flare
   smooth=1.-ease((years-11)/10.)[:,None]
  else:
   time=clamp((years-(b-1))/(26.-b))
   thick=(.21*dur(time)+.79*time**1.17)
   if n>=3:thick=time**.74
   heft=.00165+(target[None,:]-.00165)*thick[:,None]
   poss=weights([u],R[p].shape[1],order[p]<=2)[0]
   root=R[p]@poss
   heft*=np.clip((.877*root/np.maximum(1.e-6,heft[:,0])),.0,1.)[:,None]
   smooth=1.-ease((time-.51)/.42)[:,None]
  drop=np.maximum(.0,tip[:,None]-dist)
  taper=(1.-smooth)+smooth*clamp(drop/np.maximum(.01,tip[:,None]))**.578
  # A few millimetres of green wood at the active tip; older rings thicken in place.
  rad=heft*taper+(1-taper)*np.minimum(.0019,heft)
  rad[tip<.0001]=0.
  rad=np.maximum.accumulate(rad,axis=0);rad=np.minimum(target,rad)
  v0=unit(np.gradient(old,axis=0))[None]
  w=slope(P)
  rot=reorient(v[None],v0,w)
  new=P[:,:,None]+(rot-rot.mean(2,keepdims=True))*(rad/ref[None,:])[:,:,None,None]
  T[k]=P;R[k]=rad;radii[k]=rad[-1];L[k]=tip
  o['Orchard age']=oldage[k];o['first sampled age']=b;o['Parent knot']=u
  key_age(o,new,max(2,b-1))
  if n==0:
   trunk_pose=new
   # The established wood shader must not move a young branch away from its parent.
   gn=o.modifiers['Contour'].node_group;fade=gn.nodes['Established tissue']
   fade.inputs[1].default_value=36.;fade.inputs[2].default_value=184.
  if p=='trunk':log(prefix,k,'First',b,'base',np.round(parent[b-2],3),'to',np.round(parent[-1],3),'d0',np.round(rad[-1,0]*2000,2))

 log(prefix,'Axes',collections.Counter(first.values()))
 for i in range(9):
  ob0=s.objects[stem+'Root flare %02d'%i];old=ar(ob0.data.shape_keys.key_blocks[-1].data)
  root=old[None]*np.minimum(1.,(girth*ease((years-2)/16))**.92)[:,None,None]
  key_age(ob0,root)
 # Re-seat old cork and pruning scars on the recut, growing cambium.
 scar=next(o for o in s.objects if o.name.startswith('Healed •'))
 def wound(q,y):
  if y==25:return ar(scar.data.shape_keys.key_blocks[-1].data)
  m=trunk_pose[-1];a=m.mean(1);radii=lng(m-a[:,None]).mean(1)
  seg=np.interp(ar(scar.data.shape_keys.key_blocks[-1].data)[:,2],a[:,2],np.arange(12))
  c=weights(seg,12,True);p=ar(scar.data.shape_keys.key_blocks[-1].data);z=c@a;d=p-z
  g=ease((y-(12 if trained else 9))/(12 if trained else 14))
  if g<.02:return np.broadcast_to(q[2].mean(0),(len(d),3))
  return c@q.mean(1)+d*((c@R['trunk'][y-2])/(c@radii))[:,None]*(.6+.40*g)
 sc=np.stack([wound(q,idx+2) for idx,q in enumerate(trunk_pose)])
 key_age(scar,sc)
 # Carry the original sides and their stations along the same cambial paths.
 extra=s.objects[prefix+'Spur wood'];full=ar(extra.data.shape_keys.key_blocks[-1].data)
 side=np.zeros((24,len(full),3));starts=attr(extra,'first frame');radius=attr(extra,'wood radius')
 rcopy=[]
 for name,p,u,oldb,n,i in rec:
  if p in ob:base,hit=onaxis(p,u)
  else:
   base=at(p,u)[:,0];dt=lng(base-base[-1]);hit=int(np.argmax(dt<.04))+2
  # Sides begin only after extension has reached their insertion and unfold in waves.

  # Earlier deployments can mature near their terminal year; synchronize tip emergence.
  b=min({11:20,8:22,7:24,5:25}[n],max(first[p]+1,hit,oldb-1)+int(r(.15,2.6)))
  b=max(first[p],b)
  a=full[i:i+n];q=a-a[0];l=arc(q);L0=l[-1]
  dur0=min(26-b,max(1,L0/r(.4,.65)*(1-.16*trained)))
  t=L0*dur((years-b+1)/dur0)
  # Local curvature is inherited even on the shortest seasonal shoots.
  tt=np.maximum(.01,l[-1]);dist=np.minimum(l[None],t[:,None]*(.67+.33*l/tt))
  P=np.stack([np.interp(dist,l,v) for v in q.T],axis=2)+base[:,None]
  T[name]=P;first[name]=int(b);L[name]=t;side[:,i:i+n]=P;starts[i:i+n]=1+10*(b-3)
  pr=np.interp(u,np.arange(len(radii[p])),radii[p]);factor=min(1.,max(.0015,pr*.83)/radius[i])
  radius[i:i+n]*=factor;radii[name]=radius[i:i+n].copy()
  rcopy.append([name,p,u,int(b),n,i])
 add(extra,'first frame',starts);add(extra,'wood radius',radius)
 # Use local time-to-maturity for wood, not an arbitrary burst at age 25.
 ng=extra.modifiers[0].node_group;live=ng.nodes['Thicken the shoot']
 n=ng.nodes.new('GeometryNodeInputNamedAttribute');n.data_type='FLOAT';n.inputs['Name'].default_value='lignify';n.location=(-1240,-633)
 add(extra,'lignify',np.minimum(231.-starts,64.))
 ng.links.new(n.outputs['Attribute'],live.inputs[2]);live.inputs[3].default_value=.07
 key_age(extra,side);text=bpy.data.texts[prefix+'Spur index'];text.clear();text.write(json.dumps(rcopy,separators=(',',':')))
 log(prefix,'Total with sides',collections.Counter(first.values()))
 # Old high-summer leaves: the base of each petiole is mapped to the smoothed
 # wood, and cannot emerge before the active growing front has reached its node.
 leaf=s.objects[stem+'Leaf • living calendar'];M=ar(leaf.data.shape_keys.key_blocks[-1].data)
 born=attr(leaf,'born');ret=attr(leaf,'retire');assign=collections.defaultdict(list)
 for i,name in enumerate(oldindex['Leaf']):assign[name.split(':')[0]].append(i)
 idx=np.zeros(len(M));anchor=np.zeros((24,len(M),3))
 for k,ii in assign.items():
  kk=station(M[ii],previous[k]);idx[ii]=kk;anchor[:,ii]=at(k,kk)
  levels=arc(previous[k]);targetdist=np.interp(kk,np.arange(len(levels)),levels)*r(.71,.92,len(ii))
  reach=np.interp(targetdist,L[k],years)
  b=np.maximum(reach-r(.08,.46,len(ii)),first[k]-.74)
  c=ret[ii];former=born[ii]
  b=np.minimum(24.10,b+np.clip((former-oldage[k]-1.1)*.5,0,.9))
  born[ii]=b
  ret[ii]=np.where(c<26,np.minimum(23.89,b+np.maximum(1.,(c-former)*.76)),c)
 add(leaf,'born',born);add(leaf,'retire',ret);add(leaf,'Parent knot',idx)
 def drift(leaf,co,orig,fld='drift'):
  d=ar(leaf.data.attributes[fld].data,'vector');d[:,2]+=orig[:,2]-co[:,2];add(leaf,fld,d)
 drift(leaf,anchor[-1],M);key_age(leaf,anchor)
 # The older protocol stores the second set of petioles as one continuous 5-node
 # edge cage. Infer their parent once from the undisturbed source, never by age.
 lineleaf=s.objects[prefix+'Soft terminal leaves'];P=ar(lineleaf.data.shape_keys.key_blocks[-1].data)
 ends=np.array([i+n-1 for k,p,u,b,n,i in rec if n==5])
 starts4=(ends[:,None]-np.array([4,3,2,1])).ravel()
 tr=kdtree.KDTree(len(starts4))
 for j,v in enumerate((full[starts4]+full[starts4+1])*.5):tr.insert(v,j)
 tr.balance()
 near=np.array([[starts4[t[1]]for t in tr.find_n(x,16)]for x in P])
 v=full[near+1]-full[near];d=P[:,None]-full[near]
 mix=clamp((v*d).sum(-1)/np.maximum(1e-12,(v*v).sum(-1)))
 best=lng(d-v*mix[...,None]).argmin(1);h=np.arange(len(P));a=near[h,best];t=mix[h,best,None]
 assert np.max(lng(P-(full[a]*(1-t)+full[a+1]*t)))<.0001
 A=side[:,a]*(1-t)+side[:,a+1]*t;drift(lineleaf,A[-1],P)
 bline=3+(starts[a]-1)/10.-r(.49,.91,len(a));bline=np.minimum(bline,24.10)
 add(lineleaf,'born',bline);add(lineleaf,'segment',a);add(lineleaf,'knot fraction',t[:,0])
 key_age(lineleaf,A)
 # All permanent flower and bud origins move with the same inherited terminals.
 flowers=s.objects[stem+'Flower • before leaves'];buds=s.objects[stem+'Bud • winter casing']
 old=ar(flowers.data.vertices);new=old.copy();assign.clear()
 stay=np.empty((24,len(old),3));buds_age=np.zeros(len(old))
 for i,name in enumerate(oldindex['Flower and bud']):assign[name.split(':')[0]].append(i)
 for k,ii in assign.items():
  stay[:,ii]=at(k,station(old[ii],previous[k]));new[ii]=stay[-1,ii]
  buds_age[ii]=min(24.,max(11.,first[k]-.25))
 # Vegetative tips become visible as the supporting shoots develop, not as
 # a blanket switch at the 25th summer. Mature flowering dates are retained.
 def terminals(B,path,when):
  key_age(B,path);add(B,'tip year',when)
  mod=B.modifiers[0];ng=mod.node_group.copy();mod.node_group=ng;ng.name=B.name+' • maturation'
  att=ng.nodes.new('GeometryNodeInputNamedAttribute');att.data_type='FLOAT'
  att.inputs['Name'].default_value='tip year';att.location=(-1530,-1250)
  dt=ng.nodes.new('ShaderNodeMath');dt.operation='SUBTRACT';dt.label='Seasons on wood';dt.location=(-1105,-1210)
  ng.links.new(ng.nodes['Age • years'].outputs[0],dt.inputs[0]);ng.links.new(att.outputs['Attribute'],dt.inputs[1])
  late=ng.nodes['Late framework'];ng.links.new(dt.outputs[0],late.inputs[0])
  late.inputs[1].default_value=0.;late.inputs[2].default_value=.91

 def recup(F,B,orig,X,fall):
  put(F.data.vertices,X);put(B.data.vertices,X)
  if not fall:return
  i=attr(fall,'source index').astype(int);v=ar(fall.data.vertices);moved=v+(X-orig)[i];drift(fall,moved,v,'petal drift');put(fall.data.vertices,moved)
 recup(flowers,buds,old,new,s.objects[stem+'Falling tepals • spring'])
 terminals(buds,stay,buds_age)
 F=s.objects[prefix+'Side flowers'];B=s.objects[prefix+'Spur casings']
 tr=kdtree.KDTree(len(ends))
 for j,v in enumerate(full[ends]):tr.insert(v,j)
 tr.balance();orig=ar(F.data.vertices);stations=ends[[tr.find(x)[1]for x in orig]]
 recup(F,B,orig,side[-1,stations],s.objects.get(prefix+'Outermost tepals'))
 terminals(B,side[:,stations],np.minimum(24.,2.76+(starts[stations]-1.)/10))
 nursery(s,prefix,trained,stem,T,R,first,order,rng)

 log('POSE DONE',s.name)
def nursery(s,prefix,trained,stem,T,R,first,order,rng):
 # Temporary feather branches precede the permanent crown. Their attachment
 # heights don't rise as the leader grows. Lower flushes recede into the bark.
 r=rng.uniform
 P=T['trunk'];D=evaluate(P,np.linspace(0,11,276),True)
 def origin(z):
  return np.array([[np.interp(z,p[:,2],c)for c in p.T]for p in D])
 def space(q):
  if not trained:return True
  z=q[:,2]*.96126-q[:,1]*.27564;x=q[:,0]
  # This is the trained form only. Restrict temporary nursery growth around the live column.
  return not np.any((x>.32)&(z>5.71)&(z<6.91) | (x>1.58)&(z>6.63)&(z<7.90) |
                    (x>2.41)&(z<7.62) | (x<-.625)&(z<7.55) | (z>10.36))
 logs=[];poses=[];edges=[];rads=[];ready=[];retire=[];fade=[];keys=[];caps=[]
 leaves=[];born=[];shed=[];angle=[];size=[];arm=[];lpos=[];batch=[]
 buds=[];bud_age=[];bud_off=[];bud_axis=[];bud_size=[]
 def blade(p,b,e,a,holder,u,scale=1.,young=False):
  if e<=b+.12:return
  leaves.append(p);born.append(b);shed.append(e);angle.append((r(-.37,.43),r(-.65,.36) if not young else r(-.6,-.10),a))
  size.append(scale*r(.7,1.04));arm.append(holder);lpos.append(u);batch.append(1. if young else 0.)
 def terminal(p,b,e,axis):
  if e<=b+.5:return
  buds.append(p);bud_age.append(b);bud_off.append(e);bud_axis.append((*V((0,0,1)).rotation_difference(V(axis)).to_euler(),));bud_size.append(r(.39,.68))
 for j,z in enumerate(np.arange(.143,5.48 if not trained else 8.41,.052)):
  base=origin(z);y=np.interp(z,P[:,-1,2],years)
  if y>10.4:continue
  a=.33+2.39996*j+r(-.19,.21);active=1.0 if z<.46 else max(1.35,y-.33)
  blade(base,active,y+r(.89,2.04),a,-1,z,1.19 if y>2.18 else .84,True)
 terminal(P[:,-1],1.,13.6 if not trained else 15.9,(.078,.014,.975))
 def feather(base,b,e,yaw,direction,L,rad,depth,holder,atNode,pre=False):
  if b>e-.27:return
  n=[10,7,5][depth];t=np.linspace(0.,1.,n)
  v=unit(np.array([math.cos(yaw),math.sin(yaw),direction]))
  side=np.array([-sin(yaw),cos(yaw),0])
  q=L*(v[None]*t[:,None]+np.outer(np.sin(t*pi),side)*r(-.13,.16)+np.sin(2.18*pi*t[:,None]+.345)*side*r(-.055,.067)*t[:,None]+r(-.037,.037,(n,3))*np.sin(t*pi)[:,None])
  q[:,2]+=L*(-r(.05,.155)*np.sin(t*pi)+r(.045,.14)*t**4)
  if not space(base[-1]+q):return
  span=min(max(.82,e-b-.75),max(.75,L/r(.23,.45)))
  progress=dur((years-b+1)/span);q0=arc(q);tip=progress*q0[-1];local,dist=along(q,tip,.44)
  # An older shoot bends a little under the weight of the new, outermost growth.
  local[:,:,2]-=.099*L*ease((years-b)/3.5)[:,None]*t**1.3
  pos=base[:,None,:]+local
  i=len(rads);nm=len(poses);poses.append(pos)
  start=1+10*(b-3);end=1+10*(e-2)
  edges.extend([(i+x,i+x+1)for x in range(n-1)])
  ready.extend([start]*n);retire.extend([end]*n)
  phase=r(0,pi);rads.extend(rad*(1-.78*t**.846)*(1+.054*np.sin(9*t+phase)+.23*np.exp(-14*t)))
  fade.extend([min(37.,(e-b)*6.8)]*n)
  logs.append([int(holder)if isinstance(holder,int)else holder,atNode,int(b),round(e,3),n,i])
  # The first two feathers are small, and carry just a few blades.
  count=3 if pre else min(24,max(5,int(L/.034)))
  for j in range(count):
   a=yaw+j*2.39996+r(-.5,.32)
   u=(n-1)*(.30+.69*(j+r(.27,.85))/count)
   spot=evaluate(pos,[u])[:,0]
   by=b-1+(.03+u/(n-1)*.66)*span-.055
   if pre:by=1.1+r(-.12,.19)
   off=min(e-.81,by+r(2.45,4.38))
   blade(spot,by,off,a,nm,u,.86 if pre else (1.27 if not trained else 1.12))
  terminal(pos[:,-1],b-.71,e-.67,q[-1]-q[-2])
  if depth<2 and L>.332 and b<e-1.65:
   c=min(8,max(2,int(L/.134)))
   for j in range(c):
    a=yaw+(-1)**j*r(.44,1.56);u=(n-1)*(.22+.77*(j+r(.24,.9))/c)
    child=evaluate(pos,[u])[:,0]
    age=max(b+1,int(np.ceil(b-.82+span*(u/(n-1))+r(.12,1.09))))
    retireat=e-r(.13,1.04)
    if age>=retireat-.85:continue
    if depth==0:v=r(.19,.73)*min(1.,L);sz=r(.0053,.0116)
    else:v=r(.135,.33);sz=r(.0029,.0055)
    feather(child,age,retireat,a,r(-.16,.96),v,min(rad*.59,sz),depth+1,nm,u)
 # Each lower shoot belongs to its own active internode rather than a ring at one height.
 entries=[(.218,.23,.132,.0036,2,4.78),(.343,3.04,.155,.0034,2,5.47)]
 h=.502;j=0
 while h<(7.88 if trained else 5.87):
  b=max(3,int(np.ceil(np.interp(h,P[:,-1,2],years)+.43)))
  yaw=2.39996*j+r(-.41,.42)+1.18
  e=min(21.4,b+r(4.12,8.07))
  L=r(.51,1.37)*min(1.,.56+.21*h)
  if h<1.18:L*=.69
  if trained:L*=.79
  entries.append((h,yaw,L,r(.009,.024)*min(1.,.46+.29*h),b,e))
  h+=r(.135,.225);j+=1
 for i,(z,a,l,w,b,e) in enumerate(entries):
  base=origin(z)
  for k in range(5):
   count=len(poses)
   feather(base,b,e,a+k*1.72,r(.19,1.18),l*(.84**k),w,0,-1,z,i<2)
   if len(poses)>count:break
 # Temporary surface buds and feathers clothe long primary axes while the
 # original secondary sprays are still dormant. No adult leaves scaled into clumps.
 for name in first:
  if name not in order or name=='trunk' or order[name]>2:continue
  q=T[name];l=arc(q[-1]);v=q[-1,-1]-q[-1,0];yaw=math.atan2(v[1],v[0])
  n=(7 if order[name]==1 else 3)
  for j in range(n):
   u=np.interp(l[-1]*(.14+.81*(j+r(.14,.92))/n),l,np.arange(len(l)))
   basal=evaluate(q,[u],True)[:,0];b=int(np.argmax(lng(basal-basal[-1])<.084))+3
   if b>20:continue
   e=min(24.1,b+r(3.36,6.7));a=yaw+(-1)**j*r(.53,1.4)
   feather(basal,b,e,a,r(-.21,.95),r(.32,.82),r(.0045,.012),1,name,u)
   for k in range(3):
    u1=min(u+.126*k,l.shape[0]-1);blade(evaluate(q,[u1],True)[:,0],b-1.33,e-.96,a+2.4*k,-2,u1,.9)
  terminal(q[:,-1],first[name]-.6,min(23.1,first[name]+8),q[-1,-1]-q[-1,-2])
 # The adult scaffold has no young leaves along older wood. When each limb
 # extends it carries new shoots out to the tip; these recede after overshadowing.
 for name in first:
  if name not in order or name=='trunk' or order[name]>2:continue
  q=T[name];ln=arc(q[-1]);v=q[-1,-1]-q[-1,0];yaw=math.atan2(v[1],v[0])
  for j,z in enumerate(np.arange(.115,ln[-1],.063)):
   u=np.interp(z,ln,np.arange(len(ln)))
   kn=evaluate(q,[u],True)[:,0]
   b=max(first[name]-1.03,float(np.interp(z,lng(np.diff(q,axis=1)).sum(1),years))-.84)
   off=min(23.5,b+r(1.25,2.9))
   if off<b+.29:continue
   blade(kn,b,off,yaw+j*2.4+r(-.25,.25),-3,u,1.19 if not trained else 1.07)
  for j in range(5):
   u=ln.shape[0]-1-r(.03,.42)
   kn=evaluate(q,[u],True)[:,0];b=first[name]-.97+j*.084
   blade(kn,b,min(23.7,b+r(1.6,3.11)),yaw+j*2.4,-4,u,1.1,True)
 # A light-green fan unfurls around each new leader bud, not just at the old nodes.
 for j in range(5):
  kn=evaluate(P,[10.9-.111*j],True)[:,0]
  blade(kn,2.1+.071*j,11.84 if not trained else 13.5,1.6+2.39*j,-5,10.9-.111*j,1.1,True)
 def obj(label,frames,data,edges=()):
  M=bpy.data.meshes.new(prefix+label+' • young');M.from_pydata(frames[-1].tolist(),list(edges),[])
  M.update();o=bpy.data.objects.new(prefix+label,M)
  source=s.objects[stem+'Leaf • living calendar'];source.users_collection[0].objects.link(o);o.parent=source.parent
  for key,v in data.items():add(o,key,v)
  key_age(o,frames);return o
 wood=obj('Feather shoots',np.concatenate(poses,axis=1),{'first frame':ready,'last frame':retire,'wood radius':rads,'lignify':fade},edges)
 GN=s.objects[prefix+'Spur wood'].modifiers[0].node_group.copy();GN.name=prefix+'Small wood • early shade'
 wood.modifiers.new('First laterals','NODES').node_group=GN
 def att(ng,attr,x,y):
  o=ng.nodes.new('GeometryNodeInputNamedAttribute');o.data_type='FLOAT';o.name=o.label=attr;o.inputs['Name'].default_value=attr
  o.location=(x,y);return o.outputs['Attribute']
 def fn(nt,op,a,b,name,x,y):
  n=nt.nodes.new('ShaderNodeMath');n.operation=op;n.name=n.label=name;n.location=(x,y)
  for i,z in enumerate((a,b)):
   if isinstance(z,bpy.types.NodeSocket):nt.links.new(z,n.inputs[i])
   else:n.inputs[i].default_value=z
  return n.outputs[0]
 def ramp(nt,in0,a,b,c,d,name,x,y):
  n=nt.nodes.new('ShaderNodeMapRange');n.name=n.label=name;n.location=(x,y);n.interpolation_type='SMOOTHSTEP'
  nt.links.new(in0,n.inputs[0])
  for i,z in enumerate((a,b,c,d)):n.inputs[1+i].default_value=z
  return n.outputs[0]
 time=GN.nodes['Clock'].outputs['Frame']
 remaining=fn(GN,'SUBTRACT',att(GN,'last frame',-1270,-890),time,'Understorey years',-1018,-875)
 live=fn(GN,'GREATER_THAN',remaining,0.,'Before shedding',-833,-845)
 active=fn(GN,'MULTIPLY',GN.nodes['After emergence'].outputs[0],live,'Retain living shoots',-610,810)
 GN.links.new(active,GN.nodes['Individual shoots'].inputs['Selection'])
 taper=ramp(GN,remaining,0.,5.,.015,1.,'Senescent feather',-598,-713)
 rad=fn(GN,'MULTIPLY',GN.nodes['Growing section'].outputs[0],taper,'Aging cambium',-269,-336)
 GN.links.new(rad,GN.nodes['Taper'].inputs['Radius'])
 t=bpy.data.texts.new(prefix+'Feather history');t.write(json.dumps(logs,separators=(',',':')))
 n=len(leaves);A=np.stack(leaves,axis=1);forms=rng.integers(0,16,n)
 data=dict(axis=angle,form=forms,born=born,retire=shed,start=r(108,135,n),end=280+forms*2.6,size=size,airborne=np.zeros(n),drift=np.zeros((n,3)),spin=np.zeros((n,3)),**{'wind phase':r(-1.4,1.4,n),'shoot index':arm,'insertion':lpos})
 o=obj('Nursery flush',A,data);o.modifiers.new('Same leaf calendar','NODES').node_group=s.objects[stem+'Leaf • living calendar'].modifiers[0].node_group
 n=len(buds);B=np.stack(buds,axis=1)
 data=dict(axis=bud_axis,form=rng.integers(0,6,n),born=bud_age,retire=bud_off,start=r(53,78,n),end=r(85,111,n),size=bud_size)
 o=obj('Young tips',B,data);ng=s.objects[stem+'Bud • winter casing'].modifiers[0].node_group.copy();ng.name=prefix+'Silvery terminal scales'
 o.modifiers.new('New wood','NODES').node_group=ng
 age=ng.nodes['Age • years'].outputs[0]
 span=fn(ng,'SUBTRACT',age,att(ng,'born',-1530,-1190),'First summer',-1180,-1270)
 b0=ramp(ng,span,0.,.48,0.,1.,'Form next terminal',-952,-1235)
 end=fn(ng,'SUBTRACT',att(ng,'retire',-1520,-1580),age,'Last summer',-1185,-1670)
 b1=ramp(ng,end,0.,.51,0.,1.,'Terminal turns woody',-926,-1638)
 new=fn(ng,'MULTIPLY',b0,b1,'Available tips',-640,-1274)
 ng.links.new(new,ng.nodes['Math.003'].inputs[1])
 log('YOUNG',prefix,len(poses),'SITES',len(leaves),'LIVING',[(a,int(np.sum((np.array(born)<a)&(np.array(shed)>a-.65))))for a in range(2,24)])
def follow(s):
 field=next(o for o in s.objects if o.name.startswith('Field •'))
 c=field.copy();c.data=field.data.copy();c.name='Years • follow the leader';c.data.name='Years • single travelling camera'
 field.users_collection[0].objects.link(c)
 c.data.clip_start=.01;c.data.clip_end=300.
 # A travelling camera watches one growth record, then holds the Orchard view.
 # The Field camera itself is untouched and provides a fixed comparison.
 for f,w,h,x in [(1,.79,.245,-.021),(11,1.56,.48,-.033),(21,2.47,.784,-.045),(31,3.36,1.104,-.017),(41,4.25,1.405,-.009),(51,5.09,1.72,-.095),(61,5.92,2.014,-.126),(71,6.83,2.332,-.174),(81,7.69,2.58,-.163),(101,9.39,3.057,.011),(121,10.85,3.493,.114),(141,11.93,3.902,.18),(171,12.98,4.325,.258),(206,13.57,4.755,.358),(231,13.86,4.868,.4)]:
  u=ease((f-1)/229)
  focus=V((x,-.063*(1.-u),h))
  distance=w*68./36.
  direction=V((-.139,-.989,.082*(1.-u)-.136*u)).normalized()
  c.location=focus+direction*distance
  c.rotation_euler=(focus-c.location).to_track_quat('-Z','Y').to_euler()
  c.data.dof.focus_distance=distance
  c.data.dof.aperture_fstop=1.3+8.5*math.exp(-(f-1)/30.)
  if f==231:
   c.location=field.location;c.rotation_euler=field.rotation_euler;c.data.dof.focus_distance=field.data.dof.focus_distance;c.data.dof.aperture_fstop=field.data.dof.aperture_fstop
  c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
  c.data.keyframe_insert('dof.focus_distance',frame=f);c.data.keyframe_insert('dof.aperture_fstop',frame=f)
 for obj in [c,c.data]:
  for fc in obj.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
   fc.update()
 s.camera=c
matmix();process(orchard);process(phone)
follow(orchard)
for sc in (orchard,phone):
 sc['Git source']=REF;sc['Previous native SHA256']=OLD
 sc['Edition']='Annual Rings / Magnolia • 01'
 sc['Ages']='Summer at 2–25 years, 10 frames/year through frame 231. Two calendar cycles follow.'
 sc.frame_set(485)
 for k in sc.timeline_markers:
  if k.frame==31:k.name='05 • Temporary laterals'
 if sc==orchard:sc.timeline_markers.new('06 • First permanent arm',frame=41)
 if sc==phone:sc.timeline_markers.new('10 • High fork',frame=81)
 sc.render.filepath='//renders/'+('Rings-' if sc==orchard else 'Trained-')
bpy.context.window.scene=orchard
readme=bpy.data.texts['00  READ ME']
notes=readme.as_string()
readme.clear();readme.write("""MAGNOLIA × SOULANGEANA    /    Annual Rings
01   Years camera. Scrub 1 → 231 for summer growth, or jump to 1, 31, 41, 71, 111, 151 and 231.
     A close study: the camera travels back with the tree. For a fixed distance choose Field.
     The same original arms develop after the stem reaches their permanent fork heights.
     Each branch’s first sampled age is its first full annual key. Its earlier value is stored in Orchard age.
04   Mirror camera. Trained form; the original profile crop is fixed. The green verge stays a separate layer.
     1 = 2 years, 81 = 10 years, 151 = 17 years, 231 = 25 years. Same calendar as 01.
Both forms: two small early laterals give way to larger wood. The transient younger branches,
leaves and casing tips are Feather shoots, Nursery flush and Young tips. Each Feather history
row stores support (−1 = stem, number = temporary axis index, string = named arm), position
(height or knot), first age, retirement, vertex count and start. See README.md for measurements.
The old Orchard lineage notes below describe the input file before the annual study.
__________________________________________________________________________________
"""+notes)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-Rings.blend'),compress=True)
