"""Locate a repeatable optical target at the old leaf-cane interaction."""
import os,json,bpy,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
q=json.loads(Path(os.environ.get('DETAIL','detail-seat.json')).read_text())
leaf=D.objects[q['leaf']];wood=D.objects[q['wood']]
assert s.name.startswith('Uke •')
f=int(q['frame']);s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
def get(o):
 e=o.evaluated_get(dep);vv=np.empty(len(e.data.vertices)*3,dtype='f');e.data.vertices.foreach_get('co',vv)
 T=np.asarray(e.matrix_world)
 verts=vv.reshape(-1,3).astype('d')@T[:3,:3].T+T[:3,3]
 e.data.calc_loop_triangles();tt=np.empty(3*len(e.data.loop_triangles),dtype='i');e.data.loop_triangles.foreach_get('vertices',tt)
 return verts,tt.reshape(-1,3)
x,faces=get(leaf);a,b=get(wood)
start=len(leaf.data.vertices)-(leaf['Leaflets']-q['blade'])*61
cur=x[start:start+61];panels=faces[(faces>=start).all(1)&(faces<start+40).all(1)]-start
T=BVHTree.FromPolygons(a.tolist(),b.tolist(),all_triangles=True);L=BVHTree.FromPolygons(cur.tolist(),panels.tolist(),all_triangles=True)
pairs=L.overlap(T);assert pairs,(q,f)
near=Vector(cur[np.unique(panels[sorted({i for i,_ in pairs})].ravel())].mean(0))
touch,n0,*_=T.find_nearest(near);assert touch is not None
n=n0.normalized();stem=Vector(cur[40:43].mean(0));tip=Vector(cur[37]);u=(tip-stem).normalized()
t=(u-n*u.dot(n)).normalized()
if t.length<.05:t=n.cross(Vector((0,0,1))).normalized()
if t.length<.05:t=n.cross(Vector((1,0,0))).normalized()
# Do not look straight along the petiolule: retain some side silhouette
# of the leaf and an raking view of the living contact on the old branch.
view=(n*.77 + t*.40 + n.cross(t)*.53).normalized()
center=touch.lerp((stem+tip)*.5,.27)
eye=center+view*.40
q.update(dict(aim=list(center),eye=list(eye),quaternion=list((center-eye).to_track_quat('-Z','Y')),
 lens_type='ORTHO',ortho_width=max(.080,min(.25,(tip-stem).length*2.25)),upper_frame=max(1,min(1092,f+8)),
 lower_frame=max(1,min(1092,f-8)),parent_scene=s.name,
 scope='Native Uke surface root, exact same temporary camera used on before and after. Isolate the affected compound leaf and original interacting wood for a direct visual study.'))
Path(os.environ.get('LENS','detail-lens.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print('DETAIL',q,flush=True)
