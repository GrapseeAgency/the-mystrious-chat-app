"""Open the saved .blend with --disable-autoexec and sample evaluated geometry."""
import bpy,sys,json,hashlib,math
import numpy as np
from pathlib import Path
from collections import Counter
s=bpy.context.scene
root=next(o for o in s.objects if o.get('source_organ_id')==s['tree_root_id'])
wood={o['source_organ_id']:o for o in s.objects if o.get('kind')=='source-wood'}
leaves={o['source_organ_id']:o for o in s.objects if o.get('kind')=='source-leaf'}
assert len(wood)==2889 and len(leaves)==3678
assert not [x for x in bpy.utils.blend_paths(absolute=False,packed=False,local=True) if x]
assert not [x for x in bpy.data.texts if x.use_module]
assert not [o for o in bpy.data.objects if o.library]
g=bpy.context.evaluated_depsgraph_get();rec=[]
def inspect_source():
    s.frame_set(1)
    for o in wood.values():
        o1=o.evaluated_get(g);assert o.data.shape_keys.key_blocks['Annual cambium'].value==0.
        a=np.empty(len(o.data.vertices)*3,dtype='f');b=np.empty_like(a)
        o.data.vertices.foreach_get('co',a);o1.data.vertices.foreach_get('co',b)
        assert np.max(np.abs(a-b))<1.e-7
    assert all(o.scale.x>0. and not o.hide_render for o in leaves.values())
inspect_source()
for f in (1,80,116,152,203,390,577,752,794,803,815,837,869,941):
    s.frame_set(f);r=root.evaluated_get(g)
    V=[v.co.copy() for v in r.data.vertices[:16]]
    dia=sum((a-b).length for a,b in zip(V,V[8:]))/8
    count=Counter();alive=Counter()
    for di in g.object_instances:
        if not di.is_instance:continue
        nm=di.object.name
        if nm.startswith('Leaf ·'):
            count['all_generated_blades']+=1
            if di.matrix_world.translation.z>.10:count['generated_above_10cm']+=1
        elif nm.startswith(('Bud |','Acer | cohort stations','Acer | renewal on source')):count['axillary_buds']+=1
        else:count[nm[:30]]+=1
    src=sum(not o.hide_render and o.scale.x>.00005 for o in leaves.values())
    rec.append(dict(frame=f,mean_root_diameter_m=round(dia,7),source_leaf_objects_visible=src,**count))
    print('AUDIT',json.dumps(rec[-1]),flush=True)
radii=[x['mean_root_diameter_m'] for x in rec]
assert all(b>=a for a,b in zip(radii,radii[1:]));assert radii[-1]>radii[0]*5
assert rec[0].get('all_generated_blades',0)==0 and rec[0]['source_leaf_objects_visible']==3678
assert rec[7].get('all_generated_blades',0)>16000
assert rec[11].get('generated_above_10cm',0)==0
assert rec[-1].get('all_generated_blades',0)>16000
out=Path(sys.argv[sys.argv.index('--')+1])
out.write_text(json.dumps(dict(version=bpy.app.version_string,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
   source_leaf_objects=len(leaves),source_wood_objects=len(wood),new_shoots=s['added_shoots'],new_point_stations=s['renewal_stations'],
   scene_scripts_autorun=False,external_dependencies=[],sampled_frames=rec,limitations='Discrete dependency-graph samples. Blade counts include in-flight and settled litter unless a height condition is stated. This is not a swept-intersection or load audit.'),indent=2))
