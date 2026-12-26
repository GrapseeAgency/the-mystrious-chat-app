"""Guarded future native anthesis source. Modes are deliberately distinct:
pilot-old (one actual existing actor/no save), author (requires an actual
separate exact pilot receipt), reopened one selected actor (requires exact
new native master author receipt). Source code not executed independently.
Preserves original scene, real actor identities and local donor geometry;
the ONLY original data edits are three point attributes on six original
donor meshes and an instance modifier plus two new modifier gate curves
on each source flower. Old owner/action clocks and all old physical source
geometry remain exact. No root/branch authored changes. No render.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
import bpy
PINS={
 'jac':('070c80d6dc5962012024ecb823941bb52d14b6131b15408c4d1c538cac1dbc63','8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf','1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60',802,9915),
 'silk':('d1df56c8553609806a535f178bf4cba6181395b2262d93fd9d1776ee3ec6ade4','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4',576,5203)}
NODE_SHA='cf08c9e1d06e566ca76ce9c980a07b7691990bd4a1533ca5c49da9f104730aa9'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,v):
 p=Path(p);assert p.parent.is_dir()and not p.exists() and not p.is_symlink()
 with p.open('x',encoding='utf-8')as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def owner_rna(o,exclude=()):
 a=o.animation_data.action;out=[];v={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
 for f in a.fcurves:
  if f.data_path in exclude:continue
  k=f.keyframe_points;assert len(k)>0
  out.append([f.data_path,f.array_index,len(k),hd(cols(k,'co',2)),hd(np.asarray([v[x.interpolation]for x in k],dtype='u1'))])
 return hs(sorted(out))
def curve_signature(o,excluded=()):
 a=o.animation_data.action;ret=[]
 for f in a.fcurves:
  if f.data_path in excluded:continue
  k=f.keyframe_points
  ret.append((f.data_path,f.array_index,hd(cols(k,'co',2)),hd(cols(k,'handle_left',2)),hd(cols(k,'handle_right',2)),[(x.interpolation,x.handle_left_type,x.handle_right_type,x.easing,x.amplitude,x.back,x.period)for x in k],f.extrapolation,len(f.modifiers),f.mute))
 return hs([a.name,sorted(ret),len(o.animation_data.drivers),len(o.animation_data.nla_tracks)])
def object_ident(o,excluded_mod=''):
 def n(x):return x.name if x else None
 return dict(type=o.type,data=n(o.data),parent=n(o.parent),parent_type=o.parent_type,parent_inverse=tuple(tuple(x)for x in o.matrix_parent_inverse),location=tuple(o.location),rotation_mode=o.rotation_mode,rotation=tuple(o.rotation_euler),quaternion=tuple(o.rotation_quaternion),scale=tuple(o.scale),old_hide_render=bool(o.hide_render),old_hide_viewport=bool(o.hide_viewport),color=tuple(o.color),collections=sorted(c.name for c in o.users_collection),modifiers=[(m.name,m.type)for m in o.modifiers if m.name!=excluded_mod],constraints=[(c.name,c.type)for c in o.constraints],actual_action_name=n(o.animation_data.action)if o.animation_data else None)
def physical_inventory(scene,excluded_names=(),exclude_modifier=''):
 return hs({o.name:object_ident(o,exclude_modifier)for o in scene.objects if o.name not in excluded_names})
def mesh_state(m,q):
 off=np.r_[cols(m.polygons,'loop_start',1,'i4').ravel(),len(m.loops)].astype('i4');vv=cols(m.vertices,'co',3)
 assert hd(vv)==q['actual_native_source_position_sha256'] and hd(cols(m.edges,'vertices',2,'i4'))==q['actual_native_edge_vertices_sha256'] and hd(cols(m.loops,'vertex_index',1,'i4').ravel())==q['actual_native_corner_sha256'] and hd(off)==q['actual_native_face_offsets_sha256'] and hd(cols(m.polygons,'material_index',1,'i4').ravel())==q['actual_native_face_material_sha256'] and [x.name for x in m.materials]==q['actual_native_material_slots']
 assert m.shape_keys is None
 return vv
def field(root,r):
 dp=root/r['actual_input_member'];fp=root/r['actual_field_member'];assert sha(dp)==r['actual_input_sha256']and sha(fp)==r['actual_field_sha256'];q,f=read(dp),read(fp)
 assert q['native_mesh_name']==r['native_mesh_name']
 v=np.array(q['actual_vertices_xyz_float32_m'],dtype='f4');delta=np.zeros_like(v);idx=np.array(f['actual_shared_sparse_compact_offset_indices'],dtype='i4');delta[idx]=np.asarray(f['actual_shared_sparse_compact_delta_xyz_float32_m'],dtype='f4')
 g=np.asarray(r['exact_full_point_group_id'],dtype='i4');start=np.asarray(f['actual_shared_group_begin'],dtype='f4')[g].reshape(-1,1);end=np.asarray(f['actual_shared_group_end'],dtype='f4')[g].reshape(-1,1)
 assert hd(v)==q['actual_native_source_position_sha256']and hd(delta)==r['exact_full_point_delta_sha256'] and hd(start)==r['exact_full_point_begin_sha256']and hd(end)==r['exact_full_point_end_sha256']and not np.any(delta[:6])
 return q,v,delta,start,end
def attrs(m,values,N,add):
 for name,typ,prop,x in zip(N['FIELD_NAME'],('FLOAT_VECTOR','FLOAT','FLOAT'),('vector','value','value'),values):
  if add:
   assert name not in m.attributes;at=m.attributes.new(name,typ,'POINT');at.data.foreach_set(prop,x.reshape(-1))
  else:at=m.attributes[name]
  assert at.domain=='POINT'and at.data_type==typ and np.array_equal(cols(at.data,prop,x.shape[1]),x)
 if add:m.update()
def check_actor_old(o,w,wa,dp,row,excluded=()):
 assert o.name==w['name']==row['actor'] and w['axis']==row['owner_axis']==wa['id'] and o.type=='MESH' and o.data.name==dp['native_mesh_name']and o.parent.name==wa['native_object']
 assert owner_rna(o,excluded)==row['exact_original_actor_native_action_sha256'] and owner_rna(o.parent)==row['exact_original_owner_native_action_sha256']
 assert o.animation_data.action.users==1 and not o.constraints
def eval_phase(k,t):return float(np.interp(t,np.asarray(k)[:,0],np.asarray(k)[:,1]))
def eval_gate(k,t):
 a=np.asarray(k);return bool(a[np.clip(np.searchsorted(a[:,0],t,side='right')-1,0,len(a)-1),1])
def update(scene,t):
 lo=int(np.floor(t));scene.frame_set(lo,subframe=float(t-lo));bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def rows_for(scene,row,cp,donor,source_worlds,N,actor,proto):
 """Temporary realizer on ONE existing actor only. Exact same-instance
 geometry verification in native local coordinates, not matching a
 screenshot or merely checking modifier summary. Render-only isolation
 remains separate visual proof. No saved temporary modifier or node group.
 """
 q,v,delta,begin,end=donor
 m,tree=N['temporary_realizer'](actor);ret=[]
 try:
  ticks=sorted(source_worlds)
  for t in ticks:
   dg=update(scene,t);active=eval_gate(row['new_modifier_gate_keys'],t);phase=eval_phase(cp['exact_phase_knots'],t)
   mo=actor.modifiers[N['INSTANCE_NAME']];assert bool(mo.show_viewport)==active and bool(mo.show_render)==active
   pe=proto.evaluated_get(dg);pn=pe.modifiers[N['DEFORM_NAME']];sid=N['validate_deform_group'](pn.node_group)
   assert abs(float(pn[sid])-phase)<3.e-6
   ae=actor.evaluated_get(dg);world=np.array(ae.matrix_world,dtype='f8');assert np.max(abs(world-np.array(source_worlds[t],dtype='f8')))<2.e-6
   mesh=ae.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
   try:
    got=cols(mesh.vertices,'co',3)
    assert len(got)==len(v)
    if active:
     # Expected fully local native opening. Float32 GN arithmetic
     # tolerance is an explicit 0.08 micrometre, not relaxed by size.
     x=np.clip((np.float32(phase)-begin)/(end-begin),0.,1.);u=1.-x*x*(3.-2.*x);target=(v+delta*u).astype('f4')
     maxe=float(np.max(abs(got.astype('f8')-target.astype('f8'))));assert maxe<=8.e-8
     assert np.array_equal(got[:6],v[:6])
    else:
     target=v;maxe=float(np.max(abs(got.astype('f8')-target.astype('f8'))));assert np.array_equal(got,v)
    # RealizeInstances can reorder edges/faces in a future Blender;
    # held native gate must FAIL rather than accepting lost/reordered
    # old topology or a material mismatch.
    assert hd(cols(mesh.edges,'vertices',2,'i4'))==q['actual_native_edge_vertices_sha256']
    assert hd(cols(mesh.loops,'vertex_index',1,'i4').ravel())==q['actual_native_corner_sha256']
    assert hd(np.r_[cols(mesh.polygons,'loop_start',1,'i4').ravel(),len(mesh.loops)].astype('i4'))==q['actual_native_face_offsets_sha256']
    assert hd(cols(mesh.polygons,'material_index',1,'i4').ravel())==q['actual_native_face_material_sha256'] and [x.name for x in mesh.materials]==q['actual_native_material_slots']
   finally:ae.to_mesh_clear()
   ret.append(dict(actual_native_date=t,actual_source_gate_active=active,actual_native_phase=phase,actual_original_flower_world_matrix=world.tolist(),actual_max_local_point_error_m=maxe,actual_original_donor_peduncle_exact=True,actual_original_native_topology_material_exact=True,actual_local_point_sha256=hd(got)))
 finally:
  actor.modifiers.remove(m);bpy.data.node_groups.remove(tree)
 return ret
def choose_dates(row,cp,protected):
 H=np.arange(1.,840.01,.5);phase=np.array([eval_phase(cp['exact_phase_knots'],t)for t in H]);active=np.array([eval_gate(row['new_modifier_gate_keys'],t)for t in H]);use=np.flatnonzero(active&(phase>.12)&(phase<.88));assert len(use)>0
 out=[float(H[use[int(len(use)*.37)]]),float(H[use[int(len(use)*.73)]]),float(protected[0])]
 assert len(set(out))==3 and sum(eval_gate(row['new_modifier_gate_keys'],t)for t in out)==2
 return sorted(out)
def load(root,slug,Nfile):
 b=PINS[slug];plan=root/'actual-shared-anthesis-cohort-plan-attempt1'/(slug+'.json');assert sha(plan)==b[0]and sha(Nfile)==NODE_SHA
 q=read(plan)
 assert q['expected_exact_native_parent_sha256']==b[1]and q['expected_parent_author_sha256']==b[2]and q['expected_exact_required_stock_receipt_sha256']==b[3]
 assert q['actual_original_actor_to_prototype_exact_once']and q['actual_original_actor_gates_exact_at_all_half_dates']and q['actual_original_source_mature_phase_no_modifier_all']
 for rr in q['exact_input_members']:assert sha(root/rr['path'])==rr['sha256']
 N={'__name__':'source_only_native_anthesis_node_module'};exec(compile(Nfile.read_bytes(),Nfile.name,'exec'),N)
 d=[field(root,r)for r in q['actual_original_donor_field_plans']]
 return b,plan,q,N,d
def run():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)>=5
 mode,slug,root0,stock0,out0=args[:5];assert mode in ('pilot-old','author','reopen-one')
 root,stock,out=map(Path,(root0,stock0,out0));Nfile=root/'native_shared_anthesis_node_group_v1.py'
 b,p,q,N,donors=load(root,slug,Nfile);P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');a=read(AP);S=bpy.context.scene;D=bpy.data;entry=float(S.frame_current)+float(S.frame_subframe)
 assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
 assert sha(stock)==b[3];W=a['stable_axis_history'];w=a['flower_anchor_witnesses'];assert len(W)==b[4]and len(w)==q['actual_actual_original_actor_count'] and S.camera.name==a['full_profile_camera']
 cb={x['prototype']:x for x in q['actual_shared_prototypes']};r=q['actual_original_actor_bindings'];M=[D.meshes[x[0]['native_mesh_name']]for x in donors]
 assert len(cb)==q['actual_distinct_phase_donor_cohort_count']and len(M)==len(set(x.name for x in M))==6
 assert all(np.array_equal(mesh_state(m,x[0]),x[1])for m,x in zip(M,donors))
 if mode!='reopen-one':
  assert sha(P)==b[1]and sha(AP)==b[2] and a['sha256']==b[1] and len(S.objects)==b[5]
  assert all(N['INSTANCE_NAME']not in D.objects[x['actor']].modifiers and not D.objects[x['actor']].modifiers for x in r)
  orig=physical_inventory(S);meshes=sorted(x.name for x in D.meshes);camera=object_ident(S.camera)
  prior={x['actor']:curve_signature(D.objects[x['actor']])for x in r}
  for rr,ww in zip(r,w):check_actor_old(D.objects[rr['actor']],ww,W[ww['axis']],donors[rr['variant']][0],rr)
  assert not out.exists()
 if mode=='pilot-old':
  assert len(args)==5
  rr=r[0];co=cb[rr['prototype']];o=D.objects[rr['actor']];ts=choose_dates(rr,co,q['actual_source_protected_prior_visible_dates']);worlds={}
  for t in ts:
   dg=update(S,t);worlds[t]=np.array(o.evaluated_get(dg).matrix_world,dtype='f8').tolist()
  m=M[rr['variant']];attrs(m,donors[rr['variant']][2:],N,True);deform,sid=N['deform_group']();inst,oi=N['instance_group']();cl=N['new_collection'](S)
  proto=N['make_prototype'](cl,m,co,deform,sid);_,excluded=N['make_actor_instance'](o,proto,rr,inst,oi)
  result=rows_for(S,rr,co,donors[rr['variant']],worlds,N,o,proto);dg=update(S,entry)
  assert physical_inventory(S,[proto.name],N['INSTANCE_NAME'])==orig and sorted(x.name for x in D.meshes)==meshes and curve_signature(o,excluded)==prior[o.name]and object_ident(S.camera)==camera
  check_actor_old(o,w[0],W[w[0]['axis']],donors[rr['variant']][0],rr,excluded)
  report=dict(scope='Actual old-source one-actor guarded native local evaluated geometry pilot only, temporary realizer/no save and no render. Requires native full readback and visual proof separately.',species_slug=slug,exact_source_master_sha256=b[1],exact_source_author_sha256=b[2],exact_stock_sha256=b[3],exact_cohort_sha256=b[0],exact_node_source_sha256=NODE_SHA,exact_driver_source_sha256=sha(Path(__file__)),actual_native_output_local_pose_rows=result,actual_old_source_actor_inventory_exact=True,actual_active_local_geometry_replayed=True,actual_no_native_save=True,actual_actor=rr['actor'],actual_cohort=co['prototype'],actual_prototype_hide_render=True,actual_prototype_hide_viewport_layer=True)
  assert len(result)==3 and sum(x['actual_source_gate_active']for x in result)==2
  write(out,report)
 elif mode=='author':
  assert len(args)==7
  actualpilot=Path(args[5]);pilotsha=args[6];assert sha(actualpilot)==pilotsha
  pp=read(actualpilot);assert pp['scope'].startswith('Actual old-source one-actor guarded native')and pp['species_slug']==slug and pp['exact_source_master_sha256']==b[1]and pp['exact_source_author_sha256']==b[2]and pp['exact_stock_sha256']==b[3]and pp['exact_cohort_sha256']==b[0]and pp['exact_node_source_sha256']==NODE_SHA and pp['exact_driver_source_sha256']==sha(Path(__file__)) and pp['actual_old_source_actor_inventory_exact']and pp['actual_active_local_geometry_replayed'] and pp['actual_no_native_save'] and len(pp['actual_native_output_local_pose_rows'])==3 and sum(x['actual_source_gate_active']for x in pp['actual_native_output_local_pose_rows'])==2
  assert pp['actual_actor']==r[0]['actor']and pp['actual_cohort']==r[0]['prototype'] and not out.with_suffix('.author.json').exists()
  for m,x in zip(M,donors):attrs(m,x[2:],N,True)
  deform,sid=N['deform_group']();inst,oi=N['instance_group']();assert N['validate_deform_group'](deform)==sid and N['validate_instance_group'](inst)==oi
  cl=N['new_collection'](S);pr={}
  for c in q['actual_shared_prototypes']:pr[c['prototype']]=N['make_prototype'](cl,M[c['variant']],c,deform,sid)
  rows=[]
  for rr,ww in zip(r,w):
   o=D.objects[rr['actor']];n,ex=N['make_actor_instance'](o,pr[rr['prototype']],rr,inst,oi)
   assert curve_signature(o,ex)==prior[o.name];check_actor_old(o,ww,W[ww['axis']],donors[rr['variant']][0],rr,ex)
   rows.append([o.name,pr[rr['prototype']].name,rr['phase_sha256'],rr['gate_sha256']])
  assert sorted(x.name for x in D.meshes)==meshes
  # Original full old actor inventory and all six original body meshes
  # exact; no extra base mesh, no copied material or actor replacement.
  update(S,entry)
  assert len(S.objects)==b[5]+len(pr)and physical_inventory(S,pr,N['INSTANCE_NAME'])==orig and object_ident(S.camera)==camera
  for m,x in zip(M,donors):assert np.array_equal(mesh_state(m,x[0]),x[1]);attrs(m,x[2:],N,False)
  report=dict(scope='Actual source shared flower opening native AUTHOR-only; no render or production acceptance. Existing six mesh datablocks and all old physical geometry, camera, actions, identity, owner and season source intact. Hidden same-donor cohorts add local partial opening only. Actual full independent native reopen/instance scene isolation and matched visual proof remain mandatory.',species_slug=slug,exact_source_master_sha256=b[1],exact_source_author_sha256=b[2],exact_stock_sha256=b[3],exact_cohort_sha256=b[0],exact_node_source_sha256=NODE_SHA,exact_driver_source_sha256=sha(Path(__file__)),exact_actual_one_actor_native_pilot_sha256=pilotsha,actual_original_actor_inventory_sha256=orig,actual_original_actor_scene_count=b[5],actual_existing_flower_instance_actor_count=len(rows),actual_new_cohort_helpers=len(pr),actual_no_new_base_mesh=True,actual_old_source_actor_inventory_exact=True,actual_old_native_flower_and_owner_action_curves_exact=True,actual_original_old_actor_to_hidden_cohort_binding_sha256=hs(rows),actual_master_original_donor_geometry_exact=True,actual_native_saved_no_render=True)
  a['separate_actual_source_shared_anthesis_study']=report;a['master']=out.name
  D.texts.new('Separate exact shared flower opening source proof v1').write(json.dumps(report,ensure_ascii=False,indent=2))
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(P)==b[1]and sha(AP)==b[2]
  a['sha256']=sha(out);a['nbytes']=out.stat().st_size;write(out.with_suffix('.author.json'),a)
 elif mode=='reopen-one':
  # A separate exact stock no-save phase verifies actual native local
  # instanced geometry on one originally-bound actor, never realizes
  # every actor or duplicates the new native source.
  assert len(args)==8
  freshmaster,freshauth,ord0=args[5:8];i=int(ord0);assert sha(P)==freshmaster and sha(AP)==freshauth and a['sha256']==freshmaster
  z=a['separate_actual_source_shared_anthesis_study'];assert z['exact_cohort_sha256']==b[0]and z['exact_source_master_sha256']==b[1]and z['exact_node_source_sha256']==NODE_SHA and z['exact_driver_source_sha256']==sha(Path(__file__)) and z['actual_master_original_donor_geometry_exact']and z['actual_native_saved_no_render']
  assert 0<=i<len(r)and len(S.objects)==b[5]+len(cb)
  sid=N['validate_deform_group'](D.node_groups[N['DEFORM_NAME']]);oi=N['validate_instance_group'](D.node_groups[N['INSTANCE_NAME']])
  cl=D.collections[N['PROTOTYPE_COLLECTION']];assert set(x.name for x in cl.objects)==set(cb)
  for c in q['actual_shared_prototypes']:
   h=D.objects[c['prototype']];assert h.data==M[c['variant']] and h.hide_render and h.hide_get()and not h.hide_viewport and h.parent is None and len(h.modifiers)==1 and np.array_equal(np.array(h.matrix_basis),np.eye(4))
   n=h.modifiers[N['DEFORM_NAME']];pk=n.path_from_id()+'["'+sid+'"]';N['assert_curve'](h.animation_data.action.fcurves.find(pk,index=0),c['exact_phase_knots'],'LINEAR')
  for m,x in zip(M,donors):attrs(m,x[2:],N,False)
  for rr,ww in zip(r,w):
   o=D.objects[rr['actor']];proto=D.objects[rr['prototype']];assert len(o.modifiers)==1 and o.data==proto.data
   n=o.modifiers[N['INSTANCE_NAME']];assert n[oi]==proto
   ex=tuple(n.path_from_id(k)for k in N['GATE_PATHS'])
   check_actor_old(o,ww,W[ww['axis']],donors[rr['variant']][0],rr,ex)
   for k in ex:N['assert_curve'](o.animation_data.action.fcurves.find(k,index=0),rr['new_modifier_gate_keys'],'CONSTANT')
  assert physical_inventory(S,cb,N['INSTANCE_NAME'])==z['actual_original_actor_inventory_sha256']
  rr=r[i];co=cb[rr['prototype']];o=D.objects[rr['actor']];proto=D.objects[rr['prototype']];ts=choose_dates(rr,co,q['actual_source_protected_prior_visible_dates']);worlds={}
  # Parent/actor old transforms are exactly source original action and
  # geometry; selected world matrix equality is against same candidate
  # actor with old geometry bypassed, not an invented external world.
  for t in ts:
   dg=update(S,t);worlds[t]=np.array(o.evaluated_get(dg).matrix_world,dtype='f8').tolist()
  rs=rows_for(S,rr,co,donors[rr['variant']],worlds,N,o,proto);update(S,entry)
  assert sha(P)==freshmaster and sha(AP)==freshauth and physical_inventory(S,cb,N['INSTANCE_NAME'])==z['actual_original_actor_inventory_sha256']
  result=dict(scope='Actual independent stock local instanced geometry on one actual selected actor from fresh separate editable, exhaustive source gate and existing donor/owner binding verification; hidden helper scene-render isolation and memory/optics remain unverified. No save or render.',species_slug=slug,actual_native_master_sha256=freshmaster,actual_native_author_sha256=freshauth,exact_cohort_sha256=b[0],actual_original_source_actor_inventory_exact=True,actual_hidden_cohort_identities_and_driver_keys_exact=True,actual_all_original_actor_owners_and_modifier_gate_keys_exact=True,actual_no_new_source_mesh=True,actual_actor=rr['actor'],actual_native_output_local_pose_rows=rs,actual_native_output_no_save=True)
  write(out,result)
if __name__=='__main__':run()
