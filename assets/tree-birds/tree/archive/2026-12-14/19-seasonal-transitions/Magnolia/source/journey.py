"""Geometric tracking check on the native, animated saucer magnolia.
No scene save or author controls. Test the moving, projected leaf itself,
not a stationary proxy at a guessed position. Read paired native stills
for actual shading and occlusions outside the sampled subset.
"""
import sys,bpy,json,hashlib,time,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(sys.argv[sys.argv.index('--')+1])
I=json.loads((D/'input-blades.json').read_text());H=json.loads((D/'unfurl.json').read_text())
assert H['input_sha256']==I['sha256']
J=H['journey']
s=next(q for q in bpy.data.scenes if q.name.startswith('01'))
bpy.context.window.scene=s
disc=I['stations']['01']
i=disc['index'].index(6)
first=disc['start'][i]+1144
release=disc['end'][i]+1144
end=release+disc['fall duration'][i]
lo=next(o for o in s.objects if o.name.endswith('Nursery flush'))
frames=[1450,1450.75,1451,1451.5,1452,1452.5,1453,1453.5,1454,1454.5,1455,1455.5,1456,1456.5,1457,1457.5,1458,1458.5,1459,1459.5,1460,1460.5,1461,1461.5,1462,1463]
frames=sorted(set(frames+[float(release),float(end),1464,1285,1294,1319,1434,1447]))
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
rows=[];early=[];start=time.time()
def get(M,raw):
 q=np.empty(3*len(raw.vertices),'f')
 raw.vertices.foreach_get('co',q)
 return q.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def tri(m):
 m.calc_loop_triangles()
 t=np.empty(3*len(m.loop_triangles),'i');m.loop_triangles.foreach_get('vertices',t)
 return t.reshape(-1,3)
def geom(dg,fr):
 w=[];t=[];who=[];points={};step=0;seen=[]
 for key in ('trunk','Field / Feather shoots'):
    o=s.objects[key].evaluated_get(dg)
    P=get(np.asarray(o.matrix_world),o.data);T=tri(o.data)
    w.append(P);t.append(T+step);step+=len(P);who.extend([-1]*len(T))
 seq=iter([n for n,f in zip(disc['index'],disc['start']) if f+1144<fr])
 for it in dg.object_instances:
    if not it.is_instance or it.parent.name!=lo.name or not it.object.name.startswith('Blade '):continue
    m=it.object.data;name=it.object.name
    station=next(j for j in seq if int(name[6:8])==disc['form'][disc['index'].index(j)])
    k=m.attributes['Axil tissue'].data
    a=np.empty(len(k),'f');k.foreach_get('value',a)
    M=np.array(it.matrix_world)
    P=get(M,m);T=tri(m);T=T[(a[T]<.5).all(1)]
    ids,F=np.unique(T,return_inverse=True)
    assert len(ids)==1225 and len(T)==2304
    w.append(P[ids]);t.append(F.reshape(-1,3)+step);step+=len(ids);who.extend([station]*len(T))
    points[station]=(name,P[ids],M)
    seen.append(station)
 assert points[6][0].startswith('Blade 11 ') and sorted(seen)==seen
 W=np.concatenate(w);T=np.concatenate(t)
 return BVHTree.FromPolygons(W,T,all_triangles=True),np.asarray(who),points
def field(cam,fr,station,bvh,who,points,dg):
 c=s.objects[cam].evaluated_get(dg)
 t=c.matrix_world;eye=t.translation.copy();F=np.array(t.inverted())
 name,P,M=points[station];X=P@F[:3,:3].T+F[:3,3]
 if fr>=1450:assert np.all(X[:,2]<0)
 a=c.data.sensor_width/c.data.lens
 xy=.5+X[:,:2]/(np.maximum(.0001,-X[:,2:3])*a)
 bounds=np.r_[xy.min(0),xy.max(0)]
 cover=np.mean(np.all((xy>=0)&(xy<=1),axis=1))
 # Count first hits at evenly spaced camera rays. Outer one-pixel
 # details and fibre coverage are deliberately not part of this table.
 count=0;total=0;back=0
 for j in range(-17,18):
    for i in range(-17,18):
        direction=t.to_quaternion()@Vector((i*a/35,j*a/35,-1.))
        _,normal,k,_=bvh.ray_cast(eye,direction.normalized())
        if k is not None and who[k]==station:
            count+=1;back+=int(direction.dot(normal)>0)
        total+=1
 return dict(frame=fr,station=station,donor=name,view=cam,location_m=list(eye),
        orientation=list(t.to_quaternion()),bounds_left_bottom_right_top=bounds.tolist(),
        fraction_of_vertices_in_gate=float(cover),normalised_centre=xy.mean(0).tolist(),
        first_surface_hits=count,underside_first_hits=back,rays=total,
        centre_m=P.mean(0).tolist(),attachment_m=M[:3,3].tolist(),
        relative_axis=(M[:3,0]/np.linalg.norm(M[:3,0])).tolist())
for fr in frames:
 s.frame_set(int(fr),subframe=fr-int(fr));dg=bpy.context.evaluated_depsgraph_get()
 data=geom(dg,fr)
 if fr<1450:
    for key,spec in H['lenses'].items():
        if spec['frame']==fr or (key.startswith('Underside') and fr==1434):
            early.append(field(key,fr,spec['station'],*data,dg))
    continue
 r=field(J['name'],fr,J['station'],*data,dg)
 rows.append(r)
 print('FLIGHT',round(fr,4),r['first_surface_hits'],np.round(r['bounds_left_bottom_right_top'],2),round(time.time()-start,1),flush=True)
assert len(early)==7 and len(rows)==29
assert all(r['donor'].startswith('Blade 11 ') for r in rows)
orient=np.asarray([r['orientation'] for r in rows])
assert np.ptp(orient,axis=0).max()<1e-6
at=lambda q:np.asarray(q['attachment_m'])
observed=[r for r in rows if r['frame']>end]
shift=np.linalg.norm(at(observed[-1])-at(observed[0]))*1000
assert at(rows[0])[2]-at(rows[-1])[2]>.3
report=dict(master=sha,station=J['station'],first_frame=first,release_frame=release,settle_frame=end,
 scope='Frame and station IDs are counted from the original project. Bounds are projected lamina vertex extremes in the square camera gate. First-surface tests are 35x35 pinhole rays versus native nursery laminae, trunk and temporary axes only. Excludes hairs, rib strips, other scene geometry and depth of field. A zero count on the coarse grid is not a proof of occlusion. Motion is authored, not simulated.',
 photographs=early,trajectory=rows,blade_origin_delta_mm=((at(rows[-1])-at(rows[0]))*1000.).tolist(),
    minimum_coverage=min(r['fraction_of_vertices_in_gate']for r in rows),minimum_hits=min(r['first_surface_hits'] for r in rows),
    origin_delta_after_landing_mm=float(shift))
(D/'journey.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('PASS',len(rows),'samples; minimum in gate',report['minimum_coverage'],'first rays',report['minimum_hits'],'landing motion',shift,flush=True)


