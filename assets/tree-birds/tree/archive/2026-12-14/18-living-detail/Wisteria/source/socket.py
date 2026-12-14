"""Does the finished (subdivided) pedicel actually touch the cup?

Probe the same saved data block at the same modifier levels that Cycles uses,
without changing either master. Compare several stages of the same eight sprays.
Both a proper crossing and an overlap are expected where the stalk enters its
own calyx, unlike two petals pushing through one another.
"""
import bpy,json,hashlib,runpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
strict=runpy.run_path(str(Path(__file__).with_name('cross.py')))['hits']
D=bpy.data;s=bpy.context.scene;tag=s.name.lower().split()[0]
assert tag in ('kasaneiro','aoba')
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
guide=sorted((o for o in next(c for c in p.children if c.name.startswith('05')).objects if 'Fuji • curtain' in o),key=lambda o:o.name)
air={o['Aoba · flower']:o for o in p.all_objects if 'Aoba · flower'in o}
assert len(guide)==304
def point(seq):
 x=np.empty(3*len(seq),'f');seq.foreach_get('co',x);return x.reshape(-1,3).astype('d')
def vis(o):return not o.hide_render and (not o.parent or not o.parent.hide_render)
def local_xy(v):
 used,local=np.unique(v.ravel(),return_inverse=True)
 return used,local.reshape(-1,3)
def topology(mesh):
 mesh.calc_loop_triangles()
 tr=mesh.loop_triangles;idx=np.empty(len(tr),'i');tr.foreach_get('polygon_index',idx)
 a=np.empty(len(mesh.polygons),'i');mesh.attributes['aoba_socket_check'].data.foreach_get('value',a)
 tria=np.empty(len(tr)*3,'i');tr.foreach_get('vertices',tria);tria=tria.reshape(-1,3)
 side=a[idx]
 assert set(np.unique(side))=={0,1,2}
 return tuple(local_xy(tria[side==k])for k in (1,2))
def probe(o,d):
 q=o.evaluated_get(d);m=q.data
 assert len(m.polygons)>107
 k=(len(m.vertices),len(m.polygons))
 if k not in cached:cached[k]=topology(m)
 x=point(m.vertices)@np.array(q.matrix_world.to_3x3()).T*1000.
 (si,st),(ci,ct)=cached[k]
 a=x[si];b=x[ci]
 u=BVHTree.FromPolygons(a.tolist(),st.tolist(),all_triangles=True)
 v=BVHTree.FromPolygons(b.tolist(),ct.tolist(),all_triangles=True)
 pairs=u.overlap(v)
 if len(pairs):
  ids=np.array(pairs,dtype=int)
  if strict(a[st[ids[:,0]]],b[ct[ids[:,1]]]).any():return 0.
 return round(min(min(v.find_nearest(t)[3]for t in a),min(u.find_nearest(t)[3]for t in b)),6)
tracked={};cached={};labels={};rows=[];n=0
try:
 for o in guide:
  m=o.data;crease=m.attributes.get('crease_edge')
  if tag=='aoba':
   assert crease and sum(e.value>.99 for e in crease.data)==8
   assert all(crease.data[e.index].value>.99 for e in m.edges if max(e.vertices)<4 or (min(e.vertices)>=8 and max(e.vertices)<12))
  att=m.attributes.new(name='aoba_socket_check',domain='FACE',type='INT')
  assert len(att.data)==107 and att.name=='aoba_socket_check'
  att.data.foreach_set('value',np.array([1]*10+[2]*12+[0]*85,dtype='i'))
  labels[m]=att.name;m.update()
 for obj in guide+list(air.values()):
  mod=next(q for q in obj.modifiers if q.type=='SUBSURF')
  assert mod.show_render and not mod.show_viewport
  tracked[mod]=(mod.levels,mod.show_viewport)
  mod.levels=mod.render_levels;mod.show_viewport=True
 for f in (684,705,726,741,753,778,785,1064):
  s.frame_set(f)
  dep=bpy.context.evaluated_depsgraph_get()
  seen=loose=0;seams=[];tested=[]
  for o in guide:
   q=air.get(o.name)
   item=o if vis(o)else q if q and vis(q)else None
   if item is None:continue
   seen+=1;n+=1
   tested.append(o.name)
   if item!=o:loose+=1
   sep=probe(item,dep)
   if sep:seams.append([o.name,sep])
  rows.append(dict(frame=f,examined=seen,air_control=loose,referenced_names=tested,no_proper_cut=seams))
  print('CONTACTS',tag,f,seen,loose,'no confirmed cut',len(seams),flush=True)
finally:
 for mod,(level,on) in tracked.items():
  mod.levels=level;mod.show_viewport=on
 for m,name in labels.items():m.attributes.remove(m.attributes[name]);m.update()
assert n>560
data={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'examined':n,'not_confirmed':sum(len(x['no_proper_cut'])for x in rows),
 'scope':'Render-level subdivision in a disposable evaluation of the same editable file. Visible attached and falling controls from the eight camera sprays, at the listed frames. Checks for the stalk surface entering the calyx body (not the teeth or petals). Any stalk without a strict triangle intersection lists an upper bound on the nearest surface distance in world mm, sampled at evaluated vertices in both directions. Zero is also used for contacts within 0.5 nm. Poses after a release can differ between the two versions. Not a test of every frame, inter-flower collisions or exact renderer tessellation.', 'samples':rows}
Path(tag+'-socket.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
