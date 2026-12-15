"""Measure each new remnant at its own fruit's retained upper ring.
Sample the initial connection, newly visible scar, bare vine and next spring.
No authored scene or runtime application is edited by this check."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector as V,Matrix
from collections import defaultdict
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Nodo')
src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
remnants=[o for o in s.objects if 'Nodo · fruit' in o]
assert len(remnants)==68
keep=set(remnants)
tests=defaultdict(list)
for o in sorted(remnants,key=lambda n:n.name):
 p=D.objects[o['Nodo · fruit']];c=p.parent
 assert o.parent==c and not o.constraints and len(o.data.vertices)==119 and len(o.data.polygons)==104
 assert (sum((v.co for v in p.data.vertices[:5]),V((0,0,0)))*.2 - V(o['Nodo · root'])).length<1e-7
 a=int(o['Nodo · drop'])
 assert a==p['Grain · transfer']
 for f,tag in ((a-1,'attached'),(a,'transfer'),(a+2,'exposed'),(a+21,'set'),(1092,'spring')):
    tests[f].append((o,p,tag))
 keep.add(p)
 while c:
    keep.add(c);c=c.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
data={}
for f in sorted(tests):
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
 for ob,p,tag in tests[f]:
    o=ob.evaluated_get(d);por=p.evaluated_get(d)
    if tag in ('attached','transfer'):assert o.hide_viewport and o.hide_render
    else:assert not o.hide_viewport and not o.hide_render
    node=o.parent
    donor=V(ob['Nodo · root'])
    expected=ob.matrix_basis@donor
    if tag in ('exposed','set','spring'):
        actual=node.matrix_world.inverted()@o.matrix_world@donor
        assert (actual-expected).length<.000003,(ob.name,f,list(actual),list(expected))
    if tag in ('attached','transfer'):
        local = p.matrix_parent_inverse @ por.matrix_basis @ donor
        pt=node.matrix_world.inverted()@por.matrix_world@donor
        dist=(local-expected).length*1000
        worlderr=(pt-expected).length*1000 if not por.hide_viewport else None
    else:dist=worlderr=None
    M=o.matrix_world;v=V(o['Nodo · direction'])
    coords=np.array([p.co[:]for p in o.data.vertices])
    pos=np.asarray(donor)
    radial=(coords-pos)@np.asarray(v)
    hello={'frame':f,'donor_root_mm':dist,
     'world_donor_offset_mm':worlderr,'donor_hidden':por.hide_viewport,
     'before_parent_coordinates':list(expected),'tip_above_base_mm':float(radial.max()*1e3),
     'scale':list(o.scale),'material_clock':list(o.color)}
    data.setdefault(ob.name,{})[tag]=hello
for key,v in data.items():
 assert set(v)=={'attached','transfer','exposed','set','spring'}
 assert v['transfer']['donor_root_mm']<.002,(key,v['transfer'])
 # The scar footprint holds still in its parent; skin heals toward the seat.
 c=V(v['transfer']['before_parent_coordinates'])
 assert all((V(x['before_parent_coordinates'])-c).length<.000003 for x in v.values())
 assert v['spring']['tip_above_base_mm']<=v['exposed']['tip_above_base_mm']*.63
o={'master_sha256':src,'scars':len(data),'dates_checked':len(tests),'samples':sum(len(t)for t in tests.values()),
   'root_offset_at_transfer_max_mm':max(x['transfer']['donor_root_mm'] for x in data.values()),'data':data,
   'scope':'Uses the actual original pedicel upper ring and its native parent. Root equality to the donor at handover and parent-space stability later. Remnants are art-directed irregular dried surfaces, not measured wound anatomy or a complete triangle-clearance test.'}
Path('mark-readback.json').write_text(json.dumps(o,indent=2))
assert max(x['transfer']['donor_root_mm']for x in data.values())<.002
print('MARK CHECK PASS',o['scars'],o['samples'],o['root_offset_at_transfer_max_mm'],flush=True)
