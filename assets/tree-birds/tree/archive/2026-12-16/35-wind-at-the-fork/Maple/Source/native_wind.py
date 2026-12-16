"""Exact native audit of the pre-lattice capture and mature/early attached branch response.""" 
from pathlib import Path
import numpy as np,bpy,json,hashlib,sys,math
sys.dont_write_bytecode=True
H0=Path(__file__).resolve().parent;sys.path.insert(0,str(H0))
from wind_at_fork import D,BASE,NS,REF,QUIET,DELTA,attach
from cage_reference import key_archive
pred,to=map(Path,sys.argv[sys.argv.index('--')+1:])
W=bpy.context.window
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out_sha=H(Path(D.filepath));assert H(pred)==BASE
R=json.loads(D.texts[NS+'Native attachment ledger'].as_string())
assert not bpy.utils.blend_paths(absolute=False,packed=False)
assert D.texts[NS+'wind_at_fork.py'].as_string().rstrip()==(H0/'wind_at_fork.py').read_text().rstrip()
def curves(a):
 if not a:return []
 return [(f.data_path,f.array_index,[(list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation)for p in f.keyframe_points])for f in a.fcurves]
def settings():
 memo={}
 for s in D.scenes:
  cs=[]
  for o in sorted((p for p in s.objects if p.type=='CAMERA'),key=lambda o:o.name):
   c=o.data
   cs.append((o.name,o.parent.name if o.parent else None,list(o.location),list(o.rotation_euler),list(o.rotation_quaternion),c.type,c.lens,c.ortho_scale,
    c.shift_x,c.shift_y,c.clip_start,c.clip_end,c.dof.use_dof,c.dof.focus_distance,c.dof.aperture_fstop,curves(o.animation_data.action if o.animation_data else None),curves(c.animation_data.action if c.animation_data else None)))
  v=s.render
  strips=[]if not s.sequence_editor else [(p.scene.name,p.scene_camera.name,p.frame_final_start,p.frame_final_end)for p in s.sequence_editor.sequences]
  memo[s.name]=(cs,v.resolution_x,v.resolution_y,v.resolution_percentage,s.frame_start,s.frame_end,s.frame_current,[(q.name,q.use)for q in s.view_layers],strips)
 return memo
def native_value(w):
 if w.is_linked:
  a=w.links[0];return [a.from_node.name,a.from_socket.identifier]
 p=getattr(w,'default_value',None)
 if hasattr(p,'name'):return p.name
 if isinstance(p,(int,float,bool,str,type(None))):return p
 try:return list(p)
 except TypeError:return str(p)
def graph(g):
 return {n.name:(n.bl_idname,getattr(n,'operation',None),getattr(n,'data_type',None), n.mute,
  [[p.identifier,native_value(p)]for p in n.inputs if p.enabled])for n in D.node_groups[g].nodes}
def raw(m,k):
 if k=='co':
  n=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',n);return n.reshape(-1,3)
 a=m.attributes[k];typ=a.data_type
 d=3 if typ=='FLOAT_VECTOR'else 1;field='vector'if d==3 else'value';n=np.empty(d*len(a.data),'f')
 a.data.foreach_get(field,n);return n.reshape(-1,3)if d==3 else n
def old_fields(m):
 return {k:hashlib.sha256(raw(m,k).tobytes()).hexdigest()for k in ['co']+[a.name for a in m.attributes if a.domain=='POINT'and a.data_type in ('FLOAT','FLOAT_VECTOR')and a.name!='position']}
names={r['original_leaf_group'] for r in R['actors']}|{
 'Maple | A Quieter Fall · Retimed leaf flight 02','Acer | keep dormant buds only on live axes','Windrows | memory of the last leaf',
 'Maple | At the Leaf Seat · One continuous petiole','Between the Lobes | Time in fallen leaves','First green | from the scale to the lamina'}
orig_graphs={k:graph(k)for k in sorted(names)}
orig_fields={r['actor']:old_fields(D.objects[r['actor']].data)for r in R['actors']}
CAM=settings()
references=R['reference_cage']
original_cage=D.objects[references['original']]
quiet_cage=D.objects[references['reference']]
original_keys=key_archive(original_cage.data.shape_keys)
wind_paths={original_cage.data.shape_keys.key_blocks[k].path_from_id('value')for k in references['wind_keys_removed']}
assert key_archive(quiet_cage.data.shape_keys)=={k:v for k,v in original_keys.items()if k not in wind_paths}
assert original_cage.data.shape_keys!=quiet_cage.data.shape_keys
S=D.scenes.new('FORK | Transient native attachment audit');W.scene=S
for k in {r['lattice_target'] for r in R['actors']}|{R['reference_cage']['reference']}:
 o=D.objects[k];S.collection.objects.link(o)
def fixture(o,g,row,tag,keep=True):
 a=o.copy();a.name='FORK AUDIT · '+tag+' '+o.name;S.collection.objects.link(a)
 m=a.modifiers[row['leaf_modifier']];m.node_group=g
 if not keep:
  for key in ('capture_modifier','reference_modifier','restore_modifier','read_modifier'):
   a.modifiers.remove(a.modifiers[row[key]])
 return a
def inspect_leaf_group(g0,changed,sample_delta=True):
 g=g0.copy()
 i=g.nodes['Current cohort · never realize']
 data=i.inputs['Points'].links[0].from_socket
 q=i.inputs['Rotation'].links[0].from_socket
 if q.type=='ROTATION':
  n=g.nodes.new('FunctionNodeRotationToEuler');attach(g,n,'Rotation',q);q=n.outputs['Euler']
 assert q.type=='VECTOR'
 checks={
    'fork_final_angle':('FLOAT_VECTOR',q),
    'fork_air':('FLOAT',g.nodes['Detach and settle'].outputs['Result']),
    'fork_occupied':('FLOAT',i.inputs['Selection'].links[0].from_socket)}
 if changed:
  checks.update(fork_sampled_native_bend=('FLOAT_VECTOR',g.nodes[g0['fork_wind_delta_node']].outputs['Attribute']),
     fork_gate=('FLOAT',g.nodes[g0['fork_wind_gate_node']].outputs[0]),
     fork_effect=('FLOAT',g.nodes[g0['fork_wind_effect_node']].outputs[0]),
     fork_measured_projection=('FLOAT',g.nodes[g0['fork_wind_projection_node']].outputs['Value']))
 for field,(kind,v)in checks.items():
  n=g.nodes.new('GeometryNodeStoreNamedAttribute');n.domain='POINT';n.data_type=kind
  attach(g,n,'Geometry',data);attach(g,n,'Name',field);attach(g,n,'Value',v)
  data=n.outputs['Geometry']
 out=next(c for c in g.nodes if c.bl_idname=='NodeGroupOutput'and c.is_active_output)
 v=next(n for n in out.inputs if n.type=='GEOMETRY')
 g.links.new(data,v)
 return g
def vals(o,full):
 x=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 spec=('co','fork_final_angle','fork_air','fork_occupied')
 if full:spec+=('fork_sampled_native_bend','fork_gate','fork_effect','fork_measured_projection',REF,QUIET,DELTA,'rest_facing')
 return {k:raw(x,k)for k in spec}
vel_frames={
 'first':tuple(range(18,31)),
 'sheltered':tuple(range(2696,2709)),
 'crown':tuple(range(2696,2709))
}
common=[1,4,5,19,24,45,89,230,725,1087,1580,2200,2450,2673,2699,2790,2930,2976,2982,2993,3004,3040,3078,3098,3120]
def corr(a,b):
 x=a-a.mean();y=b-b.mean()
 d=float(np.linalg.norm(x)*np.linalg.norm(y))
 return None if d<.0000001 else float((x*y).sum()/d)
def band(k,a,b):
 q=k.clip(a,b)
 return q
def native_stats(d):
 return [float(x)for x in np.percentile(d,(0,10,50,90,100))]if len(d)else []
result={};total=0;max_e=0.;max_active=0.
for row in R['actors']:
 k=row['actor'];a=D.objects[k];changed=D.node_groups[row['new_graph']]
 ox=D.node_groups[row['original_leaf_group']]
 assert row['lattice_target']==a.modifiers[row['lattice_modifier']].object.name
 assert [t.name for t in a.modifiers if t.name not in tuple(row[q]for q in ('capture_modifier','reference_modifier','restore_modifier','read_modifier'))]==row['full_original_modifier_order']
 i0=a.modifiers.find(row['lattice_modifier'])
 assert [a.modifiers[i0+i].name for i in (-3,-2,-1,1)]==[row[q]for q in ('capture_modifier','reference_modifier','restore_modifier','read_modifier')]
 assert a.modifiers[row['reference_modifier']].object.name==R['reference_cage']['reference']
 dif=[x for x in orig_graphs[ox.name] if orig_graphs[ox.name][x]!=graph(changed.name)[x]]
 assert dif==['Combine XYZ'],(k,dif)
 p=fixture(a,inspect_leaf_group(ox,False),row,'untouched',False)
 n=fixture(a,inspect_leaf_group(changed,True),row,'adjusted')
 keep=1 if row['angle']=='X'else 0
 angled=1 if row['angle']=='Y'else 0
 # Isolate the actual historical lattice before any later age seating or
 # geometry nodes. This uses the original full modifier stack until read.
 exact=a.copy();exact.name='FORK AUDIT · read just after the original lattice '+k
 S.collection.objects.link(exact)
 cut=exact.modifiers.find(row['read_modifier'])+1
 for h in list(exact.modifiers)[cut:]:exact.modifiers.remove(h)
 obs=[];series=[];scope=vel_frames.get(row['key'],vel_frames['sheltered']);moved=0
 before_after_lattice_max=0.
 for f in sorted(set(common)|set(scope)):
  S.frame_set(f)
  a0,b=vals(p,False),vals(n,True)
  assert np.array_equal(a0['co'],b['co'])and np.array_equal(a0['fork_air'],b['fork_air'])and np.array_equal(a0['fork_occupied'],b['fork_occupied']),(k,f)
  assert np.array_equal(a0['fork_final_angle'][:,keep],b['fork_final_angle'][:,keep]),(k,f)
  assert np.array_equal(a0['fork_final_angle'][:,2],b['fork_final_angle'][:,2]),(k,f)
  g=b['fork_gate'];vis=b['fork_occupied']>.5
  active=vis&(g>0.)
  airborne=(b['fork_air']>0.)
  assert np.array_equal(a0['fork_final_angle'][airborne],b['fork_final_angle'][airborne]),(k,f)
  inactive=(g==0.)
  d=np.abs(b['fork_final_angle']-a0['fork_final_angle'])
  assert np.all(d[inactive]==0.),(k,f,d[inactive].max())
  # Native deformation, not a procedural wind scalar, must survive the stack.
  delta=b['fork_sampled_native_bend'];calc=b[DELTA]
  if f in (1,24,725,2699,2982,3078):
   v0=exact.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   f0=raw(v0,'co')-raw(v0,QUIET)
   same=float(np.max(np.abs(f0-raw(v0,DELTA))))
   assert same<.000004,(k,f,same)
   before_after_lattice_max=max(before_after_lattice_max,same)
  local=b['fork_measured_projection'];u=local*(row['polarity']/row['bend_scale_m'])
  expect=g*row['outer_limit_rad']*u/np.sqrt(1.+u*u)
  e0=float(np.max(np.abs(b['fork_effect']-expect)));e1=float(np.max(np.abs(calc-delta)))
  assert e0<.000003 and e1<.000004,(k,f,e0,e1)
  max_e=max(max_e,e0,e1);mx=float(d[active].max())if active.any()else 0.
  assert mx<=row['outer_limit_rad']+.00002
  max_active=max(max_active,mx)
  if f in scope:series.append((a0['fork_final_angle'][:,angled],b['fork_final_angle'][:,angled],local*row['polarity'],vis))
  x=b['fork_effect'][active];moved+=int(np.count_nonzero(d[active,angled]>.004))
  obs.append(dict(frame=f,sites=len(vis),visible=int(vis.sum()),retained_pivots_exact=True,retained_existing_detach_exact=True,
    max_visible_angle_delta=mx,active_projection_median_mm=float(np.median(np.abs(local[active]))*1000.)if len(x)else None,
    active_native_bend_mm=native_stats(np.linalg.norm(delta[active],axis=1)*1000.),active_local_angle_range=native_stats(x)))
  total+=len(vis)
 z=np.logical_and.reduce([e[3]for e in series])
 assert z.sum()>=9 and moved>25,(k,int(z.sum()),moved)
 q=[np.diff(np.stack([e[v][z]for e in series]),axis=0).reshape(-1)for v in range(3)]
 cor0,cor1=(corr(q[n],q[2])for n in (0,1))
 assert cor0 is not None and cor1 is not None,(k,cor0,cor1)
 rs=dict(frames=[scope[0],scope[-1]],tracked_visibly_living_seats=int(z.sum()),native_angle_to_local_bend_velocity_before=cor0,native_angle_to_local_bend_velocity_after=cor1,
  native_local_branch_speed_max_mm=float(np.max(np.abs(q[2]))*1000.),visibly_changed_seat_dates=moved)
 result[k]=dict(role=row['key'],visible_summary=rs,dates=obs,exact_local_pre_post_difference_error=before_after_lattice_max)
 print('FORK NATIVE ACTOR',k,total,rs,flush=True)
 D.objects.remove(p,do_unlink=True);D.objects.remove(n,do_unlink=True);D.objects.remove(exact,do_unlink=True)
bpy.ops.wm.open_mainfile(filepath=str(pred.resolve()),load_ui=False,use_scripts=False)
assert settings()==CAM and {k:graph(k)for k in sorted(names)}==orig_graphs
assert key_archive(D.objects[references['original']].data.shape_keys)==original_keys
assert {r['actor']:old_fields(D.objects[r['actor']].data)for r in R['actors']}==orig_fields
assert max_active>.022 and sum(v['visible_summary']['native_angle_to_local_bend_velocity_after']-v['visible_summary']['native_angle_to_local_bend_velocity_before']>.018 for v in result.values())>=2
memo=dict(source_sha256=BASE,output_sha256=out_sha,original_cameras=sum(len(t[0])for t in CAM.values()),
  exact_sources_and_existing_graphs=True,exact_original_wood_cage_action=True,reference_wind_only_channels=references['wind_keys_removed'],exact_original_attachment_points=True,exact_other_angles_and_airborne_rotation=True,
  original_station_date_samples=total,max_native_equation_error=max_e,max_active_adjustment_rad=max_active,
  actors=result,scope='Uses the actual reopened native actor stacks (including their old lattice) in an unsaved, isolated readback. No claim of measured outdoor wind, drag, velocity or leaf collisions.')
to.write_text(json.dumps(memo,indent=2,ensure_ascii=False))
print('FORK NATIVE PASS',total,memo['original_cameras'],max_e,max_active,flush=True)
