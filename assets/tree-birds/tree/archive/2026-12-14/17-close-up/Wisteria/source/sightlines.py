"""How much of each target petal grid is covered by a foreground leaf?
Sample surface control vertices in scene space; very thin mesh features may still occlude."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
from pathlib import Path
import bpy, hashlib, json, numpy as np
s=bpy.context.scene;D=bpy.data
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
leaves=list(next(c for c in p.children if c.name[:2]=='03').objects)
cameras={c.name[:2]:c for c in s.objects if c.type=='CAMERA' and c.name[:2] in ('38','39','41','60','61','62','63','64','65')}
results={}
for f in (690,700,706,709,712,715,718,721,724,726,729,732,735,738,741,744,747,750,752,754,1047,1064,1084):
 s.frame_set(f)
 dep=bpy.context.evaluated_depsgraph_get()
 links={n:D.objects[c['Focus flower']] for n,c in cameras.items()}
 boxes=[];meshes=[]
 for obj in leaves:
  if obj.hide_render:continue
  g=obj.evaluated_get(dep);m=np.array(g.matrix_world)
  v=np.array(g.bound_box)@m[:3,:3].T+m[:3,3]
  boxes.append([v.min(0),v.max(0)]);meshes.append(g)
 bs=np.array(boxes)
 cache={};current={}
 for key,c in cameras.items():
  target=links[key];q=target.evaluated_get(dep)
  if target.hide_render:continue
  center=c.matrix_world.translation.copy()
  net=[q.matrix_world@q.data.vertices[k].co for k in (29,33,34,35,38,39,40,43,44,45,49,64,89)]
  lo=np.min([center,*net],axis=0);hi=np.max([center,*net],axis=0)
  occluded=set()
  if len(bs):
   candidate=np.flatnonzero(np.all((bs[:,0]<=hi)&(bs[:,1]>=lo),axis=-1))
   for i in candidate:
    if i not in cache:
     a=meshes[i];data=a.data
     cache[i]=BVHTree.FromPolygons([a.matrix_world@h.co for h in data.vertices],[list(face.vertices) for face in data.polygons])
    tree=cache[i]
    for idx,u in enumerate(net):
     if idx in occluded:continue
     ray=u-center
     if tree.ray_cast(center,ray,ray.length)[0] is not None:occluded.add(idx)
  current[key]=len(occluded)
 results[f]=current
 print('LENS',f,current,flush=True)
Path('sightlines.json').write_text(json.dumps(dict(master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),names={k:o.name for k,o in links.items()},scope='Intervening compound-leaf control polygons on 13 rays from the optical centre to a target flower. Body of the exposure and other occluders are not tested.',hidden_points=results),indent=2,ensure_ascii=False))

