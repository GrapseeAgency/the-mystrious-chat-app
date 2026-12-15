"""Reopen both files to compare protected anatomy and the traced terminal contacts."""
import bpy,sys,json,numpy as np,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
D,new,record=(Path(x).resolve()for x in sys.argv[sys.argv.index('--')+1:])
R=json.loads(record.read_text());ROWS=R['records'];D.mkdir(exist_ok=True,parents=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)==R['input_SHA256'] and sha(new)==R['master_SHA256']
def A(c,k,w=3,dt='f'):
 a=np.empty((len(c),w),dtype=dt);c.foreach_get(k,a.ravel());return a
def mask(m,slot):
 I=np.flatnonzero(A(m.polygons,'material_index',1,'i').ravel()==slot)
 z=set(i for j in I for i in m.polygons[j].vertices)
 return np.array(sorted(z),dtype='i')
def sig(mesh):
 return hashlib.sha256(A(mesh.loops,'vertex_index',1,'i').tobytes()+A(mesh.polygons,'material_index',1,'i').tobytes()).hexdigest()
def isolated():
 audit=bpy.data.scenes.new('Temporary original organ study')
 for r in ROWS:audit.collection.objects.link(bpy.data.objects[r['name']])
 bpy.context.window.scene=audit;audit.frame_set(481);g=bpy.context.evaluated_depsgraph_get()
 result={}
 for r in ROWS:
  o=bpy.data.objects[r['name']];m=o.evaluated_get(g).data;x=A(m.vertices,'co').astype('d')
  slot=next(j for j,x in enumerate(o.data.materials)if x.name in ('Bark • cinnamon shoot','Bark • living terminal transition'))
  I=mask(m,slot);P=np.array([p.use_smooth for p in m.polygons if p.material_index==slot])
  result[r['name']]=dict(x=x,collar=I,smooth=int(np.count_nonzero(P)),faces=len(m.polygons),topology=sig(m),raw=A(o.data.vertices,'co'))
  print(r['name'],len(x),len(I),int(np.count_nonzero(P)),flush=True)
 return result
def bvh(m,X):
 m.calc_loop_triangles();i=A(m.loop_triangles,'vertices',3,'i')
 return BVHTree.FromPolygons(X,i,all_triangles=True)
def hits():
 s=next(c for c in bpy.data.scenes if c.name.startswith('01'))
 bpy.context.window.scene=s
 F=next(o for o in s.objects if o.get('V67 ID')=='trunk-1-late1-3-2')
 out={}
 for f in (458,472,481,489,556,9904):
  s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();stem=F.evaluated_get(g)
  T=np.array(stem.matrix_world);S=A(stem.data.vertices,'co')@T[:3,:3].T+T[:3,3]
  tip=S[-6:].mean(0);stem_bvh=bvh(stem.data,S)
  name,prefix=('Bud','Bud • winter casing')if f in (458,9904)else ('Fruit','Field / Fruit set')if f==556 else ('Cup','Flower • before leaves')
  d=1e6;M=T0=matched_name=None
  for it in g.object_instances:
   if not it.is_instance or it.parent.name!=prefix or it.object.name.split()[0]!=name:continue
   trans=np.array(it.matrix_world);gap=np.linalg.norm(trans[:3,3]-tip)
   if gap<d:
    d=float(gap);M=it.object.data;matched_name=str(it.object.name);T0=trans
  assert M is not None and d<.01,(f,d)
  X=A(M.vertices,'co').astype('d')@T0[:3,:3].T+T0[:3,3]
  Q=bvh(M,X);_p,_n,_it,gap=Q.find_nearest(V(tip))
  near=[Q.find_nearest(V(a))[-1]*1000 for a in S[-12:]]
  hit=stem_bvh.overlap(Q)
  out[f]=dict(organ=matched_name,position=T0.tolist(),origin_distance_to_axis_mm=d*1000,
    sampled_ring_min_to_surface_mm=float(min(near)),tip_center_surface_mm=float(gap*1000),
    intersecting_native_triangle_pairs=len(hit),wood_SHA256=hashlib.sha256(S.astype('<f8').tobytes()).hexdigest())
  print('Terminal attachment',f,out[f]['organ'],out[f]['intersecting_native_triangle_pairs'],flush=True)
 return out
matrix0=hits();a=isolated()
bpy.ops.wm.open_mainfile(filepath=str(new),load_ui=False,use_scripts=False)
matrix1=hits();b=isolated()
U=[]
for r in ROWS:
 n=r['name'];p,q=a[n],b[n];I=p['collar'];J=np.setdiff1d(np.arange(len(p['x'])),I)
 assert p['raw'].tobytes()==q['raw'].tobytes()
 assert p['faces']==q['faces'] and p['topology']==q['topology'] and (I==q['collar']).all()
 d=np.linalg.norm(p['x']-q['x'],axis=1)*1000
 assert np.max(d[J])<=.006,(r['role'],n,np.max(d[J]))
 assert np.max(d[I])>.10,(n,np.max(d[I]))
 assert q['smooth']>=p['smooth']
 U.append(dict(name=n,unchanged_protected_evaluated_vertices=len(J),maximum_protected_shift_mm=float(np.max(d[J])),
  max_seat_shift_mm=float(np.max(d[I])),original_mesh_exact=True,original_topology_exact=True,
  smooth_collar_faces_before=p['smooth'],smooth_collar_faces_after=q['smooth']))
for fr,p in matrix0.items():
 q=matrix1[fr]
 assert p['wood_SHA256']==q['wood_SHA256'] and p['position']==q['position'] and p['organ']==q['organ'],(fr,p,q)
 assert p['intersecting_native_triangle_pairs']>0 and q['intersecting_native_triangle_pairs']>0,(fr,p,q)
 if fr==556:assert p==q,(fr,p,q)
def early_visibility():
 all_names={r['name']for r in ROWS};r=[]
 for pose,f in ('01',978),('04',989):
  s=next(s for s in bpy.data.scenes if s.name.startswith(pose))
  bpy.context.window.scene=s;s.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
  count=sum(i.is_instance and i.object.name in all_names for i in g.object_instances)
  assert count==0,(pose,f,count)
  r.append(dict(pose=pose,frame=f,visible_altered_organ_instances=count))
 return r
younger=early_visibility()
(D/'native-young-exclusion.json').write_text(json.dumps(dict(master_SHA256=R['master_SHA256'],frames=younger,
 scope='The two credited original juvenile references have no revised reproductive source instance at these native frames in the reopened candidate.'),indent=2)+'\n')

proof=dict(input_SHA256=R['input_SHA256'],master_SHA256=R['master_SHA256'],records=U,
 before=matrix0,after=matrix1,unchanged_attachment_transforms=True,
 scope='Direct topology and unique seat-material vertex comparisons on 22 source organs, parallel native six-date terminal witness. Ghost isolate scene exists only during audit and was not saved. Measured intersection is intentional contact at the lower seat, not a whole-plant collision or biomechanical simulation.')
(D/'terminal-readback.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print('Readback:',len(U),len(matrix0),'variants/date cases',flush=True)
