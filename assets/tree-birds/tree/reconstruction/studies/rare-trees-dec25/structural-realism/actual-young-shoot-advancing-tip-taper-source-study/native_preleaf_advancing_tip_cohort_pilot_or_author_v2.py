"""Future actual stock bounded pilot OR separately approved author of
one existing physical first-life axis (one species), using two hidden
small native absolute-key editable helper meshes from exact source
quarter keys/interstage proof. Original actor/data/old shape key/action
and all owner clocks untouched except separate modifier gate FCurves.
Existing source stays old outside frame 38.25 <= t < 64. No launch here.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
from mathutils import Matrix
P={
 'jac':('8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f','132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf','1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60','33be0e0ae555cb1566b93fa47f90dda972d2946da413fe899097d5108da9a726',583,9915,'persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'),
 'silk':('032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4','b42795483f226dfb7065a20fc384cb5d9c588d61dfff5a44bc7133bedc7fdf6e',451,5203,'persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')}
LABEL='Living preleaf physical advancing apex source v1'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 assert p.parent.is_dir()and not p.exists()and not p.is_symlink()
 with p.open('x',encoding='utf-8')as f:json.dump(d,f,ensure_ascii=False,indent=2)
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def action(o,exclude=()):
 ac=o.animation_data.action;out=[]
 for f in ac.fcurves:
  if f.data_path in exclude:continue
  k=f.keyframe_points;out.append((f.data_path,f.array_index,hd(cols(k,'co',2)),hd(cols(k,'handle_left',2)),hd(cols(k,'handle_right',2)),[(z.interpolation,z.handle_left_type,z.handle_right_type,z.easing,z.amplitude,z.back,z.period)for z in k],f.extrapolation,len(f.modifiers),f.mute))
 return hs([ac.name,sorted(out),len(o.animation_data.drivers),len(o.animation_data.nla_tracks)])
def old_shape(o,d,v):
 m=o.data;keys=m.shape_keys;assert keys and not keys.use_relative and len(keys.key_blocks)==len(d)==len(v)
 allhash=[]
 for j,k in enumerate(keys.key_blocks):
  x=cols(k.data,'co',3);assert np.array_equal(x,v[j].reshape(-1,3));allhash.append(hd(x))
 fc=keys.animation_data.action.fcurves.find('eval_time');assert fc and all(x.interpolation=='LINEAR'for x in fc.keyframe_points)
 xy=cols(fc.keyframe_points,'co',2);assert np.array_equal(xy[:,0],d.astype('f4'))and np.max(abs(xy[:,1]-[x.frame for x in keys.key_blocks]))<1.e-4
 return hs(allhash),action(keys)
def identity(o,exclude=''):
 def nm(x):return x.name if x else None
 return dict(name=o.name,type=o.type,mesh=nm(o.data),parent=nm(o.parent),parent_type=o.parent_type,parent_inverse=tuple(tuple(x)for x in o.matrix_parent_inverse),location=tuple(o.location),scale=tuple(o.scale),rotation=tuple(o.rotation_euler),quat=tuple(o.rotation_quaternion),old_hide_viewport=bool(o.hide_viewport),old_hide_render=bool(o.hide_render),collections=sorted(c.name for c in o.users_collection),modifiers=[(m.name,m.type)for m in o.modifiers if m.name!=exclude])
def actual_mesh(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
 try:
  v=cols(m.vertices,'co',3);faces=[tuple(f.vertices)for f in m.polygons];mats=[x.name for x in m.materials];world=np.asarray(e.matrix_world,dtype='f8')
  return v,faces,mats,world
 finally:e.to_mesh_clear()
def frame(S,t):
 k=int(np.floor(t));S.frame_set(k,subframe=float(t-k));bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def interp(t,d,v):
 i=int(np.clip(np.searchsorted(d,t,side='right')-1,0,len(d)-2));z=np.clip((t-d[i])/(d[i+1]-d[i]),0.,1.);return v[i].astype('f8')*(1.-z)+v[i+1].astype('f8')*z
def new_helper(S,c,row,materials):
 front=row['candidate_topology_cohort_front'];name=LABEL+' helper cohort '+str(front)
 assert name not in bpy.data.objects and name not in bpy.data.meshes
 V=np.asarray(row['source_native_helper_point_values'],dtype='f4');F=[tuple(x)for x in row['source_native_helper_mesh_face_list']];t=np.asarray(row['source_native_helper_absolute_key_source_frames'],dtype='f4')
 assert len(V)==len(t) and [hd(x)for x in V]==row['source_native_helper_complete_key_xyz_float32_sha256']
 m=bpy.data.meshes.new(name);m.from_pydata(V[0].tolist(),[],F);m.update()
 assert np.array_equal(cols(m.vertices,'co',3),V[0]) and [tuple(z.vertices)for z in m.polygons]==F
 for x in materials:m.materials.append(x)
 for q in m.polygons:q.use_smooth=len(q.vertices)<8
 o=bpy.data.objects.new(name,m);c.objects.link(o);o.matrix_world=Matrix.Identity(4);o.hide_render=True;o.hide_set(True)
 for j,co in enumerate(V):
  key=o.shape_key_add(name='Exact source apex geometry %06.2f'%t[j],from_mix=False)
  if j==0:m.shape_keys.use_relative=False
  key.interpolation='KEY_LINEAR';key.data.foreach_set('co',co.reshape(-1));assert np.array_equal(cols(key.data,'co',3),co)
 keys=m.shape_keys;frames=[float(z.frame)for z in keys.key_blocks];assert np.all(np.diff(frames)>0)
 for time,x in zip(t,frames):keys.eval_time=x;keys.keyframe_insert('eval_time',frame=float(time))
 fc=keys.animation_data.action.fcurves.find('eval_time')
 for x in fc.keyframe_points:x.interpolation='LINEAR'
 assert np.array_equal(cols(fc.keyframe_points,'co',2)[:,0],t)and np.max(abs(cols(fc.keyframe_points,'co',2)[:,1]-frames))<1.e-5
 return o
def new_geometry_group():
 name=LABEL+' exact two topology cohorts'
 assert name not in bpy.data.node_groups;t=bpy.data.node_groups.new(name,'GeometryNodeTree');t.is_modifier=True
 for name0 in ('Geometry',):t.interface.new_socket(name=name0,in_out='INPUT',socket_type='NodeSocketGeometry')
 a=t.interface.new_socket(name='Physical front 2 source',in_out='INPUT',socket_type='NodeSocketObject');b=t.interface.new_socket(name='Physical front 4 source',in_out='INPUT',socket_type='NodeSocketObject');stage=t.interface.new_socket(name='Material rings have emerged',in_out='INPUT',socket_type='NodeSocketBool')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n=t.nodes;l=t.links
 ip=n.new('NodeGroupInput');op=n.new('NodeGroupOutput');u=n.new('GeometryNodeObjectInfo');v=n.new('GeometryNodeObjectInfo');sw=n.new('GeometryNodeSwitch');sw.input_type='GEOMETRY'
 for w in (u,v):w.transform_space='ORIGINAL';w.inputs['As Instance'].default_value=False
 l.new(ip.outputs['Physical front 2 source'],u.inputs['Object']);l.new(ip.outputs['Physical front 4 source'],v.inputs['Object']);l.new(ip.outputs['Material rings have emerged'],sw.inputs['Switch']);l.new(u.outputs['Geometry'],sw.inputs['False']);l.new(v.outputs['Geometry'],sw.inputs['True']);l.new(sw.outputs['Output'],op.inputs['Geometry'])
 return t,(a.identifier,b.identifier,stage.identifier)
def gate(o,path,values):
 ac=o.animation_data.action;assert ac.fcurves.find(path,index=0)is None and o.path_resolve(path)is not None
 f=ac.fcurves.new(data_path=path,index=0,action_group='Separate living preleaf apex source gates');a=np.asarray(values,dtype='f4');f.keyframe_points.add(len(a));f.keyframe_points.foreach_set('co',a.reshape(-1))
 for z in f.keyframe_points:z.interpolation='CONSTANT'
 f.extrapolation='CONSTANT';f.update();assert np.array_equal(cols(f.keyframe_points,'co',2),a)
 return f
def main():
 argv=sys.argv[sys.argv.index('--')+1:];assert len(argv)>=5
 mode,sp,root0,stock0,out0=argv[:5];assert mode in ('pilot','author')and sp in P
 root,stock,out=map(Path,(root0,stock0,out0));p=P[sp];parent=Path(bpy.data.filepath);ap=parent.with_suffix('.author.json');a=read(ap)
 plan=root/'actual-tip-native-cohort-interstage-boundary-source-v2-attempt1'/(sp+'.json');arc=root.resolve().parent/p[6]
 assert tuple(sha(x)for x in (parent,ap,stock,plan,arc))==(p[0],p[1],p[2],p[3],p[7])
 r=read(plan);assert r['actual_candidate_sampled_local_interstage_source_pass']and r['actual_new_local_same_cohort_interstage_bad_count']==0 and r['actual_original_source_axis']==p[4]
 S=bpy.context.scene;assert a['sha256']==p[0]and S.camera.name==a['full_profile_camera']and len(S.objects)==p[5]and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and not bpy.data.libraries and not out.exists()and out.parent.is_dir()
 w=a['stable_axis_history'][p[4]];o=bpy.data.objects[w['native_object']];assert o.parent.name==a['stable_axis_history'][0]['native_object'] and not o.modifiers and len(o.data.materials)==1
 assert all(z['first']>=65 for z in a['leaf_anchor_witnesses']if z['axis']==p[4])
 z=np.load(arc);s='axis_%04d_'%p[4];dates=z[s+'dates'];keys=z[s+'rings'];oldshape=old_shape(o,dates,keys);oldact=action(o);names={x.name for x in S.objects};entry=float(S.frame_current)+float(S.frame_subframe);frame(S,entry);prior=identity(o)
 selected=[38.,45.,48.125,63.75,64.];worlds={}
 if mode=='pilot':
  assert len(argv)==5
  for t in selected:
   dg=frame(S,t);b,f,m,world=actual_mesh(o,dg)
   assert len(b)==143 and np.max(abs(b-interp(t,dates,keys).reshape(-1,3)))<4.e-7
   worlds[t]=(world,hd(b),f,m)
 else:
  assert len(argv)==7
  pr=Path(argv[5]);ps=argv[6];assert sha(pr)==ps
  zz=read(pr);assert zz['actual_native_original_parent_sha256']==p[0]and zz['exact_source_helper_plan_sha256']==p[3]and zz['actual_native_original_old_absolute_shape_key_and_owner_action_preserved']and zz['actual_native_no_save_no_render']and zz['exact_native_driver_source_sha256']==sha(Path(__file__))
  assert zz['actual_native_original_parent_author_sha256']==p[1]and zz['exact_previous_stock_sha256']==p[2]and zz['actual_original_selected_actor']==o.name and zz['actual_native_original_actor_identity_unchanged']and zz['actual_native_new_helpers_hidden_source_only']
  got=zz['actual_native_evaluated_selected_poses'];assert [x['actual_native_source_frame']for x in got]==selected and all(x['actual_source_original_actor_world_pose_exact_tolerance']and x['actual_geometry_local_position_error_m']<4.e-7 and x['actual_true_local_tip_modifier_enabled']==(38.25<=x['actual_native_source_frame']<64.)for x in got)and not out.with_suffix('.author.json').exists()
 frame(S,entry)
 c=bpy.data.collections.new(LABEL+' hidden exact helper geometry');S.collection.children.link(c)
 rows=r['actual_full_new_raw_native_helper_cohort_source_geometry_plans'];assert [x['candidate_topology_cohort_front']for x in rows]==[2,4]
 hs0,hs1=[new_helper(S,c,x,[o.data.materials[0]])for x in rows]
 group,ids=new_geometry_group();m=o.modifiers.new(LABEL,'NODES');m.node_group=group;m[ids[0]]=hs0;m[ids[1]]=hs1;m[ids[2]]=False
 paths=[m.path_from_id('show_render'),m.path_from_id('show_viewport'),m.path_from_id()+'["'+ids[2]+'"]']
 for q0,p0 in zip(([[1.,0.],[38.25,1.],[64.,0.]],[[1.,0.],[38.25,1.],[64.,0.]],[[1.,0.],[48.,1.]]),paths):gate(o,p0,q0)
 assert old_shape(o,dates,keys)==oldshape and action(o,paths)==oldact
 records=[]
 if mode=='pilot':
  for t in selected:
   dg=frame(S,t);v,f,ma,world=actual_mesh(o,dg);active=38.25<=t<64.;assert m.show_render==m.show_viewport==active and bool(m[ids[2]])==(t>=48.)
   if not active:
    expect=interp(t,dates,keys).reshape(-1,3);assert hd(v)==worlds[t][1]and f==worlds[t][2]and ma==worlds[t][3]
   else:
    a0=rows[0 if t<48. else 1];expect=interp(t,np.asarray(a0['source_native_helper_absolute_key_source_frames']),np.asarray(a0['source_native_helper_point_values'],dtype='f4'));assert f==[tuple(x)for x in a0['source_native_helper_mesh_face_list']] and ma==worlds[t][3]
   assert len(v)==len(expect);er=float(np.max(abs(v-expect)));assert er<4.e-7 and np.max(abs(world-worlds[t][0]))<2.e-7
   records.append(dict(actual_native_source_frame=t,actual_true_local_tip_modifier_enabled=active,actual_native_geometry_point_count=len(v),actual_geometry_local_position_error_m=er,actual_source_original_actor_world_pose_exact_tolerance=True,actual_native_local_position_sha256=hd(v)))
 frame(S,entry);assert all(x.hide_render and x.hide_get()and not x.hide_viewport and x.parent is None and np.array_equal(np.asarray(x.matrix_basis),np.eye(4))for x in (hs0,hs1));assert action(o,paths)==oldact and old_shape(o,dates,keys)==oldshape and identity(o,LABEL)==prior and set(x.name for x in S.objects)-names=={hs0.name,hs1.name}
 v=dict(scope='One original early youth axis actual connected cap topology source. Two exact small editable helper meshes/absolute source-quarter keys, original actor/data/old stem key/action and all other source tree objects retained. Local geometry pilot required; actual native whole surrounding visible geometry and visual isolation still unverified.',species_slug=sp,actual_native_original_parent_sha256=p[0],actual_native_original_parent_author_sha256=p[1],exact_previous_stock_sha256=p[2],exact_source_helper_plan_sha256=p[3],exact_native_driver_source_sha256=sha(Path(__file__)),actual_original_selected_actor=o.name,actual_native_original_old_absolute_shape_key_and_owner_action_preserved=True,actual_native_original_actor_identity_unchanged=True,actual_native_new_helpers_hidden_source_only=True,actual_native_evaluated_selected_poses=records)
 assert sha(parent)==p[0]and sha(ap)==p[1]
 if mode=='pilot':
  v['actual_native_no_save_no_render']=True;write(out,v)
 else:
  v['exact_actual_old_stock_pilot_receipt_sha256']=argv[6];a['separate_native_preleaf_advancing_tip_source']=v;a['master']=out.name
  bpy.data.texts.new(LABEL+' actual source proof').write(json.dumps(v,ensure_ascii=False,indent=2));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);a['sha256']=sha(out);a['nbytes']=out.stat().st_size;write(out.with_suffix('.author.json'),a)
if __name__=='__main__':main()
