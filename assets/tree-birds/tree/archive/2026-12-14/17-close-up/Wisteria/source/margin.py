"""Look for piercing and gaps at three of the actual camera subjects, after
subdivision. Measured in a disposable dependency graph, never saved."""
import bpy,numpy as np,itertools,json,hashlib,runpy
from mathutils.bvhtree import BVHTree
from pathlib import Path
strict=runpy.run_path(str(Path(__file__).with_name('cross.py')))['hits']
D=bpy.data;s=bpy.context.scene
objects={k:D.objects[next(c for c in s.objects if c.type=='CAMERA' and c.name.startswith(k+' ·'))['Focus flower']] for k in ('60','63','41')}
assert len(set(objects.values()))==3
def probe(obj):
 sub=next(m for m in obj.modifiers if m.type=='SUBSURF')
 assert sub.show_render and not sub.show_viewport
 sub.levels=sub.render_levels
 sub.show_viewport=True
 # Tag every original face. Face-domain integer labels are inherited by
 # child quads; none of the material assignments or positions are edited.
 labels=obj.data.attributes.new(name='panel_for_measurement',type='INT',domain='FACE')
 panel=[0]*10+[1]*11+[2]+[3+i for i in range(5) for j in range(16)]+[8]*5
 labels.data.foreach_set('value',np.asarray(panel,dtype=np.int32))
 obj.data.update()
 return sub,labels.name
mods={o:probe(o) for o in objects.values()}
names=['stalk','cup','lining','banner','left wing','right wing','left keel','right keel','teeth']
def inspect(obj,dep):
 q=obj.evaluated_get(dep);mesh=q.data;mesh.calc_loop_triangles()
 pos=np.empty(3*len(mesh.vertices),dtype='f');mesh.vertices.foreach_get('co',pos)
 # World scale and rotation, centred near zero for BVH precision.
 xyz=pos.reshape(-1,3)@np.array(q.matrix_world.to_3x3()).T*1000.
 tr=mesh.loop_triangles;t=np.empty(len(tr)*3,'i');tr.foreach_get('vertices',t);t=t.reshape(-1,3)
 p=np.empty(len(tr),'i');tr.foreach_get('polygon_index',p)
 lab=np.empty(len(mesh.polygons),'i');mesh.attributes[mods[obj][1]].data.foreach_get('value',lab)
 assert set(lab)==set(range(9)) and len(lab)>107
 idx=lab[p];xyzlist=xyz.tolist()
 F={k:t[idx==k]for k in range(9)}
 F[9]=t[(idx==1)|(idx==2)|(idx==8)] # whole cup
 tree={k:BVHTree.FromPolygons(xyzlist,faces.tolist(),all_triangles=True) for k,faces in F.items()}
 def hits(a,b):
  pairs=tree[a].overlap(tree[b])
  if not len(pairs):return 0
  ids=np.array(pairs,dtype=int)
  return int(strict(xyz[F[a][ids[:,0]]],xyz[F[b][ids[:,1]]]).sum())
 separate={}
 for j,k in itertools.combinations(range(3,8),2):
  n=hits(j,k)
  if n:separate[names[j]+' vs '+names[k]]=n
 teeth={};insertions={}
 for k in range(3,8):
  n=hits(k,8)
  if n:teeth[names[k]]=n
  # For each panel prove a measured surface contact or report the
  # nearest sampled vertex, not a proof that the entire seam is sealed.
  cut=hits(k,9)
  insertions[names[k]]=dict(triangle_pairs_meeting_cup=cut,nearest_sample_mm=0. if cut else round(min(tree[9].find_nearest(xyz[i])[3] for i in np.unique(F[k])),6))
 return dict(subdivision_level=mods[obj][0].levels,triangles=len(tr),petal_piercings=separate,teeth_piercings=teeth,contacts=insertions)
shots={'60':[679,686,689,696,699,706,720,724,735,741,744,1047,1064],
       '63':[708,715,720,726], '41':[726,745,752]}
results=[]
try:
 for f in sorted(set(sum(shots.values(),[]))):
  s.frame_set(f)
  dep=bpy.context.evaluated_depsgraph_get()
  for k,o in objects.items():
   if f not in shots[k] or o.hide_render:continue
   released=o.data.shape_keys.key_blocks.get('Standard released')
   if released and released.value>.001:continue
   r=inspect(o,dep)
   results.append(dict(camera_subject=k,name=o.name,frame=f,**r))
   print('MARGIN',k,f,r['triangles'],r['petal_piercings'],r['teeth_piercings'],flush=True)
finally:
 for o,(m,att) in mods.items():
  m.show_viewport=False
  o.data.attributes.remove(o.data.attributes[att])
assert {row['camera_subject'] for row in results}==set(shots)
rollup={
 'native_subject_poses':len(results),
 'petal_triangle_pairs':sum(sum(row['petal_piercings'].values())for row in results),
 'tooth_triangle_pairs':sum(sum(row['teeth_piercings'].values())for row in results),
 'tested_panels':sum(len(row['contacts'])for row in results),
 'panels_piercing_cup':sum(c['triangle_pairs_meeting_cup']>0 for row in results for c in row['contacts'].values()),
 'greatest_nearest_sample_mm':max(c['nearest_sample_mm']for row in results for c in row['contacts'].values())}
print('MARGIN SUMMARY',rollup,flush=True)
Path('margin-check.json').write_text(json.dumps(dict(master_sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),scope='The flower seen in 60, 61, 64 and 65, and the subjects of 63 and 41. The original Subdivision Surface modifiers temporarily evaluated in the dependency graph at their render levels, before any renderer-specific tessellation. Proper, strict triangle crossings within a flower. Contact with the lining or cup is expected; the five sepal teeth are additionally reported separately. Nearest sample is zero for a proper intersection, otherwise an upper bound on the minimum distance between the cup including its teeth and each petal, measured at evaluated petal vertices. No test of inter-flower, subframe or self-collisions.',summary=rollup,poses=results),ensure_ascii=False,indent=2))
