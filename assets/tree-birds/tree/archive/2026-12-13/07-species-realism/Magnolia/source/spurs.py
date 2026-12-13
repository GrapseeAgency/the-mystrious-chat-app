from pathlib import Path
import sys,bpy,json,math,hashlib,zlib,collections,time
import numpy as np
from math import pi,cos,sin
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
D=Path(args[0]).resolve();D.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert s.name.startswith('01')
ROOT='0bdd2085697cd06e14362d120a20db9c0e9fc4ce'
PREV='a40471a6f9c77060ebdbb309f8ce0b28981d81c4f4ee2162ce9adfa77e67cffc'
BANK='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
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
assert s['Previous native SHA256']==PREV and s['Git source']==ROOT
p=next(x for x in bpy.data.scenes if x.name.startswith('04'));lib=next(x for x in bpy.data.scenes if x.name.startswith('03'))
def targets(scene):
 prefix='' if scene is s else 'P / '
 return {o.name[len(prefix):]:o for o in scene.objects if o.name.startswith(prefix)}
def bind(t,socket,a):
 if isinstance(a,bpy.types.NodeSocket):t.links.new(a,socket)
 else:socket.default_value=a
def nd(t,typ,name,x=0,y=0,ins=[]):
 n=t.nodes.new(typ);n.name=n.label=name;n.location=(x,y)
 for key,data in ins:bind(t,n.inputs[key],data)
 return n
def blend(t,v,a,b,name,x,y,kind='MIX'):
 n=nd(t,'ShaderNodeMixRGB',name,x,y,[(0,v),(1,a),(2,b)]);n.blend_type=kind;return n.outputs[0]
def calc(t,k,a,b,name,x,y):
 n=nd(t,'ShaderNodeMath',name,x,y,[(0,a),(1,b)]);n.operation=k;return n.outputs[0]
def vec(t,k,a,b,name,x,y):
 n=nd(t,'ShaderNodeVectorMath',name,x,y,[(0,a),(1,b)]);n.operation=k;return n.outputs[0]
def remap(t,v,a,b,c,d,name,x,y):
 n=nd(t,'ShaderNodeMapRange',name,x,y,[(0,v),(1,a),(2,b),(3,c),(4,d)]);n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def noise(t,pos,k,detail,name,x,y):
 return nd(t,'ShaderNodeTexNoise',name,x,y,[('Vector',pos),('Scale',k),('Detail',detail)]).outputs['Fac']
def pigment(t,color):
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n.inputs[0],color)
def tex(file):
 if file in bpy.data.images:return bpy.data.images[file]
 im=bpy.data.images.load(str((Path(args[1])/file).resolve()));im.pack()
 im.filepath='//maps/'+file
 if '_disp_' in file:im.colorspace_settings.name='Non-Color'
 return im
def image(t,file,xyz,name,x,y,box=True):
 n=nd(t,'ShaderNodeTexImage',name,x,y,[('Vector',xyz)]);n.image=tex(file)
 if box:n.projection='BOX';n.projection_blend=.31
 return n.outputs['Color']
def relief(t,pos,strength,distance,x,y,n=None):
 b=nd(t,'ShaderNodeBump','Near-surface relief',x,y,[('Height',pos),('Strength',strength),('Distance',distance)])
 if n is not None:bind(t,b.inputs['Normal'],n)
 return b.outputs[0]
g=np.random.default_rng(934566)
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
# Alternating spur growth on the retained living axes. Every new polyline carries
# its own cambium, bud date, off-centre lean and inherited annual attachment.
def curve_skin(ob,material):
 nt=bpy.data.node_groups.new(ob.name+' • living sections','GeometryNodeTree')
 nt.interface.new_socket(name='Annual axes',in_out='INPUT',socket_type='NodeSocketGeometry')
 nt.interface.new_socket(name='Roundwood',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 start=nd(nt,'NodeGroupInput','Growth stations',-1230,513)
 def attribute(key,x,y):
  n=nd(nt,'GeometryNodeInputNamedAttribute',key,x,y);n.data_type='FLOAT';n.inputs['Name'].default_value=key;return n.outputs['Attribute']
 now=nd(nt,'GeometryNodeInputSceneTime','Clock',-1390,-180).outputs['Frame']
 growth=calc(nt,'SUBTRACT',now,attribute('first frame',-1390,-434),'Established time',-1166,-140)
 live=remap(nt,growth,0.,37.,.14,1.,'Thicken the shoot',-927,-119)
 sz=calc(nt,'MULTIPLY',live,attribute('wood radius',-939,-389),'Growing section',-686,-80)
 mask=calc(nt,'GREATER_THAN',growth,.16,'After emergence',-941,197)
 curve=nd(nt,'GeometryNodeMeshToCurve','Individual shoots',-651,461,[(0,start.outputs[0]),('Selection',mask)])
 shape=nd(nt,'GeometryNodeSetCurveRadius','Taper',-394,465,[(0,curve.outputs[0]),('Radius',sz)])
 ring=nd(nt,'GeometryNodeCurvePrimitiveCircle','Round twig',-416,90,[('Resolution',6),('Radius',1.)])
 surf=nd(nt,'GeometryNodeCurveToMesh','Cambium',-129,467,[(0,shape.outputs[0]),(1,ring.outputs[0]),('Fill Caps',True)])
 sm=nd(nt,'GeometryNodeSetShadeSmooth','Silk surface',149,461,[(0,surf.outputs[0])])
 ink=nd(nt,'GeometryNodeSetMaterial','Bud wood',396,461,[(0,sm.outputs[0]),('Material',material)])
 nd(nt,'NodeGroupOutput','Young wood',648,457,[(0,ink.outputs[0])])
 ob.modifiers.new('Age and habit','NODES').node_group=nt
def new_mesh(name,base,frames,edges=(),data=None):
 me=bpy.data.meshes.new(name+' • stations');me.from_pydata(frames[-1].tolist(),edges,[]);me.update()
 ob=bpy.data.objects.new(name,me);base.users_collection[0].objects.link(ob);ob.parent=base.parent
 if data:
  for key,v in data.items():
   vect=np.ndim(v)==2
   a=me.attributes.new(key,'FLOAT_VECTOR' if vect else 'FLOAT','POINT')
   a.data.foreach_set('vector' if vect else 'value',np.asarray(v,dtype='f').ravel())
 if len(frames)>1:
  for i,P in enumerate(frames):
   k=ob.shape_key_add(name=f'Year {i+2:02}',from_mix=False);ob.data.shape_keys.use_relative=False
   put(k.data,P);q=ob.data.shape_keys;q.eval_time=k.frame;q.keyframe_insert('eval_time',frame=1+i*10)
  lock_clock(ob)
 return ob
def attach(axes,t):
 i=min(axes.shape[1]-2,max(0,int(t)));d=t-i
 return axes[:,i]*(1-d)+axes[:,i+1]*d
def unit(q):
 return q/max(1.e-9,np.linalg.norm(q))
def system(scene):
 trained=scene==p;prefix='Profile / 'if trained else 'Field / ';o=targets(scene);trees={};years={};orders={}
 rg=np.random.default_rng(206725+int(trained));r=rg.uniform
 for name,ob in o.items():
  if not ob.get('V67 ID'):continue
  n=ob['branch order'];orders[name]=n;yyyy=aget(ob);years[name]=int(ob['first sampled age'])
  poses=np.array([arr(dat).reshape(-1,(28,16,11,8,6)[n],3).mean(1)for age,dat in yyyy])
  if len(poses)<24:poses=np.concatenate([np.repeat(poses[:1],24-len(poses),axis=0),poses])
  trees[name]=poses
 records=[];branch=[];edges=[];rr=[];first=[];count=0
 roses=[];blades=[];spray_owners=[]
 def grow(parent,k,v,base_radius,birth,grade):
  nonlocal count
  root=attach(trees[parent],k);L=np.linalg.norm(v);n=(11,8,7,5)[grade]
  t=np.linspace(0,1,n);tcol=t[:,None];left=unit(np.cross(v,[0.,0.,1.]))
  if np.linalg.norm(left)<.1:left=np.array([1.,0.,0.])
  E=r(-1.,1.,(n,3));phase=r(0.,6.28)
  A=tcol*v+L*((.049*E+.165*left*cos(phase))*np.sin(pi*tcol)+.055*left*np.sin(tcol*2*pi))
  A[:,2]-=L*np.sin(pi*t)*r(.051,.186)
  if grade>0:A[:,2]+=L*t**4*r(.032,.2)
  frac=np.arange(2,26)-birth+1
  dur=min(26-birth,[6.,4.,2.8,1.7][grade]);power=np.clip(frac/dur,0.,1.)**.796
  P=root[:,None,:]+A[None,:,:]*power[:,None,None]
  if trained:
   mature=P[-1];Z=mature[:,2]*.961262-mature[:,1]*.275637;X=mature[:,0]
   # Preserve open reading space. The already approved phone camera stays untouched.
   if np.any((X>3.38)&(Z<8.86)) or np.any((X>1.76)&(Z<7.99)) or np.any((X>.45)&(Z<6.98)) or np.any((X<.5)&(Z>10.56)):return None
  ID='spur%05d'%len(records);records.append((ID,parent,float(k),int(birth),n,count))
  trees[ID]=P;years[ID]=birth;branch.append(P);edges.extend([[j,j+1]for j in range(count,count+n-1)]);count+=n
  rr.extend(base_radius*(1-.74*t**.8)*(1.+.19*np.exp(-t*11)+.078*np.sin(10*t+phase)))
  first.extend([1+10*(birth-3)]*n)
  return ID
 # Scaffolds emerge from particular older limbs where the crown previously had
 # long unbroken poles. Each gets asymmetrical upper and lower side branches.
 boughs=[
 ('lateBasal',4.87,(-4.43,-1.1,3.15)),('lateBasal',5.76,(-3.17,1.44,3.89)),('lateBasal',6.49,(-4.32,-.17,5.01)),
 ('lateSkirtLeft',4.31,(2.42,2.07,3.65)),('lateSkirtLeft',5.71,(4.17,.1,3.46)),('lateSkirtLeft',6.61,(3.45,1.5,4.65)),
 ('0',5.07,(3.64,-.2,5.87)),('0',6.29,(2.78,1.65,6.63)),('1',4.42,(-2.76,2.05,4.54)),('1',6.43,(-3.7,-.97,5.96)),
 ('2',4.1,(-.26,-2.4,6.58)),('2',5.62,(1.61,-3.42,5.54)),('3',5.77,(.0,3.1,6.27)),('4',3.55,(-1.87,-1.58,6.84)),('4',4.9,(-2.5,.58,7.22)),
 ('5',4.66,(2.57,-1.36,7.05)),('5',5.68,(.65,-.77,7.94)),
 ('1',4.92,(-1.44,2.55,5.91)),('1',6.06,(-2.97,2.1,5.67)),('4',5.42,(-3.12,-1.71,6.84)),
 ('2',4.47,(-1.4,-2.19,4.33)),('lateBasal',4.58,(-2.77,-1.33,2.31)),('lateSkirtLeft',4.07,(2.84,-.46,2.58)),
 ('lateSkirtLeft',5.66,(3.4,2.57,3.92)),('5',6.4,(.05,.76,8.15)),('3',4.19,(.18,2.64,4.46)),
 ('4',4.62,(-.26,2.2,6.47)),('0',6.8,(3.28,.36,6.13)),('1',7.01,(-3.91,.52,5.9))] if not trained else [
 ('lateSkirtLeft',4.76,(.93,.31,7.58)),('0',4.76,(3.14,1.03,8.59)),('0',5.92,(4.19,-.14,9.22)),('0',6.25,(3.22,-.39,9.11)),
 ('2',4.88,(3.71,.76,9.89)),('2',5.7,(3.24,-.61,9.42)),('3',4.19,(1.91,1.2,9.83)),('4',4.25,(.64,-.71,10.01)),('5',4.37,(3.37,1.11,10.36)),
 ('lateSkirtLeft',5.31,(1.39,1.8,7.88)),('0',4.17,(1.62,1.32,7.91)),('1',4.46,(.36,1.84,8.21))]
 sides=[]
 for tag,k,goal in boughs:
  name='trunk-'+tag;root=attach(trees[name],k)[-1];vec0=np.array(goal)-root
  birth=years[name]+int(r(1.,4.));b=grow(name,k,vec0,r(.029,.060),birth,0)
  if b is None:continue
  sides.append(b)
  for j in range(7):
   a=math.atan2(vec0[1],vec0[0])+(-1)**j*r(.37,1.66)
   ext=r(.52,1.49)*(.54 if trained else 1.)
   v=ext*np.array([cos(a),sin(a),r(-.34,1.20)])
   ch=grow(b,3.72+j*.90+r(-.35,.29),v,r(.013,.024),min(23,birth+int(r(1.,4.))),1)
   if ch:sides.append(ch)
 woodlist=list(sides)
 for b in sides:
  for j in range(7):
   k=(trees[b].shape[1]-1)*r(.34,1.)
   a=j*2.39996+r(-.62,.6);v=r(.21,.72)*np.array([cos(a),sin(a),r(-.41,1.25)])*(.63 if trained else 1.)
   ch=grow(b,k,v,r(.0061,.011),min(24,years[b]+int(r(1,4.))),2)
   if ch:woodlist.append(ch)
 twigs=[name for name in orders if orders[name]>=3]+woodlist
 for name in twigs:
  path=trees[name][-1];P=unit(path[-1]-path[-min(4,len(path))]);n=path.shape[0]
  nshoots=int(r(1.4,4.82)) if not trained else int(r(1.15,3.08))
  # Some branch ends retain an open window to the sky. Others carry a fan of
  # alternating short shoots of unequal vigour, not a ring of identical buds.
  if rg.random() < (.085 if name in woodlist else .16):continue
  base_angle=math.atan2(P[1],P[0])+r(-.6,.6)
  for j in range(nshoots):
   tslot=(n-1)*min(.998,(.41+.57*(j+r(.1,.9))/nshoots))
   yaw=base_angle+j*2.39996+r(-.62,.62)
   v=np.array([cos(yaw),sin(yaw),r(-.39,1.45)])*.77+P*.49
   v=unit(v)*r(.147,.435)*(.70 if trained else 1.)
   yy=min(25,years[name]+int(r(1.,3.)));ch=grow(name,tslot,v,r(.00345,.00613),yy,3)
   if ch is None:continue
   vec_last=unit(trees[ch][-1,-1]-trees[ch][-1,-2])
   if rg.random()<.851:
    tip=trees[ch][-1,-1];roses.append((tip,vec_last,rg.random(),yaw))
   for l in range(int(r(2.15,5.85))):
    a=yaw+l*2.39996+r(-.38,.42);u=r(1.37,4)
    blades.append((attach(trees[ch],u),yy,a,vec_last))
 log('Shoot count and flowering / leaf stations',prefix,len(records),len(roses),len(blades))
 F=o['Flower • before leaves'];B=o['Bud • winter casing'];L=o['Leaf • living calendar']
 twig=new_mesh(prefix+'Spur wood',L,np.concatenate(branch,axis=1),edges,{'wood radius':rr,'first frame':first})
 curve_skin(twig,bpy.data.materials['Bark • cinnamon shoot'])
 bpy.data.texts.new(prefix+'Spur index').write(json.dumps(records,separators=(',',':')))
 # Shared existing node trees give these new shoots the same seasonal clock.
 def carrier(name,base,poses,data):
  ob=new_mesh(prefix+name,base,poses,data=data);ob.modifiers.new('Same calendar','NODES').node_group=base.modifiers[0].node_group
  return ob
 xyz=np.array([r0[0]for r0 in roses]);v=np.array([r0[1]for r0 in roses]);n=len(xyz)
 t=r(49.,72.,n);form=np.round((t-49)*.60);ax=np.column_stack([-v[:,1]*.6+r(-.31,.31,n),v[:,0]*.6+r(-.26,.26,n),r(0.,6.283,n)])
 size=r(.53,1.02,n) if trained else r(.686,1.122,n);end=t+r(27.,38.,n)
 carrier('Side flowers',F,[xyz],dict(axis=ax,form=form,size=size,start=t,end=end,**{'wind phase':r(-1.46,1.46,n)}))
 carrier('Spur casings',B,[xyz],dict(axis=ax,form=rg.integers(0,6,n),size=size*1.18,start=t,end=end))
 poses=np.transpose(np.array([b[0]for b in blades]),(1,0,2));yaw=np.array([b[2]for b in blades]);n=len(yaw)
 birth=np.array([b[1]for b in blades])-r(.54,.91,n)
 a=np.column_stack([r(-.69,.69,n),r(-.78,.52,n),yaw]);forms=rg.integers(0,16,n);d=np.column_stack([r(-.30,.34,n),r(-.35,.48,n),.014-poses[-1,:,2]])
 carrier('Soft terminal leaves',L,poses,dict(axis=a,form=forms,born=birth,retire=np.full(n,40.),start=r(110.,133.,n),end=283+2.25*forms+r(-5.89,6.33,n),size=r(.47,.83,n),airborne=(rg.random(n)<.042),drift=d,spin=np.column_stack([r(-5.78,5.75,n),-a[:,1],r(-4.,4.,n)]),**{'wind phase':r(-1.46,1.46,n)}))
for view in [s,p]:system(view)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'spurs.blend'),compress=True)
