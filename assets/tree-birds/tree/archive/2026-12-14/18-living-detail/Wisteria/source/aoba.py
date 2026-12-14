"""Continue the authenticated Kasaneiro scene in a separate file.
The editable native keys and node trees need no Python at playback."""
import bpy,math,sys,os,json,hashlib,time,numpy as np
from pathlib import Path
from mathutils import Vector as V, Euler, Quaternion, Matrix
from math import pi,sin,cos
D=bpy.data;s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get("TARGET",root.parent/'Wisteria-Aoba.blend')).resolve()
src='3c61d12b805d1f6c6096646a0cb4fa745332efeb2d51c8565eb1813a2e8388d8'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target and not target.exists()
assert bpy.app.version[:2]==(4,3)
clock=time.time()
def log(*x):print('AOBA',round(time.time()-clock,2),*x,flush=True)
def load(name):exec(compile((root/name).read_text(),str(root/name),'exec'),globals())
def coords(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def write(seq,a):seq.foreach_set('co',np.asarray(a,dtype='f').ravel())
def member(num):return next(m for m in D.materials if m.name.startswith(num+' ·'))
def cam(num):return next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith(str(num)+' ·'))
def fc(o,n,i=0):return o.animation_data.action.fcurves.find(n,index=i) if o.animation_data and o.animation_data.action else None
s.frame_set(726)
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
flowers=list(next(k for k in plant.children if k.name.startswith('05')).objects)
guides=sorted([o for o in flowers if 'Fuji • curtain' in o],key=lambda o:o.name)
assert len(flowers)==6306 and len(guides)==304 and len({o.parent for o in guides})==8
leaves=[o for o in plant.all_objects if 'Leaflets' in o]
skip={o.data for o in leaves if 'Hikari departure contact end' in o}
meshes={o.data:o for o in leaves if o.data not in skip}
assert len(leaves)==815
load('pinna.py')
for m,o in meshes.items():
 bk=m.shape_keys.key_blocks;allkeys=[coords(k.data) for k in bk]
 normal=None
 if 'Ibuki contact' in o:
  frame=o['Ibuki contact']
  R=Euler(tuple(cv.evaluate(frame) if (cv:=fc(o,'rotation_euler',i)) else o.rotation_euler[i] for i in range(3))).to_matrix()
  normal=np.array(R[2])
 poses=leaf_shape(m.name,o['Leaflets'],allkeys,[k.name for k in bk],normal)
 for k,v in zip(bk,poses):write(k.data,v)
 write(m.vertices,poses[0])
 m.update()
log('Leaf keys',len(meshes),'runner meshes held',len(skip))
load('crease.py');load('alare.py')
finish_flowers();log('Eight flowering racemes')
load('tissue.py')
load('departure.py')
load('view.py')
s.name='Aoba • Japanese wisteria'
s['Source commit']='702d9c9511360e6ebb8a026b2d57c429ef5e9a83'
s['Source Git blob']='99ed986219de6a6a3826aa8b3ef489ff29a8239c'
s['Seed scene']='17-close-up/Wisteria/Wisteria-Kasaneiro.blend / '+src
s['Aoba']='Look along the compound leaf in camera 66; follow a single spent flower on camera 67, then 68 near the ground. The 296 new air paths use their own living flower meshes. Original 156 individual banner releases retained separately.'
D.texts.new('00 • Aoba | through the leaves').write("""Aoba | a trained Japanese wisteria
Wisteria floribunda

Open the Timeline and scrub the original 1,092-frame scene. No scripts or
libraries are needed. Switch to a numbered camera for a particular study:

  34 ·    4    Paired leaflets on the new cutting
  36 ·  151    Winter bud
  37 ·  186    Next spring at the same axil
  43 · 1–527   Fixed view of secondary thickening
  55 · 570–624 A late-season shoot shedding leaves
  64 · 679–706 One unfolding flower; compare the next spring at 1064
  20 ·  726    Whole specimen
  66 ·  755    Compound leaves coming across the flower spray
  69 ·  755    A closer look at the very same leaflet and midrib
  67 · 747–787 Follow K • 000.06 as it releases from the raceme
  68 ·  785    Studio floor, looking down at that floret

For a flower, inspect collection 05. For the same corolla after release
look in 21. Both objects refer to one mesh. Each departing object lists
the original object, spray and dates. Do not make both visible at once.
The old single drifting standards in 11 are still independent.

This is a close-range study of the eight foreground sprays. It does not
simulate physics, pollination, soil interactions, or collisions. Leaf
and flower smoothing are meant to be seen in a Cycles render. The
existing portrait mock-up is optional and remains separate.
""")
s.render.filepath='//renders/Aoba-' 
for name in ['aoba.py','pinna.py','alare.py','crease.py','tissue.py','view.py','departure.py']:
 D.texts.new('Aoba • '+name).write((root/name).read_text())
s.frame_set(726)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target.name,target.stat().st_size)
