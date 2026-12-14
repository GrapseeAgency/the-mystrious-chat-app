"""Direct readback of the reopened Magnolia • Unfurl master, in Blender 4.3.2."""
import bpy,numpy as np,sys,time,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
D=Path(sys.argv[sys.argv.index('--')+1])
s,p=(next(q for q in bpy.data.scenes if q.name.startswith(k)) for k in ('01','04'))
def prop(m,k):
    a=m.attributes[k];v=a.data_type=='FLOAT_VECTOR';q=np.empty((len(a.data),3) if v else (len(a.data),),dtype='f')
    a.data.foreach_get('vector' if v else 'value',q.ravel())
    return q.astype('d')
def ar(v):
    q=np.empty((len(v),3),dtype='f');v.foreach_get('co',q.ravel());return q.astype('d')
def fw(obj,v):
    m=np.array(obj.matrix_world)
    return v@m[:3,:3].T+m[:3,3]
def length(q):return np.linalg.norm(q,axis=-1)
def on(sc,fr):
    if bpy.context.window.scene!=sc:bpy.context.window.scene=sc
    sc.frame_set(int(fr),subframe=float(fr-int(fr)))
    return bpy.context.evaluated_depsgraph_get()
def write(name,out):
    out.update(SHA256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())
    (D/(name+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
def distance(mesh,Q):
    # A candidate from the native BVH alone is imprecise on a fraction of
    # very small skin triangles. Re-test incident triangles in float64.
    from mathutils.kdtree import KDTree
    X=ar(mesh.vertices);mesh.calc_loop_triangles()
    tri=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    kd=KDTree(len(X))
    for i,v in enumerate(X):kd.insert(v,i)
    kd.balance()
    rings=[[]for _ in X]
    for i,t in enumerate(tri):
        for j in t:rings[j].append(i)
    candidates=[list({i for _,j,_ in kd.find_n(v,6) for i in rings[j]}) for v in Q]
    index=np.array([a+[a[0]]*(max_n-len(a)) for max_n in [max(map(len,candidates))] for a in candidates])
    A,B,C=X[tri[index]].transpose(2,0,1,3);P=Q[:,None,:]
    dot=lambda a,b:np.sum(a*b,axis=2)
    N=np.cross(B-A,C-A);H=N*(dot(N,P-A)/np.maximum(1e-36,dot(N,N)))[:,:,None]
    best=np.full(index.shape,1e8);inside=np.ones(index.shape,bool)
    for a,b in ((A,B),(B,C),(C,A)):
        V=b-a;U=P-a
        inside&=dot(N,np.cross(V,U))>-1e-22
        t=(dot(V,U)/np.maximum(1e-28,dot(V,V))).clip(0.,1.)
        best=np.minimum(best,length(U-t[:,:,None]*V))
    return np.min(np.where(inside,length(H),best),axis=1)
# This is a cap-to-seat test of *real meshes*, independent of the measured
# pivot depth. A smoothed five-sided end may pull away from its own pivot.
from mathutils.bvhtree import BVHTree
def tris(m,slot=None):
    m.calc_loop_triangles()
    T=np.empty((len(m.loop_triangles),3),'i')
    m.loop_triangles.foreach_get('vertices',T.ravel())
    if slot is not None:
        I=np.empty(len(T),'i');m.loop_triangles.foreach_get('material_index',I)
        T=T[I==slot]
    return T
def compact(X,F):
    ids,local=np.unique(F,return_inverse=True)
    return X[ids],local.reshape(-1,3).astype('i')
def bvh(X,F):return BVHTree.FromPolygons(X,F,all_triangles=True)
def physical(dg,nursery,e,st,V0,which):
    donors=[];C={};T=tris(e.data)
    for it in dg.object_instances:
        if not(it.is_instance and it.parent.name==nursery.name and it.object.name.startswith('Blade ')):continue
        name=it.object.name
        if name not in C:
            m=it.object.data
            slot=next(i for i,y in enumerate(m.materials)if y and y.name=='Petioles • olive')
            C[name]=compact(ar(m.vertices),tris(m,slot))
        M=np.array(it.matrix_world);q,f=C[name]
        donors.append((q@M[:3,:3].T+M[:3,3],f,name,M[:3,3]))
    real=fw(e,V0);stem=None
    def tissue(h,w,k):
        nonlocal stem
        x,t,name,heel=donors[h]
        target=which[T[:,0]]==k
        y,f=compact(real,T[target])
        stalk=bvh(x,t);skin=bvh(y,f)
        count=len(stalk.overlap(skin));stem_count=None
        if not count:
            if stem is None:stem=bvh(fw(st,ar(st.data.vertices)),tris(st.data))
            stem_count=len(stalk.overlap(stem))
        near=x[length(x-heel)<.004]
        distance=0. if count else min([skin.find_nearest(p)[3]*1000. for p in near]+[float(length(x-w).min())*1000.])
        return dict(site=int(k),donor=name,seat_triangle_contacts=count,trunk_test_on_miss=stem_count,
                    closest_heel_sample_mm=distance,closest_cap_vertex_to_pivot_mm=float(1000.*min(length(x-heel))))
    return np.array([row[3] for row in donors]),tissue
spot='spot' in sys.argv[sys.argv.index('--')+1:]
def read(sc):
    field=sc==s
    obj=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    trunk=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
    nursery=next(o for o in sc.objects if o.name.endswith('/ Nursery flush'))
    probe=nursery.copy()
    probe.name='Survey / petiole before the leaf instancer';probe.modifiers.remove(probe.modifiers[-1])
    sc.collection.objects.link(probe);probe.hide_render=True
    exact=1144+prop(nursery.data,'end')[2]
    dates=sorted(set([1145,1245,1250,1261,1263,1269,1274,1279,1285,1294,1308,1326,1345,1366,1376,1397,1410,1424,1426,1449,1462,1477,1482,1509,1531,1575,1588,1604,1620,1630,1644,1655,1660,1671,1680,1691,2056,9617]+[float(exact)+d for d in (-1,-.25,-.04,0,.14,.28,.85,1.4,2.1,3.4,5.2,8,12,17)]))
    if spot:dates=[1326,1424,1459] if field else [1326]
    observations=[];maxsocket=0;maxcontact=0;maxlens=0;worst=0;total=0;taps=0;seen=[];measured=[];depth_error=[];pull=[]
    for fr in dates:
        dg=on(sc,fr);e=obj.evaluated_get(dg);m=e.data;st=trunk.evaluated_get(dg)
        if not len(m.vertices):
            assert fr<=1246 or fr>=1688,(fr,len(m.vertices));continue
        centers=np.flatnonzero(prop(m,'Focus')>.5);which=prop(m,'Station').astype(int);stations=which[centers]
        mm=probe.evaluated_get(dg).data
        sockets=prop(m,'Socket')[centers];expected=ar(mm.vertices)[stations]
        gap=length(sockets-expected)*1000
        fresh=prop(m,'Strength')[centers]>.98
        live=(prop(m,'Scar age')[centers]<0)&fresh
        print('Contact',sc.name[:2],fr,len(centers),round(max(gap),6),flush=True)
        if live.any():maxsocket=max(maxsocket,float(gap[live].max()));total+=int(live.sum())
        V0=ar(m.vertices)
        base=prop(m,'Bark contact')
        diff=length(V0-(base+prop(m,'Spoke')*prop(m,'Projection')[:,None]))
        worst=max(worst,float(1000*diff.max()))
        assert prop(m,'Ray success').min()>.99
        ind=np.unique(np.r_[np.arange(0,len(V0),43),centers])
        skin=distance(st.data,base[ind]);maxcontact=max(maxcontact,float(1000*max(skin)));taps+=len(ind)
        if field:
            for lens in [c for c in sc.objects if c.type=='CAMERA' and c.get('Station',-300) in stations and c.constraints and c.constraints[0].target==obj]:
                lens=lens.evaluated_get(dg)
                v=V0[centers[stations==lens['Station']][0]]
                d=lens.matrix_world@V((0,0,-lens.data.dof.focus_distance))-V((0,0,lens.get('Focal offset',0.)))
                err=float(1000*(e.matrix_world@V(v)-d).length);maxlens=max(maxlens,err)
        contacts=[]
        if fr<=1509 and live.any():
            Q,compare=physical(dg,nursery,e,st,V0,which)
            if len(Q):
                for h in np.flatnonzero(live):
                    # The stored socket remains in the twig. The evaluated petiole
                    # now seats just below the real surface on the same station.
                    pt=fw(e,sockets[h]);w=fw(e,V0[centers[h]])
                    best=int(np.argmin(length(Q-pt)));err=float(1000*length(Q[best]-pt))
                    tip=float(1000*length(Q[best]-w))
                    target=fw(e,V0[centers[h]]-.00034*prop(m,'Spoke')[centers[h]])
                    height=float(1000*length(Q[best]-target))
                    c=compare(best,w,stations[h]);contacts.append(c)
                    if spot or not c['seat_triangle_contacts']:print('CONTACT',fr,h,json.dumps(c),flush=True)
                    depth_error.append(height)
                    seen.append(err);measured.append(tip)
                    if stations[h]==2:
                        pull.append(dict(frame=float(fr),actual_depth_mm=tip,anchor_error_mm=height,base_to_axis_mm=err))
        rec=dict(frame=round(fr,6),cap_contacts=contacts,vertices=len(V0),stations=stations.tolist(),active_petiole_checks=int(live.sum()),max_sample_surface_error_mm=round(1000*float(skin.max()),8))
        if 2 in stations:
            i=centers[stations==2][0];rec.update(seal_02=float(prop(m,'Seal')[i]),strength_02=float(prop(m,'Strength')[i]))
        observations.append(rec)
    print('Readback',total,taps,maxcontact,maxsocket,maxlens,worst,flush=True)
    bpy.data.objects.remove(probe,do_unlink=True)
    print('Live origins',len(seen),np.percentile(seen,[50,95,100]),np.percentile(measured,[50,95,100]),flush=True)
    assert len(depth_error)==total
    assert max(depth_error)<.004,(sc.name,max(depth_error),pull)
    hats=[x for rec in observations for x in rec['cap_contacts']]
    assert len(hats)==total
    hits=sum(x['seat_triangle_contacts']>0 for x in hats)
    buried=sum(bool(x['trunk_test_on_miss']) for x in hats)
    print('Pivot real contact',sc.name,hits,buried,'of',total,flush=True)
    return dict(cap_hits=hits,trunk_only=buried,cap_scope='Native evaluated petiole times the associated collar, including its stipule ring. If no BVH triangle contact is found, separately test the same petiole against native trunk geometry. This is a sampled, two-sided surface contact check, not a weld or an exhaustive clearance test. The point sample distance recorded on a miss is only an upper bound.',anchor_error_max_mm=max(depth_error),seat_depth_mm=.34,samples_at_node02=pull,observations=observations,live=total,nearest_blade_observations=len(seen),nearest_nursery_blade_to_socket_mm_P50_P95_P100=np.percentile(seen,[50,95,100]).tolist(),nearest_nursery_blade_to_skin_mm_P50_P95_P100=np.percentile(measured,[50,95,100]).tolist(),bark_samples=taps,bark_error_mm=maxcontact,original_socket_delta_mm=maxsocket,lens_alignment_mm=maxlens,relief_error_mm=worst)
out={sc.name[:2]:read(sc)for sc in [s,p]}
write('seat-test' if spot else 'internodes',out)



