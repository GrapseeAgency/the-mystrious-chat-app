"""Direct readback of the reopened Magnolia • Velvet master, in Blender 4.3.2."""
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
def check(sc):
    field=sc==s;st=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
    branches=[o for o in sc.objects if o.get('support')=='trunk' and 'V67 ID' in o]
    assert len(branches)==10
    rows=[];max_rise=0;taps=0;max_gap=0;max_shift=0;max_deg=0
    for year in (6,7,8,9,10,11,12,14,16,19,22,25):
        fr=1144+(year-1)*365;dg=on(sc,fr);trunk=st.evaluated_get(dg)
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
            fold=prop(m,'Velvet crease')
            free=prop(m,'Flare tint')*width
            aim=free*(1.-fold)
            adj=1000.*(free-rise)
            mismatch=float(1000.*np.max(abs(aim-rise)))
            assert fold.min()>=-.00001 and fold.max()<=.26801 and mismatch<.0001
            assert rise.max()<=width*.255+1e-6
            max_gap=max(max_gap,dev);max_shift=max(max_shift,float(err));taps+=len(ik)
            max_rise=max(max_rise,1000*float(rise.max()))
            rows.append(dict(arm=branch['V67 ID'],year=year,frame=fr,max_rise_mm=round(float(1000*rise.max()),6),rise_error_mm=round(float(err),7),moving_vertices=len(idx),turned_back=int((adj>.00001).sum()),max_reduction_mm=round(float(adj.max()),6),crease_error_mm=round(mismatch,7),parent_check_mm=round(dev,7),diameter_mm=round(2000*width,6)))
        print(sc.name[:2],year,len(rows),max_gap,max_shift,flush=True)
    return dict(arm_dates=len(rows),max_rise_mm=max_rise,rise_error_mm=max_shift,max_contact_delta_mm=max_gap,distance_samples=taps,records=rows)
out={sc.name[:2]:check(sc)for sc in (s,p)}
write('unions',out)


