"""Independent Blender reopen and local tepal mechanism readback.
Matched packet tests a set of poses, not collision freedom at all times."""
import bpy,sys,numpy as np,hashlib,json,collections,itertools,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];D=Path(a[0]);child=Path(a[1]);D.mkdir(parents=True,exist_ok=True)
REF='332181b54d6203581fdbb0b96a1bdc2736e8d9962c9aff400789bfc35cab1b25'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb')as q:
  while x:=q.read(1024*1024):h.update(x)
 return h.hexdigest()
assert sha(bpy.data.filepath)==REF
def ar(c,k='co',n=3,dtype='f'):
 a=np.empty(len(c)*n,dtype=dtype);c.foreach_get(k,a);return a.reshape(-1,n).astype('d')
def prop(mesh,k):
 return ar(mesh.attributes[k].data,'value',1).ravel()
def bank(new):
 sc=next(s for s in bpy.data.scenes if s.name.startswith('03'));bpy.context.window.scene=sc
 g=bpy.context.evaluated_depsgraph_get()
 q={};geom={}
 for o in sorted(sc.objects,key=lambda x:x.name):
  if 'Cup source'not in o or not o.name.startswith('Tepal '):continue
  raw=ar(o.data.vertices)
  e=o.evaluated_get(g);m=e.data;E=ar(m.vertices)
  m.calc_loop_triangles()
  idx=ar(m.loop_triangles,'vertices',3,'i').astype('i')
  assert len(raw)==126
  geom[o.name]=dict(positions=E,faces=idx,raw=raw,loops=ar(m.loops,'vertex_index',1,'i'),polygons=ar(m.polygons,'loop_total',1,'i'))
  if not new:continue
  d=ar(o.data.attributes['Ivory • rim offset m'].data,'vector')
  uv=o.data.uv_layers['Surface'].data
  VV=ar(uv,'uv',2)
  V=ar(o.data.loops,'vertex_index',1,'i').ravel().astype('i')
  Z=np.empty((126,2));Z[V]=VV
  GU=Z[:,0]
  Q=(raw+d).reshape(2,63,3)
  P=raw.reshape(2,63,3)
  gap1=np.linalg.norm(Q[0]-Q[1],axis=1)
  gap0=np.linalg.norm(P[0]-P[1],axis=1)
  assert np.max(np.linalg.norm(d[GU<=.125],axis=1))<2e-10
  assert np.all(gap1<=gap0+2e-8) and gap1.min()>.00024
  q[o.name]=dict(old_peak_mm=1000*gap0.max(),old_floor_mm=1000*gap0.min(),new_floor_mm=1000*gap1.min(),
    thin_points=int(np.sum(gap1/gap0<.78)),preserved_heel_tags=int(np.sum(GU<=.125)),
    thickness_ratio_min=float((gap1/gap0).min()),raw_displacement_mm=1000*np.linalg.norm(d,axis=1).max())
 assert len(geom)==144
 return geom,q

def frame(s,f):
 s.frame_set(int(f),subframe=f-int(f))
 return bpy.context.evaluated_depsgraph_get()
def sampled():
 s=next(s for s in bpy.data.scenes if s.name.startswith('01'));bpy.context.window.scene=s
 carrier=s.objects['Flower • before leaves']
 q=carrier.copy();q.name='Temporarily expose tepal trajectories';s.collection.objects.link(q)
 q.hide_render=True
 mod=q.modifiers[0];mod.node_group=mod.node_group.copy();G=mod.node_group
 G.links.new(G.nodes['Trajectory'].outputs[0],G.nodes['Group Output'].inputs[0])
 samples={}
 for f in [472.,475.,477.,479.,481.,483.,485.,487.,489.,491.]:
  g=frame(s,f);m=q.evaluated_get(g).data
  if not len(m.vertices):print('No trajectories at',f,flush=True);continue
  ind=prop(m,'Flower number').astype(int)
  j=prop(m,'Whorl number').astype(int)
  serial=prop(m,'Tepal type').astype(int)
  prog=prop(m,'Lost contact')
  X=ar(m.vertices)
  T=np.asarray(q.matrix_world);X=X@T[:3,:3].T+T[:3,3]
  select=np.flatnonzero(ind==558)
  if not len(select):continue
  records={k:(int(j[k]),X[k],float(prog[k]))for k in select}
  bytype={int(serial[k]):k for k in select};assert len(bytype)==len(select)
  hits={};result={}
  for it in g.object_instances:
   if not it.is_instance or it.parent.name!=carrier.name or not it.object.name.startswith('Tepal '):continue
   c,d=map(int,it.object.name.split()[1].split('.'));i=bytype.get(c*9+d)
   if i is None:continue
   M=np.array(it.matrix_world,dtype='d')
   if np.linalg.norm(M[:3,3]-records[i][1])>2.5e-5:continue
   assert i not in hits
   ev=it.object.data
   g0=ar(ev.vertices)
   ev.calc_loop_triangles()
   triangles=ar(ev.loop_triangles,'vertices',3,'i').astype('i')
   Xw=g0@M[:3,:3].T+M[:3,3]
   hits[i]=BVHTree.FromPolygons(Xw,triangles,all_triangles=True)
   result[int(j[i])]=dict(matrix=M.tolist(),progress=records[i][2],instance=it.object.name,vertices=len(g0),coordinate_mean=Xw.mean(0).tolist())
  assert len(hits)==len(select),(f,len(hits),len(select))
  overlap={}
  for i,k in itertools.combinations(sorted(hits),2):
   if records[i][2]>0 or records[k][2]>0:continue
   v=hits[i].overlap(hits[k])
   if v:overlap[f'{min(j[i],j[k])}-{max(j[i],j[k])}']=len(v)
  print('Tracked tear and release',f,len(hits),'touching pairs',len(overlap),flush=True)
  samples[f]=dict(pose=sorted(result.items()),active=len(select),attached=int(np.count_nonzero(prog[select]==0.)),airborne=int(np.count_nonzero((prog[select]>0.)&(prog[select]<1.))),at_rest=int(np.count_nonzero(prog[select]==1.)),overlapping_attached_tepal_pairs=overlap)
 bpy.data.objects.remove(q,do_unlink=True)
 return samples
B,_=bank(False);OLD=sampled()
bpy.ops.wm.open_mainfile(filepath=str(child),load_ui=False,use_scripts=False)
A,thick=bank(True);NEW=sampled()
assert sorted(OLD)==sorted(NEW)
same=0;nate=0.;crossover=[]
for f,x in OLD.items():
 y=NEW[f]
 for k in ('active','attached','airborne','at_rest'):assert x[k]==y[k]
 assert len(x['pose'])==len(y['pose'])
 for (i,a0),(j,b0) in zip(x['pose'],y['pose']):
  assert i==j and a0['instance']==b0['instance'] and a0['vertices']==b0['vertices']
  assert a0['matrix']==b0['matrix'] and a0['progress']==b0['progress']
  same+=1
 ended=set(x['overlapping_attached_tepal_pairs'])-set(y['overlapping_attached_tepal_pairs'])
 started=set(y['overlapping_attached_tepal_pairs'])-set(x['overlapping_attached_tepal_pairs'])
 crossover.append(dict(frame=f,no_longer_intersect=sorted(ended),newly_intersect=sorted(started),
      before=x['overlapping_attached_tepal_pairs'],after=y['overlapping_attached_tepal_pairs']))
tessellation_differences=0
for k,ref in B.items():
 P=ref['positions'];Q=A[k]['positions']
 assert np.array_equal(B[k]['raw'],A[k]['raw']),(k,'The raw cage changed')
 assert np.array_equal(B[k]['loops'],A[k]['loops']) and np.array_equal(B[k]['polygons'],A[k]['polygons']),(k,'The evaluated polygon or vertex loop topology changed')
 tessellation_differences+=int(not np.array_equal(B[k]['faces'],A[k]['faces']))
 E=float(np.max(np.linalg.norm(P-Q,axis=1))*1000);nate=max(E,nate);thick[k]['evaluated_delta_mm']=E
 assert E>.015 and E<3.3,(k,E)
report=dict(pinned_SHA256=REF,saved_SHA256=sha(child),unchanged_prototype_topology=len(A),triangulation_diagonal_changed_prototypes=tessellation_differences,independent_shell_thickness=thick,
  independent_matching_existing_placements=same,checked_frames=list(OLD),max_evaluated_offset_mm=nate,pair_contact_diagnostic=crossover,
  definitions='The two wax skins of each tepal are matched by the original equal UVs. Raw positions, evaluated polygon sizes and vertex loops are exactly preserved. Blender may split the same slightly recurbed quads along a different diagonal for rendering. Positive across-skin thickness is a paired-distance measure, not a collision test. The tracked orchard flower #558 uses actual native instance matrices and release progress matched by existing station/type/hinge. Pair diagnostics indicate whether evaluated triangular surfaces intersect in this sampled flower; they do not establish collision freedom or botanical calibration.',old=OLD,new=NEW)
(D/'rim-readback.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('Verified',len(A),'all prototype combinations;',same,'intact instance origins',flush=True)
