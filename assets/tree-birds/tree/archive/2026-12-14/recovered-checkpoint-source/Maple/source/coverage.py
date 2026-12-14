"""Measure closed bark coverage on the saved, wind-evaluated axes.
Compare against a temporary second copy of each sleeve with only the extra
Undercurrent offsets muted. Both versions see the identical moving wood.
The check does not change the saved file.
"""
from pathlib import Path
import bpy,sys,numpy as np,json,hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=bpy.data;C=D.collections;s=bpy.context.scene
out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
new=[next(o for o in s.objects if o.name.startswith('Cambium | fluted collar'))]+sorted([o for o in s.objects if o.name.startswith('Silver branch')],key=lambda o:o.name)
paths=[o['leader_organs'if k==0 else'axes'].split(',') for k,o in enumerate(new)]
records=json.loads(D.texts['One Bark | four sleeves'].as_string())
assert len(new)==4 and sum(map(len,paths))==114
controls=[]
for i,o in enumerate(new):
    assert o['periderm_routes'].split(',')==paths[i]
    temp=o.copy();temp.data=o.data.copy();s.collection.objects.link(temp)
    assert temp.data.shape_keys!=o.data.shape_keys
    listed=records[o.name]['rows']
    for row in listed:
        key=temp.data.shape_keys.key_blocks[row['layer']]
        assert not key.mute
        key.mute=True
    controls.append(temp)
assert len([ob for ob in W.values() if ob.data.attributes.get('bark_birth')])==2889
assert len([ob for ob in W.values() if ob.data.attributes.get('grey_branch')])==372
assert not [i for i in D.texts if i.use_module]
for o in W.values():
    a=o.data.attributes['bark_birth'].data
    assert abs(a[0].value-100.-o['spring_frame'])<.0003
    assert abs(a[-1].value-100.-o['tip_frame'])<.0003
g=bpy.context.evaluated_depsgraph_get()
def vertices(ob):
    d=ob.evaluated_get(g)
    a=np.empty(len(d.data.vertices)*3,'f');d.data.vertices.foreach_get('co',a)
    return a.reshape(-1,16,3)@np.asarray(d.matrix_world.to_3x3()).T+np.asarray(d.matrix_world.translation)
def inspect(o,centres,points):
    assert o.matrix_world.is_identity
    surface=BVHTree.FromObject(o,g,deform=True,cage=False)
    cover=[];miss=0
    for a,b in zip(centres,points):
        r=Vector(b-a)
        hit,normal,face,d=surface.ray_cast(Vector(a),r.normalized(),2.)
        if d is None:miss+=1
        else:cover.append((d-r.length)*1000)
    c=np.asarray(cover)
    return dict(samples=len(points),rays_without_intersection=miss,breakthroughs=int(np.sum(c<-.05)),
        within_tolerance=int(np.sum(c>=-.05)),max_breakthrough_mm=round(float(max(0,-c.min())),4),
        median_clearance_mm=round(float(np.median(c)),5),smallest_clearance_mm=round(float(np.min(c)),5))
report={}
for f in [905,949,1029,1129,1260,1389,1450,1571,1669,1749,1789,1801,1848,1929,2015,2080,2150,2190,2240,2377,2469,2546,2596,2645,2690]:
    s.frame_set(f);rows=[]
    for i,route in enumerate(paths):
        if i>0 and f<1749:continue
        # Test all 16 rays of each cross section in the lower 1.25 m
        # of the leader. Exclude its open ends. On the three side arms,
        # check the first 8 internodes, except the union's open end.
        if i:
            fraction=route[1:9];rings=np.vstack([vertices(W[q]) for q in fraction])
        else:
            rings=np.vstack([vertices(W[q]) for q in route])
            xyz=rings.mean(1)
            mask=(xyz[:,2]>=.075)&(xyz[:,2]<=1.325)
            rings=rings[mask]
        points=rings.reshape(-1,3)
        ctr=np.repeat(rings.mean(1),16,axis=0)
        before=inspect(controls[i],ctr,points)
        after=inspect(new[i],ctr,points)
        row=dict(name=new[i].name,before=before,after=after)
        rows.append(row)
        print('SCOPE',f,i,len(ctr),before['breakthroughs'],after['breakthroughs'],after['rays_without_intersection'],after['smallest_clearance_mm'],flush=True)
    report[f]=rows
for o in controls:D.objects.remove(o,do_unlink=True)
fpath=Path(D.filepath)
verified=dict(sha256=hashlib.sha256(fpath.read_bytes()).hexdigest(),source_sha256=s['parent_maple_sha256'],
    closures=s['sleeve_fits'],stems=s['bark_organs'],age_textured_axes=s['bark_main_axes'],stages=report,
    method='Sixteen rays from each original woody ring centre through its own vertices toward its assigned outer sheath, via evaluated Blender BVHs. A breakthrough is an inner vertex over 0.05 mm farther from the centre than the first outer surface intersection. Ray misses are separate. Main: ring centres between 75 mm and 1325 mm world height. Arms: second to ninth source organs inclusive. Old is a temporary duplicate of the saved skin with its new offsets muted. The immediate fork, distal tips and unprobed wood have no guarantee. Not a watertightness test.')
(out/'coverage.json').write_text(json.dumps(verified,indent=2))
assert report[1801][0]['before']['breakthroughs']>2000
for t,items in report.items():
    for row in items:assert row['after']['breakthroughs']+row['after']['rays_without_intersection']==0,(t,row['name'])
print('PASS',len(report),sum(rows[0]['after']['samples']for rows in report.values()),flush=True)

