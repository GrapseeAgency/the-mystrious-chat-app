"""Direct continuation of the authenticated Fuji .blend. No imports of
replacement assets, no render-layer substitutions and no run-time scripts."""
import bpy,math,sys,os,json,hashlib,time,numpy as np
from pathlib import Path
from mathutils import Vector as V
from math import pi,sin,cos
D=bpy.data;s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Kasaneiro.blend')).resolve()
src='2d534348312d1efce375a54907426a453fbae97088604925e5ebb41cb0591225'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target and not target.exists()
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*x):print('KASANEIRO',round(time.time()-clock,2),*x,flush=True)
def load(name):exec(compile((root/name).read_text(),str(root/name),'exec'),globals())
def coords(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def write(seq,a):seq.foreach_set('co',np.asarray(a,dtype='f').ravel())
def member(num):return next(m for m in D.materials if m.name.startswith(num+' ·'))
def cam(num):return next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith(str(num)+' ·'))
s.frame_set(726)
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
flowers=list(next(k for k in plant.children if k.name.startswith('05')).objects)
guides=sorted([o for o in flowers if 'Fuji • curtain' in o],key=lambda o:o.name)
assert len(flowers)==6306 and len(guides)==304 and len({o.parent for o in guides})==8
load('pleat.py');load('crease.py')
stages=[];locks=[]
for o in guides:
 sk=o.data.shape_keys;bk=sk.key_blocks
 v=coords(bk[0].data);b=coords(bk['In bud'].data)
 m=coords(bk['Fuji • unfurling turn'].data)+.5*(b-v)
 f=coords(bk['Fuji • tired silk'].data)
 locked='Standard released'in bk
 locks.append(locked);stages.append(fold(o.name,np.stack([b,m,v,f]),locked))
assert sum(locks)==8
log('Loaded geometry',len(guides))
solved=relax(np.stack(stages),np.asarray(locks))
log('Solved')
load('give.py');load('satin.py')
for o,(b,m,v,f),locked in zip(guides,solved,locks):
 mesh=o.data;sk=mesh.shape_keys;bk=sk.key_blocks
 if locked:
  # A cast sheet inherits the original mother shape down to the
  # last stored vertex; the collapse control must still zero that sheet.
  original=coords(bk[0].data)
  assert np.array_equal(v[27:52],original[27:52])
  out=v.copy();out[27:52]=original[29];write(bk['Standard released'].data,out)
 write(mesh.vertices,v);write(bk[0].data,v);write(bk['In bud'].data,b)
 write(bk['Fuji • unfurling turn'].data,m+.5*(v-b))
 write(bk['Fuji • tired silk'].data,f)
 assert len(mesh.materials)==7 and mesh.polygons[21].material_index==1
 if not locked:
  # A life-clock for the pigment, matching the existing wilt gesture
  # on each of the 296 non-cast standards. Cast hand-off colour is held.
  wilt=bk['Fuji • tired silk']
  cv=sk.animation_data.action.fcurves.find(wilt.path_from_id('value'))
  assert cv and len(cv.keyframe_points)==8
  for pt in cv.keyframe_points:
   o['silk_age']=float(pt.co.y)
   o.keyframe_insert(data_path='["silk_age"]',frame=float(pt.co.x),group='Kasaneiro • dry edge')
  fc=o.animation_data.action.fcurves.find('["silk_age"]')
  for pt in fc.keyframe_points:
   pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
  fc.update()
  give(o,cv)
 mesh.materials.append(lining);mesh.polygons[21].material_index=7
 a=mesh.attributes['Lamina'].data
 for j in range(5):a[j+22].vector=(cos(.206+j*2*pi/5),sin(.206+j*2*pi/5),0.)
 # The render subdivision is kept separate from the authoring cage.
 mod=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
 if mod is None:
  mod=o.modifiers.new('Kasaneiro • soft edge','SUBSURF');mod.show_viewport=False
 mod.show_viewport=False;mod.show_render=True
 mod.render_levels=3 if o.parent==D.objects['K • 000.06'].parent else 2
 mesh.update()
log('Pressed, lined and shaded')
load('lens.py')
s.name='Kasaneiro • Japanese wisteria'
s['Source commit']='6495b69ea1eca2b23af58dd238332d406f18d16e'
s['Source Git blob']='cdb248a616b056663ad16726ac162a725659943a'
s['Seed scene']='16-restored-proof/Wisteria/Wisteria-Fuji.blend / '+src
s['Kasaneiro']='Pick K • 000.06 and look through camera 64. The wings follow the moving cup, then loosen around the keel. Camera 61 catches the side view as a leaf passes 60. See the original casting on 41.'
s.render.filepath='//renders/Kasaneiro-'
for name in ['kasaneiro.py','pleat.py','crease.py','give.py','satin.py','lens.py']:
 D.texts.new('Kasaneiro • '+name).write((root/name).read_text())
s.frame_set(726)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target.name,target.stat().st_size)

