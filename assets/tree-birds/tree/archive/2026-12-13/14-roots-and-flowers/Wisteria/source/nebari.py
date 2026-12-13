"""Direct edit of the checked Kioku plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Nebari.blend')).resolve()
src='83e4086cb42cfd8038d27b4c4b1cb348d35d32b5027ff04767057ae7e4a7dc33'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('NEBARI',round(time.time()-clock,2),*args,flush=True)
s.frame_set(726)
P=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
wood,shoot,leaf,rac,flower,pod,buds,group,extra,li,petals,branch,bark,young=list(P.children)[:14]
assert len(flower.objects)==6306 and len(rac.objects)==179
def new(name,c,dat=None):
 o=D.objects.new(name,dat or D.meshes.new(name));c.objects.link(o);return o
def action(o):return o.animation_data.action if o.animation_data else None
def key(o,path,items):
 for f,v in items:setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
def clear(o,fields):
 if not action(o):return
 for fc in list(action(o).fcurves):
  if fc.data_path in fields:action(o).fcurves.remove(fc)
def sizes(o,items):key(o,'scale',[(f,(v,)*3) for f,v in items])
def show(o,items):
 for p in ('hide_render','hide_viewport'):key(o,p,[(f,not v) for f,v in items])
def coords(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a);return a.reshape(-1,3)
def write(seq,a):seq.foreach_set('co',np.asarray(a,dtype='f').ravel())
def rng(v):return random.Random('Nebari/'+str(v))
def soft(x):v=min(max(x,0),1);return v*v*(3-2*v)
def bell(x):return exp(-x*x)
def member(name):return next(m for m in D.materials if m.name.startswith(name+' ·'))
def load(name):exec((root/name).read_text(),globals())
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))

def fc(o,attr,i=0):return action(o).fcurves.find(attr,index=i)
def ramp(seq,f,axis):
 t=np.clip((axis[0,2]-f)/(axis[0,2]-axis[-1,2]),0,1)*(len(axis)-1)
 k=min(len(axis)-2,int(t));return seq[k]+(seq[k+1]-seq[k])*(t-k)
def unit(w):return w/max(1e-10, np.linalg.norm(w))
def each(o,label,items):
 key(o,label,items)
 for c in action(o).fcurves:
  if c.data_path!=label:continue
  for k in c.keyframe_points:
   k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED';k.interpolation='BEZIER'
  c.update()
def smooth(o,k):
 mod=next((m for m in o.modifiers if m.type=='SUBSURF'),None) or o.modifiers.new('Natural contour • render','SUBSURF')
 mod.render_levels=k;mod.levels=1;mod.quality=2;mod.show_viewport=False;mod.show_only_control_edges=True
def vset(o,n):
 assert o.type=='MESH' and not o.parent and len(o.data.vertices)%n==0
 assert np.max(np.abs(np.array(o.matrix_world)-np.eye(4)))<.0001
def stages(o,n):
 m=o.data
 return np.stack([coords(b.data).reshape(-1,n,3) for b in m.shape_keys.key_blocks],axis=0).astype('d')
def stamp(o,a):
 write(o.data.vertices,a[0])
 for b,r in zip(o.data.shape_keys.key_blocks,a):write(b.data,r)
 o.data.update()
def normalize(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)
def timing(o):
 b=o.data.shape_keys
 return [tuple((round(p.co.x,4),round(p.co.y,4))for p in fc(b,k.path_from_id('value')).keyframe_points) for k in list(b.key_blocks)[1:]]
stem=D.objects['A · stem'];extension=D.objects['Leader · extension 0']
def ramp01(z):
 u=np.clip(z,0.,1.)
 return u*u*(3.-2.*u)
def peaks(o):
 b=o.data.shape_keys
 return [float(max(fc(b,k.path_from_id('value')).keyframe_points,key=lambda p:p.co.y).co.x)for k in list(b.key_blocks)[1:]]
def pose(o,r,f):
 b=o.data.shape_keys
 a=r[0].copy()
 for v,k in zip(r[1:],list(b.key_blocks)[1:]):
  w=fc(b,k.path_from_id('value')).evaluate(f)
  if w:a+=w*(v-r[0])
 return a
def animate(o,fs,mats,caption):
 assert len(fs)==len(mats)>=2 and fs==sorted(set(fs))
 write(o.data.vertices,mats[-1])
 o.shape_key_add(name='Fully established',from_mix=False)
 for j,f in enumerate(fs[:-1]):
  k=o.shape_key_add(name=caption+' %07.2f'%f,from_mix=False)
  write(k.data,mats[j])
  key(k,'value',([(fs[j-1],0)] if j else [])+[(f,1),(fs[j+1],0)])
 for curve in action(o.data.shape_keys).fcurves:
  for p in curve.keyframe_points:p.interpolation='LINEAR'
 o.data.update()
def rotate(R,T):
 # Shortest rotation from one set of unit tangents to another.
 v=np.cross(R,T);c=(R*T).sum(axis=1)
 assert min(c)>-.999
 return lambda u:u+np.cross(v[:,None],u)+np.cross(v[:,None],np.cross(v[:,None],u))/(1.+c)[:,None,None]
def sides(a):
 return normalize(np.diff(np.pad(a,((1,1),(0,0)),mode='edge'),axis=0)[:-1]+np.diff(np.pad(a,((1,1),(0,0)),mode='edge'),axis=0)[1:])
def attr(o,n):
 q=o.data.attributes[n];h=3 if q.data_type=='FLOAT_VECTOR' else 1
 p=np.empty(h*len(q.data),'f');q.data.foreach_get('vector'if h==3 else 'value',p)
 return p.reshape(-1,h)
def setatt(o,n,v):
 h=v.size//len(o.data.vertices);assert h in (1,3)
 if n not in o.data.attributes:o.data.attributes.new(n,'FLOAT_VECTOR'if h==3 else 'FLOAT','POINT')
 o.data.attributes[n].data.foreach_set('vector'if h==3 else 'value',np.asarray(v,'f').ravel())
U='Kioku • pith coordinates';B='Kioku • station set';T='Kioku • face'
A=[D.objects['A · root%d'%j] for j in range(4)]
shell=D.objects['A · Wisteria | Root collar']
woodmat=stem.data.materials[0]
load('soil.py')
load('laterals.py')
load('heel.py')
load('lenses.py')
s.frame_set(726)
s.name='Nebari • Japanese wisteria'
s['Source commit']='bec5b7954ffe028c2d19cb42e8898fa9a64292eb'
s['Source Git blob']='947945a5135d363f7079ed9f807fae45b6e543f7'
s['Seed scene']='13-living-wood/Wisteria/Wisteria-Kioku.blend / '+src
s['Nebari']='Follow the old cutting from below. Camera 49 reads the soil line, 50 the root fan: move the studio Sweep down to see it. This is a proximal section, not a complete root system.'
s.render.filepath='//renders/Nebari-'
for name in ['README.md','nebari.py','soil.py','laterals.py','heel.py','lenses.py']:
 p=(root.parent if name=='README.md' else root)/name
 if p.exists():D.texts.new('00 • Nebari' if name=='README.md' else 'Nebari • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target.name,target.stat().st_size)
