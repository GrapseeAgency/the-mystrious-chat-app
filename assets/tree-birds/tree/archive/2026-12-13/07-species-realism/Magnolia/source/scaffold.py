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
assert sha(bpy.data.filepath)==PREV
s['Git source']=ROOT;s['Previous native SHA256']=PREV
s.name='01 • Magnolia | Orchard'
p=next(o for o in bpy.data.scenes if o.name.startswith('04'))
lib=next(o for o in bpy.data.scenes if o.name.startswith('03'))
g=np.random.default_rng(233511)
def targets(scene):
 prefix='' if scene is s else 'P / '
 return {o.name[len(prefix):]:o for o in scene.objects if o.name.startswith(prefix)}
# Whole specimen: preserve the primary forks, but give each of the old leaders
# a different run towards open sky, a low elbow, a loaded pause and a return.
# Coordinates are displacement along the major arm, not screen-space scaling.
framework={
 '0':([0,.08,.13,.32,.63,.89,.98,1.39,1.63],[0,.09,.22,.45,.78,1.34,1.69,2.19,2.67],.38,1.24),
 '1':([0,-.08,-.204,-.372,-.91,-1.26,-1.64,-1.86,-2.22],[0,.111,.252,.467,.663,.86,1.30,1.79,2.13],-.27,1.15),
 '2':([0,-.013,-.07,-.03,-.17,.24,.15,.39,.78],[0,.074,.17,.35,.79,1.15,1.51,1.87,2.31],-1.26,1.20),
 '3':([0,.025,.08,.23,.62,.84,1.03,.96,.8],[0,.099,.2,.43,.87,1.26,1.76,2.17,2.43],.86,1.17),
 '4':([0,-.12,-.21,-.36,-.54,-.72,-.84,-.75,-.82],[0,.12,.21,.4,.78,1.17,1.62,2.08,2.53],-.36,1.04),
 '5':([0,.1,.21,.5,.73,1.04,1.24,1.62,1.71],[0,.06,.1,.22,.541,.83,1.15,1.38,1.85],.15,.9),
 'lateBasal':([0,-.148,-.302,-.59,-1.19,-1.81,-2.36,-2.77,-3.15],[0,.04,.11,.26,.47,.44,.7,1.24,1.43],.15,1.19),
 'lateSkirtLeft':([0,.112,.258,.487,.842,1.42,2.03,2.53,2.88],[0,.08,.17,.386,.76,1.15,1.24,1.51,1.85],-.39,1.1)}
trained_routes={
 '0':([0,.012,.10,.119,.27,.04,.055,-.08,-.11],[0,.01,-.06,-.145,-.36,-.24,-.06,.072,.08]),
 '1':([0,.02,.05,.13,.19,.28,.05,.17,.09],[0,.015,.05,.08,.12,.01,.04,-.11,-.06]),
 '2':([0,.037,.08,.12,.39,.16,.05,.1,.16],[0,.023,.046,.22,.36,.24,.091,.14,.18]),
 '3':([0,.00,.05,.099,.27,.51,.34,.23,.30],[0,.031,.042,.13,.095,.15,-.02,.028,.047]),
 '4':([0,-.027,-.073,-.18,-.31,-.34,-.15,-.06,-.065],[0,.013,.046,.09,.054,.12,.26,.12,.073]),
 '5':([0,.028,.054,.06,.21,.36,.19,.16,.05],[0,.02,.063,.125,-.05,.11,.04,-.12,-.03]),
 'lateBasal':([0,-.015,.016,.045,.1,.053,.00,.14,.19],[0,.03,.067,.123,.078,.092,.143,.14,.115]),
 'lateSkirtLeft':([0,.011,.041,.13,.194,.12,.013,.024,-.07],[0,.024,.015,-.024,-.092,.04,.12,.092,.13])}
def change(p,base,n,age,phase,ref,name,trained):
 f=ease((age-2)/9)
 if n==0:
  d=p.copy()
  if trained:
   d[:,0]+=f*np.array([0,0,0,-.016,.236,-.128,.085,.06,.021,.08,.17,.1]);d[:,1]+=f*np.array([0,0,0,.05,.081,-.079,.19,.34,.21,0,.21,.22])
  else:
   d[:,0]+=f*np.array([0,0,0,-.015,.022,-.164,.046,.226,.237,.09,-.064,-.284])
   d[:,1]+=f*np.array([0,0,0,.011,.133,.027,.26,.3,.46,.44,.61,.80])
  return d
 L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
 if L<=1.e-6:return np.broadcast_to(base,p.shape).copy()
 k=tidy(L/max(.001,np.linalg.norm(np.diff(ref,axis=0),axis=1).sum()))
 family=name.split('-')[1];a=np.array([0,.036,.079,.165,.333,.50,.667,.8333,1.])
 d=p-p[0]
 if n==1:
  if trained:
   x,z=trained_routes[family];d[:,0]+=f*k*np.array(x);d[:,2]+=f*k*np.array(z)
   d[:,1]+=f*k*np.sin(pi*a)*.16*cos(phase)
  else:
   x,z,y,th=framework[family];d[:,0]+=f*(np.array(x)*k-d[:,0]);d[:,2]+=f*(np.array(z)*k-d[:,2])
   d[:,1]+=f*k*(a*y+.24*np.sin(pi*a*1.7)*cos(phase))
  return base+d
 # Variable internode turns: the finer shoots reach out and then back up.
 rng=np.random.default_rng(zlib.crc32(('habit/'+name).encode()))
 bits=rng.uniform(-1,1,(9,3));az=math.atan2(d[-1,1],d[-1,0]);v=np.array([cos(az),sin(az),0])
 twist=np.array([v[1],-v[0],0])
 if not trained:
  spread=[0,0,.34,.26,.16][n]
  bias=[0,0,.206,.129,.054][n]
  droop={'lateBasal':.26,'lateSkirtLeft':.20,'0':.069,'1':.16,'2':.088,'3':-.03,'4':-.14,'5':-.018}.get(family,.08)
  d+=f*L*(a[:,None]*v*spread*(1.+.56*bits[1,0])+np.sin(a*pi)[:,None]*twist*.137*bits[0,1])
  d[:,2]-=f*L*((bias+droop+.184*bits[0,0])*a+np.sin(a*pi)*(.074+.062*bits[2,1]))
  d[:,2]+=f*L*a**3*(.078+.071*bits[2,2])
 else:
  d+=f*L*(a[:,None]*twist*.155*bits[1,0]+np.sin(a*pi)[:,None]*v*.085*bits[2,2])
  d[:,2]+=f*L*(a*(.121*bits[0,2]+.015)-np.sin(a*pi)*(.067+.056*bits[1,1]))
 # Each shoot has its own break and a side elbow. Avoid over-randomising each ring.
 delta=bits*(.013+.039*np.sin(a*pi))[:,None];delta[0]=0;delta[1:3]*=.24
 d+=f*L*delta
 if trained:
  h=(base[2]+d[:,2])*.96126-(base[1]+d[:,1])*.275638
  # Let the two long lower branch tips lift toward the open side of the crown.
  # This move is in the wood, upstream of the original station tables.
  X=base[0]+d[:,0]
  def soft(t):
   w=np.clip(t,0.,1.);return w*w*(3.-2.*w)
  rise=.308*soft((X-1.38)/.58)*soft((8.22-h)/.57)+.381*soft((X-3.10)/.59)*soft((9.09-h)/.56)
  d[:,2]+=f*soft(a*2.7)*rise
  d[:,2]-=f*np.minimum(1.,a*3)*np.maximum(h-10.4,0)*.46
  if family=='lateSkirtLeft':
   d[:,2]+=f*np.minimum(1.,a*3)*np.maximum(7.23-h,0)*.22
 return base+d
def guide(org,target,r,n,y,trained,phase,name):
 v=np.gradient(org,axis=0);w=np.gradient(target,axis=0)
 rotations=np.array([V(a).rotation_difference(V(b)).to_matrix() if a@a>1.e-12 and b@b>1.e-12 else np.eye(3)for a,b in zip(v,w)])
 ring=(r-org[:,None,:])@rotations.transpose(0,2,1)
 j=np.arange(len(v))[:,None];theta=(2*pi/r.shape[1])*np.arange(r.shape[1])[None,:]
 if not n:
  # Carry load into the flared collar. The former profile narrowed at its foot.
  z=[2.33,2.51,2.32,1.87,1.07,.81,.99,1.19,1.3,1.13,1.21,1.1] if trained else [1.96,1.92,1.91,1.76,1.47,1.31,1.26,1.43,1.35,1.27,1.15,1.]
  sc=np.array(z)[:,None]
 elif n==1:
  sc=(1.13 if trained else framework[name.split('-')[1]][3])*np.array([1.22,1.13,1.07,1.19,1.35,1.31,1.22,1.37,1.14])[:,None]
 else:sc=(1.29 if n==2 else 1.28)*(1.+.092*cos(phase))
 f=ease((y-3)/10);scale=1+(sc-1)*f
 scale=scale*(1+f*(.061*np.sin(4*theta+phase+j*.42)+.032*np.sin(3*theta-j*.602+phase*.72)+.024*np.cos(7*theta+j*.51)))
 ring*=np.asarray(scale)[...,None]
 return target[:,None]+ring-ring.mean(1,keepdims=True)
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
   q=change(p,base,n,y,phase,ref,name,trained)
   new=guide(p,q,r,n,y,trained,phase,name)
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
 o=next(o for o in col.objects if o.name.startswith('Healed • '))
 for y,dat in aget(trunk):
  q=evaluate(y,dat);k=o.data.shape_keys.key_blocks[f'Year {y:02}'];put(k.data,q)
 put(o.data.vertices,q);o.data.update()
def buttress(ob,trained):
 for slot in [o for o in ob.values() if 'Root flare' in o.name]:
  for y,dat in aget(slot):
   q=arr(dat);q[:,:2]*=1+(.59 if trained else .44)*ease((y-4)/8);q[:,2]*=1+.28*ease((y-4)/9)
   put(dat,q)
  put(slot.data.vertices,q);slot.data.update()
for nr,scene in enumerate((s,p)):
 o=targets(scene);curves=repose(o,bool(nr));healed(o['trunk'],scene);buttress(o,bool(nr))
 allpts=np.vstack([data[1] for name,data in curves[25].items()]);log('Bounds',nr,len(curves[25]),allpts.min(0),allpts.max(0))
 old=scene.objects['Neutral review ground']if scene is s else None
bpy.ops.wm.save_as_mainfile(filepath=str(D/'scaffold.blend'),compress=True)
