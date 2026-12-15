"""When a previous surface intersection disappears, test for full entombment in the native trunk.
blender -b EDITABLE.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/solid.py -- Proof/Contacts.json Proof/Solid.json
"""
import bpy,json,sys,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
old,out=map(Path,sys.argv[sys.argv.index('--')+1:])
r=json.loads(old.read_text());source=Path(bpy.data.filepath)
finger=hashlib.sha256(source.read_bytes()).hexdigest()
assert r['hashes'][source.name]==finger
D=bpy.data;S=bpy.context.scene
def get(m):
 m.calc_loop_triangles()
 v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 return BVHTree.FromPolygons(v.tolist(),[list(t.vertices)for t in m.loop_triangles],all_triangles=True,epsilon=1e-7),v
def parity(T,x,dir):
 d=Vector(dir).normalized();q=Vector(x);n=0
 for _ in range(32):
  loc,N,j,m=T.ray_cast(q,d,3.)
  if loc is None:return n%2==1
  n+=1;q=loc+d*3e-6
 raise AssertionError('Unexpected repeated intersections')
rows=[]
for t in r['frames']:
 date=t['frame']
 if not t['new_losses']:continue
 S.frame_set(date);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 surface,_=get(D.objects['TRUNK'].evaluated_get(dg).data)
 for name in t['new_losses']:
  root,u=get(D.objects[name].evaluated_get(dg).data)
  dirs=((1,.031,.07),(.018,1,.073),(.05,.07,-1))
  assert not surface.overlap(root)
  rays=[[parity(surface,p,v)for v in dirs]for p in u]
  cc=sum(sum(h)>=2 for h in rays)
  individual=[sum(h[i]for h in rays)for i in range(3)]
  depth=[float(surface.find_nearest(Vector(p))[3])*1000 for p in u]
  print('SOLID_NATIVE',date,name,cc,len(u),individual,min(depth),max(depth),flush=True)
  assert cc==len(u) and min(depth)>0.
  rows.append(dict(frame=date,shoulder=name,vertices=len(u),fully_inside=cc,votes=individual,
      min_solid_depth_mm=round(min(depth),6),max_solid_depth_mm=round(max(depth),6),surface_pairs=0,
      reason='Fully embedded rather than detached; its faces do not cross the exterior triangles.'))
ans=dict(model=source.name,sha256=finger,tests=rows,scope='Majority ray parity in three skew directions, with at least two of three inside votes per vertex and positive exterior clearance at every tested vertex.')
out.write_text(json.dumps(ans,indent=2))
print('PASS',len(rows),'missing surface intersections reconciled as enclosed root volume.')
