"""Frame a small piece of the real underside. Temporary camera; no scene save.
Run on the final Unfurl first, then on Axil. Same focus / lamp / field,
no re-shading or drawing over pixels. Distances in the same world space.
"""
from pathlib import Path
import bpy, numpy as np, hashlib, sys, json, runpy, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
folder,edition=sys.argv[sys.argv.index('--')+1:]
D=Path(folder).resolve()
assert edition in ('Axil','Unfurl')
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
lineage=json.loads((D/'continuity.json').read_text())
assert sha==lineage[('output' if edition=='Unfurl' else 'input')+'_SHA256']
s=next(o for o in bpy.data.scenes if o.name.startswith('01'))
bpy.context.window.scene=s;s.frame_set(1319)
dg=bpy.context.evaluated_depsgraph_get()
records=json.loads((D/(('output'if edition=='Unfurl'else'input')+'-blades.json')).read_text())
reference=next(o for o in records['poses']['01']if o['frame']==1319)
carrier=next(q for q in reference['leaves']if q['station']==6)
assert carrier['source'].startswith('Blade 11')
view=np.array(carrier['transform'])
def normalise(q):
 return q/np.maximum(1.e-12,np.linalg.norm(q,axis=-1,keepdims=True))
def feature(q,k,n=1):
 a=np.empty(len(q)*n,'f')
 q.foreach_get(k,a)
 return a.reshape(-1,n).astype(float)if n>1 else a.astype(float)
def geom(m,M):
 P=feature(m.vertices,'co',3)@M[:3,:3].T+M[:3,3]
 m.calc_loop_triangles()
 T=feature(m.loop_triangles,'vertices',3).astype('i')
 return P,T
P=[];F=[];owners=[];offset=0;count=0
for i in dg.object_instances:
 if not i.is_instance or not i.object.name.startswith('Blade ')or not i.parent.name.endswith('Nursery flush'):continue
 M=np.array(i.matrix_world)
 m=i.object.data;x,t=geom(m,M)
 label=np.full(len(t),-1,'i')
 if np.max(abs(M-view))<1e-6:
    assert i.object.name==carrier['source']
    label[:]=-2;count+=1
    whole=x
    if edition=='Unfurl':
        down=feature(m.attributes['Unfurl hair'].data,'value')>.5
        anchor=feature(m.attributes['Unfurl anchor'].data,'vector',3)[down][::5]
        low=feature(m.attributes['Unfurl underside'].data,'value')>.5
        blade=~(down|low)
        ids=np.flatnonzero(blade)
        normals=normalise(feature(m.vertices,'normal',3)[blade]@np.linalg.inv(M[:3,:3]))
        a,b=anchor[:,:2].astype('i').T;u=anchor[:,2:3]
        out=-normalise((1-u)*normals[a]+u*normals[b])
        allx=x[down].reshape(-1,5,3)
        r=allx[:,:2].mean(1);h=allx[:,2:4].mean(1);tip=allx[:,4]
        middle=allx[:,2:5].mean(1)
        assert len(tip)==1954
        rid=np.full(len(x),-1,'i');rid[down]=np.repeat(np.arange(len(r)),5)
        hit=down[t].all(axis=1)
        label[hit]=rid[t[hit,0]]
    else:ids=np.arange(len(x))
    base=x[ids]
 P.append(x);F.append(t+offset);owners.append(label);offset+=len(x)
assert count==1
for key in ['trunk','Field / Feather shoots']:
 o=s.objects[key].evaluated_get(dg)
 x,t=geom(o.data,np.array(o.matrix_world))
 P.append(x);F.append(t+offset);owners.append(np.full(len(t),-3,'i'));offset+=len(x)
v=np.concatenate(P);tri=np.concatenate(F)
bvh=BVHTree.FromPolygons(v,tri,all_triangles=True)
mask=np.concatenate(owners)
def probe(origin,vector):
 _,_,k,_=bvh.ray_cast(origin,vector.normalized())
 return -4 if k is None else int(mask[k])
def grid(origin,quat,n):
 rays=[]
 for j in range(n):
    for i in range(n):
      unit=quat@V((width*((i+.5)/n-.5),width*((j+.5)/n-.5),-distance))
      rays.append(probe(origin,unit))
 a=np.array(rays)
 return np.mean((a==-2)|(a>=0)),len(set(int(i)for i in a if i>=0)),sum(a>=0)
width=.0052;distance=.043
def arrange():
 # Test grazing directions near the bases of real fibres. No geometry is
 # clipped or hidden to expose the subject; outside foliage is left in place.
 rng=np.random.default_rng(509)
 edge=normalise(allx[:,1]-allx[:,0])
 height=np.linalg.norm(tip-r,axis=1)
 broad=np.linalg.norm(allx[:,1]-allx[:,0],axis=1)
 weights=height**.8*broad**1.7
 samples=rng.choice(len(tip),size=205,replace=False,p=weights/weights.sum())
 top=-1;result=None
 for seq in samples:
    opening=normalise(np.cross(out[seq],edge[seq]))
    up=out[seq]
    for slope in [.076,.245,.485]:
      angle=rng.normal(0,.34)
      rsign=rng.choice([-1,1])
      look=normalise(up*slope+rsign*(opening*math.cos(angle)+edge[seq]*math.sin(angle)))
      at=r[seq]*.57+tip[seq]*.43
      eye=V(at+distance*look)
      q=(-V(look)).to_track_quat('-Z','Y')
      if probe(eye,V(middle[seq])-eye)!=seq:continue
      # Positions in the underlying 5.2 mm field. Reward an edge in the
      # background and a visible cluster of long, side-lit fibres in front.
      basis=np.asarray(q.to_matrix())
      project=lambda x:(x-np.asarray(eye))@basis
      def image(p):
        X=project(p)
        return X[:,:2]*distance/np.maximum(.000001,-X[:,2:3])/width
      centres=image(middle)
      sel=(np.abs(centres).max(1)<.456)&(np.linalg.norm(middle-at,axis=1)<.0065)
      ids=np.flatnonzero(sel)
      if len(ids)<4:continue
      visible=[j for j in ids if probe(eye,V(middle[j])-eye)==j]
      if len(visible)<4:continue
      A=image(tip[visible])-image(r[visible])
      B=image(allx[visible,1])-image(allx[visible,0])
      projected=np.abs(A[:,0]*B[:,1]-A[:,1]*B[:,0])
      coverage,num,total=grid(eye,q,13)
      if coverage<.4:continue
      score=480*projected.sum()+.12*min(len(visible),35)-6*abs(coverage-.69)+float(look[2]<.15)
      if score>top:
        top=score;result=dict(eye=list(eye),target=list(at),orientation=list(q),unfurl_anchor=int(seq),unfurl_sampled_strip_centres=[int(i)for i in visible])
 assert result is not None
 return result
if edition=='Unfurl':
 record=arrange()
else:
 record=json.loads((D/'loupe-Unfurl.json').read_text())['lens']
 assert np.max(abs(view-np.array(record['leaf_matrix'])))<.00001
eye=V(record['eye']);target=V(record['target'])
import mathutils
q=mathutils.Quaternion(record['orientation'])
coverage,num,total=grid(eye,q,181)
if edition=='Unfurl':assert num>=3 and total>=10,(num,total)
data=bpy.data.cameras.new('Loupe / lower surface')
c=bpy.data.objects.new('Loupe / lower surface',data);s.collection.objects.link(c);s.camera=c
c.location=eye;c.rotation_mode='QUATERNION';c.rotation_quaternion=q
data.type='PERSP';data.lens=6.*distance/width;data.sensor_width=6.;data.sensor_fit='HORIZONTAL'
data.dof.use_dof=False;data.dof.focus_distance=distance
data.clip_start=.0001;data.clip_end=200.
s.frame_set(1319);g=bpy.context.evaluated_depsgraph_get()
cam=c.evaluated_get(g)
assert (cam.matrix_world@V((0.,0.,-distance))-target).length<.000001
parameters=dict(record,leaf_matrix=view.tolist(),camera_matrix=np.asarray(cam.matrix_world).tolist(),
 field_width_mm=width*1000,focus_mm=1000*distance,sensor_mm=data.sensor_width,lens_mm=data.lens,depth_of_field=False)
row=dict(scene=edition,sha256=sha,station=6,frame=1319,donor=carrier['source'],lens=parameters,width=640,samples=6,
 subject_fraction=float(coverage),distinct_strips_hit=int(num),rays_hitting_strips=int(total),rays=181**2,
 scope='Temporary perspective lens; 5.2 mm across at a focus distance of 43 mm. Unchanged scene, shading and natural lighting. Depth of field off for inspection. Rays count live nursery blade geometry, stem and temporary axes, not background or other scene objects. Each strip count is a first-hit geometry measurement, not a count of fibres discernible to an observer.')
(D/('loupe-'+edition+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n')
print('LOUPE',edition,coverage,num,total,flush=True)
sub=D/('baseline'if edition=='Axil' else 'renders')
sys.argv=['blender','--',str(sub),str(row['samples']),'01:Loupe / lower surface:1319:640:640:Loupe']
runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')

