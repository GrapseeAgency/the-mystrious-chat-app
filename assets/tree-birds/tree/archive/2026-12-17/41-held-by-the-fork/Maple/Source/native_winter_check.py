"""Reopened support/ground audit of the exact authoring result, with a native quiet reference."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from held_by_the_fork import D,CAGE,BASE,NS,sha,curve,signature
p=Path(D.filepath);out=Path(sys.argv[-1])
tag=D.texts[NS+'Native wind ledger'];L=json.loads(tag.as_string())
assert L['parent_sha256']==BASE
S=D.scenes['Maple | Between the Lobes']
assert not bpy.utils.blend_paths(absolute=False,packed=False)
orig=D.objects[CAGE];K=orig.data.shape_keys;A=K.animation_data.action
exact_paths={K.key_blocks[j['key']].path_from_id('value')for j in L['keys']}
all_old=[curve(f)for f in A.fcurves if f.data_path not in exact_paths]
assert len(all_old)==19 and hashlib.sha256(json.dumps(all_old,ensure_ascii=False).encode()).hexdigest()==L['old_action_digest']
assert {f.data_path for f in A.fcurves if f.data_path in exact_paths}==exact_paths
U=D.scenes.new('Proof only · held and quiet wood');bpy.context.window.scene=U
q=orig.copy();q.data=orig.data.copy();q.name='Proof only · before the winter fields';U.collection.objects.link(q);U.collection.objects.link(orig)
qk=q.data.shape_keys;qk.animation_data.action=A.copy()
for f in qk.animation_data.action.fcurves:
 if f.data_path in exact_paths:f.mute=True
for j in L['keys']:qk.key_blocks[j['key']].value=0.
assert qk!=K and qk.animation_data.action!=A
assert all(f.mute for f in qk.animation_data.action.fcurves if f.data_path in exact_paths)
roles=('Wood 1c73bbb2b483902c68e1709e','Acer | buttress roots · 8 buried tips','Acer | Pendant bough and low sprays',
       'Acer | annual wood 2','Acer | annual wood 3','Acer | annual wood 4','Acer | renewal on source sockets')
result={}
for name in roles:
 src=S.objects[name];v=[]
 for k,lat in enumerate((q,orig)):
  o=src.copy();o.name='Proof only '+str(k)+' '+src.name;U.collection.objects.link(o)
  for m in tuple(o.modifiers):
   # Site coordinates read immediately after the native original lattice.
   if m.type=='LATTICE'and m.object==orig:m.object=lat
   elif name=='Acer | renewal on source sockets':o.modifiers.remove(m)
  assert any(m.type=='LATTICE'and m.object==lat for m in o.modifiers)
  v.append(o)
 result[name]=v
moss=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
real=D.node_groups[moss['active_group']].copy();real.is_modifier=True
inst=real.nodes['A leaf remains after the tree moves on'];E=real.nodes['Last year’s paper']
p0=inst.inputs['Points'].links[0].from_socket
for label,typ,u in (('native_moss_occupied','FLOAT',inst.inputs['Selection'].links[0].from_socket),('native_moss_scale','FLOAT_VECTOR',inst.inputs['Scale'].links[0].from_socket)):
 n=real.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type=typ;n.domain='POINT';n.inputs['Name'].default_value=label
 real.links.new(p0,n.inputs['Geometry']);real.links.new(u,n.inputs['Value']);p0=n.outputs['Geometry']
real.links.new(p0,E.inputs[0])
grounds=[]
for k,lat in enumerate((q,orig)):
 seed=S.objects['Acer | cohort stations 4'];g=D.objects.new('Proof only moss '+str(k),seed.data);U.collection.objects.link(g)
 m=g.modifiers.new('Original world-space breeze','LATTICE');m.object=lat
 m=g.modifiers.new('Exact prior moss solver','NODES');m.node_group=real;grounds.append(g)
def co(o,dg):
 x=o.evaluated_get(dg);y=x.to_mesh();p=np.empty(3*len(y.vertices),'f');y.vertices.foreach_get('co',p);x.to_mesh_clear()
 M=np.asarray(x.matrix_world,dtype='d')
 return p.reshape(-1,3).astype('d')@M[:3,:3].T+M[:3,3]
def grass(o,dg):
 m=o.evaluated_get(dg).data;N=len(m.vertices)
 p=np.empty(3*N,'f');m.vertices.foreach_get('co',p)
 a=np.empty(N,'f');m.attributes['native_moss_occupied'].data.foreach_get('value',a)
 b=np.empty(3*N,'f');m.attributes['native_moss_scale'].data.foreach_get('vector',b)
 return p,a,b
# Historical ages, exact signed optical holds, and both whole wind envelopes.
frames=sorted(set([1,124,760,2698,2775,2819.5,2831.5,2846,2897,2972,2998.5,3011.5,3026,3098,3120,
                  *range(2820,2832),*range(2999,3012),2827.5,3007.5]))
N=0;GN=0;largest_root=0.;largest_tip=0.;profile={};aim=None;prev_old=None;prev_new=None
for frame in frames:
 U.frame_set(int(frame),subframe=frame-int(frame));dg=bpy.context.evaluated_depsgraph_get()
 active=(2820<frame<2831 and frame!=2824)or(2999<frame<3011 and frame!=3004)
 depth=[];st={};phase_old=None;phase_new=None
 for k,pair in result.items():
  a,b=[co(o,dg)for o in pair]
  assert a.shape==b.shape and np.isfinite(b).all()
  N+=len(a)
  d=np.linalg.norm(b-a,axis=1)*1000.
  if not active:assert np.array_equal(a,b),(frame,k,float(d.max()))
  root=a[:,2]<.16
  if root.any():
   largest_root=max(largest_root,float(d[root].max()))
   assert float(d[root].max())<.0005,(frame,k,float(d[root].max()))
  outer=(a[:,2]>2.6)&(np.linalg.norm(a[:,:2],axis=1)>.4)
  if outer.any() and k.startswith('Acer | annual wood'):depth.extend(d[outer].tolist())
  st[k]=dict(vertices=len(a),peak_delta_mm=float(d.max()),ground_region_exact=(not root.any()or not np.any(d[root])))
  if frame==3008 and k=='Acer | annual wood 4':
   ids=np.where((a[:,2]>3.35)&(a[:,2]<4.65)&(np.abs(a[:,0])>.65)&(a[:,1]<.4))[0]
   if not len(ids):ids=np.where(outer)[0]
   j=int(ids[d[ids].argmax()]);aim=dict(station_row=j,quiet_xyz_m=a[j].tolist(),moving_xyz_m=b[j].tolist(),moved_mm=float(d[j]),frame=frame,actor=k)
  if k=='Acer | annual wood 4'and 3005<=frame<=3010 and int(frame)==frame:
   phase_old=a[outer];phase_new=b[outer]
 g0,g1=[grass(o,dg)for o in grounds]
 assert all(np.array_equal(a,b)for a,b in zip(g0,g1)),('Original ground not exact',frame)
 GN+=len(g0[0])//3
 pk=max(depth,default=0.);largest_tip=max(largest_tip,pk)
 sta=dict(after_minus_before_outer_peak_mm=float(pk),outer_p90_mm=float(np.percentile(depth,90))if depth else 0.,moss_placement_population_exact=True,actor=st)
 if phase_old is not None and prev_old is not None and prev_old.shape==phase_old.shape:
  sta['old_vs_new_consecutive_peak_mm']=[float(np.linalg.norm(a-b,axis=1).max()*1000.)for a,b in ((phase_old,prev_old),(phase_new,prev_new))]
 if phase_old is not None:prev_old=phase_old;prev_new=phase_new
 profile[str(frame)]=sta
 if frame in (2826,2828,3004,3007,3008,3011):
  print('WINTER FIELD',frame,round(pk,4),round(sta['outer_p90_mm'],4),flush=True)
assert largest_tip>=4. and largest_tip<=55. and aim and aim['moved_mm']>4.
R=dict(new_master_sha256=sha(D.filepath),parent_sha256=BASE,checks='Native readback of old and new common-lattice support; exact original active curves preserved. Ground positions and occupancy checked in the original moss point/instance graph after each candidate cage. Checked inactive source frames and exact signed winter holds.',
    baselines_literal_same_on_checked_inactive_poses=True,original_action_curves_bit_exact=True,ground_positions_and_mask_bit_exact=True,
    original_winter_anchors_exact=[2824,3004],active_regions=L['chronology'],checked_vertex_date_observations=N,checked_ground_point_dates=GN,
    worst_root_position_delta_mm=largest_root,peak_outer_wood_motion_mm=largest_tip,close_optic_actual_wood_aim=aim,frames=profile)
out.write_text(json.dumps(R,indent=2,ensure_ascii=False)+'\n')
print('DORMANT NATIVE AUDIT',N,GN,largest_root,largest_tip,aim,flush=True)
