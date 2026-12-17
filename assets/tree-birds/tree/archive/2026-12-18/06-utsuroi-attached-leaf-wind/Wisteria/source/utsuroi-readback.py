"""Exact stock Blender A/B snapshots; compare protected tissue, transforms and the native release."""
from pathlib import Path
import sys,os,hashlib,json,math,collections,bpy,numpy as np
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location('auth',Path(__file__).with_name('author-utsuroi.py'));A=module_from_spec(sp);sp.loader.exec_module(A)
D=bpy.data;S=bpy.context.scene
old=os.environ['UTSUROI_VARIANT']=='parent'
prototype=os.environ['UTSUROI_VARIANT']=='prototype'
report=json.loads(Path(os.environ['UTSUROI_REPORT']).read_text());R=report['selected']
sha=A.hashfile(D.filepath)
assert sha==(A.SHA if old or prototype else os.environ['UTSUROI_EXPECT_SHA'])
if prototype:
 report=A.solve();R=report['selected'];g,sockets=A.attach(report)
 report.update(node_group=g.name,socket_ids=sockets,modifier=A.U.MOD)
assert (S.frame_start,S.frame_end)==(1,1092) and len(D.scenes)==2
preexisting=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
cameras=sorted([o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')],key=lambda o:o.name)
keep=set(cameras)|{D.objects[n]for n in R}|{o for o in S.objects if 'Ochiba original falling leaf'in o or 'Nokori · real first autumn donor'in o}
if not old:
 g=D.node_groups[report['node_group']]
 assert g and len(g.nodes)>30
 assert {o.name for o in preexisting.all_objects if any(m.name==A.U.MOD for m in o.modifiers)}==set(R)
for n,p in R.items():
 o=D.objects[n]
 mods=list(o.modifiers)
 assert [[m.name,m.type]for m in (mods if old else mods[:-1])]==p['precise_old_modifiers']
 assert o.data.name==p['data'] and (o.parent.name if o.parent else None)==p['native_ancestry']
 # Independently observe the actual existing release clocks again, not just copied author stats.
 for k,w in p['windows'].items():
  x=A.young(o)if k=='young'else A.adult(o,(548.,628.)if k=='trained'else(865.,980.),k)
  assert x==w,(n,w,x)
  assert w['fully_settled_by']<=w['exact_native_release']-.4499
 if not old:
  m=mods[-1];assert m.name==A.U.MOD and m.node_group==g and m.show_render and m.show_viewport
  ids=report['socket_ids']
  for i,k in enumerate(('young','trained','mature')):
   q=p['windows'].get(k)
   assert abs(m[ids[A.U.S_NAMES[2*i]]]-(q['first_visible_aged_tissue']if q else 5000.))<.00008
   assert abs(m[ids[A.U.S_NAMES[2*i+1]]]-(q['fully_settled_by']if q else 5060.))<.00008
  assert abs(m[ids[A.U.S_NAMES[6]]]-p['amplitude_m']) <1.e-8
  assert abs(m[ids[A.U.S_NAMES[7]]]-p['phase'])<.000003
fields=set()
def dep(nt):
 if not nt or nt.name in fields:return set()
 fields.add(nt.name);x=set()
 for n in nt.nodes:
  if hasattr(n,'node_tree'):x|=dep(n.node_tree)
  for v in n.inputs:
   a=getattr(v,'default_value',None)
   if isinstance(a,bpy.types.Object):x.add(a)
   elif isinstance(a,bpy.types.Collection):x.update(a.all_objects)
 return x
for _ in range(8):
 n=len(keep);t=set()
 for o in keep:
  if o.parent:t.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):t.add(c.target)
  for m in o.modifiers:
   if m.type=='NODES':
    t|=dep(m.node_group)
    t.update(v for v in m.values()if isinstance(v,bpy.types.Object))
   elif m.type in ('ARMATURE','LATTICE','CURVE')and getattr(m,'object',None):t.add(m.object)
  for ad in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if ad:
    for f in ad.drivers:
     for v in f.driver.variables:
      t.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
 keep|=t
 if len(keep)==n:break
D.batch_remove(ids=[o for o in D.objects if o not in keep])
proofpath=Path(os.environ['UTSUROI_RESULT']); snap=proofpath.with_suffix('.npz')
fixed=[1,29,80,94,101,107,111,116,121,129,155,178,217,320,420,527,547,554,561,570,580,594,622,686,726,810,853,874,883,887,893,901,910,916,922,940,955,978,1016,1084,1092]
subjects={}
for phase in ('young','trained','mature'):
 rows=[(n,p['windows'][phase])for n,p in R.items()if phase in p['windows']]
 for i in np.linspace(0,len(rows)-1,8,dtype=int):
  n,w=rows[i]; f=w['exact_native_release'];s=w['fully_settled_by']
  for frame in (s, f-.125,f,f+.125,w['original_visible_end']):
   subjects.setdefault(round(float(frame),6),set()).add(n)
frames=sorted({float(x)for x in fixed}|set(subjects))
ref=np.load(os.environ['UTSUROI_PARENT_SNAP'])if not old else None
out={}; values={}
def get_xyz(o):
 g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g);d=e.data
 a=np.empty(3*len(d.vertices),'f');d.vertices.foreach_get('co',a)
 c=np.empty_like(a)
 if A.U.FIELD in d.attributes:d.attributes[A.U.FIELD].data.foreach_get('vector',c)
 else:c.fill(0.)
 return a.reshape(-1,3),c.reshape(-1,3), np.asarray(e.matrix_world,dtype='d'),tuple(e.color),len(d.polygons),bool(e.hide_render)
pe=sum(len(p['windows'])for p in R.values());occ=set();contacts=0;acts=0;peak=0.;count=0;unchanged=0
triangles_seen=0;triangle_reversals=0;worst_triangle_cosine=1.;native_shoulder_examples={}
hidden_cache_audit=[]
for i,t in enumerate(frames):
 S.frame_set(math.floor(t),subframe=t-math.floor(t));g=bpy.context.evaluated_depsgraph_get()
 doc={};cache=[]
 names=sorted(R)if float(t)in fixed else sorted(subjects[t])
 for name in names:
  ob=D.objects[name];v,q,M,c,np0,hide=get_xyz(ob);p=R[name]
  pin=(q[:,0]<=.13998)|(np.abs(q[:,1])<=.11998)
  is_active=not hide and any(w['first_visible_aged_tissue']+.00001<t<w['fully_settled_by']-.00001 for w in p['windows'].values())
  safe=not any(w['first_visible_aged_tissue']-.00010<t<w['fully_settled_by']+.00010 for w in p['windows'].values())
  if t in subjects and name in subjects[t]:safe=True;contacts+=1
  key=str(t)+'|'+name
  nn=[len(v),np0,hide,list(c),hashlib.sha256(M.tobytes()).hexdigest(),hashlib.sha256(q.tobytes()).hexdigest()]
  if old:
   values['x'+key]=v
   values['m'+key]=np.asarray([len(v),np0,int(hide)],dtype='i')
  else:
   a=ref['x'+key];b=ref['m'+key];assert (len(v),np0,int(hide))==tuple(b)
   assert a.shape==v.shape
   d=np.linalg.norm((v-a)@M[:3,:3].T,axis=1)
   if prototype and hide and not np.array_equal(v,a):
    hidden_cache_audit.append(dict(actor=name,frame=t,in_memory_hidden_cache_delta_mm=float(d.max())*1000.,scope='not a visible or reopened native guarantee'))
    a=v.copy();d=np.zeros(len(v),'f')
   if safe and hide and not np.array_equal(v,a):
    # A retired hidden cage can be evaluated in different inherited cache states
    # when opening separate masters. Verify the added layer's true contribution
    # against its own exact reopened, disabled input at this very same pose.
    overall=float(d.max())
    m=ob.modifiers[-1];assert m.name==A.U.MOD and m.show_viewport
    try:
     m.show_viewport=False;bpy.context.view_layer.update()
     original,other_attr,other_matrix,_,other_faces,other_hide=get_xyz(ob)
    finally:
     m.show_viewport=True;bpy.context.view_layer.update()
    v1,q1,M1,_,p1,h1=get_xyz(ob)
    assert np.array_equal(other_matrix,M1) and np.array_equal(q1,other_attr)and p1==other_faces and h1==other_hide, (name,t,'retired fields')
    assert np.array_equal(original,v1), (name,t,'retired layer contribution',float(np.linalg.norm(original-v1,axis=1).max()))
    hidden_cache_audit.append(dict(actor=name,frame=t,old_file_hidden_cache_delta_mm=1000.*overall,isolated_layer_world_delta_mm=0.))
    assert overall<.001,(name,t,'unexpected hidden cache discrepancy',overall)
    v=v1; a=original
    d=np.linalg.norm((v-a)@M[:3,:3].T,axis=1)
   assert np.all(d[pin]==0.),(name,t,float(np.max(d[pin])))
   e=float(d.max());peak=max(peak,e);assert e<=.011,(name,t,e)
   if safe:
    assert np.array_equal(a,v),(name,t,e)
    unchanged+=1
   elif is_active and e>.00020:
    occ.add(name);acts+=1
    mesh=ob.evaluated_get(g).data
    mesh.calc_loop_triangles()
    xyz=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',xyz.ravel())
    va=a[xyz];vb=v[xyz]
    w0=np.cross(va[:,1]-va[:,0],va[:,2]-va[:,0]);w1=np.cross(vb[:,1]-vb[:,0],vb[:,2]-vb[:,0])
    area=np.linalg.norm(w0,axis=1);result_area=np.linalg.norm(w1,axis=1)
    good=(area>2.e-7)&(result_area>2.e-7)&np.any(d[xyz]>.00012,axis=1)
    coss=np.sum(w0[good]*w1[good],axis=1)/(area[good]*result_area[good])
    if len(coss):
     triangles_seen+=len(coss);triangle_reversals+=int(np.count_nonzero(coss<0))
     worst_triangle_cosine=min(worst_triangle_cosine,float(coss.min()))
    if t in (111.,887.):
     native_shoulder_examples[str(t)]={'checked_triangles':native_shoulder_examples.get(str(t),{}).get('checked_triangles',0)+len(coss),
      'triangles_rotating_over_right_angle':native_shoulder_examples.get(str(t),{}).get('triangles_rotating_over_right_angle',0)+int(np.count_nonzero(coss<0))}

   doc[name]={'base':nn,'peak_world_delta_mm':e*1000.,'pinned_vertices':int(np.count_nonzero(pin)),'quiet_boundary':safe,'visible_active':is_active}
  if old:doc[name]={'base':nn,'pinned_vertices':int(np.count_nonzero(pin)),'quiet_boundary':safe,'visible_active':is_active}
  count+=1
 camera=[[o.name,np.asarray(o.evaluated_get(g).matrix_world,dtype='d').tolist()]for o in cameras]
 out[str(t)]=dict(native_camera=camera,actors=doc)
if old:np.savez_compressed(snap,**values)
else:assert acts>250 and len(occ)>90 and peak>.0012,(acts,len(occ),peak)
meta=dict(variant=os.environ['UTSUROI_VARIANT'],sha256=sha,existing_release_windows=pe,real_sites=len(R),all_world_pose_checks=count,
 shifted_pose_count=acts,shifted_actor_count=len(occ),native_boundary_controls=contacts,required_static_posed_matches=unchanged,
 triangle_checks=dict(paired_visible_moving_triangles=triangles_seen,normal_changes_over_right_angle=triangle_reversals,worst_cosine=worst_triangle_cosine,featured_frame_summaries=native_shoulder_examples),
 peak_normal_travel_world_mm=peak*1000.,frame_count=len(frames),retired_hidden_cache_isolated=hidden_cache_audit,dates=out,
 scope='Stock Blender actual inherited material-pair geometry in the viewport depsgraph, raw movable lamina positions and exact holdout patches. Visible authored routes and quiet boundary positions must match the exact published parent. Any retired hidden cage cache drift is recorded separately and accepted only if toggling the source layer in the reopened portable stock evaluator proves exactly zero geometric contribution. Paired matched render evidence independent. Nonlinear shadow/whole-scene collisions are not simulated or claimed.')
proofpath.write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':'))+'\n')
print('UTSUROI NATIVE READBACK',report['published_parent_commit'],len(R),pe,count,len(frames),len(occ),acts,unchanged,peak,flush=True)
