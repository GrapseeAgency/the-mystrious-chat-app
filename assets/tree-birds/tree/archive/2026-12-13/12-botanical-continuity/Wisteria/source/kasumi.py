"""Direct edit of the checked Mizue plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Kasumi.blend')).resolve()
src='592094a5353d609582606c0509f04ac22f560a4047682a4a6e85327da6b86808'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('KASUMI',round(time.time()-clock,2),*args,flush=True)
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
def rng(v):return random.Random('Kasumi/'+str(v))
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
load('phase.py')
load('corolla.py')
load('pigment.py')
load('flutter.py')
load('optics.py')
s.frame_set(726)
s.name='Kasumi • Japanese wisteria'
s['Source commit']='87f9aa2c595547152d876b8a36183b28afeb0659'
s['Source Git blob']='17a806a8850cd32d22a365f903e7c55c03cdb97b'
s['Seed scene']='11-living-tree/Wisteria/Wisteria-Mizue.blend / '+src
s['Kasumi']='Follow opening down each raceme. Each floret has its own attached pedicel, clock and unfolding corolla; each selected cast banner leaves its donor.'
s.render.filepath='//renders/Kasumi-'
for f,label in [(684,'Lanterns'),(711,'Flowers on the move'),(738,'First pale standards'),(754,'Petals separate')]:s.timeline_markers.new(label,frame=f)
for name in ['README.md','kasumi.py','phase.py','corolla.py','pigment.py','flutter.py','optics.py']:
 p=(root.parent if name=='README.md' else root)/name
 if p.exists():D.texts.new('00 • Kasumi' if name=='README.md' else 'Kasumi • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('saved',target.name,target.stat().st_size)
