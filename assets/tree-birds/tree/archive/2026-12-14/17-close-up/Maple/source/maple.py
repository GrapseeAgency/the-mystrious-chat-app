"""Continue the exact First Green file in a new Blender master. Never overwrite it."""
from pathlib import Path
import bpy,sys,hashlib,time,json
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from first_green_utils import *
import side_veins,edge_pattern,tissue_age,new_views
import numpy as np
s=bpy.context.scene;start=time.perf_counter()
old=Path(D.filepath).resolve();out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert old!=out and not out.exists()
digest=hashlib.sha256(old.read_bytes()).hexdigest()
assert digest=='6c2b50dff3ea0b6ea130e0942e434aa3840f21e2fc12de4acb335b43b7dfad0c'
assert s.frame_end==2772 and s['fg_shoot_count']==216 and s['fg_tip_leaves']==1728
assert s.camera.name.startswith('F ·')
def note(*a):print('VEINS',round(time.perf_counter()-start,2),*a,flush=True)
note('verified',digest,len(s.objects))
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
s['predecessor_of_first_green']=s['parent_maple_sha256'];s['parent_maple_sha256']=digest
s['sv_base_commit']='c4071cea0ba63260de63aff84a58130097e63391'
s['sv_start']='First Green continued in place, saved under a new name.'
s.name='Maple | Side Veins'
side_veins.make(s);note('margin and surface')
tissue_age.make(s);note('wood and flower')
new_views.make(s);note('framing')
s.render.filepath='//frames/Side-Veins-'
s.timeline_markers.new('AL | Stamen and sepal',frame=2486)
s.timeline_markers.new('AJ | The red rim',frame=2596)
s.timeline_markers.new('AN | The second leaf pair',frame=2708)
s.timeline_markers.new('AK | Summer wood',frame=2764)
D.texts.new('Side Veins | opening the file').from_string("""Start in AJ at 2596. Compare that site at 2561, 2606, 2645 and 2693.
AH and AD are the earlier wide and unfolding views. AL is the flower at 2486.
AN is attached to the growing wood itself, at the second opposed pair on shoot 16.
Use it from frames 2685 to 2772. AK holds the entire run between the first pairs.
AM is a closer look at the bark. The original camera F still follows the whole tree.
The editable, early meshes and all First Green actions are retained. Turn off the
Side Veins modifier on a leaf template to inspect the old raw control mesh.
The hidden construction collection contains geometry guides and is not a plant.
""")
for n in ('maple.py','edge_pattern.py','side_veins.py','tissue_age.py','new_views.py','first_green_utils.py'):
    D.texts.new('Side Veins | '+n).from_string((src/n).read_text())
def quick():
    # Both variants must evaluate before a save. Inspect the actual modifier, not a rest copy.
    template=first(D.objects,'Leaf · seven lobes · 17')
    old=next(o for o in D.collections['21 | In the litter · nineteen folded fans'].objects if o['from_lamina']==template.name)
    items=[]
    for ob in (template,old):
        p=ob.copy();s.collection.objects.link(p)
        p.hide_viewport=False;p.hide_set(False)
        q=ob.copy();s.collection.objects.link(q)
        q.hide_viewport=False;q.hide_set(False)
        q.modifiers.remove(q.modifiers[-1]);items.append((ob,p,q))
    s.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    table=edge_pattern.create()
    def sampled(dup):
        ev=dup.evaluated_get(dg);geo=ev.data
        print('QUICK',dup.name,len(geo.vertices),len(geo.polygons),[u.name for u in geo.attributes][:15],[m.name if m else None for m in geo.materials],flush=True)
        arr=np.empty(len(geo.vertices)*3,'f');geo.vertices.foreach_get('co',arr);return arr.reshape(-1,3)
    for ob,p,q in items:
        raw_guide=read(ob,'sv_guide')
        actual=sampled(p);cage=sampled(q)
        expected=edge_pattern.sample(cage,raw_guide,table)
        assert actual.shape==expected.shape
        dist=np.max(np.linalg.norm(actual-expected,axis=1))
        note('stencil difference',ob.name,float(dist));assert dist<2.e-5,dist
        assert p.evaluated_get(dg).data.attributes.get('palmate_ray')
    for ob,p,q in items:
        D.objects.remove(p,do_unlink=True);D.objects.remove(q,do_unlink=True)
    bpy.context.view_layer.update()
quick()
note('saving',len(s.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
note('saved',out.stat().st_size)

