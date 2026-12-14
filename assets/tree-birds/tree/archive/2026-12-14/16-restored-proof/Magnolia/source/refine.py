"""Direct readback of the reopened Magnolia • Circlet master, in Blender 4.3.2."""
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
# Recompute the seven broad-phase outliers from internodes.py. All other
# samples already have sub-micron upper bounds on their nearest distance.
initial=json.loads((D/'internodes.json').read_text());results={}
assert initial['SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
for sc in (s,p):
    obj=next(o for o in sc.objects if o.name.endswith('Circlet • stipule rings and leaf scars'))
    trunk=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
    rec=[];worst=0;checked=0
    for item in initial[sc.name[:2]]['observations']:
        err=item['max_sample_surface_error_mm']
        if err>.0001:
            dg=on(sc,item['frame']);e=obj.evaluated_get(dg);m=e.data
            assert len(m.vertices)==item['vertices']
            ind=np.unique(np.r_[np.arange(0,len(m.vertices),43),np.flatnonzero(prop(m,'Focus')>.5)])
            X=fw(e,prop(m,'Bark contact')[ind]);T=trunk.evaluated_get(dg);A=np.array(T.matrix_world.inverted())
            local=X@A[:3,:3].T+A[:3,3]
            value=float(1000.*distance(T.data,local).max())
            print('Refined',sc.name[:2],item['frame'],err,value,flush=True)
            rec.append(dict(frame=item['frame'],broad_mm=err,nearest_upper_mm=value,samples=len(ind)))
            err=value;checked+=len(ind)
        worst=max(worst,err)
    results[sc.name[:2]]=dict(outliers_retested=rec,tighter_samples=checked,overall_upper_mm=worst,original_measurements=initial[sc.name[:2]]['bark_samples'])
write('scar-contact',results)

