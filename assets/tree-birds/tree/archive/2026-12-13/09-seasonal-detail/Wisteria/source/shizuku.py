"""Direct edit of the checked Kasane plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Shizuku.blend')).resolve()
src='a9818c0cebea8fd7f994504c4145c284c2314d78d8496475a72cf6f0a04f8def'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('SHIZUKU',round(time.time()-clock,2),*args,flush=True)
s.frame_set(726)
P=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
wood,shoot,leaf,rac,flower,pod,buds,group,extra,li,petals,branch,bark,young=P.children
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
def rng(v):return random.Random('Shizuku/'+str(v))
def soft(x):v=min(max(x,0),1);return v*v*(3-2*v)
def bell(x):return exp(-x*x)
def member(name):return next(m for m in D.materials if m.name.startswith(name+' ·'))
def load(name):exec((root/name).read_text(),globals())
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
# Each flower's two pedicels share a socket even when still in bud. Every axis
# now flexes distally as well as turning with the wind at its existing shoulder.
load('cascade.py')
load('climber.py')
load('light.py')
s.frame_set(726)
s.name='Shizuku • Japanese wisteria'
s['Source commit']='13fe43e468a02f878b3b6c1e486ab0d1660fdeb8'
s['Source Git blob']='684011084ce8b4088e542e954fb7720825b27f15'
s['Seed scene']='08-natural-growth/Wisteria/Wisteria-Kasane.blend / '+src
s['Frame notes']='1–1092 • 20 full, 21 profile, 25 growth, 27 blossom portrait, 28 renewal whip. No auto-run required.'
s['Shizuku']='One new clockwise renewal whip on Kasane’s return leader. At first flower, compare F690, 710, 726, 747 and 760. For collar renewal inspect F655, 730, 810, 971, 1084.'
s.render.filepath='//renders/Shizuku-'
for f,label in [(644,'Water shoot'),(691,'First open standards'),(713,'Hanging sprays'),(753,'Petal rain'),(809,'New wood sets'),(1072,'Return of the sprays')]:s.timeline_markers.new(label,frame=f)
for name in ['README.md','shizuku.py','cascade.py','climber.py','light.py']:
 p=(root.parent if name=='README.md' else root)/name
 if p.exists():D.texts.new('00 • Shizuku' if name=='README.md' else 'Shizuku • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('saved',target.name,target.stat().st_size)
