"""Read the saved geometric output of the leaf modifier, from the
unmodified master. No sampling of the authoring routines. Never save this
transient pruned graph. Camera checks use the same scene world transforms.
"""
import bpy,hashlib,json,numpy as np
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.kdtree import KDTree
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Grain')
H=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
for name in ('sprig.py','edges.py','windlight.py','down.py'):
 embedded=D.texts['Sprig • '+name].as_string().strip()
 assert hashlib.sha256(embedded.encode()).hexdigest()=={'sprig.py': '9e3056500f14ce4be03977006befb23c40431f50b6602bd625ffeab42b1ccace', 'edges.py': 'c0f19d8c3be8b653a42577d8d66d381d80e524bcd741964478bd32d0b30ac1ff', 'windlight.py': '3adc85b6684280e34573ad675f00bcb3a4b707352bcc09c2d68a2a7e5a242c33', 'down.py': '10465f7aada87c0f037130ad954e84508542b834bd43d0fd7d975ce8aee69edd'}[name],name
axils=[o for o in s.objects if 'Fuyume • leaf'in o]
G=D.node_groups['Sprig · A brief coat of down']
assert len(axils)==101 and G.is_modifier
ports={p.name:p.identifier for p in G.interface.items_tree if p.item_type=='SOCKET'and p.in_out=='INPUT'}
names=['Leaf • young lateral 01.03','Unfurling pinna • 13.02'];control={}
ages=Counter()
for o in axils:
 leaf=D.objects[o['Fuyume • leaf']]
 mod=leaf.modifiers[-1]
 assert mod.type=='NODES'and mod.node_group==G and mod.show_render and not mod.show_viewport
 xs=json.loads(o['Fuyume • starts']);assert 0<len(xs)<=3
 expected=(xs+[5000.]*3)[:3]
 actual=[mod[ports[k]]for k in ('First','Second','Third')]
 assert np.allclose(actual,expected,rtol=0.,atol=.0001)
 young='Ibuki attachment intervals' in leaf
 age=mod[ports['Youth']]
 assert age==(22. if young else 54.)
 ages[int(age)]+=1
 control[leaf.name]=xs
assert len(control)==101 and ages=={22:77,54:24}
cameras={o['Sprig · leaf']:o for o in s.objects if o.type=='CAMERA' and 'Sprig · leaf' in o}
assert set(cameras)==set(names)
keep=set(cameras.values())
for name in names:
 o=D.objects[name]
 while o:keep.add(o);o=o.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def mesh(o):
 bpy.context.view_layer.update()
 dep=bpy.context.evaluated_depsgraph_get()
 q=o.evaluated_get(dep);m=q.data
 a=np.empty(len(m.vertices)*3,'f')
 m.vertices.foreach_get('co',a)
 return a.reshape(-1,3).astype(float),len(m.polygons),np.asarray(q.matrix_world).copy()
def collect(o,f):
 mod=o.modifiers[-1]
 mod.show_viewport=False
 s.frame_set(f)
 V,faces,T=mesh(o)
 mod.show_viewport=True
 W,faces1,T1=mesh(o)
 assert np.array_equal(T,T1) and np.allclose(W[:len(V)],V,rtol=0.,atol=.0000003), (o.name,f,len(V),len(W))
 v=W[len(V):].reshape(-1,4,5,3)
 assert faces1==faces+17*len(v)
 row={'leaf':o.name,'frame':f,'visible':not o.hide_render,'base_vertices':len(V),'bristles':len(v)}
 if not len(v):return row
 # A five-sided closed cone. Select base by larger end radius.
 avg=v.mean(2);r=np.linalg.norm(v-avg[:,:,None,:],axis=3).mean(2)
 wide=int(r[0].argmax());assert wide in (0,3)
 assert (np.argmax(r,axis=1)==wide).all()
 a,b=avg[:,wide,:],avg[:,3-wide,:]
 # Cross-check root location on the evaluated surface, in millimetres.
 tree=KDTree(len(V))
 for i,p in enumerate(V):tree.insert(Vector(p),i)
 tree.balance()
 distances=[tree.find(Vector(p))[2]*1000 for p in a]
 assert max(distances)<.022, (o.name,f,max(distances))
 delta=b-a
 extent=np.linalg.norm(delta,axis=1)*1000
 length=np.linalg.norm(delta@T[:3,:3].T,axis=1)*1000
 row.update(peak_root_offset_local_mm=round(max(distances),6),median_local_length_mm=round(float(np.median(extent)),6),
     median_world_length_mm=round(float(np.median(length)),6),max_world_length_mm=round(float(length.max()),6))
 return row
rows=[]
for key,name in enumerate(names):
 leaf=D.objects[name];cam=cameras[name]
 for sd in leaf.modifiers:
  if sd.type=='SUBSURF'and sd.show_render:sd.show_viewport=True;sd.levels=sd.render_levels
 for start in control[name]:
  f=int(np.ceil(start))
  track=[]
  for offset in ([2,6,9,12,15,18,20,22,28]if not key else[3,9,16,19,23,28,34,40,46,52,55,60]):
   frame=f+offset
   row=collect(leaf,frame);rows.append(row);track.append(row)
   print('LEAF',row,flush=True)
  assert track[0]['bristles']>0 and track[-1]['bristles']==0
  sizes={r['bristles']for r in track if r['bristles']};assert len(sizes)==1
  lengths=[r.get('median_local_length_mm',0.)for r in track]
  assert max(np.diff(lengths))<.000025
summary={'master_sha256':H,'bud_leaf_links':len(control),'starts':sum(map(len,control.values())),
 'full_spring_coats_by_duration_frames':dict(ages),'sampled_poses':len(rows),
 'evaluated_shafts_including_repeated_sites':sum(r['bristles']for r in rows),
 'worst_nearest_leaf_vertex_local_mm':max(r.get('peak_root_offset_local_mm',0.)for r in rows),
 'scope':'Every linked leaf clock and render toggle read directly. At all listed dates, two selected leaves had render-level subdivision and the same Geometry Nodes graph temporarily enabled in the viewport, compared to their no-down output. No hair-motion physics; shafts are swept cones about evaluated leaf vertices, root distances in object space; checks exclude subframes and mutual intersections.',
 'details':rows}
Path('bristles.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
print('DOWN PASSED',summary['starts'],summary['evaluated_shafts_including_repeated_sites'],flush=True)
