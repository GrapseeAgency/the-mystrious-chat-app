"""Measure original pod/support trajectories before any authored change."""
from pathlib import Path
from collections import Counter,defaultdict
import bpy,numpy as np,hashlib,json,math
B=bpy.data;S=bpy.context.scene
P='828dd4e017e80349c2296a08449b7b04be01a9896b72fa158d7b7a1a97e693b7'
with open(B.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==P
assert S.name.startswith('Awase •')and (S.frame_start,S.frame_end)==(1,1092)
def action(i):
 d=i.animation_data;return d.action if d and d.action else None
def fc(o,p,k=0):
 a=action(o);return a.fcurves.find(p,index=k)if a else None
def reveal(o):
 h=fc(o,'hide_render');assert h is not None,(o.name,o.hide_render)
 return [round(float(p.co.x),6)for p in h.keyframe_points if p.co.y<.5]
def arr(q,k,d=3,dt='f'):
 x=np.empty(len(q)*d,dt);q.foreach_get(k,x);return x.reshape(-1,d)
def nums(a,s=9):return np.asarray(a).round(s).tolist()
pods=sorted([o for o in S.objects if 'Grain · floral axis' in o],key=lambda o:o.name)
seeds=sorted([o for o in S.objects if 'Grain · mother' in o],key=lambda o:o.name)
husks=sorted([o for o in S.objects if 'Grain · husk'in o],key=lambda o:o.name)
marks=sorted([o for o in S.objects if 'Nodo · fruit'in o],key=lambda o:o.name)
assert [len(g)for g in [pods,seeds,husks,marks]]==[68,204,68,68]
H={o['Grain · husk']:o for o in husks};K=defaultdict(list)
for o in seeds:K[o['Grain · mother']].append(o)
assert set(K)==set(H)=={o.name for o in pods}and set(len(v)for v in K.values())=={3}
def safe(a):
 if isinstance(a,bpy.types.ID):return a.name
 if hasattr(a,'to_list'):return a.to_list()
 if isinstance(a,(float,int,bool,str))or a is None:return a
 return repr(type(a))
print('EXACT NATIVE INPUT',P,'pods',len(pods),'interlocked seeds',len(seeds),flush=True)
for o in pods:
 assert o.parent is not None and o.type=='MESH' and o.rotation_mode=='XYZ'
plan={}
for n,o in enumerate(pods):
 V=arr(o.data.vertices,'co')
 a=action(o);st=fc(o,'scale');on=reveal(o)[0]
 # Springs are allowed only after the modeled tissue has begun developing.
 start=next((float(k)for k in np.arange(on,900,.25)if st.evaluate(float(k))>.16),None)
 assert start is not None
 kids=[]; earliest=1050.
 for k in K[o.name]:
  fr=reveal(k)
  keys=[(f.data_path,f.array_index,len(f.keyframe_points))for f in action(k).fcurves]
  kids.append(dict(name=k.name,visible_from=fr[0],constraints=[(c.name,c.type,safe(getattr(c,'target',None)))for c in k.constraints],actions=keys,site=[(x,safe(k[x]))for x in k.keys()]))
  earliest=min(earliest,fr[0])
 own=[(f.data_path,f.array_index,len(f.keyframe_points),round(f.range()[0],3),round(f.range()[1],3)) for f in a.fcurves]
 a0={k:safe(o[k])for k in o.keys()if k.startswith('Grain')}
 local_motion=[x for x in own if x[0].startswith(('rotation','delta_location','location'))and x[3]<earliest]
 H0=H[o.name]
 m=o.modifiers[0];key=m.node_group.name
 g=[(k,safe(v))for k,v in m.items()]
 plan[o.name]=dict(native_object=o.name,parent=o.parent.name,pod_properties=a0,attachment_location=list(o.location),
  original_basis_vertex_count=len(V),basis_box=[nums(V.min(0)),nums(V.max(0))],basis_nearest_vertex_mm=float(np.linalg.norm(V,axis=1).min()*1e3),
  initial_delta_pose=[list(o.delta_location),list(o.delta_rotation_euler),list(o.delta_scale)],old_motion_before_first_kernel=local_motion,
  old_action_name=a.name,old_body_action_domains=own,original_pod_reveal=on,earliest_kernel=earliest,
  supported_mode_start=start,mature_window_candidate_stop=min(earliest-3.,float(a0['Grain · open'])-8.),
  inherited_split=float(a0['Grain · open']),shell=H0.name,shell_first_visible=reveal(H0)[0],
  actual_husk_tags={k:safe(H0[k])for k in H0.keys()if 'Grain' in k},seed_bindings=kids,
  modifier_group=key,modifier_items=g,all_original_constraints=[(z.name,z.type,safe(getattr(z,'target',None)))for z in o.constraints],
  timeline=[])
cams={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
ns=set(pods)|set(cams.values()); oldbelong=set(ns)
seen=set()
def node_dependencies(group):
 if not group or group.name in seen:return set()
 seen.add(group.name);r=set()
 for n in group.nodes:
  if hasattr(n,'node_tree'):r|=node_dependencies(n.node_tree)
  for i in n.inputs:
   v=getattr(i,'default_value',None)
   if isinstance(v,bpy.types.Object):r.add(v)
   elif isinstance(v,bpy.types.Collection):r.update(v.all_objects)
 return r
for _ in range(7):
 add=set()
 for o in ns:
  if o.parent:add.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):add.add(c.target)
  z=o.animation_data
  if z:
   for f in z.drivers:
    for v in f.driver.variables:
     add.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
  for m in o.modifiers:
   if m.type=='NODES':
    add|=node_dependencies(m.node_group)
    add|={v for k,v in m.items()if isinstance(v,bpy.types.Object)}
 next0=ns|add
 if len(next0)==len(ns):break
 ns=next0
print('Keep actual original parent/driver dependency closure',len(ns),flush=True)
B.batch_remove(ids=[o for o in B.objects if o not in ns]);B.orphans_purge(do_recursive=True)
def M(o,g):return np.asarray(o.evaluated_get(g).matrix_world,dtype='d')
def fr(f): j=math.floor(f);S.frame_set(j,subframe=f-j)
opt={}
ear=min(x['supported_mode_start']for x in plan.values())
late=max(x['mature_window_candidate_stop']for x in plan.values())
dates=[int(t)for t in np.arange(math.floor(ear)-4,math.ceil(late)+5)]
witness=set([dates[0],int(ear+6),818,837,dates[-1]])
for f in dates:
 fr(f);g=bpy.context.evaluated_depsgraph_get()
 opt[str(f)]={r:dict(matrix=nums(M(c,g)),scale=float(c.data.ortho_scale),width=int(c['Width']),height=int(c['Height']))for r,c in cams.items()}
 for o in pods:
  v=plan[o.name]
  sp=M(o.parent,g);p=M(o,g);r=np.linalg.solve(sp,p)
  w=dict(f=f,origin=nums(p[:3,3]),world=p[:3,:3].round(9).tolist(),support_rotation=nums(sp[:3,:3]),parent_relative_orientation=nums(r[:3,:3]))
  if f in witness and not o.evaluated_get(g).hide_render:
   V=arr(o.evaluated_get(g).data.vertices,'co')
   if len(V):
    z=np.quantile(V,[.01,.5,.99],axis=0);J=np.argsort(np.linalg.norm(V,axis=1))
    w.update(local_mesh_percentiles=nums(z),native_evaluated_vertices=len(V),local_nearest_mm=float(np.linalg.norm(V[J[:7]],axis=1).max()*1000),
         anchor_7=nums(V[J[:7]]),native_far_points=nums(V[J[-20:]]))
  v['timeline'].append(w)
 if f%8==0:print('READ EXACT NATIVE FRAME',f,flush=True)
report=dict(master_sha256=P,range=dates,claimed_clock='Original 1–1092. Working read of intact pod motion between the raised ovary and earliest visible seed.',
 location_context='Same named live pod, its own woody parent pivot, original local contact, each native seed and spent shell route. Matrices only on the original read-only dependency closure.',
 cameras=opt,pods=plan)
Path('tmp/pod-survey.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n')
print('POD SURVEY COMPLETE',len(pods),len(dates),chr(10),[(n,v['supported_mode_start'],v['mature_window_candidate_stop'])for n,v in list(plan.items())[:4]],flush=True)
