"""Measure distances from first rings to BENT parent centrelines. An overlapping-wood test, not watertightness."""
import bpy, numpy as np, json, sys,hashlib
from pathlib import Path
D=bpy.data; C=D.collections;s=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
W={x['source_organ_id']:x for x in C['Source woody axes'].objects}
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
def rings(obj):
    me=obj.evaluated_get(g).data
    xyz=np.empty(3*len(me.vertices),'f')
    me.vertices.foreach_get('co',xyz)
    XYZ=xyz.reshape(-1,16,3)
    axis=XYZ.mean(1)
    rad=np.linalg.norm(XYZ-axis[:,None],axis=2).mean(1)
    return axis+np.array(obj.location),rad
records={}
for t in [1,31,365,725,760,915,1081,1260,1440,1620,1801,2190,2596,2645]:
    s.frame_set(t);profiles={k:rings(obj) for k,obj in W.items() if not obj.hide_render}
    metric=[];outside=[]
    for k,(cc,rad) in profiles.items():
        p=W[k]['source_parent_id'];u=W[k]['attachment_along']
        if not p:continue
        pc,pr=profiles[p]
        # Project to the nearest segment of the bent parent, not the chord.
        d=pc[1:]-pc[:-1];q=cc[0]-pc[:-1]
        r=np.clip((q*d).sum(1)/np.maximum((d*d).sum(1),1e-20),0,1)
        dist=np.linalg.norm(q-r[:,None]*d,axis=1)
        j=dist.argmin()
        off=np.linalg.norm(cc[0]-((1-u)*pc[0]+u*pc[-1]))
        prj=pr[j]+r[j]*(pr[j+1]-pr[j])
        gap=max(0.,dist[j]-prj-rad[0])
        metric.append((1000*off,1000*dist[j],1000*gap))
        if gap>.0005:outside.append(dict(id=k,parent=p,offset_mm=round(1000*gap,4)))
    z=np.asarray(metric)
    records[t]=dict(measured=len(z),max_to_straight_chord_mm=z[:,0].max(),max_to_bent_axis_mm=z[:,1].max(),outside_combined_mean_radii_max_mm=z[:,2].max(),beyond_half_mm=len(outside),exceptions=sorted(outside,key=lambda it:-it['offset_mm'])[:5])
    print('FORK',t,len(z),z.max(axis=0),len(outside),flush=True)
(out/'forks.json').write_text(json.dumps(dict(master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),frames=records,
    method='Distance from each visible original axis first-ring centre to its parent chord and to its closest parent polyline section. The third distance is after subtracting both mean wood radii. Indicative only; not full mesh intersections. The original sleeves and buds are not included.'),indent=2))




