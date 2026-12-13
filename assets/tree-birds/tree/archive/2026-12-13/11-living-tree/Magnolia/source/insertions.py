"""Check inserted young wood and sockets in the evaluated orchard.
Run using source/REPRODUCE.md.
"""
import bpy,numpy as np,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=s
first=s.objects['trunk'];sides=s.objects['Field / Feather shoots']
def ev(o,g):return o.evaluated_get(g)
def geo(obj,g):
    ob=ev(obj,g);p=ob.data
    xyz=np.empty(len(p.vertices)*3,dtype='f');p.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape(-1,3)
    M=np.array(ob.matrix_world)
    pts=(xyz@M[:3,:3].T)+M[:3,3]
    return BVHTree.FromPolygons(pts,[tuple(i.vertices) for i in p.polygons]),pts
def fcast(bh,pt):
    # Short ray from a candidate point through the wood.
    axis=Vector((.7513,-.8484,.6221)).normalized()
    start=Vector(pt);hit=0
    for i in range(22):
        contact,norm,_,t=bh.ray_cast(start,axis)
        if contact is None:break
        hit+=1;start=contact+axis*.000001
    return bool(hit%2)
def outside(bh,pt):
    _,_,_,r=bh.find_nearest(Vector(pt))
    return 0. if fcast(bh,pt) else round(r*1000,3)
samples=[]
for day in (78,103,111,116,119,121,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,138,140,142,144,146,148,150,154,157,162,166,171,176,182,186,191,197,207,246):
    s.frame_set(1144+day);g=bpy.context.evaluated_depsgraph_get()
    wood,pts=geo(first,g);shoots,v=geo(sides,g)
    heel=v.reshape(-1,28,10,3).mean(axis=2)[:,0]
    errors=[];vanes=[];other=[]
    for inst in g.object_instances:
        if not inst.is_instance:continue
        if not inst.object.name.startswith('Blade '):continue
        point=inst.matrix_world.translation
        dx=min(outside(wood,point),outside(shoots,point))
        if inst.parent.name.endswith('Nursery flush'):
            errors.append(dx)
            if dx>.59:vanes.append([inst.object.name.split()[1],dx,[round(float(f),4)for f in point]])
        else:other.append(dx)
    q=dict(day=day,blades=len(errors),heel_to_stem_mm=[outside(wood,t)for t in heel],max_nursery_outside_mm=max(errors or [0]),max_other_mm=max(other or [0]),above_threshold=vanes,extra_leaf_carriers=len(other))
    samples.append(q)
    print('ATTACH',day,len(errors),q['heel_to_stem_mm'],q['max_nursery_outside_mm'],q['max_other_mm'],vanes,flush=True)
print('Total',sum(q['blades']for q in samples))
(d/'insertions.json').write_text(json.dumps(dict(SHA256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),scope='Sampled world-coordinate insertion of young shoot heels and nursery petiole pivots on the first orchard stem and its two laterals, using evaluated viewport surfaces. Odd ray parity within wood counts as zero. No claims about surface intersections farther along the leaf or other years.',samples=samples),indent=2)+'\n')

