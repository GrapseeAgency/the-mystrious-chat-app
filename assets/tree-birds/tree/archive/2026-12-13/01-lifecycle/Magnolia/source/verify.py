"""Read-only check on a freshly reopened Magnolia.blend; no external input is needed."""
import bpy, json, math, hashlib, sys, numpy as np
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector as V
base=Path(bpy.data.filepath).resolve().parent
s=bpy.context.scene
assert s.name.startswith('01 ') and s.frame_current==492 and s.camera.name.startswith('Portrait')
assert not bpy.data.libraries and not [im for im in bpy.data.images if im.filepath]
assert len(bpy.data.scenes)==3
old=next(sc for sc in bpy.data.scenes if sc.name.startswith('02 '));library=next(sc for sc in bpy.data.scenes if sc.name.startswith('03 '))
assert len(old.objects)==611 and len(library.objects)==38
items={o.name:o for o in s.objects if o.get('V67 ID')}
assert len(items)==1016
assert all(o.get('support')=='soil' or o.parent.name==o.get('support') for o in items.values())
assert all(o.data.shape_keys and not o.data.shape_keys.use_relative for o in items.values())
meta=json.loads(bpy.data.texts['Station index • JSON'].as_string())
assert len(meta['Leaf'])==len(set(meta['Leaf']))==23643
assert len(meta['Flower and bud'])==len(set(meta['Flower and bud']))==1796
def sample(frame):
    s.frame_set(frame)
    d=bpy.context.evaluated_depsgraph_get()
    # Capture positions from Blender's evaluated world matrices, after actual node instancing.
    groups=defaultdict(list)
    for inst in d.object_instances:
        if not inst.is_instance:continue
        k=inst.object.name.split()[0]
        xyz=inst.matrix_world.translation.copy();assert all(math.isfinite(q) for q in xyz)
        groups[k].append(xyz)
    return groups
report={'blender':bpy.app.version_string,'opened':Path(bpy.data.filepath).name,'SHA256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'originalSceneObjects':len(old.objects),'templateMeshes':len(library.objects),'persistentWoodObjects':len(items),'namedParents':sum(o['support']!='soil' for o in items.values()),'linkedLibraries':len(bpy.data.libraries),'evaluatedInstances':{}}
frame_data={}
for fr in [1,6,11,31,71,111,151,191,231,338,399,415,471,488,492,530,551,596,704,714,733,764]:
    result=sample(fr);counts={k:len(v) for k,v in result.items()}
    if fr in [596,764]:frame_data[fr]=result
    report['evaluatedInstances'][fr]=counts
    print('EVALUATED',fr,counts,flush=True)
r=report['evaluatedInstances']
assert r[1]=={'Blade':8} and r[231]==r[596]=={'Blade':22759} and r[492]=={'Cup':1771} and r[764]==r[399]=={'Bud':1796}
assert r[1]['Blade']<r[31]['Blade']<r[71]['Blade']<r[111]['Blade']<r[151]['Blade']<r[191]['Blade']<r[231]['Blade']
# Extract each keyed control cage from the reopened scene. Only the smoothing modifiers
# on the major branches are muted for these numerical centerline measurements in memory.
for o in items.values():
    for m in o.modifiers:m.show_viewport=False
def cage(o,d):
    e=o.evaluated_get(d);sectors=(28,16,11,8,6)[o['branch order']];me=e.data
    pts=np.empty((len(me.vertices)*3),dtype='f');me.vertices.foreach_get('co',pts)
    ring=pts.reshape(-1,sectors,3);c=ring.mean(1)
    return [e.matrix_world@V(q) for q in c]
def dist(p,axis):
    v=1e9
    for a,b in zip(axis[:-1],axis[1:]):
        delta=b-a;t=max(0,min(1,(p-a).dot(delta)/max(1.e-14,delta.length_squared)))
        v=min(v,(a+delta*t-p).length)
    return v
report['ageCages']={}
for age in range(2,26):
    fr=1+(age-2)*10;s.frame_set(fr);deps=bpy.context.evaluated_depsgraph_get()
    paths={name:cage(o,deps) for name,o in items.items() if o['first sampled age']<=age}
    offsets={name:dist(pts[0],paths[items[name]['support']]) for name,pts in paths.items() if name!='trunk'}
    report['ageCages'][age]={'count':len(paths),'tipHeightM':round(max(p.z for path in paths.values() for p in path),4),'maxRootToParentAxisMm':round(max(offsets.values(),default=0.)*1000,4)}
    assert max(offsets.values(),default=0)<.01
assert len(paths)==1016
# Point order follows the unhashed V67 station index. Select only the still-active mature leaves.
leaf=s.objects['Leaf • living calendar'];attr=leaf.data.attributes
ids=[n for i,n in enumerate(meta['Leaf']) if attr['retire'].data[i].value>25]
def error(pts,ids):
    assert len(pts)==len(ids)
    samples=[dist(p,paths[name.split(':')[0]]) for p,name in zip(pts,ids)]
    return {'number':len(pts),'medianDistanceMm':round(float(np.median(samples))*1000,5),'maxDistanceMm':round(max(samples)*1000,5),'countOver1Mm':sum(x>.001 for x in samples)}
report['matureRootToNamedSupportCage']={'summer':error(frame_data[596]['Blade'],ids),'winter':error(frame_data[764]['Bud'],meta['Flower and bud'])}
report['scope']='World-space instance-root and pre-subdivision woody centerline checks at the specified poses. Not an all-frame intersection, mechanical, horticultural or app performance certificate.'
print(json.dumps(report['matureRootToNamedSupportCage']),flush=True)
(base/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
