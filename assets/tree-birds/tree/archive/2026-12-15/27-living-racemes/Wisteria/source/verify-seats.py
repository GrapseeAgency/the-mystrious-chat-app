"""Independent evaluated contact and unchanged distal positions.
Reads the saved editable; changes its evaluation only, not the file."""
import bpy,numpy as np,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import defaultdict
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Musubi •')
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
P=Path(__file__).resolve().with_name('collar-plan.json');H=json.loads(P.read_text())['chosen']
o0=[o for o in s.objects if 'Musubi · wood seat' in o]
assert len(o0)==len(H)==s['Musubi · seated racemes']
sets=defaultdict(list);keep=set(o0)
def array(collection):
    v=np.empty(len(collection)*3,dtype='f');collection.foreach_get('co',v)
    return v.reshape(-1,3).astype('d')
def signed(tree,r):
    out=[]
    for p in r:
        p=V(p);h=tree.find_nearest(p);assert h[0]is not None
        out.append(float((p-h[0]).dot(h[1]))*1e3)
    return np.array(out)
for o in o0:
    formal=H[o.name];wood=D.objects[formal['host']]
    assert wood.name==o['Musubi · wood seat'] and o.parent==wood.parent
    assert len(o.data.vertices)==65 and len(o.modifiers)==1 and o.modifiers[0].name.startswith('Musubi')
    B=o.data.shape_keys
    assert B is not None and B.use_relative
    A=array(o.data.vertices)
    stable=A.copy();d=[]
    for k in list(B.key_blocks)[1:]:
        assert k.relative_key in B.key_blocks.values()
        offset=array(k.data)-array(k.relative_key.data);d.append((k,offset))
    outline=[list(p.vertices)for p in o.data.polygons[:7]]
    for t in formal['read_dates']:sets[t].append((o,wood,stable,d,outline))
    keep.add(wood)
for o in list(keep):
    p=o.parent
    while p:keep.add(p);p=p.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
results={}
def w(x,M):return x@M[:3,:3].T+M[:3,3]
for f,group in sorted(sets.items()):
    s.frame_set(f)
    dep=bpy.context.evaluated_depsgraph_get();shells={}
    for o,h,A,ds,outline in group:
        a=o.evaluated_get(dep);g=h.evaluated_get(dep)
        assert not a.hide_render and not g.hide_render and len(a.data.vertices)==65
        expected=A.copy()
        for k,delta in ds:expected+=delta*float(k.value)
        raw=array(a.data.vertices)
        max_tip=float(np.linalg.norm(raw[15:]-expected[15:],axis=1).max()*1e3)
        displacement=np.array(H[o.name]['arr'])
        err=float(np.linalg.norm(raw[:15]-expected[:15]-displacement,axis=1).max()*1e3)
        assert max_tip<.008 and err<.008,(o.name,f,max_tip,err)
        M=np.array(a.matrix_world)
        x=w(expected,M);y=w(raw,M)
        if h.name not in shells:
            site=w(array(g.data.vertices),np.array(g.matrix_world))
            mats=g.data.materials
            faces=[list(p.vertices)for p in g.data.polygons if not(mats and mats[p.material_index]and 'Bud scales'in mats[p.material_index].name)]
            shells[h.name]=BVHTree.FromPolygons(site.tolist(),faces)
        support=shells[h.name]
        B0=BVHTree.FromPolygons(x[:10].tolist(),outline);B1=BVHTree.FromPolygons(y[:10].tolist(),outline)
        prior=signed(support,x[:5]);final=signed(support,y[:5])
        old_r=signed(B0,x[10:15]);new_r=signed(B1,y[10:15])
        row={'frame':f,'flower_scale':float(np.linalg.norm(M[:3,0])),
             'old_ring_into_wood_mm':[float(prior.min()),float(prior.max())],
             'new_ring_into_wood_mm':[float(final.min()),float(final.max())],
             'old_rachis_inside_socket_mm':[float(old_r.min()),float(old_r.max())],
             'new_rachis_inside_socket_mm':[float(new_r.min()),float(new_r.max())],
             'distal_control_seats':50,'distal_control_error_mm':max_tip,'expected_basal_displacement_error_mm':err}
        results.setdefault(o.name,[]).append(row)
    print('FRAME',f,len(group),flush=True)
data=[item for series in results.values()for item in series]
lead='A · arm2.side2.shoot1__n6__raceme__9'
assert lead in results
r={'master_sha256':sha,'racemes':len(results),'raceme_dates':len(data),'untouched_distal_positions':sum(q['distal_control_seats']for q in data),
   'unchanged_distal_max_error_mm':max(q['distal_control_error_mm']for q in data),
   'fitted_basal_max_error_mm':max(q['expected_basal_displacement_error_mm']for q in data),
   'lead':lead,'lead_dates':results[lead],'records':results,
   'scope':'Signed nearest-face measurements of the first five rim points and their original woody support, and of the second ring mating into the original socket. Distal source morphs and position witnesses unchanged; not a universal collision or new-year simulation.'}
Path('raceme-readback.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
print('RACEME READBACK',r['racemes'],r['raceme_dates'],r['untouched_distal_positions'],r['unchanged_distal_max_error_mm'],flush=True)
print('HERO',[(p['frame'],p['old_ring_into_wood_mm'],p['new_ring_into_wood_mm'],p['old_rachis_inside_socket_mm'],p['new_rachis_inside_socket_mm'])for p in r['lead_dates']],flush=True)
