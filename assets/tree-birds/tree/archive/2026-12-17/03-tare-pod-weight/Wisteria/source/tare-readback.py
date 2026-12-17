"""Stock reopen, actual attached/cast/floor controls and original camera comparison."""
from pathlib import Path
from collections import defaultdict
import bpy, numpy as np, json,hashlib,math,os,re
D=bpy.data; S=bpy.context.scene
PARENT='828dd4e017e80349c2296a08449b7b04be01a9896b72fa158d7b7a1a97e693b7'
MOD='Tare · supported pod weight'
with open(D.filepath,'rb')as f:own=hashlib.file_digest(f,'sha256').hexdigest()
assert (own!=PARENT or os.getenv('TARE_INMEMORY_BASE')==PARENT) and S.name.startswith('Tare •') and len(D.scenes)==2 and [S.frame_start,S.frame_end]==[1,1092]
plan=json.loads(Path(os.getenv('TARE_PLAN','tmp/pod-response-plan-v3.json')).read_text())
author=json.loads(Path(os.environ.get('AUTHOR','tmp/tare-author.json')).read_text())
R=plan['donor_pods'];q=author['verified_controller_sites']
assert R.keys()==q.keys()and len(R)==plan['eligible']==author['affected_native_pods']
assert hashlib.sha256(Path(os.getenv('TARE_PLAN','tmp/pod-response-plan-v3.json')).read_bytes()).hexdigest()==author['author_plan_hash']
def capture(o):
 G=bpy.context.evaluated_depsgraph_get()
 v=o.evaluated_get(G);m=v.data
 X=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',X)
 p=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',p)
 A=np.asarray(v.matrix_world,dtype='d')
 return X.reshape(-1,3),A,len(m.polygons),p,bool(v.hide_render)
def fit(c,W):
 M=np.asarray(c.matrix_world.inverted());a=W@M[:2,:3].T+M[:2,3]
 h=float(c.data.ortho_scale);w=h*float(c['Width'])/float(c['Height'])
 u=a[:,0]/w+.5;v=.5-a[:,1]/h
 p=float(min(u.min(),v.min(),1-u.max(),1-v.max()))
 return p
def gate(f):
 j=math.floor(f);S.frame_set(j,subframe=f-j)
def A(n):return D.objects[n]
def get(o,p):
 z=o.animation_data
 return z.action.fcurves.find(p)if z and z.action else None
def animate(o,enable):
 m=o.modifiers[MOD];m.show_viewport=enable;o.update_tag()
 bpy.context.view_layer.update()
count=0;positions=0;old_support=[]
for n,j in R.items():
 o=A(n);ctrl=A(q[n]['controller'])
 assert o.parent.name==j['parent'] and o.animation_data.action.name==q[n]['old_action']
 m=o.modifiers[MOD]
 assert o.modifiers[-1]==m and m.node_group.name==MOD
 assert [x.name for x in o.modifiers][0]==q[n]['old_geometry']
 assert abs(m[author['inputs'][0]]-q[n]['anchor_m'])<1.e-6
 new_drivers=[d for d in o.animation_data.drivers if MOD in d.data_path]
 assert len(new_drivers)==3 and all(d.driver.is_simple_expression and d.driver.expression=='bend'and d.driver.variables[0].targets[0].id==ctrl for d in new_drivers)
 p=np.array(j['frames'],dtype=np.float32)
 for i,f in enumerate(sorted(ctrl.animation_data.action.fcurves,key=lambda f:f.array_index)):
  # Prove the saved controls, not cumulative counts redrawn from source.
  out=np.zeros(2*len(f.keyframe_points),'f');f.keyframe_points.foreach_get('co',out)
  assert np.array_equal(out.reshape(-1,2),p[:,[0,i+1]]),(n,i,len(f.keyframe_points),len(p),out.reshape(-1,2)[:8].tolist(),p[:8,[0,i+1]].tolist())
  assert f.extrapolation=='CONSTANT'and all(z.interpolation=='LINEAR'for z in f.keyframe_points)
  begin=float(np.float32(j['first_developmental_observation'])); end=float(np.float32(j['terminal_zero_before_kernel']))
  for t in [begin-.5,begin-.125,begin,end,*np.arange(math.floor(end*2)/2.+.5,1092.01,.5),j['first_seed_visible'],j['split'],j['first_shell_visible']]:
   assert f.evaluate(float(t))==0.,(n,i,t)
   count+=1
  positions+=len(f.keyframe_points)
 k=A(j['shell']);assert get(k,'hide_render').evaluate(float(j['first_shell_visible'])+.00001)<.51
 for seed in j['seed_names']:assert 'Grain · mother' in A(seed) and A(seed)['Grain · mother']==n
 old_support.append([n,o.parent.name,o.animation_data.action.name])
cams={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
assert len(cams)==4
# Record up to two candidate stations on each real existing arm plus stem if any.
arms=defaultdict(list)
for n,j in R.items():
 z=re.search(r'arm([0-5])',n)
 if z:arms[int(z.group(1))].append(n)
subjects=set()
for n,v in sorted(arms.items()):
 v=sorted(v,key=lambda n:R[n]['rotation_body_displacement_proxy_mm'],reverse=True)
 subjects.update(v[:2])
assert len(arms)>=5 and len(subjects)>=10
keep=set(cams.values())
for p in subjects:
 j=R[p]
 keep|={A(p),A(j['shell']),A(q[p]['controller'])}
 keep.update(A(z)for z in j['seed_names'])
seen=set()
def refs(group):
 if not group or group.name in seen:return set()
 seen.add(group.name);ret=set()
 for n in group.nodes:
  if hasattr(n,'node_tree'):ret|=refs(n.node_tree)
  for f in n.inputs:
   j=getattr(f,'default_value',None)
   if isinstance(j,bpy.types.Object):ret.add(j)
   elif isinstance(j,bpy.types.Collection):ret.update(j.all_objects)
 return ret
for _ in range(8):
 add=set()
 for o in keep:
  if o.parent:add.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):add.add(c.target)
  if o.animation_data:
   for f in o.animation_data.drivers:
    for v in f.driver.variables:add.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
  for m in o.modifiers:
   if m.type=='NODES':
    add|=refs(m.node_group)
    add.update(v for k,v in m.items()if isinstance(v,bpy.types.Object))
 k=keep|add
 if len(k)==len(keep):break
 keep=k
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
rows=[];clearances=[];contact_vertices=0;rest_checks=0
def same(a,b):return all(np.array_equal(j,k)if isinstance(j,np.ndarray)else j==k for j,k in zip(a,b))
for n in sorted(subjects):
 print('MATCHED STOCK FRUIT',n,flush=True)
 o=A(n);j=R[n];seat=q[n]['anchor_m']
 start=j['first_developmental_observation'];tail=j['terminal_zero_before_kernel'];peak=j['strongest_frame']
 measures=[];rests=[]
 for f in sorted(set((start-.04,peak-1.5,peak,peak+.5,peak+2.25,(peak+tail)/2.,tail+.25,j['first_seed_visible']+.5,j['split']+.5,j['first_shell_visible']-.125,j['first_shell_visible']+.5,1018.,1084.))):
  gate(f);animate(o,False);v0,M0,c0,i0,h0=capture(o)
  t0={k:np.asarray(A(k).evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world).copy()for k in j['seed_names']+[j['shell'],j['parent']]}
  animate(o,True);v1,M1,c1,i1,h1=capture(o)
  t1={k:np.asarray(A(k).evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world).copy()for k in t0}
  assert len(v0)==len(v1)and np.array_equal(M0,M1)and np.array_equal(i0,i1)and c0==c1 and h0==h1 and all(np.array_equal(t0[n],t1[n])for n in t1)
  branch=np.linalg.norm(v0,axis=1)<=seat-1.e-6
  assert np.array_equal(v0[branch],v1[branch])
  contact_vertices+=int(branch.sum())
  move=float(np.max(np.linalg.norm((v1-v0)@M1[:3,:3].T,axis=1),initial=0.)*1000)
  cam={}
  if move>0. and not h1:
   assert np.any(branch)and start<f<tail,(n,f,start,tail,move,int(branch.sum()))
   W=v1@M1[:3,:3].T+M1[:3,3];U=v0@M0[:3,:3].T+M0[:3,3]
   cam={k:[fit(c,U),fit(c,W)]for k,c in cams.items()}
   assert not any(x>0. and y<=0. for x,y in cam.values())
   clearances.extend(y for x,y in cam.values())
  if f<start or f>=tail:
   assert move==0.,(n,f,move)
   rest_checks+=1
  measures.append(dict(native_date=f,world_body_shift_mm=move,exact_contact_points=int(branch.sum()),matched_optics=cam,same_object_and_seed_husk_world_transforms=True))
 assert .12<max(x['world_body_shift_mm']for x in measures)<12.
 rows.append(dict(subject=n,first_seed=j['first_seed_visible'],old_split=j['split'],old_shell_transfer=j['first_shell_visible'],
  parent=j['parent'],matched_cage_and_render_tissue=measures,crest=peak))
out=dict(parent_sha256=PARENT,master_sha256=own,pods_with_exact_controller_signature=len(R),existing_identity_and_support_links=old_support,
  exact_saved_scalar_samples=positions,exact_zero_controller_checks_before_first_visible_seed_through_spring=count,rest_mesh_checks=rest_checks,
  fixed_contact_vertices_across_measured_poses=contact_vertices,
  matched_geometry_and_visibility_poses=sum(len(x['matched_cage_and_render_tissue'])for x in rows),
  matched_pose_count_by_arm={k:len([n for n in v if n in subjects])for k,v in arms.items()},
  stable_cameras_and_no_added_edge_crossing=True,sampled_minimum_native_inset=min(clearances),
  peak_body_movement_mm=max(y['world_body_shift_mm']for x in rows for y in x['matched_cage_and_render_tissue']),
  measurements=rows,
  readback_mode='in memory on released Awase'if os.getenv('TARE_INMEMORY_BASE')==PARENT else 'stock reopen of separate Tare',
  scope='Matched disable/enable of the added Geometry Nodes only, in the original stock Blender engine. No whole-plant collision, field wind or device claim. Original visible seed, valve opening, shell transfer, landing, dormant canopy and next spring inherit exactly zero from this field.')
Path(os.getenv('TARE_READBACK','tmp/tare-readback-v3.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('NATIVE TARE VERIFIED',len(R),len(rows),out['matched_geometry_and_visibility_poses'],count,out['peak_body_movement_mm'],flush=True)
