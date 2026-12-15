"""Native readback of same old tube, independent bud islands and real support.
Nothing is authored or saved by this reader."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from collections import defaultdict
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Fushi •')
with open(D.filepath,'rb')as f:source_sha=hashlib.file_digest(f,'sha256').hexdigest()
oldest=[o for o in s.objects if 'Fushi · original support'in o]
noutput=s['Fushi · edited wood islands']
assert len(oldest)==noutput and noutput>0
keep=set(oldest)
checks=defaultdict(list)
ws=['Whip · arm2.side2.shoot1','Axil · arm2.side2.shoot1/n6']
plan=Path(__file__).resolve().with_name('seat-plan.json')
data=json.loads(plan.read_text())['selection']
for o in oldest:
    a=data[o.name]
    d=D.objects[o['Fushi · original support']]
    assert d==D.objects[a['original_support']] and o.parent==d.parent
    n=o['Fushi · axis sides'];count=o['Fushi · woody vertices']
    assert len(o.data.vertices)-count==o['Fushi · unchanged bud vertices']
    assert len(o.modifiers)==1 and o.modifiers[0].node_group.name.startswith('Fushi · round old wood')
    keep.add(d)
    for t,_,_ in a['times']:checks[t].append((o,d,n,count))
for o in list(keep):
    p=o.parent
    while p:keep.add(p);p=p.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def array(o):
    z=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',z)
    return z.reshape(-1,3).astype('d')
def W(a,o):
    w=np.array(o.matrix_world);return a@w[:3,:3].T+w[:3,3]
def signed(B,rows):
    result=[]
    for pt in rows:
        pt=V(pt);q=B.find_nearest(pt)
        assert q[0]is not None
        result.append(float((pt-q[0]).dot(q[1]))*1e3)
    return np.array(result)
target={}
for f,events in sorted(checks.items()):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();cache={}
    for o,p,n,m in events:
        a=o.evaluated_get(dg);b=p.evaluated_get(dg)
        assert not a.hide_render and not b.hide_render
        A=array(o);Q=array(a)
        axial=a.data.attributes['Fushi · old basal station']
        masks=np.empty(len(Q),dtype='f');axial.data.foreach_get('value',masks)
        keep0=Q[masks<-.5]
        assert len(keep0)==len(A)-m,(o.name,f,len(keep0),len(A)-m)
        chain=KDTree(len(keep0))
        for i,q in enumerate(keep0):chain.insert(V(q),i)
        chain.balance()
        err=max(chain.find(V(q))[2]for q in A[m:])*1e3 if len(keep0) else 0.
        assert err<.0003,(o.name,f,err)
        if p not in cache:
            Z=W(array(b),b);cache[p]=BVHTree.FromPolygons(Z.tolist(),[list(f.vertices)for f in b.data.polygons])
        B=cache[p];old=signed(B,W(A[:n],a))
        cap=a.data.attributes['Fushi · original base cap'];assert cap.domain=='FACE'
        weights=np.empty(len(a.data.polygons),dtype=np.bool_);cap.data.foreach_get('value',weights)
        ids={y for x in np.flatnonzero(weights)for y in a.data.polygons[int(x)].vertices}
        assert ids and max(masks[i]for i in ids)<.32,(o.name,f,sorted(ids))
        base_points=Q[sorted(ids)]
        new=signed(B,W(base_points,a))
        offset=np.empty(len(A)*3,dtype='f')
        o.data.attributes['Fushi · seated offset'].data.foreach_get('vector',offset)
        old_corner=A[:n]+offset.reshape(-1,3)[:n]
        cap_tree=KDTree(len(base_points))
        for it,q in enumerate(base_points):cap_tree.insert(V(q),it)
        cap_tree.balance()
        pin_error=max(cap_tree.find(V(q))[2]for q in old_corner)*1e3
        assert len(new)>n,(o.name,f,len(new))
        # The starting cage's control data did not change. A lower outermost
        # signed distance is evidence of seating, not a full collision solve.
        v=dict(frame=f,subdivided_wood_positions=int(len(Q)-len(keep0)),frozen_bud_positions=len(keep0),frozen_bud_error_mm=err,
            prior_root_mm=[float(old.min()),float(old.max())],new_root_mm=[float(new.min()),float(new.max())],
            prior_outward=int((old>.0005).sum()),new_outward=int((new>.0005).sum()),new_root_witnesses=len(new),root_ring_pin_error_mm=pin_error)
        target.setdefault(o.name,[]).append(v)
for name in ws:
    print('FEATURE',name,[(q['frame'],q['prior_root_mm'],q['new_root_mm'])for q in target.get(name,[])],flush=True)
report={'master_sha256':source_sha,'wood_sites':len(target),'observations':sum(map(len,target.values())),
    'untouched_bud_vertex_samples':sum(x['frozen_bud_positions'] for q in target.values()for x in q),
    'maximum_held_base_ring_error_mm':max(x['root_ring_pin_error_mm'] for q in target.values()for x in q),
    'maximum_bud_error_mm':max(x['frozen_bud_error_mm'] for q in target.values()for x in q),
    'site_dates':target,'scope':'Nearest triangle distances for each tagged base cap of the edited native ring and its named original support, with sign given by that support face. Existing small bud islands are independently checked at their own unchanged local positions. Not generic mesh/material collision or new seasonal simulation.'}
Path('tissue-readback.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('READBACK',report['wood_sites'],report['observations'],report['untouched_bud_vertex_samples'],report['maximum_bud_error_mm'],flush=True)
