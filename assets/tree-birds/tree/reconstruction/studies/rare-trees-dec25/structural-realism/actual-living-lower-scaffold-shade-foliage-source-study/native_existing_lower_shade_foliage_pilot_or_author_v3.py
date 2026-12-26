"""Future exact one-species local modifier author or separately approved
no-save native one-original-actor pilot. New geometry is a genuine spatial
transform of the already existing editable, animated, rooted compound
leaf mesh, not an object size, duplicate or replacement. Prior actor ID,
old scale/rotation/seat/visibility/action/wood/camera matrices preserved.
Requires an actual independent stock input gate and exact root-reviewed
whole source proof; no execution by the source worker.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
LABEL='Living retained lower scaffold shade frond • exact local growth'
PRE='1bf28246a6882d3538d1c3ee2f62d8832b16c9d97e0d1a2f005cad5cbea22b4e'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def main():
 v=sys.argv[sys.argv.index('--')+1:];assert len(v)==9;sp,mode,base,stock,prior,prior_sha,pilot,pilot_sha,out=v
 assert sp in ('jac','silk')and mode in ('pilot','author')and len(prior_sha)==64
 base,stock,prior,out=map(Path,(base,stock,prior,out));f=base/'structural-realism/actual-living-lower-scaffold-shade-foliage-source-study/preflight_actual_existing_lower_shade_foliage_stock_v2.py';assert sha(f)==PRE and sha(prior)==prior_sha
 K={'__name__':'shade_stock_gate_import'};exec(compile(f.read_bytes(),f.name,'exec'),K)
 folder,S,p,M,a,r,t,A,E,P,W=K['bind'](base,sp,stock);R=read(prior)
 assert R['source_master_sha256']==p['M']and R['source_author_sha256']==p['A']and R['species_slug']==sp and R['exact_stock_preflight_source_sha256']==PRE and R['actual_old_selected_and_neighbor_curve_inputs_valid']and R['actual_old_full_donor_envelope_bounds_valid']and R['actual_native_no_save_no_render']
 assert (R['exact_source_candidate_sha256'],R['exact_source_forecast_sha256'],R['exact_actual_source_all_wood_clearance_sha256'],R['exact_stock_parent_receipt_sha256'])==K['PIN'][sp]
 assert len(R['actual_source_40_existing_lower_leaf_rows'])==40 and len(R['actual_source_2_old_juvenile_donors'])==2 and len(R['actual_source_11_resolved_absent_original_trunk_leaves'])==11 and all(x['actual_source_all_changed_dates_hidden_or_exact_zero']for x in R['actual_source_11_resolved_absent_original_trunk_leaves'])
 if mode=='author':
  pp=Path(pilot);assert sha(pp)==pilot_sha;Q=read(pp);assert Q['scope_marker']=='ONE_FOCAL_NO_SAVE_NATIVE_ACTUAL_LEAF_LOCAL_GROWTH_PILOT' and Q['native_source_master_sha256']==p['M'] and Q['exact_prior_stock_preflight_receipt_sha256']==prior_sha and Q['exact_native_author_source_sha256']==sha(Path(__file__)) and Q['native_focal_readback_gate_pass']
 else:assert pilot==pilot_sha=='NONE'
 assert not out.exists()and not out.is_symlink()and out.parent.is_dir();out.mkdir()
 allrows=P['source_candidate_selected_actor_rows'];assert len(allrows)==(13 if sp=='jac'else 15)
 def choice(z):return max(np.asarray(z['source_candidate_original_new_peak_effective_scale_xyz'])[1])
 focal=max(allrows,key=choice);assert mode=='pilot'or Q['actual_selected_focal_original_actor']==focal['actual_existing_original_leaf_actor']
 rows=[focal]if mode=='pilot'else allrows
 scene=bpy.context.scene
 def frame(t):
  j=int(np.floor(t));scene.frame_set(j,subframe=float(t-j));bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
 def plain(o):
  return dict(mesh=o.data.name,acted_name=o.name,parent=o.parent.name,scene_users=sorted(c.name for c in o.users_collection),current_mesh_donor_identity=K['donor'](o.data),old_action_sha256=K['old_action'](o))
 def pose(o,dg):
  e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
  try:
   # Ordinary mesh already has native leaf shape-key geometry at this
   # exact date. Local transform must preserve all face topology and
   # actual material slot sequence, old world attachment and camera.
   x=K['cols'](m.vertices,'co',3);h=K['hs']([K['hd'](K['cols'](m.edges,'vertices',2,'i4')),K['hd'](K['cols'](m.loops,'vertex_index',1,'i4')),K['hd'](K['cols'](m.polygons,'loop_start',1,'i4')),K['hd'](K['cols'](m.polygons,'loop_total',1,'i4')),K['hd'](K['cols'](m.polygons,'material_index',1,'i4')),K['hd'](K['cols'](m.polygons,'use_smooth',1,'?')),[x.name for x in m.materials]])
   return x,h,np.asarray(e.matrix_world,dtype='f8'),bool(e.hide_render),bool(e.hide_viewport),np.asarray(scene.camera.matrix_world,dtype='f8'),float(scene.camera.data.ortho_scale)
  finally:e.to_mesh_clear()
 def knots(z):
  f=np.asarray(z['source_candidate_native_local_modifier_factor_xyz_keys'],dtype='f4');assert K['hd'](f)==z['source_candidate_native_modifier_factor_keys_sha256']and np.all(f[:,1:]>=1.);return f
 def fac(f,t):return np.asarray([np.interp(t,f[:,0],f[:,j])for j in (1,2,3)],dtype='f4')
 def sample_dates(z):
  f=knots(z);times=np.arange(408.,840.01,.5);vv=np.array([fac(f,x)for x in times]);i=np.argmax(np.max(vv,axis=1));changed=np.flatnonzero(np.any(vv>1.+1.e-6,axis=1));assert len(changed)>10
  early=max(250.,float(times[changed[0]])-2.);mid=float(times[changed[len(changed)//2]]);winter=474. if sp=='jac'else 738.;dates=sorted(set([early,float(times[i]),mid,winter]));assert any(np.all(fac(f,x)==1.)for x in dates)and any(np.any(fac(f,x)>1.)for x in dates);return dates
 actor_old={};prior_pose={};sample={}
 for z in rows:
  name=z['actual_existing_original_leaf_actor'];o=bpy.data.objects[name];old=plain(o);rr=R['actual_source_40_existing_lower_leaf_rows'][name]
  assert old['old_action_sha256']==rr['actual_original_actor_action_sha256'] and old['mesh']==rr['actual_original_mesh'] and K['hs'](old['current_mesh_donor_identity'])==K['hs'](R['actual_source_2_old_juvenile_donors'][old['mesh']]) and not o.modifiers
  actor_old[name]=old;sample[name]=sample_dates(z)
 # Avoid repeated expensive whole scene time changes by one evaluation
 # per union of each focal actor's actual meaningful source times.
 for date in sorted({x for d in sample.values()for x in d}):
  dg=frame(date)
  for name,dates in sample.items():
   if date in dates:
    o=bpy.data.objects[name];old_hidden=K['hide'](o,np.array([date]))[0];actor_old[name].setdefault('actual_readonly_source_hidden_diagnostic',{})[str(date)]=bool(old_hidden)
    if not old_hidden:prior_pose[name,date]=pose(o,dg)
 assert LABEL not in bpy.data.node_groups;ng=bpy.data.node_groups.new(LABEL,'GeometryNodeTree');ng.is_modifier=True
 ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');scale=ng.interface.new_socket(name='Local compound frond living growth',in_out='INPUT',socket_type='NodeSocketVector');scale.default_value=(1.,1.,1.);scale.min_value=1.;scale.max_value=32.;ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=ng.nodes;links=ng.links;ip=n.new('NodeGroupInput');op=n.new('NodeGroupOutput');t=n.new('GeometryNodeTransform');t.label='Root-origin old compound frond growth';assert t.inputs['Translation'].default_value[:]==(0.,0.,0.)and t.inputs['Rotation'].default_value[:]==(0.,0.,0.)
 links.new(ip.outputs['Geometry'],t.inputs['Geometry']);links.new(ip.outputs[scale.name],t.inputs['Scale']);links.new(t.outputs['Geometry'],op.inputs['Geometry']);sid=scale.identifier
 added={}
 for z in rows:
  name=z['actual_existing_original_leaf_actor'];o=bpy.data.objects[name];ac=o.animation_data.action;assert ac.users==1 and not o.modifiers
  m=o.modifiers.new(LABEL,'NODES');m.node_group=ng;m[sid]=(1.,1.,1.);m.show_render=True;m.show_viewport=True
  data=m.path_from_id()+'["'+sid+'"]';assert all(ac.fcurves.find(data,index=j) is None for j in range(3));k=knots(z)
  for j in range(3):
   fc=ac.fcurves.new(data,index=j,action_group=LABEL);fc.keyframe_points.add(len(k));xy=np.column_stack([k[:,0],k[:,j+1]]).astype('f4');fc.keyframe_points.foreach_set('co',xy.reshape(-1));
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
   fc.extrapolation='CONSTANT';fc.update();assert np.array_equal(K['cols'](fc.keyframe_points,'co',2),xy)and all(pt.interpolation=='LINEAR'for pt in fc.keyframe_points)
  assert K['old_action'](o,exclude=(data,))==actor_old[name]['old_action_sha256'];added[name]=(data,k)
 results=[]
 for date in sorted({x for d in sample.values()for x in d}):
  dg=frame(date)
  for name,dates in sample.items():
   if date not in dates:continue
   o=bpy.data.objects[name];data,k=added[name]
   if (name,date) not in prior_pose:
    assert K['hide'](o,np.array([date]))[0] and np.all(fac(k,date)==1.) and K['old_action'](o,exclude=(data,))==actor_old[name]['old_action_sha256']
    results.append(dict(actor=name,source_frame=date,actual_original_source_hidden_and_identity_local_growth=True,actual_existing_original_world_matrix_and_camera_and_hidden_gates_exact=False,actual_existing_original_native_source_action_exact=True));continue
   x,h,m,u,v,c,s=prior_pose[name,date];y,j,n,u2,v2,c2,s2=pose(o,dg);data,k=added[name];ff=fac(k,date);p2=x.astype('f8')*ff.astype('f8');err=float(np.max(abs(p2-y)));assert h==j and np.array_equal(m,n)and (u,v)==(u2,v2)and np.array_equal(c,c2)and s==s2 and err<=7.e-7,(date,name,err)
   if np.all(ff==1.):assert np.array_equal(x,y),(date,name,'protected existing geometry identity')
   assert K['donor'](o.data)==actor_old[name]['current_mesh_donor_identity'] and K['old_action'](o,exclude=(data,))==actor_old[name]['old_action_sha256']
   root0=np.mean(x[:5].astype('f8'),axis=0);root1=np.mean(y[:5].astype('f8'),axis=0);assert np.linalg.norm(root1-root0)<=1.e-7
   results.append(dict(actor=name,source_frame=date,mentor_local_factor_xyz=ff.tolist(),actual_before_original_local_vertices_sha256=K['hd'](x),actual_after_native_local_vertices_sha256=K['hd'](y),actual_native_same_original_material_face_winding_payload_sha256=h,actual_existing_original_root_origin_drift_m=float(np.linalg.norm(root1-root0)),actual_native_max_local_modifier_geometry_error_m=err,actual_existing_original_world_matrix_and_camera_and_hidden_gates_exact=True))
 assert len(results)>=3 and sum(z['actual_existing_original_world_matrix_and_camera_and_hidden_gates_exact']for z in results)>=2 and all(z.get('actual_existing_original_world_matrix_and_camera_and_hidden_gates_exact')or z.get('actual_original_source_hidden_and_identity_local_growth')for z in results)
 assert all(any(z['actor']==name and z.get('actual_existing_original_world_matrix_and_camera_and_hidden_gates_exact') and np.any(np.asarray(z['mentor_local_factor_xyz'])>1.)for z in results)for name in added)
 receipt=dict(scope_marker='ONE_FOCAL_NO_SAVE_NATIVE_ACTUAL_LEAF_LOCAL_GROWTH_PILOT' if mode=='pilot'else 'EXACT_EXISTING_NATIVE_ALL_SELECTED_LOWER_SHADE_LEAF_MODIFIER_AUTHOR',scope='Same exact old original native actors, mesh donors, source old actions, root origins and whole original plant/season/camera. Genuine new editable local frond-scale animation only on old existing allowed source actor modifiers. Native selected-pose checks, not continuous whole scene photographic/collision acceptance or independent reopen.',species_slug=sp,native_source_master_sha256=p['M'],native_source_author_sha256=p['A'],exact_prior_stock_preflight_receipt_sha256=prior_sha,exact_native_author_source_sha256=sha(Path(__file__)),exact_source_plan_sha256=K['PIN'][sp][0],actual_selected_focal_original_actor=focal['actual_existing_original_leaf_actor'],actual_native_changed_original_actors=sorted(added),native_focal_readback_gate_pass=True,actual_native_selected_old_unchanged_and_new_local_geometry_pose_rows=results,actual_no_native_render=True)
 assert sha(M)==p['M']and sha(prior)==prior_sha
 if mode=='author':
  target=out/('native-'+sp+'-living-lower-shade-fronds-study.blend');assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);assert target.is_file();receipt['actual_authored_new_master_sha256']=sha(target);receipt['actual_authored_new_master_bytes']=target.stat().st_size;receipt['actual_exact_prior_no_save_pilot_receipt_sha256']=pilot_sha
 else:receipt['actual_no_save']=True
 K['write'](out/'native-local-lower-shade-frond-receipt.json',receipt)
if __name__=='__main__':main()
