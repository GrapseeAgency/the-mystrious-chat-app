"""Test for coverage where the finite surfaces never cross. Run with just
the retained file; do not save the temporary reduced graph."""
from pathlib import Path
import json,hashlib,math,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=bpy.data;s=bpy.context.scene
base=hashlib.sha256(Path(d.filepath).read_bytes()).hexdigest()
source=json.loads(Path('grain-seats.json').read_text())
assert source['master_sha256']==base
table=source['nursery']['not_crossing_nearest_vertex_mm']
names={k for g in table.values()for k in g}
arms={k:d.objects[k]['Fuyume • cane']for k in names}
focus='Bud retained • Leaf • young lateral 01.03'
retained_leaf=d.objects[focus]['Fuyume • leaf']
hold=names|set(arms.values())|{retained_leaf}
april=[]
assert not any(d.objects[x].parent for x in hold)
d.batch_remove(ids=[o for o in d.objects if o.name not in hold]);d.orphans_purge(do_recursive=True)
for obj in d.objects:
 for mod in obj.modifiers:
  if mod.type=='SUBSURF' and mod.show_render:
   mod.show_viewport=True;mod.levels=mod.render_levels
def get(name):
 ob=d.objects[name].evaluated_get(dep);m=ob.data;T=np.array(ob.matrix_world)
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
 v=v.reshape(-1,3).astype(float)@T[:3,:3].T+T[:3,3]
 m.calc_loop_triangles()
 tr=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',tr)
 return v,tr.reshape(-1,3)
def farthest(pts,centre):
 return int(np.linalg.norm(pts-centre,axis=-1).argmax())
def parts(p,t):
 leaders=list(range(len(p)))
 def find(i):
  while leaders[i]!=i:
   leaders[i]=leaders[leaders[i]];i=leaders[i]
  return i
 for i,j,k in t:
  f=find(i);leaders[find(j)]=f;leaders[find(k)]=f
 grouped={}
 for i in range(len(p)):grouped.setdefault(find(i),[]).append(i)
 return list(grouped.values())
# Equal-area oblique probes with antipodal partners; the woody mesh may
# have uncapped ends. A ratio is a coverage measure, not a signed volume.
a=np.arange(32);z=(a+.5)/32;r=np.sqrt(1-z*z);t=2.3999632297*a+.46292
dirs=np.column_stack([r*np.cos(t),r*np.sin(t),z])
points=[Vector(x)for x in np.concatenate([dirs,-dirs])]
rows=[]
for key,group in table.items():
 s.frame_set(int(key));dep=bpy.context.evaluated_depsgraph_get()
 for node,closest in group.items():
  name=arms[node];wood,surface=get(name);bud,panels=get(node)
  trunk=BVHTree.FromPolygons(wood.tolist(),surface.tolist(),all_triangles=True)
  obj=BVHTree.FromPolygons(bud.tolist(),panels.tolist(),all_triangles=True)
  assert not obj.overlap(trunk)
  groups=parts(bud,panels)
  def test(p):return sum(trunk.ray_cast(Vector(p),ray)[0] is not None for ray in points)
  center=d.objects[node].matrix_world.translation
  hits=[test(bud[g[farthest(bud[g],np.asarray(center))]])for g in groups]
  if node==focus and not d.objects[retained_leaf].hide_render:
   blade,sides=get(retained_leaf)
   leaf=BVHTree.FromPolygons(blade.tolist(),sides.tolist(),all_triangles=True)
   april.append(dict(leaf=retained_leaf,frame=int(key),leaf_wood_triangle_pairs=len(leaf.overlap(trunk)),
    leaf_node_triangle_pairs=len(leaf.overlap(obj)),pivot_offset_mm=1000*(center-d.objects[retained_leaf].matrix_world.translation).length,
    farthest_leaf_vertex_wood_hits_of_64=test(blade[farthest(blade,np.asarray(center))])))
  rows.append(dict(frame=int(key),bud=node,cane=name,nearest_vertex_mm=closest,probe_count=len(hits),hits_of_64_on_farthest_component_vertex=hits,pivot_hits_of_64=test(center)))
assert len(rows)==source['nursery']['unconfirmed']
lo=min(min(g['hits_of_64_on_farthest_component_vertex'])for g in rows)if rows else None
result=dict(master_sha256=base,poses=len(rows),minimum_hits_of_64=lo,probes=sum(r['probe_count']for r in rows),rows=rows,first_leaf_under_bark=april,
 scope='All juvenile node poses where no surface crossing was recorded. One probe at the vertex furthest from the bud origin in each connected render-level island, plus the pivot. Each probe fires 64 directions toward its own wood. Surrounding coverage supports burial, but does not prove a sealed solid, continuous clearance between frames, or a watertight attachment.')
Path('wood-coverage.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print('WOOD COVERAGE',len(rows),result['probes'],lo,flush=True)
