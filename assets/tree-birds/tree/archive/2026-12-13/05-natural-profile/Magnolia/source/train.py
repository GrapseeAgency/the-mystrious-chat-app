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
# The studio keeps the natural 263 degree bearing. The profile is an alternate,
# light-trained horticultural study of the SAME axes, not a flattened or scaled render.
CS,SS=cos(math.radians(16)),sin(math.radians(16))
def panel(a):
 b=a.copy();b[...,2]=CS*a[...,2]-SS*a[...,1];return b
def local(a):
 b=a.copy();b[...,2]=(a[...,2]+SS*a[...,1])/CS;return b
route={
 '0':(3.36,8.83,-.021,.47,.97),'1':(-.69,9.02,.13,-.40,.32), '2':(3.66,9.28,.065,-.58,1.13),
 '3':(2.17,9.66,.104,.36,.47),'4':(.25,9.61,-.03,-.13,.31),'5':(3.36,9.76,.17,-.31,.66),
 'lateBasal':(-.77,8.16,-.085,.28,.12),'lateSkirtLeft':(1.47,7.90,-.18,.27,.24)}
def profile_bend(p,base,n,age,phase,ref,name):
 z=p[:,2];f=ease((age-2)/8.5)
 if n==0:
  q=panel(p);z0=[-.1,.08,.55,1.55,2.39,3.13,3.79,4.58,5.35,6.14,7.3]
  q[:,2]+=f*(np.interp(z,z0,[-.1,.08,1.79,5.39,6.82,7.64,8.14,8.70,9.16,9.52,9.9])-q[:,2])
  q[:,0]+=f*np.interp(z,z0,[0,0,-.108,.101,-.188,.067,.244,.39,.57,.88,1.18])
  return local(q)
 family=name.split('-')[1];x,H,arc,curv,reach=route.get(family,(.00,9.5,-.04,.04,.43))
 diff=p-p[0];d=np.linalg.norm(np.diff(p,axis=0),axis=1)
 if d.sum()<1e-6:return np.broadcast_to(base,p.shape).copy()
 t=np.r_[0,d.cumsum()/d.sum()];A=panel(base);out=panel(diff);k=tidy(d.sum()/max(.001,np.linalg.norm(np.diff(ref,axis=0),axis=1).sum()))
 if n==1:
  # Long leading shoots extend beyond the crown before recurving. The lowest
  # pair leave breathing room at the level of the name, avatar and navigation.
  target=np.array([x,ref[-1,1],H]);toward=target-A
  w=np.sin(pi*t);u=np.sin(2*pi*t)
  out[:,0]=(1-f)*out[:,0]+f*k*(toward[0]*t+arc*w-.094*u+.035*np.sin(4*pi*t))
  out[:,1]+=k*curv*w*.51
  out[:,2]=(1-f)*out[:,2]+f*k*(toward[2]*t+w*(.16+arc)+u*(.087+.03*sin(phase)))
 else:
  # The 3D azimuth and depth of each lateral inform its reach into open sky.
  dZ=out[:,2].copy();dX=out[:,0].copy()
  out[:,0]+=f*((.88-1.)*dX+(.32*reach+.084*sin(phase))*dZ+.088*out[:,1])
  out[:,2]+=f*(-.59*dZ+cos(phase)*.097*dZ+.040*dX)
  xx=A[0]+out[:,0]
  h=A[2]+out[:,2]
  if n==2:
   out[:,2]+=f*np.clip((h-8.85)/1.1,0,1)*(.18*np.sin(3.05*xx+1.33)-.084*np.sin(5.14*xx+.3)+.115*sin(phase))*t
  v=np.maximum(h-10.25,0.)
  out[:,2]-=f*t*(v-.387*np.tanh(v/.387))
 return local(out+A)
assert s['Previous native SHA256']==PREV
p=bpy.data.scenes.new('04 • Anuxeve | Light-trained form')
p.world=s.world;p.render.engine='CYCLES';p.cycles.samples=32;p.cycles.use_denoising=True
p.render.resolution_x=752;p.render.resolution_y=1482;p.render.resolution_percentage=100
p.render.image_settings.file_format='PNG';p.render.image_settings.color_mode='RGBA';p.render.film_transparent=True
p.cycles.max_bounces=3;p.cycles.diffuse_bounces=2;p.render.filepath='//renders/Anuxeve-'
p.view_settings.view_transform='AgX';p.view_settings.look='AgX - Medium High Contrast';p.view_settings.exposure=-.145
p.frame_start=1;p.frame_end=961;p.render.fps=s.render.fps
def coll(name):
 co=bpy.data.collections.new(name);p.collection.children.link(co);return co
fore=coll('04   /   Trained structure');org=coll('04   /   Trained stations');light=coll('04   /   Profile studio')
olds={o.name:o for o in s.objects if o.get('V67 ID')or o.name.startswith(('Root flare','Leaf • living','Flower • before','Bud • winter','Falling tepals •','Magnolia • specimen','Pruning •'))}
new={}
for key,o in olds.items():
 a=o.copy()
 if o.data:a.data=o.data.copy()
 a.name='P / '+key
 (org if key.startswith(('Leaf','Flower','Bud','Falling')) else fore).objects.link(a)
 new[key]=a
for key,o in olds.items():
 if o.parent:new[key].parent=new[o.parent.name]
for o in s.objects:
 if o.type=='LIGHT':light.objects.link(o)
# The dimensions are those of the inner phone rectangle measured on the supplied layout.
def cam(w,h):
 data=bpy.data.cameras.new(f'Mirror {w} × {h}');o=bpy.data.objects.new(f'Mirror • {w} × {h}',data)
 light.objects.link(o);data.type='ORTHO';data.ortho_scale=6.24*h/w;data.sensor_fit='VERTICAL'
 o.location=V((-.366*6.24,0,0))+V((0,SS,CS))*(data.ortho_scale*.5-1.023)+V((0,-CS,SS))*25
 o.rotation_euler=V((0,CS,-SS)).to_track_quat('-Z','Y').to_euler()
 return o
p.camera=cam(752,1482)
tree=new['Magnolia • specimen origin'];tree.location.z=-.044
q=repose(new,True)
log('Profile posed',len(q[25]))
if len(args)>1:
 path=Path(args[1]).resolve();assert sha(path)==BANK
 with bpy.data.libraries.load(str(path),link=False)as(data_from,data_to):
  data_to.collections=[name for name in data_from.collections if name.startswith('VERGE  /  Root-collar origin')]
 assert len(data_to.collections)==1
 p.collection.children.link(data_to.collections[0]);p['Verge SHA256']=BANK
p['Source']='Anuxeve 752 × 1482 reference crop; collar at 86.6% from left.'
for frame,title in [(1,'Sprout'),(71,'Juvenile'),(231,'Maturity'),(399,'Rest'),(488,'Spring peak'),(512,'Tepal rain'),(596,'Leaf'),(704,'Fall'),(764,'Bare'),(961,'Return')]:p.timeline_markers.new(title,frame=frame)
p.frame_set(488);s.frame_set(492)
bpy.context.window.scene=s
# B-spline limit surface of the existing 28-sided control cage. The old
# pruning scars wrap around the cambium and grow with the trunk.
def healed(trunk,col):
 def weights(k):
  i=np.floor(k).astype(int);f=k-i
  return (i[:,None]+np.arange(-1,3)[None,:],np.stack([(1-f)**3,3*f**3-6*f*f+4,-3*f**3+3*f*f+3*f+1,f**3],1)/6)
 def mat(name,c):
  if name in bpy.data.materials:return bpy.data.materials[name]
  ma=bpy.data.materials['Bark • silver umber'].copy();ma.name=name;nt=ma.node_tree
  bs=nt.nodes['Principled BSDF'];inp=bs.inputs['Base Color'];old=inp.links[0].from_socket
  m=nt.nodes.new('ShaderNodeMixRGB');m.label='Old wound • translucent resin';m.blend_type='MULTIPLY';m.location=(85,955)
  m.inputs[0].default_value=.94;m.inputs[2].default_value=(*c,1.);nt.links.new(old,m.inputs[1]);nt.links.new(m.outputs[0],inp)
  bs.inputs['Roughness'].default_value=.82;return ma
 bark=bpy.data.materials['Bark • silver umber'];old=mat('Wound • old heartwood',(.714,.597,.553));lip=mat('Wound • receding seam',(.463,.363,.342));new=mat('Wound • callus',(1.135,1.031,.844))
 last=arr(trunk.data.shape_keys.key_blocks[-1].data).reshape(-1,28,3)
 L=[];idx=[];faces=[];N=36
 for offset,(height,theta,scale,width) in enumerate([(4.67,.45,.92,.35),(5.11,-.74,.46,.33),(4.09,.26,.33,.64)]):
  ref=last[round(height)];ang=int(np.argmax((ref-ref.mean(0))@np.array([sin(theta),cos(theta),0])))
  phase=np.arange(N)/N*2*pi;start=len(L)*N
  for j,(rad,delta,slot)in enumerate([(.063,.02,1),(.38,.026,1),(.444,.038,1),(.514,.057,2),(.614,.098,3),(.79,.087,0),(.884,.078,0),(1,.012,0),(1.12,-.105,0)]):
   u=rad*(1+.067*np.cos(2*phase+.79*offset)+.045*np.sin(3*phase+.5)+.026*np.sin(5*phase))
   x=width*(np.cos(phase)*u+.096*u*np.sin(phase)+.075*np.cos(2*phase+.3*offset)*u)*scale
   z=(.73*np.sin(phase)*u+.038*np.cos(2*phase+offset))*scale
   L.append((height,ang,x,z,delta*scale*np.ones(N)))
   if not j:faces.append(tuple(range(start,start+N)));idx.append(1)
   if j:
    a=start+j*N
    for h in range(N):k=(h+1)%N;faces.append((a-N+h,a+h,a+k,a-N+k));idx.append(slot)
 def evaluate(y,dat):
  r=arr(dat).reshape(-1,28,3);axis=r.mean(1);radii=np.linalg.norm(r-axis[:,None,:],axis=2).mean(1)
  grow=ease((y-5.)/8.)
  ang=np.concatenate([a+x*28/(2*pi)*grow for h,a,x,z,d in L])
  along=np.concatenate([h+z*grow*radii[round(h)]/max(.001,np.linalg.norm(axis[round(h)]-axis[round(h)-1]))for h,a,x,z,d in L])
  i,iw=weights(along);k,kw=weights(ang)
  a=np.einsum('ijkc,ij,ik->ic',r[i[:,:,None],k[:,None,:]%28],iw,kw)
  center=np.einsum('ijc,ij->ic',axis[i],iw)
  return a+(a-center)*(np.concatenate([d for h,ang,x,z,d in L])[:,None]*grow-(1.-grow)*.12)
 mesh=bpy.data.meshes.new('Healed wood • three lenticular calluses');mesh.from_pydata(evaluate(25,aget(trunk)[-1][1]).tolist(),[],faces);mesh.update()
 for m in (bark,old,lip,new):mesh.materials.append(m)
 for f,i in zip(mesh.polygons,idx):f.material_index=i;f.use_smooth=True
 o=bpy.data.objects.new('Healed • '+trunk.name,mesh);col.objects.link(o);o.parent=trunk
 for y,dat in aget(trunk):
  k=o.shape_key_add(name=f'Year {y:02}',from_mix=False);o.data.shape_keys.use_relative=False
  put(k.data,evaluate(y,dat));q=o.data.shape_keys;q.eval_time=k.frame;q.keyframe_insert('eval_time',frame=1+(y-2)*10)
 lock_clock(o)
healed(s.objects['trunk'],s.objects['trunk'].users_collection[0])
healed(new['trunk'],fore)
for m in bpy.data.materials:
 if m.name.startswith(('Bark •','Wound •')) and m.use_nodes and m.node_tree.nodes.get('Cork lenticels'):
  m.node_tree.nodes['Cork lenticels'].inputs[2].default_value=(.294,.252,.212,1)
# Keep separate macro cameras for the living branch and the summer blade.
def camera(name,target,direction,span,persp=False):
 base=s.camera;ob=base.copy();ob.data=base.data.copy();ob.name=name
 base.users_collection[0].objects.link(ob)
 for k in list(ob.keys()):del ob[k]
 d=V(direction).normalized();dist=1.42 if persp else 14.
 ob.location=V(target)+d*dist;ob.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 ob.data.sensor_fit='AUTO';ob.data.ortho_scale=span
 if persp:
  ob.data.type='PERSP';ob.data.lens=ob.data.sensor_width*dist/span;ob.data.dof.use_dof=True;ob.data.dof.focus_distance=dist;ob.data.dof.aperture_fstop=8.;ob.data.dof.aperture_blades=9
 return ob
camera('Cambium • mature scar',(-.09,-.075,1.215),(.035,-1,.043),.73)
camera('Collar • low scaffold',(-.007,-.018,2.41),(-.09,-1,.09),1.88)
leafpos=arr(s.objects['Leaf • living calendar'].data.vertices)*np.array([-1,-1,1])
d=np.array([-.11,-.82,.56]);idx=int(np.argmax(leafpos@d-.16*np.abs(leafpos[:,0])))
camera('Obovate • high summer',leafpos[idx],d,.464,True)
cup=next(o for o in s.objects if o.name.startswith('Cup •'))
cup.data.dof.aperture_fstop=10.;cup.data.lens=96.
for blade in next(x for x in bpy.data.scenes if x.name.startswith("03 ")).objects:
 if blade.name.startswith("Blade "):
  sub=blade.modifiers.new("Soft wax margin","SUBSURF");sub.levels=0;sub.render_levels=1
  shader=blade.data.materials[0].node_tree.nodes["Principled BSDF"];shader.inputs["Roughness"].default_value=.447;shader.inputs["Coat Weight"].default_value=.065
s['Edition']='Saucer / V67 • 03';s['Profile form']='04 • Anuxeve | Light-trained form'
notes=bpy.data.texts.get('00  READ ME') or bpy.data.texts.new('00  READ ME')
notes.clear();notes.write("""Magnolia × soulangeana  |  Saucer study
Open scene 01 for the original divided fan. Camera view, F12 for Cycles colour.
Jump to 1 / 31 / 111 / 231 for age, or 399 / 471 / 485 / 512 / 551 / 596 / 704 / 764 / 857 / 961 for seasons.
Scene 02 is the inherited spring checkpoint. Scene 03 edits every shared organ template.
Scene 04 is an alternate light-trained pose for the profile. Its spring crown deliberately enters from the right.
The cropping and the more extended leader belong to this context pose only. Cameras never scale the tree unequally.
The new timing spline is shared in form by every annual cage and station carrier. Keep their clocks aligned.
For branch edits, preserve the matching point carriers (Station index • JSON). The Blender model has no auto-run scripts.
""")
s.frame_set(492);p.frame_set(485);bpy.context.window.scene=s
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Magnolia-Saucer.blend'),compress=True)
