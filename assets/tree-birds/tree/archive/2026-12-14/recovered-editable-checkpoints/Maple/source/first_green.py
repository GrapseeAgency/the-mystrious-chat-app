"""First Green | restore the retained interventions on the exact Windrows master."""
from pathlib import Path
import bpy,hashlib,sys,json,time
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from first_green_utils import *
from leader import new_shoots
from scale_buds import bud_meshes,unfold
from valves import compact,eclosion,connect
from flowering import deepen
from cork import bark
from close_focus import optics
s=bpy.context.scene;C=D.collections
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert src!=dst and not dst.exists()
pin=hashlib.sha256(src.read_bytes()).hexdigest()
assert pin=='f91bc0f82314dfb162a12a42a41b8fe2d9b8661340ecfb768e922cdad5e1a994'
assert len(C['Source woody axes'].objects)==2889 and s['sleeve_fits']==84 and s['carried_leaves']==43051
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
s['starting_commit']='81a8899dd70318e06198b8d26656fccf277efd20'
s['parent_maple_sha256']=pin
s.name='Maple | First Green'
s['fg_origin']='Authoring restored from the verified Windrows master and retained code, not the original draft binary.'
start=time.perf_counter()
def say(*a):print('OPENING',round(time.perf_counter()-start,2),*a,flush=True)
ledger=new_shoots(s);say('shoots',s['fg_shoot_count'],s['fg_anchors'],s['fg_tip_leaves'])
fields=sorted([o for o in s.objects if o.type=='MESH' and o.data.attributes.get('first_flush')],key=lambda o:o.name)
assert len(fields)==10
groups={o.modifiers[-1].node_group for o in fields}
for o in fields:compact(o)
say('compact',len(fields),len(groups))
connect(groups,eclosion(bud_meshes()));say('valves')
unfold(sorted(C['07 | Inherited leaf palette · hidden in scene'].objects,key=lambda o:o.name));say('leaves')
deepen(s);say('flowers')
bark(s);say('bark')
optics(s,ledger);say('optics',s['fg_bud'],s['fg_line'])
s.render.filepath='//frames/First-Green-'
for t,title in [(2478,'Red and cream'),(2487,'At the nectar ring'),(2492,'A fading flower'),(2504,'The pair takes shape'),(2653,'Swelling valves'),(2661,'To the light'),(2675,'At the last node'),(2706,'Out beyond last year')]:
    s.timeline_markers.new(title,frame=t)
D.texts.new('First green | start here').from_string("""Camera AD: focus on one of last year's buds. Watch from 2649 to 2687.
Camera AE: the end of a fourth-cohort arm. From 2651 to 2727 the extension and its opposite pairs use the same lattice as the parent.
Camera AG: see the centre of flower 07/00 from 2478 to 2494. O is the wider view. V shows grey bloom at the lowest fork.
The fifth flush starts in the last spring of this timeline. Its later winter is outside the scene.
The old calendar and cameras, dry litter, released keys and profile grass remain.
The exact Windrows file is the parent. First Green was restored from the saved authoring record.
""")
for n in ('first_green.py','leader.py','first_green_utils.py','scale_buds.py','valves.py','flowering.py','cork.py','close_focus.py'):
    D.texts.new('First green | '+n).from_string((here/n).read_text())
s.frame_set(1);bpy.context.view_layer.update()
say('saving',len(s.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
say('saved',dst.stat().st_size)
