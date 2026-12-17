"""Measure selected stages of this exact reconstructed Studio.
Method inherited from the published A Bud Becomes a Branch native annual auditor.
"""
import bpy,sys,json,hashlib,numpy as np,math
from collections import Counter
from pathlib import Path
path=Path(bpy.data.filepath);target=Path(sys.argv[sys.argv.index('--')+1])
D=bpy.data;S=bpy.context.scene
assert len(json.loads(S['lateral_study']))==59
h=hashlib.sha256(path.read_bytes()).hexdigest()
axes=json.loads(S['source_wood_ids']); assert len(axes)==1503 and axes[0]=='TRUNK'
wood=[D.objects[n] for n in axes]
def position(o):
 m=o.data;a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a)
 p=a.reshape(-1,3).astype('d');M=np.asarray(o.matrix_world)
 return p@M[:3,:3].T+M[:3,3]
def diameter(o,height=.2):
 m=o.data;x=position(o);a=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',a)
 u,v=x[a.reshape(-1,2)].transpose(1,0,2)
 keep=(u[:,2]-height)*(v[:,2]-height)<0
 u=u[keep];v=v[keep];cross=u+(v-u)*((height-u[:,2])/(v[:,2]-u[:,2]))[:,None]
 assert len(cross)>4,(o.name,len(cross),x.min(0),x.max(0))
 return [round(float(v*1000),4)for v in np.ptp(cross[:,:2],axis=0)]
def study(t):
 S.frame_set(t);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 b=D.objects['TRUNK'].evaluated_get(dg)
 y=position(b);vmax=y[:,2].max()
 extents=[]
 # Dormant members are collapsed to a point at their eventual position.
 # Discard those points. Exclude the fan and temporary nursery collections,
 # whose parked control geometry also reaches the height of a mature tree.
 for ob in wood:
  obj=ob.evaluated_get(dg)
  if obj.hide_render or obj.type!='MESH' or not len(obj.data.vertices):continue
  M=np.asarray(obj.matrix_world);corners=np.asarray(obj.bound_box)
  pts=corners@M[:3,:3].T+M[:3,3]
  if np.linalg.norm(np.ptp(pts,axis=0))<.001:continue
  co=position(obj)
  if np.linalg.norm(np.ptp(co,axis=0))<.001:continue
  extents.append((co.min(0),co.max(0)))
 extents=np.asarray(extents); assert np.isfinite(extents).all()
 low=extents[:,0,:].min(0);high=extents[:,1,:].max(0)
 counts=Counter()
 for obj in dg.object_instances:
  if not obj.is_instance or not obj.parent:continue
  parent=obj.parent.original.name
  if not ('|'in parent or '•'in parent):continue
  M=obj.matrix_world.to_3x3()
  if abs(M.determinant()) < 1.e-12:continue
  counts[parent]+=1
 return dict(frame=t,wood_extent_min_m=low.tolist(),wood_extent_max_m=high.tolist(),bole_span_at_20cm_mm=diameter(b),bole_top_m=float(vmax),noncollapsed_permanent_axes=len(extents),source_instances=dict(sorted(counts.items())))

poses=[1,203,233,442,547,843,862,1282,1327,1382,1391,1456,1522,1545,1567,1623,1646,1702]
foliage={'04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush',
'Fan | alternate blades','Nurse wood | alternating serrate blades','Renewal | petioles and blades',
'Short shoots | alternate foliage'}
rows=[study(f) for f in poses];data={x['frame']:x for x in rows}
def leaves(f): return sum(data[f]['source_instances'].get(x,0)for x in foliage)
def axis(f): return data[f]['noncollapsed_permanent_axes']
assert .54<data[1]['wood_extent_max_m'][2]<.56 and axis(1)==1
assert data[1702]['wood_extent_max_m'][2]>7.5 and all(axis(f)==1503 for f in poses if f>=1282)
for i in (0,1):
 a=[data[f]['bole_span_at_20cm_mm'][i] for f in [1,442,547,862,1282,1567,1702]]
 assert all(x<y for x,y in zip(a,a[1:])),a
assert leaves(1456)>leaves(1522)>leaves(1545)>leaves(1567)==0
assert leaves(1327)==0<leaves(1382)<leaves(1456)
assert leaves(1567)<leaves(1623)<leaves(1702)
assert data[1382]['source_instances']['03 • Axillary clusters']==data[1623]['source_instances']['03 • Axillary clusters']==19824
assert hashlib.sha256(path.read_bytes()).hexdigest()==h
for row in rows:row['attached_leaf_field_instances']=leaves(row['frame'])
target.write_text(json.dumps(dict(source_sha256=h,source_file=path.name,native_dates=len(rows),wood_members=len(wood),year_windows=json.loads(S['annual_windows']),poses=rows,scope='Native world-space end points and bole at z=0.20m, not full canopy extents. Branch ids are permanent source axes, foliage are evaluated instance-bank counts, not field metrics. Sampled edited model, not anatomical proof of every subframe.'),ensure_ascii=False,indent=2)+'\n')
print('WHOLE TREE AUDIT PASS',len(rows),data[1]['wood_extent_max_m'][2],data[1702]['wood_extent_max_m'][2],leaves(1567),leaves(1702),flush=True)
