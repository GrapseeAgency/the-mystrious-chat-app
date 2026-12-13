"""Direct edit of the checked Ibuki plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Mizue.blend')).resolve()
src='a28fdda0d93201ba762a5c2714f34aed34db87d0d30b22a8e04f28835e296ac5'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('MIZUE',round(time.time()-clock,2),*args,flush=True)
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
def rng(v):return random.Random('Mizue/'+str(v))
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
  o.animation_data_create();o.animation_data.action=a=D.actions.new(o.name+' • Mizue')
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
block=D.collections.new('17  /  Mizue • Buds left behind');P.children.link(block)
load('lamina.py')
load('sap.py')
load('reserve.py')
load('lenses.py')
s.frame_set(726)
s.name='Mizue • Japanese wisteria'
s['Source commit']='81a2534c5d8af3c808b695e798d572b35674296f'
s['Source Git blob']='a15cb366c18f1f1fc20f8e65d789c2f19bfbfc3e'
s['Seed scene']='10-growth-continuity/Wisteria/Wisteria-Ibuki.blend / '+src
s['Mizue']='F1–16 leaf ridges and small petiolules. F125–182 leaf scars and pointed buds. F726 canopy. Cameras 34–37 are detail studies.'
s.render.filepath='//renders/Mizue-'
for f,label in [(6,'On the rachis'),(151,'Wood remembers the fall'),(183,'Opening again'),(729,'The trained vine')]:s.timeline_markers.new(label,frame=f)
for name in ['README.md','mizue.py','lamina.py','sap.py','reserve.py','lenses.py']:
 p=(root.parent if name=='README.md' else root)/name
 if p.exists():D.texts.new('00 • Mizue' if name=='README.md' else 'Mizue • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('saved',target.name,target.stat().st_size)
