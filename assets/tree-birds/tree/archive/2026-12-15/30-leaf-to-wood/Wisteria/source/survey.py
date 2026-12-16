"""Track real leaflet panels against existing woody members, no scene saves."""
from pathlib import Path
from collections import Counter
import json,hashlib,bpy,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
PARENT='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
with Path(D.filepath).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
leaves=[o for o in plant.all_objects if o.type=='MESH' and 'Leaflets'in o]
wood=[o for k in plant.children if k.name[:2] in ('01','02','09','10','13','18') for o in k.objects if o.type=='MESH']
assert len(leaves)==815
keep=set(wood+leaves)
for o in list(keep):
 p=o.parent
 while p:keep.add(p);p=p.parent
 for c in o.constraints:
  a=getattr(c,'target',None)
  if a:keep.add(a)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def get(o,dep):
 e=o.evaluated_get(dep);m=e.data;T=np.array(e.matrix_world)
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
 v=v.reshape(-1,3).astype('d')@T[:3,:3].T+T[:3,3]
 m.calc_loop_triangles()
 t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t)
 return v,t.reshape(-1,3)
def bvh(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
out={}
for f in (59,83,123,181,248,329,463,527,624,686,726,744,793,832,886,929,945,1045,1084):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 bed=[(o,*get(o,dep))for o in wood if not o.hide_render]
 mn=np.stack([v.min(0)for o,v,t in bed]);mx=np.stack([v.max(0)for o,v,t in bed])
 tests={};coll=[]
 for o in leaves:
  if o.hide_render:continue
  v,t=get(o,dep);n=o['Leaflets'];k=len(o.data.vertices)-n*61
  if len(v)!=len(o.data.vertices):continue
  # Actual panel surfaces only; don't mistake an intentionally inserted
  # rachis or basal petiolule for interference with old branch wood.
  z=t-k;mask=(z>=0).all(1)&((z%61)<40).all(1)
  triangles=t[mask];pinna=(triangles[:,0]-k)//61
  if not len(triangles):continue
  vmin=v[triangles].min((0,1));vmax=v[triangles].max((0,1))
  cand=np.where(((vmax>=mn)&(vmin<=mx)).all(1))[0]
  if not len(cand):continue
  leaf=bvh(v,triangles)
  for j in cand:
   w,a,b=bed[j]
   # The old early runner treatment already protects these authored seams.
   if o.get('Hikari departure contact end') is not None:continue
   if w not in tests:tests[w]=bvh(a,b)
   cross=leaf.overlap(tests[w])
   for i,num in Counter(int(pinna[i])for i,_ in cross).items():
    coll.append({'leaf':o.name,'wood':w.name,'blade':i,'pairs':num})
 out[str(f)]=coll
 print(f,len([o for o in leaves if not o.hide_render]),len(coll),sum(c['pairs']for c in coll),sorted(coll,key=lambda r:-r['pairs'])[:6],flush=True)
 report={'master_sha256':PARENT,'poses':out,'scope':'Native evaluated, before render-only finish. Blade surface triangle overlap pairs, excluding rachis and petiolule seats, with visible woody branches; point locations/art clocks untouched. These are not exhaustive collision events.'}
Path('leaf-wood-survey.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
