"""Direct edit of the verified Hikari plant. Stored animation never executes this file."""
import bpy, math, numpy as np, os, sys, json, hashlib, random, time
from collections import defaultdict
from math import sin, cos, tan, pi, sqrt, exp, radians
from mathutils import Vector as V, Quaternion as Q
from pathlib import Path
D=bpy.data; s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Fuji.blend')).resolve()
src='8894c3e2bee52ced989f1d35f4b135e53e8062f0b56ca966af08a5e54faa19a5'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*args):print('FUJI',round(time.time()-clock,2),*args,flush=True)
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
def rng(v):return random.Random('Fuji/'+str(v))
def soft(x):v=min(max(x,0),1);return v*v*(3-2*v)
def bell(x):return exp(-x*x)
def member(name):return next(m for m in D.materials if m.name.startswith(name+' ·'))
def load(name):exec((root/name).read_text(),globals())
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))

def fc(o,attr,i=0):return action(o).fcurves.find(attr,index=i)
def unit(w):return w/max(1.e-12,np.linalg.norm(w))
def each(o,k,items):
 for f,v in items:k.value=v;k.keyframe_insert(data_path='value',frame=f)
 cv=fc(o,k.path_from_id('value'))
 for idx,p in enumerate(cv.keyframe_points):
  p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED';p.interpolation='BEZIER'
 cv.update()
def campick(i):return next(q for q in s.objects if q.type=='CAMERA' and q.name.startswith(str(i)+' ·'))
def anchor(i):return D.objects[campick(i)['Focus flower']]
bunches=defaultdict(list)
for obj in flower.objects:bunches[obj.parent].append(obj)
rows=sorted(rac.objects,key=lambda o:(o.matrix_world.translation.y,o.name))
axes=list(dict.fromkeys([anchor(38).parent,anchor(39).parent,anchor(41).parent]+rows[:8]))
guides=[q for ax in axes for q in bunches[ax]]
log('Forward sprays',len(axes),len(guides),anchor(38).name)
load('crease.py')
load('corolla.py')
load('tissue.py')
load('lenses.py')
s.frame_set(725);s.frame_set(726)
s.name='Fuji • Japanese wisteria'
s['Source commit']='4e186d75ae7327ac1c7a1d013cf41e698f67aff8'
s['Source Git blob']='3dfedd76707392a923b1dcef2194c05253a24aec'
s['Seed scene']='15-seasonal-continuity/Wisteria/Wisteria-Hikari.blend / '+src
s['Fuji']='Cameras 60–63. Track the banner sweeping ahead of the folded wings, dark keel cupped beneath. Watch a sunlit spray fade, then lose its pale banner on 753. The original two springs are intact.'
s.render.filepath='//renders/Fuji-'
for name in ['fuji.py','crease.py','corolla.py','tissue.py','lenses.py']:
 p=root/name;D.texts.new('Fuji • '+name).write(p.read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target.name,target.stat().st_size)
