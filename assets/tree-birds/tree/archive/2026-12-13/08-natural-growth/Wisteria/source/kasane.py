"""Non-destructive edit of Noda. Run once with 4.3.2. No script required for playback."""
import bpy,math,random,os,time,sys,json,hashlib,numpy as np
from collections import defaultdict
from pathlib import Path
from math import sin,cos,pi,exp,atan2,radians
from mathutils import Vector as V, Matrix as M, Quaternion as Q
root=Path(__file__).resolve().parent
target=Path(os.environ.get('TARGET',root.parent/'Wisteria-Kasane.blend')).resolve()
clock=time.time()
def log(*args):print(round(time.time()-clock,2),*args,flush=True)
D=bpy.data;sc=bpy.context.scene
src='816aab33a3492c8ccf94e521b79cd7c1f8a8bef13d14ff59c0398e587c382892'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
sc.frame_set(438);bpy.context.view_layer.update()
P=next(k for k in D.collections if k.name.startswith('01  /  Standard'));stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
wood,shoot,leaf,rac,flower,pod,buds,group,extra,li,petals,branch,bark=P.children
assert len(P.all_objects)==5028
def groupnew(name):
 k=D.collections.new(name);P.children.link(k);return k
def new(name,k,dat=None):
 o=D.objects.new(name,dat if dat else D.meshes.new(name));k.objects.link(o);return o
def action(o):return o.animation_data.action if o.animation_data else None
def key(o,path,values):
 for f,v in values:
  setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
def clear(o,fields):
 if action(o):
  for fc in list(action(o).fcurves):
   if fc.data_path in fields:action(o).fcurves.remove(fc)
def sizes(o,values):key(o,'scale',[(f,(v,v,v)) for f,v in values])
def show(o,values):
 for p in ['hide_viewport','hide_render']:key(o,p,[(f,not v) for f,v in values])
def vals(seq):
 v=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',v);return v.reshape(-1,3)
def points(o):return vals(o.data.vertices)
def rings(o,n):return points(o).reshape(-1,n,3).mean(axis=1)
def alter(o,fn):
 for v in [o.data.vertices]+([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
  a=fn(vals(v));v.foreach_set('co',a.astype('f').ravel())
 o.data.update()
def sample(ps,t):
 z=min(max(0,t),1)*(len(ps)-1);i=min(len(ps)-2,int(z));return V(ps[i]).lerp(V(ps[i+1]),z-i)
def randoms(v):return random.Random('Noda / '+str(v))
def soft(t):t=max(0,min(t,1));return t*t*(3-2*t)
def gauss(x):return exp(-x*x)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def member(name):return next(m for m in D.materials if m.name.startswith(name+' ·'))
def tube(pts,radii,n,flat=1):
 vs=[];fs=[];U=X
 for j,p in enumerate(pts):
  t=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  if abs(t.dot(U))>.96:U=t.orthogonal()
  U=(U-t*t.dot(U)).normalized();B=t.cross(U)
  for k in range(n):
   a=2*pi*k/n;vs.append(p+(U*cos(a)+B*(flat*sin(a)))*radii[j]*(1+.047*sin(3*a+j*.21)))
   if j>0:
    u=(j-1)*n+k;v=(j-1)*n+(k+1)%n;fs.append((u,v,v+n,u+n))
 fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
 return vs,fs
def mesh(name,pool,vs,fs,mat):
 o=new(name,pool);o.data.from_pydata(vs,[],fs);o.data.materials.append(mat)
 o.data.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool));o.data.update();return o
def load(name): exec((root/name).read_text(),globals())
# The inherited base poses remain intact; each growing ring keeps its own alignment.
leader=D.objects['A · stem']; ext=D.objects['Leader · extension 0']
axis=np.vstack((rings(leader,24),rings(ext,18)[1:76]))
def axial(z):return V((np.interp(z,axis[:,2],axis[:,0]),np.interp(z,axis[:,2],axis[:,1]),z))
donors=[o for o in leaf.objects if o.get('Leaflets') in (15,17,19) and not o.hide_render and 'arm' in o.name]
def poses(o):
 sk=o.data.shape_keys
 if sk is None:return
 for k in list(sk.key_blocks)[1:]:
  fc=action(sk).fcurves.find(k.path_from_id('value'))
  yield k,max(fc.keyframe_points,key=lambda p:p.co.y).co.x
def write(k,xyz):k.data.foreach_set('co',np.asarray(xyz,dtype='f').reshape(-1))
def gain(f):
 return np.interp(f,[1,14,26,42,60,73,95,111,134,155,177,195,214,230,239],[.465,.452,.434,.385,.341,.328,.36,.412,.482,.581,.704,.819,.933,.99,1.])
def radially(o,n,factor):
 for k,f in poses(o):
  a=vals(k.data).reshape(-1,n,3);C=a.mean(axis=1,keepdims=True)
  mod=factor(f)
  if o==leader:
   # Keep the green growing tip round instead of reducing it to a sharp edge.
   t=np.clip((C[:,:,2]+.01)/max(C[:,:,2].max(),.01),0,1)[:,:,None]
   mod*=1+(.64*(1-soft((f-65)/53)))*t**1.8
  write(k,C+(a-C)*mod)
 o.data.update()
radially(leader,24,gain)
# Delayed radial growth where the leader elongates, including both raised edge strips.
for o in list(extra.objects)[:3]:
 assert o.name.startswith('Leader · extension')
 for k,f in poses(o):
  n=18 if o==ext else 8;a=vals(k.data).reshape(-1,n,3)
  C=a.mean(axis=1,keepdims=True) if n==18 else vals(ext.data.shape_keys.key_blocks[k.name].data).reshape(-1,18,3).mean(axis=1,keepdims=True)
  mod=gain(f)+(1-gain(f))*(.38+.31*np.clip((C[:,:,2]-2.33)/1.6,0,1)[:,:,None])
  write(k,C+(a-C)*mod)
 o.data.update()
for o in wood.objects:
 if o.name.startswith('A · arm'):
  radially(o,8,lambda f: .2+.8*gain(f))
 elif o.name.startswith('A · root'):
  assert len(o.data.vertices)==36*24
  radially(o,24,gain)
# Keep secondary bark and stems against the growing plant rather than a mature scaffold.
for o in list(wood.objects)+list(li.objects):
 is_liana=o in list(li.objects)[:14] or o.name.startswith('Twining stem')
 if not is_liana and not o.name.startswith('Cambium'):continue
 for k,f in poses(o):
  if f>=239:continue
  a=vals(k.data)
  z=a[:,2];w=np.clip((4.18-z)/.51,0,1)
  mod=gain(f)*(.22+.78*soft((f-91)/125) if is_liana else .99)
  for j in [0,1]:
   mid=np.interp(z,axis[:,2],axis[:,j])
   a[:,j]+=(mid-a[:,j])*(1-mod)*w
  write(k,a)
 o.data.update()
for o in list(wood.objects)+list(bark.objects):
 if not o.name.startswith(('Buttress','Root toe')):continue
 for fc in action(o).fcurves:
  if fc.data_path=='scale':
   for p in fc.keyframe_points:p.co.y*=gain(p.co.x)
   fc.update()
log('Secondary growth')
# Independently stagger each support arm and its dependent spurs and foliage.
# Separate early autumn / winter, then return to Noda's exact seasonal clock +288.
old_birth=[124,120,129,116,113,133]
new_birth=[150,139,163,127,114,177]
A=[1,24,46,63,69,70,73,107,125,147,177,214,239]
B=[1,44,84,117,134,166,185,255,291,335,399,477,527]
def retime(x,idx=None):
 if x>=239:return x+288
 if x<=1:return x
 if idx!=None:
  lo=old_birth[idx];hi=new_birth[idx]
  x=1+(x-1)*(hi-1)/(lo-1) if x<lo else hi+(x-lo)*(239-hi)/(239-lo)
 from bisect import bisect_right
 j=bisect_right(A,x)-1
 if j>=len(A)-1:return x+288
 return B[j]+(B[j+1]-B[j])*(x-A[j])/(A[j+1]-A[j])
actions={}
def register(o,idx):
 a=action(o)
 if a and a not in actions:actions[a]=idx
for o in list(P.all_objects)+list(stage.all_objects):
 idx=None;p=o
 while p:
  if '· support pivot' in p.name:idx=int(p.name.split()[1]);break
  p=p.parent
 if o.name.startswith('Shoulder · callus'):idx=int(o.name[-2:])
 register(o,idx)
 if o.type=='MESH' and o.data.shape_keys:register(o.data.shape_keys,idx)
 if o.type=='LIGHT':register(o.data,None)
for owner in [sc,sc.world,sc.world.node_tree]:
 if owner:register(owner,None)
for a,idx in actions.items():
 for fc in a.fcurves:
  # Fast contiguous translation of post-training animation. Preserve original handles.
  kps=fc.keyframe_points
  if len(kps)==0:continue
  v=np.empty(2*len(kps),dtype='f');kps.foreach_get('co',v);u=v[::2]
  L=int(u.searchsorted(239))
  diff=np.full(len(u),288.,dtype='f')
  if L:diff[:L]=[retime(float(x),idx)-float(x) for x in u[:L]]
  u+=diff;kps.foreach_set('co',v)
  for field in ['handle_left','handle_right']:
   kps.foreach_get(field,v);v[::2]+=diff;kps.foreach_set(field,v)
  fc.update()
sc.frame_end=1092
for marker in sc.timeline_markers:marker.frame=round(retime(marker.frame))
for f,n in [(29,'First lateral'),(112,'First autumn'),(155,'Young dormant vine'),(176,'Second leaf'),(212,'Climbing flush'),(726,'Noda canopy')]+[(round(retime(k)),'Arm %s starts'%j) for j,k in enumerate(new_birth)]:sc.timeline_markers.new(n,frame=f)
for idx,t in enumerate(new_birth):
 p=D.objects['Shoulder %d · support pivot'%idx];p['Cane emergence']=round(retime(t))
log('Retimed',len(actions),'independent actions')
sc.frame_set(99);bpy.context.view_layer.update()
load('youth.py')
load('optics.py')
sc.frame_set(726)
sc.name='Kasane • Japanese wisteria'
sc['Source commit']='3fa80e41baf05438e63d9dae99458c1aba51af5e'
sc['Source Git blob']='e1c9ba8d48183c88488d2d8bbee81fb043d358f7'
sc['Seed scene']='07-species-realism / Wisteria-Noda.blend / '+src
sc['Season']='1–139 cutting / first autumn, 155 winter rest, 166–527 renewed leader and training, 557 gold, 624 dormant, 726 flowering, 832 pods, 904 gold, 978 dormant, 1084 renewal.'
sc['Frame notes']='Kasane • 1–1092. Camera 20 fixed specimen, 21 profile, 25 moving growth study. Embedded Noda/Fuji notes are historical.'
sc.render.filepath='//renders/Kasane-'
for name in ['kasane.py','youth.py','optics.py','README.md']:
 p=root/name if name!='README.md' else root.parent/name
 if p.exists():
  tt=D.texts.new('00 • Kasane' if name=='README.md' else 'Kasane • '+name);tt.write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target)
