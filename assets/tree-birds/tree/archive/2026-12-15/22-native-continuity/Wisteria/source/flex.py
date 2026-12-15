"""Read the sampled shell fields from the saved scene, not the body generator.
Check both surfaces, including inner wall, longitudinal joint and end caps."""
from pathlib import Path
import numpy as np,bpy,json,hashlib
from collections import Counter
D=bpy.data;S=bpy.context.scene
src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
assert S.name.startswith('Grain')
templates=[o for o in S.objects if 'Grain · variation' in o]
assert sorted(t['Grain · variation']for t in templates)==[2,3,4]
result={'master_sha256':src,'forms':{},'scope':'Control shells including both lips, inner walls and short seed ties. Every stored fold and ten uniform intermediate blends on each segment; checks polygon winding and quad area, not full self-collision.'}
def field(mesh,i):
    a=mesh.attributes['Grain · pose '+str(i)]
    b=np.empty(len(mesh.vertices)*3,'f');a.data.foreach_get('vector',b)
    return b.reshape(-1,3).astype('d')
for o in templates:
    m=o.data
    n=o['Grain · children']
    gr=Counter()
    q=[]
    for f in m.polygons:
        vs=list(f.vertices)
        if len(vs)==4:q.append(vs)
        gr.update(zip(vs,vs[1:]+vs[:1]))
    assert all(a!=b and gr[b,a]==nn==1 for (a,b),nn in gr.items())
    # Half-edge identity and disjoint islands; the two halves should
    # not be welded along their dorsal or ventral seam.
    sets=list(range(len(m.vertices)))
    def rep(a):
        while sets[a]!=a:a=sets[a]
        return a
    for a,b in gr:
        ra,rb=rep(a),rep(b)
        if ra!=rb:sets[ra]=rb
    groups=Counter(rep(a)for a in range(len(sets)))
    assert len(groups)==2+n and sorted(groups.values())[-2:]==[378,378]
    quads=np.array(q,dtype='i');bad=0;minimum=1.;changes=[];count=0
    poses=np.stack([field(m,i)for i in range(8)])
    gaps=[]
    for k,pc in enumerate(poses):
        rings=pc[:756].reshape(2,27,14,3)
        # Outer suture on the beak, not the distance between the raised backs.
        tip=np.linalg.norm(rings[0,-1,0]-rings[1,-1,0])
        gaps.append(round(tip*1000,5))
        if k==0:seq=[pc]
        else:seq=[pc*alpha+poses[k-1]*(1-alpha)for alpha in np.linspace(0.,1.,12)[1:]]
        for p in seq:
            assert np.isfinite(p).all()
            a,b,c,d=p[quads].transpose(1,0,2)
            s=np.cross(b-a,c-a);t=np.cross(c-a,d-a)
            bad+=int((((s*t).sum(axis=1))<=0.).sum());count+=len(s)
            minimum=min(minimum,float(np.linalg.norm(s,axis=1).min()),float(np.linalg.norm(t,axis=1).min()))
    assert bad==0 and minimum>1e-14 and gaps[1]<.36 and gaps[-1]>35,(o.name,bad,minimum,gaps)
    result['forms'][o.name]=dict(vertices=len(sets),faces=len(m.polygons),oriented_edges=len(gr),closed_components=len(groups),tie_count=n,quads_checked=count,opposing=bad,smallest_half_cross_m2=minimum*.5,template_beak_separation_mm=gaps)
Path('flex.json').write_text(json.dumps(result,indent=2))
print('Folded surfaces',result['forms'],flush=True)
