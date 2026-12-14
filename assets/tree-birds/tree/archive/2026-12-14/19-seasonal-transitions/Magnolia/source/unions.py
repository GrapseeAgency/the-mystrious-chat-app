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
    """Double-precision query, including edge cases on thin triangles.
    Any triangle containing a closer point must intersect that vertex-
    distance box. This is essential near long, narrow faces of the stem:
    incident faces of the six nearest vertices alone can miss the answer.
    """
    from mathutils.kdtree import KDTree
    X=ar(mesh.vertices);mesh.calc_loop_triangles()
    tri=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    V=X[tri];lo=V.min(1);hi=V.max(1);kd=KDTree(len(X))
    for i,v in enumerate(X):kd.insert(v,i)
    kd.balance()
    qmax=np.array([length(X[kd.find(q)[1]]-q) for q in Q])+2.e-9
    # Ragged broad phase, because the root or apex can have many faces.
    indices=[];pts=[]
    for i,(q,r) in enumerate(zip(Q,qmax)):
        index=np.flatnonzero((lo[:,0]<=q[0]+r)&(hi[:,0]>=q[0]-r)&(lo[:,1]<=q[1]+r)&(hi[:,1]>=q[1]-r)&(lo[:,2]<=q[2]+r)&(hi[:,2]>=q[2]-r))
        assert len(index)
        indices.extend(index);pts.extend([i]*len(index))
    A,B,C=V[indices].transpose(1,0,2);P=Q[pts]
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    N=np.cross(B-A,C-A);nn=dot(N,N);H=N*(dot(N,P-A)/np.maximum(nn,1e-40))[:,None]
    best=np.full(len(P),1e8);inside=nn>1.e-32
    for a,b in ((A,B),(B,C),(C,A)):
        W=b-a;U=P-a
        inside&=dot(N,np.cross(W,U))>=-1e-12*nn
        t=(dot(W,U)/np.maximum(1e-38,dot(W,W))).clip(0.,1.)
        best=np.minimum(best,length(U-t[:,None]*W))
    answer=np.full(len(Q),np.inf)
    np.minimum.at(answer,pts,np.where(inside,length(H),best))
    return answer
def triangles(e):
    from mathutils.bvhtree import BVHTree
    m=e.data;m.calc_loop_triangles()
    V=fw(e,ar(m.vertices))
    T=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',T.ravel())
    return BVHTree.FromPolygons(V,T,all_triangles=True),T
def check(sc):
    field=sc==s;st=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
    branches=[o for o in sc.objects if o.get('support')=='trunk' and 'V67 ID' in o]
    assert len(branches)==10
    witness=sc.objects['Axil / '+sc.name[:2]+' / linked pre-contact stem']
    assert witness.data==st.data and witness.hide_render and witness.hide_viewport
    parents=[]
    rows=[];max_rise=0;taps=0;max_gap=0;max_shift=0;max_deg=0
    for year in (6,7,8,9,10,11,12,14,16,19,22,25):
        fr=1144+(year-1)*365;dg=on(sc,fr);trunk=st.evaluated_get(dg)
        exposed=trunk;trunk=witness.evaluated_get(dg)
        # The trained form intentionally receives no shoulder modifier before
        # its first permanent side limb. Require original topology AND world
        # coordinates, absence of the rise signal and zero live limbs here.
        X=ar(exposed.data.vertices)
        dormant=all(int(o['first sampled age'])>year for o in branches)
        if dormant:
            assert 'Axil grain origin' not in exposed.data.attributes
            assert 'Axil parent rise' not in exposed.data.attributes
            assert 'Axil ridge' not in exposed.data.attributes
            old=ar(trunk.data.vertices)
            assert X.shape==old.shape,(year,X.shape,old.shape)
            shift=float(1000*length(fw(exposed,X)-fw(trunk,old)).max())
            assert shift<.0001,(year,shift)
            parents.append(dict(year=year,frame=fr,evaluated_stem_points=len(X),bearing_points=0,
                   max_roll_mm=0.,delta_mm=shift,z_limits_m=None,dormant_identity=True))
            print(sc.name[:2],year,'Dormant stem',len(X),'max drift in mm',shift,flush=True)
            continue
        raw=prop(exposed.data,'Axil grain origin')
        delta=1000*length(raw-X)
        promise=1000*prop(exposed.data,'Axil parent rise')
        confidence=prop(exposed.data,'Axil ridge')
        assert np.isfinite(X).all() and np.max(np.abs(delta-promise))<.002
        assert min(confidence)>-.0001 and max(confidence)<1.001
        assert min(promise)>=0 and np.mean(promise>1e-6)<.45
        assert np.max(promise[raw[:,2]<.50],initial=0.)<.00001
        zone=np.flatnonzero(promise>.00002)
        # No change at the root or away from the emerging arm. Check that
        # the displacement is local in relation to the original stem.
        assert len(raw)>=len(trunk.data.vertices)
        if year>=10:assert max(promise)>0.
        parents.append(dict(year=year,frame=fr,evaluated_stem_points=len(X),bearing_points=len(zone),
                            max_roll_mm=float(promise.max()),delta_mm=float(np.max(abs(promise-delta))),
                            z_limits_m=[float(k) for k in [raw[zone,2].min(),raw[zone,2].max()]] if len(zone) else None))
        BV,parent_faces=triangles(exposed)
        max_width=0.
        for branch in branches:
            if int(branch['first sampled age'])>year:continue
            ob=branch.evaluated_get(dg);m=ob.data
            assert ob.modifiers[-1].name=='Union • contact with trunk'
            X=ar(m.vertices);raw=prop(m,'Unswollen wood')
            rise=prop(m,'Union rise');gap=prop(m,'Parent gap')
            actual=length(X-raw);err=abs(rise-actual).max()*1000
            assert err<.002 and rise.min()>=0 and np.isfinite(rise).all()
            idx=np.flatnonzero(rise>.000001)
            if len(idx)<9:print('Small sample',year,branch.name,len(idx),float(rise.max()),flush=True)
            # The first season can have fewer than nine shifted points.
            # Test all of them plus the closest unaffected neighbours.
            probes=np.unique(np.r_[idx, np.argsort(gap)[:4]])
            ik=probes[np.linspace(0,len(probes)-1,min(17,len(probes))).round().astype(int)]
            anchors=fw(ob,raw[ik]);T=np.array(trunk.matrix_world.inverted());q=anchors@T[:3,:3].T+T[:3,3]
            d=distance(trunk.data,q);dev=float(1000*abs(d-gap[ik]).max())
            width=ob.modifiers[-1].node_group.nodes['First ring radius'].outputs[0].default_value
            max_width=max(width,max_width)
            fold=prop(m,'Velvet crease')
            free=prop(m,'Flare tint')*width
            aim=free*(1.-fold)
            adj=1000.*(free-rise)
            mismatch=float(1000.*np.max(abs(aim-rise)))
            assert fold.min()>=-.00001 and fold.max()<=.26801 and mismatch<.0001
            assert rise.max()<=width*.255+1e-6
            max_gap=max(max_gap,dev);max_shift=max(max_shift,float(err));taps+=len(ik)
            max_rise=max(max_rise,1000*float(rise.max()))
            # True crossings of the two visible meshes, not the proxy.
            # This establishes joint contact but does not assert watertightness.
            child,_=triangles(ob)
            hits=BV.overlap(child)
            lifted=0.;contact_pts=0
            if hits:
                ids=np.unique(parent_faces[np.asarray(hits,dtype=int)[:,0]].ravel())
                lifted=float(np.max(promise[ids]))
                contact_pts=int(np.count_nonzero(promise[ids]>.00002))
            rows.append(dict(intersecting_faces=len(hits),raised_contact_points=contact_pts,max_parent_roll_at_arm_mm=lifted,arm=branch['V67 ID'],year=year,frame=fr,max_rise_mm=round(float(1000*rise.max()),6),rise_error_mm=round(float(err),7),moving_vertices=len(idx),turned_back=int((adj>.00001).sum()),max_reduction_mm=round(float(adj.max()),6),crease_error_mm=round(mismatch,7),parent_check_mm=round(dev,7),diameter_mm=round(2000*width,6)))
        assert promise.max()<.1571*1000*max_width+.002
        print(sc.name[:2],year,len(rows),max_gap,max_shift,flush=True)
    assert len(parents)==12
    return dict(support='Original linked raw parent for branch roll; post-roll shoulders measured on the visible parent',parent_frames=parents,arm_dates=len(rows),max_rise_mm=max_rise,rise_error_mm=max_shift,max_contact_delta_mm=max_gap,distance_samples=taps,records=rows)
out={sc.name[:2]:check(sc)for sc in (s,p)}
write('unions',out)





