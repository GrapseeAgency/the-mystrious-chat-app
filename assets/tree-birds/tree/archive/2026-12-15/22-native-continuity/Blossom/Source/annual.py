"""Measure one Yoshino across the original time windows. No scene edits saved.
blender -b STUDIO.blend --disable-autoexec --python-exit-code 7 -P Source/annual.py -- Proof/Annual.json
"""
import bpy,sys,json,hashlib,numpy as np,math
from collections import Counter
from pathlib import Path
path=Path(bpy.data.filepath);target=Path(sys.argv[sys.argv.index('--')+1])
D=bpy.data;S=bpy.context.scene
assert S['main_base']=='a7d6eda4f1647b82d38507cc7c0ced56223a5131' and len(json.loads(S['lateral_study']))==59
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
poses=[1,22,49,64,81,113,127,173,199,203,219,234,337,442,489,510,547,652,736,757,862,967,1072,1177,1282,1327,1362,1382,1391,1403,1428,1456,1498,1522,1528,1545,1567,1607,1623,1634,1646,1702]
# Read budbreak, leaf crown, autumn and rest in each shortened season.
windows=json.loads(S['annual_windows'])
poses=sorted(set(poses+[a+t for a,n in windows[:13] for t in (14,60,87,107) if a+t>=1]))
if '--trial' in sys.argv:poses=[22,1382,1456,1567]
rows=[]
for t in poses:
 r=study(t);rows.append(r)
 print('GARDEN',t,r['bole_span_at_20cm_mm'],round(r['bole_top_m'],3),r['source_instances'],flush=True)
 assert sorted(r['bole_span_at_20cm_mm'])[0]>0
assert hashlib.sha256(path.read_bytes()).hexdigest()==h
target.write_text(json.dumps(dict(studio=path.name,sha256=h,wood_members=len(wood),windows=json.loads(S['annual_windows']),poses=rows,scope='Native viewport readback: trunk mesh cut by world plane z = 0.20 m, measuring spans along X and Y, not breast-height or a circle fit. Wood bounds use evaluated world vertices of the 1,503 permanent axes, excluding collapsed meshes under a millimetre, temporary branches, fan fields and leaves. These are not total canopy dimensions. Counts are nondegenerate Geometry Nodes instances grouped by parent, not a census of individual flowers or petals; realized geometry and tiny instances are not counted.'),ensure_ascii=False,indent=2))
