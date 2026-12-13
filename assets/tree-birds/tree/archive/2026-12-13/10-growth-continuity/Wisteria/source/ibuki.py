"""Direct edit of the checked Shizuku plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Ibuki.blend')).resolve()
src='d3daec4dd0e9b6c253bb3201715b20c369b9f60bce3a3f38d179a48755cb8f84'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('IBUKI',round(time.time()-clock,2),*args,flush=True)
s.frame_set(726)
P=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
wood,shoot,leaf,rac,flower,pod,buds,group,extra,li,petals,branch,bark,young=list(P.children)[:14]
assert len(flower.objects)==3153 and len(rac.objects)==179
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
def rng(v):return random.Random('Ibuki/'+str(v))
def soft(x):v=min(max(x,0),1);return v*v*(3-2*v)
def bell(x):return exp(-x*x)
def member(name):return next(m for m in D.materials if m.name.startswith(name+' ·'))
def load(name):exec((root/name).read_text(),globals())
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
# Helpers to read native motion from inherited keys without violating parent spaces.
from mathutils import Euler, Matrix
def ch(o,p,a=0):return action(o).fcurves.find(p,index=a) if action(o) else None
def at(o,p,f):
 prop=getattr(o,p)
 if isinstance(prop,(float,int,bool)):
  fc=ch(o,p);return fc.evaluate(f) if fc else prop
 return V([fc.evaluate(f) if (fc:=ch(o,p,i)) else val for i,val in enumerate(prop)])
def axiscurves(o,n):
 sk=o.data.shape_keys;basis=coords(sk.reference_key.data).reshape(-1,n,3).mean(1)
 return (basis,[(ch(sk,k.path_from_id('value')),coords(k.data).reshape(-1,n,3).mean(1)-basis) for k in list(sk.key_blocks)[1:]])
def axispos(curves,f):
 basis,series=curves;r=basis.copy()
 for fc,arr in series:
  w=fc.evaluate(f) if fc else 0
  if w:r+=w*arr
 return r
def sample(pts,u):
 j=max(0,min(len(pts)-1,u*(len(pts)-1)));i=min(len(pts)-2,int(j))
 return V(pts[i]).lerp(V(pts[i+1]),j-i)
def linear(o,attrs):
 for fc in action(o).fcurves:
  if fc.data_path in attrs:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
   fc.update()
def rot(o,f):return Euler(at(o,'rotation_euler',f)).to_quaternion()
def path(o,string,seq):
 # Full controls at integer frames. Bulk insert keeps the new curves compact.
 a=action(o)
 if not a:
  o.animation_data_create();o.animation_data.action=a=D.actions.new(o.name+' • Ibuki')
 clear(o,{string})
 for i in range(len(seq[0][1])):
  fc=a.fcurves.new(data_path=string,index=i);k=fc.keyframe_points;k.add(len(seq))
  k.foreach_set('co',np.asarray([(f,v[i]) for f,v in seq],dtype='f').ravel())
  for pt in k:pt.interpolation='LINEAR'
  fc.update()
def unwind(q,prev):
 e=q.to_euler('XYZ',Euler(prev)) if prev is not None else q.to_euler('XYZ')
 return V(e[:])
A=D.objects['A · stem'];E=D.objects['Leader · extension 0']
armatures=[D.objects['Training lateral • %02d'%i] for i in range(8)]
primary=[o for o in leaf.objects if o.name.startswith(('A · stem__n','Juvenile ·'))]
secondary=[o for o in young.objects if 'On lateral' in o]
block=D.collections.new('16  /  Ibuki • First-year shoots');P.children.link(block)
load('reach.py')
load('silk.py')
load('flush.py')
load('detail.py')
s.frame_set(726)
s.name='Ibuki • Japanese wisteria'
s['Source commit']='57b63b11f4a9bc9f0118da1522060eea8131be3d'
s['Source Git blob']='0c08fe52f3db0af217e91459ec9119c99720abfa'
s['Seed scene']='09-seasonal-detail/Wisteria/Wisteria-Shizuku.blend / '+src
s['Frame notes']='1–1092 • 25 youth tracking, 26 fixed wood, 31–32 leaf lenses, 20 mature, 21 profile, 27–30 flower studies.'
s['Ibuki']='F1 cutting, F41 searching stem, F83 shoots, F120 abscission, F155 first rest, F193 second break, F263 reaching leader, F399 overhead arms. Adult Shizuku preserved.'
s.render.filepath='//renders/Ibuki-'
for f,label in [(1,'First pinnae'),(46,'Searching tip'),(91,'Leaf load'),(123,'First-year leaf fall'),(194,'Copper and lime')]:s.timeline_markers.new(label,frame=f)
for name in ['README.md','ibuki.py','reach.py','silk.py','flush.py','detail.py']:
 p=(root.parent if name=='README.md' else root)/name
 if p.exists():D.texts.new('00 • Ibuki' if name=='README.md' else 'Ibuki • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('saved',target.name,target.stat().st_size)
