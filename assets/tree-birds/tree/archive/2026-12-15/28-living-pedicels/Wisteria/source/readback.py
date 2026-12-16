"""Independent native inspection of evaluated pedicel bends and untouched endpoints."""
import bpy,hashlib,json,numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
from collections import Counter
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Fusa •')
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
root=Path(__file__).resolve().parent
a=json.loads((root/'pedicel-plan.json').read_text())
q=[o for o in s.objects if 'Fusa · old flower axis'in o]
assert len(q)==len(a['chosen'])==s['Fusa · pedicels fitted']
roles={o.name:o['Fusa · amount of refinement'] for o in q}
selected=[d for d in a['chosen']if d['hero']]
seen={d['name']for d in selected}
for prefix in ('A','B'):
    for lv in (1,2):
        for pool in sorted([d for d in a['chosen']if d['axis'].startswith(prefix) and d['level']==lv and d['name']not in seen],key=lambda v:hashlib.sha256(v['name'].encode()).hexdigest())[:90]:
            selected.append(pool);seen.add(pool['name'])
keep={o for o in s.objects if o.name.startswith('Fusa · ')and o.name.endswith('-station construction tube')};assert len(keep)==2
original={}
def basis(x):
    q=np.empty(len(x)*3,dtype='f');x.foreach_get('co',q)
    return q.reshape(-1,3).astype('d')
for d in selected:
    o=D.objects[d['name']];assert roles[o.name]==d['level'] and o.parent.name==d['axis']
    assert len(o.modifiers)==1 and len(o.data.vertices)==157
    m=o.data;K=m.shape_keys;assert K.use_relative
    old=basis(m.vertices);morph=[]
    for k in list(K.key_blocks)[1:]:
        morph.append((k,basis(k.data)-basis(k.relative_key.data)))
    original[o]=(old,morph,d);keep.add(o)
    while o.parent:
        o=o.parent;keep.add(o)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def metric(rows):
    u=np.diff(rows,axis=0);m=np.linalg.norm(u,axis=1)
    assert min(m)>1.e-9,m
    a=(u[:-1]*u[1:]).sum(1)/np.maximum(m[:-1]*m[1:],1e-16)
    return float(np.max(np.degrees(np.arccos(np.clip(a,-1.,1.))))),float(m.sum()*1e3)
def closest(cur,ref):
    dd=KDTree(len(cur))
    for i,p in enumerate(cur):dd.insert(V(p),i)
    dd.balance()
    return max(dd.find(V(r))[2]for r in ref)*1e3
r={}
counts=Counter()
for f in (197,272,362,422,517,570,599,624,646,660,668,679,696,704,718,730,749,770,1006,1024,1040,1054,1068,1083,1092):
    s.frame_set(f);de=bpy.context.evaluated_depsgraph_get()
    for o,(B,keys,d) in original.items():
        a=o.evaluated_get(de)
        if a.hide_render or a.scale[0]<.09:continue
        A=B.copy()
        for k,delta in keys:A+=float(k.value)*delta
        Z=basis(a.data.vertices);x=np.empty(len(Z),dtype='f')
        att=a.data.attributes['Fusa · same flower stem station']
        assert att.domain=='POINT'
        att.data.foreach_get('value',x)
        # Face-domain separation can carry a handful of old loose points
        # through the inverted branch. Compare the actual flower surfaces,
        # plus every original body point, rather than assuming no loose data.
        body=np.flatnonzero(x<-1.)
        original_faces=list(o.data.polygons[8:])
        live_faces=[p for p in a.data.polygons if all(x[i]<-1. for i in p.vertices)]
        assert len(live_faces)==len(original_faces),(o.name,f,len(live_faces),len(original_faces))
        assert all(len(p.vertices) in {len(q.vertices)for q in original_faces} for p in live_faces)
        old_used=sorted({i for p in original_faces for i in p.vertices})
        used=sorted({i for p in live_faces for i in p.vertices})
        untouched=max(closest(Z[body],A[12:]),closest(A[old_used],Z[used]),closest(Z[used],A[old_used]))
        extra=set(body)-set(used)
        visible={i for p in a.data.polygons for i in p.vertices}
        assert not extra&visible
        if len(body)>145 and not r:
            print('BODY',o.name,f,len(body),len(used),len(old_used),len(extra),flush=True)
        v=Z[x>=-.01]
        pin=closest(v,A[[0,1,2,3,8,9,10,11]])
        assert untouched<.008 and pin<.008,(o.name,f,untouched,pin)
        param=x[x>=-.01];labels=np.unique(np.round(param,6))
        assert len(labels)==(5 if d['level']==1 else 9),(o.name,f,list(labels))
        after=np.stack([v[abs(param-t)<.000002].mean(0)for t in labels])
        radius=np.empty(len(Z),dtype='f')
        a.data.attributes['Fusa · intended skin radius'].data.foreach_get('value',radius)
        rr=radius[x>=-.01]
        radius_error=[];actual_r=[]
        for t in labels[1:-1]:
            ids=abs(param-t)<.000002
            rad=np.linalg.norm(v[ids]-v[ids].mean(0),axis=1)
            assert len(rad)==8,(o.name,t,len(rad))
            radius_error.extend(np.abs(rad-rr[ids])*1e3)
            actual_r.extend(rad*1e3)
        radial_error=float(max(radius_error))
        assert radial_error<.002,(o.name,f,radial_error)
        one,len0=metric(A[:12].reshape(3,4,3).mean(1))
        two,len1=metric(after)
        row=dict(frame=f,new_sections=len(labels),bend_deg_before=one,bend_deg_after=two,
          path_mm_before=len0,path_mm_after=len1,largest_radius_error_mm=radial_error,minimum_actual_radius_mm=float(min(actual_r)),maximum_actual_radius_mm=float(max(actual_r)),root_and_calyx_pin_error_mm=pin,unmodified_petal_and_calyx_error_mm=untouched)
        r.setdefault(o.name,[]).append(row)
        counts[f]+=1
    print('SAMPLED',f,counts[f],flush=True)
review=[d for body in r.values()for d in body]
assert review
v={'master_sha256':sha,'authored_pedicels':len(roles),'sampled_stalks':len(r),'whole_date_observations':len(review),
  'held_base_and_calyx_samples':len(review)*8,'unchanged_petal_and_calyx_samples':len(review)*145,
  'largest_sampled_skin_radius_error_mm':max(q['largest_radius_error_mm']for q in review),
  'worst_pin_delta_mm':max(q['root_and_calyx_pin_error_mm']for q in review),
  'worst_rest_delta_mm':max(q['unmodified_petal_and_calyx_error_mm']for q in review),
  'observed_native_frame_counts':dict(counts),'per_stalk':r,
  'scope':'Maximum adjacent section turn and actual inner station radii in the evaluated tube, with the original cage evaluated on its preserved bud shape clock. The original root and calyx sections must have their old points. Composition and numbers are sampled, not a full collision solver or new seasonal flowering.'}
Path('pedicel-readback.json').write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
print('PEDICEL READBACK',len(roles),len(r),len(review),v['worst_pin_delta_mm'],v['worst_rest_delta_mm'],flush=True)
print('BEND MEDIAN BEFORE AFTER',float(np.median([p['bend_deg_before']for p in review])),float(np.median([p['bend_deg_after']for p in review])),flush=True)
