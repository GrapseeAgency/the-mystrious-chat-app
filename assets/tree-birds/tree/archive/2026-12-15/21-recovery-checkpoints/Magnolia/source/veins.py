"""Read the live upper/lower surfaces from the deformed donor; count which
secondary rib surfaces actually intersect the central tube, rather than
using apparent contact in a photograph. Blender 4.3.2, no file changes.
"""
import bpy,numpy as np,time,hashlib,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
sc=next(q for q in bpy.data.scenes if q.name.startswith('01'));bpy.context.window.scene=sc
src=Path(bpy.data.filepath);edition=sc['Edition'].split(' ')[0]
assert edition in ['Silk','Unfurl']
def geom(m):
    V=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',V)
    m.calc_loop_triangles()
    t=np.empty(3*len(m.loop_triangles),'i');m.loop_triangles.foreach_get('vertices',t)
    return V.reshape(-1,3).astype(float)*1000,t.reshape(-1,3)
def fld(m,n):
    a=m.attributes[n].data
    x=np.empty(len(a),'f');a.foreach_get('value',x)
    return x
def partition(kind,under,T):
    # Distinct connected components, calculated from actual topology for
    # each side. The new named "Silk" attributes are not used for this.
    ids=(kind>2.5)
    roots=list(range(len(kind)))
    def root(i):
        while roots[i]!=i:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    for u,v,w in T[ids[T].all(1)]:
        for i in (v,w):
            a=root(int(u));b=root(int(i))
            roots[max(a,b)]=min(a,b)
    seen=np.array([root(k)if ids[k]else -1 for k in range(len(kind))])
    K=np.full_like(seen,-1)
    for face in (False,True):
        subset=ids&(under==face);sections=np.unique(seen[subset])
        assert len(sections)==18 and all(np.count_nonzero(seen==i)==85 for i in sections)
        for j,i in enumerate(sections):K[seen==i]=j+18*int(face)
    assert np.array_equal(K[163:343:10],np.arange(18)),K[163:343:10]
    return K
def tree(V,F):
    ids,local=np.unique(F,return_inverse=True)
    return BV.FromPolygons(V[ids],local.reshape(-1,3),all_triangles=True)
def evidence(V,T,kind,under,K):
    def cells(mark):return T[mark[T].all(1)]
    mid=tree(V,cells(kind==2.));stem=tree(V,cells(kind==1.))
    blade=tree(V,cells(kind==0.))
    side=cells(kind>2.5)
    assert len(side)==36*128
    ids=K[side[:,0]]
    assert (K[side]==ids[:,None]).all()
    direct=set(int(ids[k])for _,k in mid.overlap(tree(V,side)))
    contact=mid.overlap(stem)
    # Gap here means vertex to nearest midrib triangle. A nonzero value
    # can accompany an intersection when the first row is inside.
    base=V[163:343:10]
    tip=V[171:343:10]
    shift=np.linalg.norm(base-tip,axis=1)
    gap=[float(mid.find_nearest(q)[3])for q in base]
    centers=V[111:163].reshape(13,4,3).mean(1)[1:10]
    approach=V[163:343].reshape(9,2,5,2,3)[:,:,0].mean(2)
    e=np.linalg.norm(approach-centers[:,None],axis=2)
    return dict(upper_count=sum(x<18 for x in direct),lower_count=sum(x>=18 for x in direct),
      missing_upper=[x for x in range(18) if x not in direct],missing_lower=[x for x in range(18)if x+18 not in direct],
      petiole_midrib=bool(contact),midrib_skin=bool(mid.overlap(blade)),
      lateral_reach_p0_50_100_mm=np.percentile(shift,[0,50,100]).round(6).tolist(),
      first_row_to_ring_mm=np.percentile(e,[0,50,100]).round(6).tolist(),
      first_vertex_to_tube_mm=np.percentile(gap,[0,50,100]).round(6).tolist(),
      skin_SHA256=hashlib.sha256(V[kind==0.].astype('<f4').tobytes()).hexdigest(),
      midrib_SHA256=hashlib.sha256(V[kind==2.].astype('<f4').tobytes()).hexdigest(),
      petiole_SHA256=hashlib.sha256(V[kind==1.].astype('<f4').tobytes()).hexdigest())
def summarize(rows):
    return dict(samples=len(rows),observations=len(rows)*36,contacts=sum(q['upper_count']+q['lower_count']for q in rows),
       upper=sum(q['upper_count'] for q in rows),lower=sum(q['lower_count']for q in rows),
       stalk_contacts=sum(int(q['petiole_midrib'])for q in rows),tube_contacts=sum(int(q['midrib_skin'])for q in rows))
def run():
    rows=[];start=time.time();K=None;T0=None
    short='small' in sys.argv
    
    for fr in ([1319,1434]if short else [1285,1294,1319,1434,1457,9721,9830]):
        sc.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
        for i in range(16):
            name='Blade %02d • lamina and veins'%i
            M=bpy.data.objects[name].evaluated_get(dg).data
            V,T=geom(M);kind=fld(M,'Axil tissue');under=fld(M,'Unfurl underside')>.5
            if K is None:K=partition(kind,under,T)
            assert (K[under]>=18).all()and np.all((K>=0)==(kind>2.5))
            rows.append(dict(frame=fr,donor=i,**evidence(V,T,kind,under,K)))
        print(edition,'MIDRIB',fr,round(time.time()-start,2),summarize(rows),flush=True)
    output=dict(edition=edition,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
       scope='Every donor evaluated on the specified dates. Native surface triangle intersections on deformed meshes before instance scaling. Each side counts independently. These samples do not establish a closed manifold or prove the conductivity of real tissue. Ring-based distances are not gap sizes.',
       summary=summarize(rows),samples=rows)
    (D/('veins-'+edition+'.json')).write_text(json.dumps(output,indent=2)+'\n')
if __name__=='__main__':run()

