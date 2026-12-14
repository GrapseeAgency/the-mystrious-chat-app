"""Continue Aoba; all authored changes are native and editable without scripts."""
from pathlib import Path
import bpy,numpy as np,math,hashlib,sys,json,os,time
from mathutils import Euler,Quaternion,Matrix,Vector as V
root=Path(__file__).resolve().parent
D=bpy.data;s=bpy.context.scene
target=Path(os.environ.get('TARGET',root.parent/'Wisteria-Fuyume.blend')).resolve()
src='8bf00ea1ffe5670188f96399fdd74b74bb59239ec400c44d176b834b82f5b346'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==src
assert Path(D.filepath).resolve()!=target and not target.exists()
assert bpy.app.version[:2]==(4,3) and s.name.startswith('Aoba')
clock=time.time()
def log(*x):print('FUYUME',round(time.time()-clock,2),*x,flush=True)
def load(name):exec(compile((root/name).read_text(),str(root/name),'exec'),globals())
def coords(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def write(seq,a):seq.foreach_set('co',np.asarray(a,dtype='f').ravel())
def fc(o,n,i=0):return o.animation_data.action.fcurves.find(n,index=i) if o.animation_data and o.animation_data.action else None
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
hero1=next(o for o in plant.all_objects if o.get('Mizue • leaf')=='Leaf • young lateral 01.03')
hero2=D.objects['Axillary bud • 13.02']
heroes=(hero1.name,hero2.name)
scripts=['fuyume.py','sheath.py','periderm.py','node.py','optics.py']
for name in scripts[1:4]:load(name)
assert s.frame_current==726
author_nodes()
load('optics.py')
s.name='Fuyume • Japanese wisteria'
s['Source commit']='25f4c805a55eb91128056c23f053dd308011ed6d'
s['Source Git blob']='6cdb751f19363b8ca902a2fdf37adefaaefcd8e8'
s['Seed scene']='18-living-detail/Wisteria/Wisteria-Aoba.blend / '+src
s['Fuyume']='The vacant place beneath a winter bud. 77 nursery nodes and 24 nodes on the four later canes use their own leaf calendar. See the Fuyume guide in Text Editor.'
D.texts.new('00 • Fuyume | winter buds').write("""Fuyume | Japanese wisteria
Use the original 1,092-frame timeline. No scripts or driver permissions needed.

Select a bud in the collection 17 (training shoots) or 20 (older vine).
The original leaf name and its dates appear in the Custom Properties.
Its object's transform still follows the growing cane. Look at the two
relative keys: a pad uncovers the trace when the leaf comes away, and
three scales separate as a new leaf develops. The object Color channels
carry the fresh cut, returning green and local tone. Native Cycles shows
the smooth thin edges and the cork along the branch.

36 and 37   first winter at 151 and the new leaf at 186
70 and 71   closer to the same axil in the first two seasons
55          the old runner in autumn
72 and 73   return to a node on the same runner in the mature vine
20 and 21   whole plant and portrait
64 and 67   earlier Aoba studies of flowering and the freed floret

The signature of the prior master is recorded on the scene. The older
authored controls have not been flattened. This is a close study of those
specific nodes, not a simulation of every bud or tissue in the garden.
""")
for name in scripts:D.texts.new('Fuyume • '+name).write((root/name).read_text())
s.render.filepath='//renders/Fuyume-'
s.frame_set(726)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
log('Saved',target.name,target.stat().st_size)
