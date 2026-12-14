"""Continue the exact Side Veins file as a new master. Never overwrite it."""
from pathlib import Path
import bpy,sys,hashlib,time,json
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from first_green_utils import *
import bud_forms,bud_nodes,bud_joins,bud_lenses
s=bpy.context.scene;start=time.perf_counter()
def note(*a):print('PAIRED',round(time.perf_counter()-start,2),*a,flush=True)
old=Path(D.filepath).resolve();out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert old!=out and not out.exists()
digest=hashlib.sha256(old.read_bytes()).hexdigest()
assert digest=='227c525ad42aa8ae96c049576b40e746db4fb2c3ff112e9fd09fccc46602bd23'
assert s.frame_end==2772 and s['fg_shoot_count']==216 and s['fg_tip_leaves']==1728
assert s.camera.name.startswith('F ·') and s['sv_study']==10
note('verified',digest,len(s.objects))
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
s['predecessor_of_side_veins']=s['parent_maple_sha256'];s['parent_maple_sha256']=digest
s['pb_base_commit']='f3a32da8d23fbfb709ea8f8320df9ddbe3ada219'
s['pb_record']='A summer bud grows between each new petiole and the same wood. The fifth summer ends before any of these buds opens.'
s.name='Maple | Paired Buds'
folder=D.collections.new('26 | Opposite · where the twig thickens')
s.collection.children.link(folder)
forms=bud_forms.make(s);note('scales',[(q.name,len(q.data.vertices))for q in forms])
field=bud_nodes.make(s,folder,forms);note('paired sockets',len(field.data.vertices))
bud_joins.make(s,folder);note('flowers')
s.frame_set(2772)
bpy.context.view_layer.update()
g=bpy.context.evaluated_depsgraph_get();ev=field.evaluated_get(g)
counts={f:0 for f in forms}
for ins in g.object_instances:
    if not ins.is_instance or not ins.parent or ins.parent.original!=field:continue
    ob=ins.object.original
    if ob in counts:counts[ob]+=1
note('current bud and node counts',list(counts.values()))
assert list(counts.values())==[648,216,1296,432]
focus=D.collections.new('28 | Opposite · field lenses');s.collection.children.link(focus)
bud_lenses.make(s,focus);note('framing')
s.render.filepath='//frames/Paired-Buds-'
for n,t in [('AQ | The flower neck',2486),('AR | A fork under the spray',2491),('AN | At the second pair',2705),('AO | Between leaf and wood',2761),('AP | Paired points',2772)]:
    s.timeline_markers.new(n,frame=t)
D.texts.new('Opposite | opening the file').from_string("""At frame 2772 choose AO or AP. Two small buds sit beside the last pair of leaves.
Follow the same branch back to 2687 with AN. The first scales separate with an
opening leaf. In summer, new red buds form in its axils. This is not a loop.
AS frames a spring spray. AQ looks behind the sepals, AR towards its wood.
The existing camera F still follows the complete tree from frame 1.
No original wood axes were removed. The added modifiers use geometry nodes,
without drivers, hidden caches, plug-ins, or loading a second linked scene.
Collection 26 holds the shoulders and bud seats. Collection 27 contains four
shared, hidden geometry guides; collection 28 contains observation cameras.
""")
for n in ('paired_buds.py','bud_forms.py','bud_nodes.py','bud_joins.py','bud_lenses.py','first_green_utils.py'):
    D.texts.new('Opposite | '+n).from_string((src/n).read_text())
note('saving',len(s.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
note('saved',out.stat().st_size)

