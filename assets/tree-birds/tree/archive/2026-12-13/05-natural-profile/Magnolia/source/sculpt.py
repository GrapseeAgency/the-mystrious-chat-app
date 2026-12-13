from pathlib import Path
import sys,bpy,json,math,hashlib,zlib,collections,time
import numpy as np
from math import pi,cos,sin
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
D=Path(args[0]).resolve();D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert s.name.startswith('01')
ROOT='48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad'
PREV='a87d4b40029e16cf8758a074eaefb24462b07e7f14953a714757f190fd15cdb5'
BANK='ededbd5e6c6d54fc571df6bd43fa22d7f1107226abf74d86e77d729fef536960'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
bpy.context.preferences.edit.use_global_undo=False;bpy.context.preferences.filepaths.save_version=0
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
t0=time.time()
def log(*args):print('SAUCER',round(time.time()-t0,2),*args,flush=True)
def arr(v,field='co'):
 a=np.empty(len(v)*3,dtype='f');v.foreach_get(field,a)
 return a.reshape(-1,3).astype('d')
def put(v,xyz,field='co'):
 assert np.isfinite(xyz).all()
 v.foreach_set(field,np.asarray(xyz,dtype='f').ravel())
def attr(o,n):
 a=o.data.attributes[n].data;q=np.empty(len(a),dtype='f');a.foreach_get('value',q);return q
def setattr_(o,n,q):o.data.attributes[n].data.foreach_set('value',np.asarray(q,dtype='f').ravel())
def tidy(x):return min(1.,max(0.,float(x)))
def ease(x):
 x=tidy(x);return x*x*(3-2*x)
def nearest(points,old,new):
 first=old[:-1];v=np.diff(old,axis=0);delta=points[:,None,:]-first[None,:,:]
 t=np.clip(np.einsum('ijk,jk->ij',delta,v)/np.maximum((v*v).sum(axis=1)[None,:],1.e-16),0,1)
 diff=delta-t[:,:,None]*v[None,:,:];i=np.argmin(np.einsum('ijk,ijk->ij',diff,diff),axis=1)
 return new[i]+t[np.arange(len(points)),i,None]*(new[i+1]-new[i])
def aget(o):
 return [(int(k.name.split()[-1]),k.data) for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [(25,o.data.vertices)]
def guide(org,target,r,n,y,trained,phase):
 v=np.gradient(org,axis=0);w=np.gradient(target,axis=0)
 rotations=np.array([V(a).rotation_difference(V(b)).to_matrix() if a@a>1.e-12 and b@b>1.e-12 else np.eye(3)for a,b in zip(v,w)])
 ring=(r-org[:,None,:])@rotations.transpose(0,2,1)
 j=np.arange(len(v))[:,None];theta=(2*pi/r.shape[1])*np.arange(r.shape[1])[None,:]
 if trained:
  scale=(1.58,1.19,1.07,1.0,1.0)[n]
  if n==0:scale=1+(scale-1)*np.clip((org[:,2:3]-.08)/.48,0,1)
  scale=1+(scale-1)*ease((y-2)/9)
 else:
  # Smooth mature bark interrupted by slender flutes and a slight swollen shoulder at each fork.
  base=(1.13,1.05,1.06,1.099,1.18)[n]
  scale=base+(.049 if n<2 else .026)*np.sin(4*theta+phase+j*.49)+.019*np.sin(7*theta-j*.43+phase*.74)
  scale*=1+.078*np.exp(-((j-(6 if n==0 else 2.55))**2)/2.1) if n<3 else 1
  if n==0:scale=1+(scale-1)*np.clip((org[:,2:3]-.02)/.21,0,1)
  scale=1+(scale-1)*ease((y-2)/7)
 ring*=np.asarray(scale)[...,None]
 return target[:,None]+ring-ring.mean(1,keepdims=True)
def native_bend(p,base,n,age,phase):
 # Preserve the divided leader and lifted fan. Unequal branch shoulders impart a slight
 # weight to scaffold middles; finer stems recurve upwards at their last two buds.
 t=np.array([0,.036,.079,.165,.333,.50,.667,.8333,1.]) if n else np.linspace(0,1,len(p))
 h=p[:,2]
 if n==0:
  q=p.copy();w=np.clip((h-.14)/1.2,0,1)*ease((age-2)/7.)
  q[:,0]+=w*(.073*np.sin(h*2.04+.43)-.018*np.cos(h*5.1))
  q[:,1]+=w*(.051*np.sin(h*2.7+1))
  return q
 d=p-p[0];L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
 if L<1.e-6:return np.broadcast_to(base,p.shape).copy()
 f=ease((age-2)/7);v=d[-1,:2];v=v/max(1e-6,np.linalg.norm(v))
 # A slow lateral twist and nodal elbows; one arm reaches slightly further than its neighbour.
 a=(.018,.028,.038,.055,.069)[n]
 shift=(np.sin(pi*t)*(1+.27*np.sin(3*pi*t+phase))+np.sin(2.1*pi*t)*.33)*L*a*f
 d[:,:2]+=shift[:,None]*np.array([v[1]*cos(phase)+v[0]*.79,-v[0]*cos(phase)+v[1]*.79])
 d[:,2]-=L*f*(.019+.038*abs(cos(phase)))*np.sin(pi*t)**2
 d[:,2]+=L*f*(.023 if n<2 else .046)*np.sin(phase+.7)*t**2
 if n>=2:
  d[-2,:2]+=.016*L*f*v;d[-1,2]+=.023*L*f
 return base+d
def lock_clock(o):
 # The absolute positions are linearly coupled within each parent segment. Ease time
 # itself with the same cubic on every key, including a newborn arm's first interval.
 k=o.data.shape_keys
 if k is None:return
 for key in k.key_blocks:key.interpolation='KEY_LINEAR'
 if not k.animation_data:return
 for fc in k.animation_data.action.fcurves:
  if fc.data_path!='eval_time':continue
  for i,kp in enumerate(fc.keyframe_points):
   x,y=kp.co[:];kp.interpolation='BEZIER';kp.handle_left_type=kp.handle_right_type='FREE'
   slope=.81 if x>1 and x<231 else .0
   kp.handle_left=(x-10/3,y-slope*10/3);kp.handle_right=(x+10/3,y+slope*10/3)
  fc.update()
def repose(objects,trained=False):
 c={y:{}for y in range(2,26)}
 axes=sorted([o for o in objects.values() if o.get('V67 ID')],key=lambda o:o['branch order'])
 assert len(axes)==1016
 basis={}
 for o in axes:
  n=o['branch order'];name=o['V67 ID'];phase=(zlib.crc32(name.encode())%65537)*pi/32768
  # The last annual pose is the length reference for this individual arm.
  ref=arr(o.data.shape_keys.key_blocks[-1].data).reshape(-1,(28,16,11,8,6)[n],3).mean(1)
  for y,dat in aget(o):
   r=arr(dat).reshape(-1,(28,16,11,8,6)[n],3);p=r.mean(1)
   pair=c[y].get(o['support'])
   base=nearest(ref[:1],c[25][o["support"]][0],pair[1])[0]if pair is not None else p[0]
   q=profile_bend(p,base,n,y,phase,ref,name) if trained else native_bend(p,base,n,y,phase)
   new=guide(p,q,r,n,y,trained,phase)
   c[y][name]=(p,q)
   put(dat,new)
  put(o.data.vertices,new);o.data.update();lock_clock(o)
 # The local coordinate origin of each sprouting organ moves with its mesh’s actual
 # parent segment at every stored year. No world-space tree scaling.
 def transfer(o,names):
  groups=collections.defaultdict(list)
  for i,name in enumerate(names):groups[name.split(':')[0]].append(i)
  ref=arr(aget(o)[-1][1])
  for y,data in aget(o):
   xyz=arr(data);out=xyz.copy()
   for parent,idx in groups.items():
    while parent not in c[y]:parent=objects[parent]['support']
    out[idx]=nearest(ref[idx],c[25][parent][0],c[y][parent][1])
   put(data,out)
  put(o.data.vertices,out);o.data.update();lock_clock(o);return xyz,out
 leaf,cup,bud,tepal=[objects[k]for k in ('Leaf • living calendar','Flower • before leaves','Bud • winter casing','Falling tepals • spring')]
 old,leaves=transfer(leaf,meta['Leaf'])
 orig,new=transfer(cup,meta['Flower and bud']);_,buds=transfer(bud,meta['Flower and bud'])
 assert np.allclose(new,buds,atol=.0001)
 idx=attr(tepal,'source index').astype(int)
 oldt=arr(tepal.data.vertices);T=new[idx]+(oldt-orig[idx]);put(tepal.data.vertices,T)
 for o,pts,field in [(leaf,leaves,'drift'),(tepal,T,'petal drift')]:
  data=o.data.attributes[field].data;drift=arr(data,'vector');drift[:,2]=.016-pts[:,2]
  if trained:
   drift[:,:2]*=.34;drift[:,0]-=.078*pts[:,0]
  put(data,drift,'vector')
 return c
assert sha(bpy.data.filepath)==PREV
s['Previous native SHA256']=PREV;s['Git source']=ROOT;s.name='01 • Magnolia | Saucer'
g=np.random.default_rng(69317)
library=next(sc for sc in bpy.data.scenes if sc.name.startswith('03 '))
def color(m,colors):
 t=m.node_tree
 for nd in t.nodes:
  if nd.label in colors:
   for e,cl in zip(sorted(nd.color_ramp.elements,key=lambda e:e.position),colors[nd.label]):e.color=(*cl,1)
def pigment(m,socket):
 nt=m.node_tree
 for n in nt.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):nt.links.new(socket,n.inputs[0])
def node(t,typ,name,x,y):
 n=t.nodes.new(typ);n.name=n.label=name;n.location=(x,y);return n
def mix(t,a,b,val,name,x,y,mode='MULTIPLY'):
 n=node(t,'ShaderNodeMixRGB',name,x,y);n.blend_type=mode
 for v,inp in [(val,n.inputs[0]),(a,n.inputs[1]),(b,n.inputs[2])]:
  if isinstance(v,bpy.types.NodeSocket):t.links.new(v,inp)
  else:inp.default_value=v
 return n.outputs[0]
def mathop(t,a,b,mode,name,x,y):
 n=node(t,'ShaderNodeMath',name,x,y);n.operation=mode
 for v,inp in [(a,n.inputs[0]),(b,n.inputs[1])]:
  if isinstance(v,bpy.types.NodeSocket):t.links.new(v,inp)
  else:inp.default_value=v
 return n.outputs[0]
def vec(t,a,b,op,name,x,y):
 n=node(t,'ShaderNodeVectorMath',name,x,y);n.operation=op;t.links.new(a,n.inputs[0]);n.inputs[1].default_value=b;return n.outputs[0]
def grain(t,v,scale,detail,x,y,name):
 n=node(t,'ShaderNodeTexNoise',name,x,y);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;t.links.new(v,n.inputs[0]);return n.outputs['Fac']
def levels(t,socket,a,b,x,y,name):
 n=node(t,'ShaderNodeMapRange',name,x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
 t.links.new(socket,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;return n.outputs[0]
# The outermost three tepals are lower and spreading, inner three taller and held like
# porcelain spoons. Both surfaces of every inherited tepal use the same local frame.
def petals(a,i,close=False):
 b=a.copy();cone=b[:1134].reshape(9,2,9,7,3)
 t=np.linspace(0,1,9)[:,None];u=np.linspace(-1,1,7)[None,:]
 for j,w in enumerate(cone):
  ring=j//3;phase=2.19*j+1.11*i
  rho=w[0,6,3,:2]-w[0,0,3,:2];rho/=np.linalg.norm(rho)
  perp=np.array([-rho[1],rho[0]])
  for surf in w:
   root=surf[0,3].copy();d=surf-root
   scale=([1.36,1.22,.975][ring]+.06*cos(phase)) if not close else .99
   across=1.12+.095*np.sin(t*pi)+.023*np.sin(4*t+phase)*u
   radial=(d[:,:,:2]@rho)*scale
   radial+=(.0034*np.sin(5*t+phase)*u+.004*abs(u)**2*t)*t
   along=(d[:,:,:2]@perp)*across+.0037*t**2*sin(phase)
   d[:,:,:2]=radial[:,:,None]*rho+along[:,:,None]*perp
   # Faint midline keel and slight unevenness of the lip.
   d[:,:,2]*=([1.14,1.36,1.51][ring]+.08*sin(phase))if not close else 1.27
   d[:,:,2]+=t**2*(.0034*cos(phase)+.0042*np.cos(u*2.7)+.0021*np.sin(4*u+phase))+.0028*np.sin(t*pi)*(abs(u)**1.7)
   if not close:d[:,:,2]+=[-.011,.001,.009][ring]*t**3
   # The rim meets on a rounded, slightly asymmetric tip instead of a pointed spike.
   d[-1,:,2]=.5*d[-1,:,2]+.5*d[-1,3,2]
   d[-1,:,2]=d[-1,:,2]*.67+.33*d[-2,:,2]
   d[-1,:,:2]+=.121*(d[-2,:,:2]-d[-2,3,:2])
   surf[:]=root+d
 # Give the woody spur a real insertion through the receptacle and support even
 # after Catmull-Clark rounding. Its old cap ended short of both mating surfaces.
 stem=b[1134:1152].reshape(3,6,3)
 for r0 in stem:
  r0[:]=r0.mean(0)+(r0-r0.mean(0))*1.32
 stem[0,:,2]-=.007
 stem[2]+=np.array([-.002,.0067,.0125])
 b[1152:1160,2]-=.0046
 return b
for ob in library.objects:
 if ob.name.startswith('Cup '):
  i=int(ob.name.split()[1]);keys=ob.data.shape_keys.key_blocks
  a=petals(arr(keys[0].data),i);put(keys[0].data,a);put(ob.data.vertices,a);put(keys[1].data,petals(arr(keys[1].data),i,True))
  # Slightly relaxed after peak. Outer lips uncurl first and open to the sky.
  k=ob.shape_key_add(name='Spent • outer lips',from_mix=False);xyz=a.copy()
  for j,T in enumerate(xyz[:1134].reshape(9,2,9,7,3)):
   u=np.linspace(0,1,9)[None,:,None];T[:,:,:,2]-=(.024-.002*j)*u**2;T[:,:,:,:2]*=(1+.105*u[:,:,:,None]**2)
  put(k.data,xyz)
  for base in (0,365):
   for fr,val in [(475+i*.89,0.),(496+i*.84,1.),(541,1.),(583,0.)]:
    k.value=val;k.keyframe_insert('value',frame=fr+base)
  ob.data.update()
 if ob.name.startswith('Blade '):
  i=int(ob.name.split()[1])
  for j,k in enumerate(ob.data.shape_keys.key_blocks):
   a=arr(k.data);t=np.clip((a[:,0]-.0265)/.154,0,1)
   # All side veins and midribs follow the blade, including opening and dry poses.
   a[:,1]*=1.+.17*np.sin(pi*t)*np.clip(t*1.92,0,1)-.08*t
   a[:,2]+=.0018*np.sin(27*t+.46*i+13*a[:,1])*abs(a[:,1])/.045+.0054*t**2*sin(i*.82)-.009*t**6
   put(k.data,a)
   if j==0:put(ob.data.vertices,a)
  ob.data.update()
 if ob.name.startswith('Bud '):
  a=arr(ob.data.vertices);a[:,2]*=1.42;a[:,:2]*=1.33;put(ob.data.vertices,a);ob.data.update()
pet=next(o for o in library.objects if o.name.startswith('Tepal • '))
p=arr(next(o for o in library.objects if o.name.startswith('Cup 05')).data.vertices)[:126]
put(pet.data.vertices,p-p[:7].mean(0));pet.data.update()
for m in bpy.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 if not bs:continue
 if m.name.startswith('Blade '):
  shade=bs.inputs[0].links[0].from_socket
  # Lift suppressed leaves, and reveal softer, pale undersides as the leaf turns.
  geom=node(nt,'ShaderNodeNewGeometry','Side of lamina',-375,-805)
  a=mix(nt,shade,(1.11,1.21,1.47,1.),.88,'June • olive and malachite',-60,335)
  b=mix(nt,a,(1.49,1.34,1.8,1.),geom.outputs['Backfacing'],'Silvery abaxial wax',144,320)
  pigment(m,b);bs.inputs['Roughness'].default_value=.405
  bs.inputs['Coat Weight'].default_value=.13;bs.inputs['Coat Roughness'].default_value=.32
 if m.name.startswith('Tepal •'):
  ext='reverse'in m.name
  colors=[(.117,.002,.032),(.584,.051,.195),(.952,.343,.50),(1.,.782,.784)]if ext else[(.505,.092,.22),(.931,.654,.741),(.998,.864,.825),(1.,.963,.878)]
  color(m,{'Tepal blush':colors})
  bc=bs.inputs[0].links[0].from_socket
  uv=node(nt,'ShaderNodeTexCoord','Tepal • vein coordinates',-1110,-690).outputs['UV']
  scale=vec(nt,uv,(2.2,24.,1.),'MULTIPLY','Tapered striation',-897,-650)
  fiber=grain(nt,scale,2.4,3,-643,-697,'Silk threads')
  strength=levels(nt,fiber,.48,.77,-382,-687,'Capillary mask')
  ret=mix(nt,bc,(.76,.51,.68,1.),strength,'Veins under light',81,638)
  pigment(m,ret);bs.inputs['Roughness'].default_value=.432
 if m.name.startswith('Bark •'):
  older='silver'in m.name
  if older:color(m,{'Mottled bark • sun and shade':[(.069,.054,.048),(.165,.139,.112),(.255,.219,.182),(.322,.303,.249)]})
  else:color(m,{'Mottled bark • sun and shade':[(.044,.022,.017),(.123,.063,.041),(.243,.156,.086)]})
  # Short horizontal pores and charcoal-rimmed silver speckles, not deep oak furrows.
  G=node(nt,'ShaderNodeTexCoord','Bark position',-1130,-782).outputs['Object']
  V0=vec(nt,G,(.74,.74,4.55),'MULTIPLY','Transverse direction',-917,-810)
  spots=grain(nt,V0,31.4 if older else 73.,1.6,-664,-749,'Lenticels')
  lo=levels(nt,spots,.638,.687,-351,-715,'Weathered edge')
  hi=levels(nt,spots,.668,.738,-90,-736,'Pale pore')
  col=bs.inputs[0].links[0].from_socket
  shade=mix(nt,col,(.49,.414,.38,1),lo,'Lenticel rim',37,649)
  new=mix(nt,shade,(.46,.392,.292,1.),hi,'Cork lenticels',271,681,'MIX');pigment(m,new)
  relief=node(nt,'ShaderNodeBump','Bark fibre relief',172,-536);relief.inputs['Strength'].default_value=.35;relief.inputs['Distance'].default_value=.00083
  nt.links.new(hi,relief.inputs['Height']);nt.links.new(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal']);nt.links.new(relief.outputs[0],bs.inputs['Normal'])
  bs.inputs['Roughness'].default_value=.716
 if m.name.startswith('Bud •'):
  bs.inputs['Sheen Weight'].default_value=.67;bs.inputs['Sheen Roughness'].default_value=.748
# Retain every station, but give the outward terminals larger cups than crowded lateral sites.
f=s.objects['Flower • before leaves'];q=attr(f,'size');xyz=arr(f.data.vertices)
val=np.clip(np.linalg.norm(xyz[:,:2],axis=1)/2.32,0,1)
setattr_(f,'size',q*(.934+.133*val+g.uniform(-.075,.076,len(val))))
leaf=s.objects['Leaf • living calendar'];a=leaf.data.attributes['axis'].data;ori=arr(a,'vector')
ori[:,1]+=g.uniform(-.175,.135,len(ori));put(a,ori,'vector')
# A few golden, drifting blades remain in the air; the newly released cups re-use the
# native organ clocks and their original parent IDs.
for o in [f,leaf]:
 nt=o.modifiers[0].node_group
 if o==leaf:
  nt.nodes['Unfurl'].inputs[2].default_value=30.
  nt.nodes['Detach'].inputs[2].default_value=15.
  nt.nodes['Wind clears the ground'].inputs[1].default_value=16.
  nt.nodes['Wind clears the ground'].inputs[2].default_value=32.
 if o==f:nt.nodes['Spring opening'].inputs[2].default_value=11.
log('Preserved organ library and sculpted nine-tepal cups',len(library.objects))
c=repose({o.name:o for o in s.objects})
log('Re-posed branches and reseated organ stations',len(c[25]))
bpy.ops.wm.save_as_mainfile(filepath=str(D/'study.blend'),compress=True)
