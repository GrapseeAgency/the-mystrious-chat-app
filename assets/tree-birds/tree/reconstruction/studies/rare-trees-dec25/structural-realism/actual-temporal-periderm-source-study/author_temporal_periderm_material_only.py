"""Future one-species additive native material study, using the actual
source-age and independent physical local normal budget receipts. No native
run here. Every native physical vertex/key, transform/owner, material-clock
channel, original ground/camera/organ geometry stays unchanged. Do not
run before root grants reviewed native slot. The fixed-source plan cannot
be silently applied after future root/branch geometry modifications.
"""
from pathlib import Path
import bpy,json,hashlib,sys,collections
import numpy as np
PINS={
 'jac':dict(oldM='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',oldA='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',stock='1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60',plan='025d585e7857682752028ca0a730b8b802e84786ab8eb002454e8aa31f83b908',axes=802,keys=31427,actors=9915),
 'silk':dict(oldM='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',oldA='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',stock='a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4',plan='7d252fc1b27784178a864e5c25340056551421e6f1d215bc6deaad15a92a5e8d',axes=576,keys=22731,actors=5203)}
INDEPENDENT={'jac': '2caf9be1c1d0b9b5c0d4bca9e36a279ab7a1b6fbdfa53c218b846e380c430986', 'silk': 'f6ececbcf4dd3e27de1ae99103574159d9cc5293d16fc33b57d0ce1421857685'}
SHADER='b276a4a5c8584e291d64df346c0b033d5cff14b3bf181aed669b9e8711092882'
PROPS=('Living_periderm_age','Living_periderm_body_response')
PATHS=tuple('["'+x+'"]'for x in PROPS)
ATTRS=('Living periderm fixed mature XYZ','Living periderm fixed curved station','Living periderm exact local normal budget')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def native_actions(data,exclude=()):
 ad=data.animation_data
 if not ad:return None
 ac=ad.action
 assert not ad.drivers or not any(f.data_path in PATHS for f in ad.drivers)
 out=[]
 if ac:
  for f in ac.fcurves:
   if f.data_path in exclude:continue
   ks=f.keyframe_points
   h=(hd(cols(ks,'co',2)),hd(cols(ks,'handle_left',2)),hd(cols(ks,'handle_right',2)))
   modes=[(k.interpolation,k.handle_left_type,k.handle_right_type,k.easing,k.amplitude,k.back,k.period)for k in ks]
   out.append([f.data_path,f.array_index,h,modes,f.extrapolation,bool(f.mute),len(f.modifiers)])
 return hs([None if ac is None else ac.name,sorted(out),len(ad.drivers),len(ad.nla_tracks)])
def owner_rna(o,exclude=()):
 ac=o.animation_data.action;rows=[]
 for f in ac.fcurves:
  if f.data_path in exclude:continue
  ks=f.keyframe_points;assert len(ks)>0
  vals={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
  ipo=np.array([vals[x.interpolation]for x in ks],dtype='u1')
  rows.append([f.data_path,f.array_index,len(ks),hd(cols(ks,'co',2)),hd(ipo)])
 return hs(sorted(rows))
def skin(m,with_mats=True):
 h=hashlib.sha256()
 h.update(hs([len(m.vertices),len(m.edges),len(m.loops),len(m.polygons)]).encode())
 for cc,k,n,dt in [(m.vertices,'co',3,'f4'),(m.edges,'vertices',2,'i4'),(m.loops,'vertex_index',1,'i4'),(m.polygons,'loop_start',1,'i4'),(m.polygons,'loop_total',1,'i4'),(m.polygons,'material_index',1,'i4'),(m.polygons,'use_smooth',1,'?')]:
  h.update(cols(cc,k,n,dt).tobytes())
 if with_mats:h.update(hs([x.name if x else None for x in m.materials]).encode())
 if m.shape_keys:
  q=m.shape_keys;h.update(hs([q.use_relative,native_actions(q)]).encode())
  for b in q.key_blocks:
   h.update(hs([b.name,b.frame,b.interpolation]).encode());h.update(cols(b.data,'co',3).tobytes())
 return h.hexdigest()
def actor(o,wood=False):
 # No pointer or host-specific metadata in the durable witness.
 def name(x):return x.name if x else None
 row=dict(type=o.type,data=name(o.data),parent=name(o.parent),parent_type=o.parent_type,matrix_parent_inverse=tuple(tuple(r)for r in o.matrix_parent_inverse),location=tuple(o.location),rotmode=o.rotation_mode,rotation_euler=tuple(o.rotation_euler),rotation_quaternion=tuple(o.rotation_quaternion),scale=tuple(o.scale),color=tuple(o.color),hide_render=bool(o.hide_render),hide_viewport=bool(o.hide_viewport),action=native_actions(o,PATHS if wood else ()),modifiers=[(m.name,m.type)for m in o.modifiers],constraints=[(c.name,c.type)for c in o.constraints],collections=sorted(c.name for c in o.users_collection))
 if not wood:row['material_slots']=[(m.link,name(m.material))for m in o.material_slots]
 return hs(row)
def graph(m):
 if not m.use_nodes:return hs([m.name,tuple(m.diffuse_color)])
 N=m.node_tree.nodes;L=m.node_tree.links;out=[]
 for n in N:
  vals=[]
  for s in n.inputs:
   if not hasattr(s,'default_value'):continue
   v=s.default_value
   try:v=tuple(v)
   except TypeError:pass
   if isinstance(v,(int,float,str,bool,tuple)):vals.append((s.identifier,v))
  extra={k:getattr(n,k)for k in ('operation','blend_type','distribution','noise_dimensions','voronoi_dimensions','feature','distance','clamp','attribute_name','attribute_type')if hasattr(n,k)}
  if hasattr(n,'color_ramp'):extra['ramp']=[n.color_ramp.interpolation,[(e.position,tuple(e.color))for e in n.color_ramp.elements]]
  out.append((n.name,n.bl_idname,vals,extra))
 return hs([sorted(out),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in L)])
def field_arrays(r,f):
 exact=f.astype('f8');cent=exact.mean(1);rad=np.sqrt(np.mean(np.sum((exact-cent[:,None,:])**2,axis=2),axis=1));arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))]
 theta=2*np.pi*np.arange(f.shape[1])/f.shape[1]
 axial=np.stack([rad[:,None]*np.cos(theta)[None,:],rad[:,None]*np.sin(theta)[None,:],np.broadcast_to(arc[:,None],f.shape[:2])],axis=2).astype('f4')
 w=np.asarray(r['candidate_static_local_per_ring_normal_budget_weight'],dtype='f4');loc=np.broadcast_to(w[:,None],f.shape[:2]).astype('f4').copy()
 assert hd(f)==r['candidate_rest_xyz_material_field_sha256']and hd(axial)==r['candidate_curved_station_field_sha256']and hd(loc)==r['candidate_static_local_normal_budget_sha256']
 return f.reshape(-1,3),axial.reshape(-1,3),loc.reshape(-1,1)
def read_native_geometry(o,r):
 m=o.data;assert o.type=='MESH'and o.parent is None and not o.modifiers and not o.constraints and m.users==1
 k=m.shape_keys;assert k and not k.use_relative
 n=len(r['candidate_static_local_per_ring_normal_budget_weight']);sid=len(m.vertices)//n;assert n*sid==len(m.vertices)
 f=[]
 for j,b in enumerate(k.key_blocks):
  assert j==0 or b.interpolation=='KEY_LINEAR'
  f.append(cols(b.data,'co',3).reshape(n,sid,3))
 v=np.stack(f);assert hd(v)==r['source_geometry_full_key_payload_sha256'] and np.array_equal(cols(m.vertices,'co',3),v[0].reshape(-1,3))
 kv=k.animation_data.action.fcurves.find('eval_time');assert kv and all(x.interpolation=='LINEAR'for x in kv.keyframe_points)
 xy=cols(kv.keyframe_points,'co',2);assert len(xy)==len(f)and np.max(abs(xy[:,1]-[b.frame for b in k.key_blocks]))<.0001
 d=xy[:,0].astype('i4');assert np.array_equal(d,xy[:,0])and hd(d)==r['source_geometry_dates_sha256']
 return v[-1],len(f)
def proof_snapshot(S,woods):
 ws=set(woods);actor_sig={o.name:actor(o,o.name in ws)for o in S.objects}
 meshes={o.data.name:o.data for o in S.objects if o.type=='MESH'and o.name not in ws}
 # Every actual shared leaf/flower/fruit mesh and ground/camera actor
 # remains exact, including existing relative keys and material indices.
 nonwood_mesh={n:skin(m)for n,m in meshes.items()}
 wood_mesh={n:skin(o.data,False)for n,o in woods.items()}
 cams={o.name:hs([actor(o),native_actions(o.data),o.data.type,o.data.lens,o.data.ortho_scale,o.data.clip_start,o.data.clip_end])for o in S.objects if o.type=='CAMERA'}
 return dict(all_actor_sha256=hs(actor_sig),all_nonwood_mesh_sha256=hs(nonwood_mesh),all_exact_wood_topology_and_shape_sha256=hs(wood_mesh),all_existing_cameras_sha256=hs(cams),original_scene_clock=[S.frame_start,S.frame_end,S.render.fps],actual_scene_camera=S.camera.name,actual_world=S.world.name)
def new_curve(o,p,ks):
 key='["'+p+'"]';ac=o.animation_data.action
 assert ac and ac.fcurves.find(key) is None and p not in o
 o[p]=float(ks[0][1]);fc=ac.fcurves.new(data_path=key,index=0,action_group='Separate living periderm optical age')
 xy=np.asarray(ks,dtype='f4');assert len(xy)>=2 and np.all(np.diff(xy[:,0])>0)and np.min(np.diff(xy[:,1]))>=0
 fc.keyframe_points.add(len(xy));fc.keyframe_points.foreach_set('co',xy.reshape(-1))
 for k in fc.keyframe_points:k.interpolation='LINEAR'
 fc.extrapolation='CONSTANT';fc.update();assert np.array_equal(cols(fc.keyframe_points,'co',2),xy)
 return hd(xy)
def check_new_curve(o,p,ks):
 key='["'+p+'"]';fc=o.animation_data.action.fcurves.find(key);assert fc and fc.array_index==0 and fc.extrapolation=='CONSTANT'and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
 xy=np.array(ks,dtype='f4');assert np.array_equal(cols(fc.keyframe_points,'co',2),xy)
 # Check fractional source time is continuous with old timing.
 for a,b in zip(xy[:-1],xy[1:]):
  f=float((a[0]+b[0])*.5);y=float((a[1]+b[1])*.5);assert abs(fc.evaluate(f)-y)<2.e-6
 return hd(xy)
def native_field_hashes(o,r,f,write):
 m=o.data;ar=field_arrays(r,f);ret=[]
 for n,typ,prop,a in zip(ATTRS,('FLOAT_VECTOR','FLOAT_VECTOR','FLOAT'),('vector','vector','value'),ar):
  if write:
   assert n not in m.attributes;q=m.attributes.new(n,typ,'POINT');q.data.foreach_set(prop,a.reshape(-1))
  else:q=m.attributes[n];assert q.data_type==typ and q.domain=='POINT'
  assert np.array_equal(cols(q.data,prop,a.shape[1]),a)
  ret.append(hd(a))
 return ret
def modules(shader):
 assert sha(shader)==SHADER;N={};exec(compile(shader.read_bytes(),shader.name,'exec'),N);assert tuple(N[x]for x in ('AGE','THICK'))==PROPS and tuple(N[x]for x in ('REST','AXIAL','LOCAL'))==ATTRS
 return N
def load_plan(slug,plan,ind):
 b=PINS[slug];assert sha(plan)==b['plan']and sha(ind)==INDEPENDENT[slug];q=read(plan);i=read(ind)
 assert q['source_master_sha256']==i['source_master_sha256']==b['oldM']and q['source_author_sha256']==i['source_author_sha256']==b['oldA']
 assert i['actual_v4_candidate_payload_sha256']==b['plan']and i['actual_all_true_source_integer_checks_pass']and i['actual_all_nominal_normal_budgets_within_eight_percent'] and i['actual_old_native_keys']==b['keys']and i['actual_old_native_axis_count']==b['axes'] and i['actual_maximum_candidate_nominal_normal_to_native_current_radius_ratio']<=.08
 assert q['actual_wood_axis_count']==b['axes']and q['actual_all_native_owner_actions_distinct']
 return b,q,i
def validate_materials(D,slug,kind,expected):
 nm=('Silk'if slug=='silk'else'Provisional Jac')+' • living periderm '+kind+' • source age v1';mat=D.materials[nm];N=mat.node_tree.nodes
 for label,name in [('Actual axis time since living emergence',PROPS[0]),('Actual source physical body radius response',PROPS[1])]:
  n=N[label];assert n.bl_idname=='ShaderNodeAttribute'and n.attribute_type=='OBJECT'and n.attribute_name==name
 for label,name in [('Shared native mature rest-space',ATTRS[0]),('Real curved material station',ATTRS[1]),('Exact every-date local ring relief ceiling',ATTRS[2])]:
  n=N[label];assert n.bl_idname=='ShaderNodeAttribute'and n.attribute_type=='GEOMETRY'and n.attribute_name==name
 assert len([n for n in N if n.bl_idname=='ShaderNodeBump'])==3 and abs(mat['native_optical_nominal_stack_distance_strength_m']-expected)<1.e-12
 o=N['Original opaque surface only'];assert o.inputs['Surface'].is_linked and not o.inputs['Displacement'].is_linked and not o.inputs['Volume'].is_linked
 return mat
def run_author():
 args=sys.argv[sys.argv.index('--')+1:];assert len(args)==7
 slug,plan0,ind0,indsha,stock0,shader0,out0=args;assert slug in PINS
 plan,ind,stock,shader,out=map(Path,(plan0,ind0,stock0,shader0,out0))
 b,q,i=load_plan(slug,plan,ind);assert sha(ind)==indsha and sha(stock)==b['stock']
 P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');assert sha(P)==b['M']and sha(AP)==b['A'] and out.parent.is_dir()and not out.exists()and not out.with_suffix('.author.json').exists()
 a=read(AP);assert a['sha256']==b['M'];s=read(stock)
 if slug=='jac':
  assert s['native_master_sha256']==b['M']and s['native_author_sha256']==b['A']and s['actual_native_wood_absolute_payload_count']==b['keys']
 else:
  assert s['master_sha256']==b['M'] and s['actual_reopened_wood_key_payloads_exact_byte_equal']==b['keys']
 D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert len(S.objects)==b['actors']and not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
 assert S.camera.name==a['full_profile_camera'];W=a['stable_axis_history'];assert len(W)==b['axes'];rows=q['candidate_source_fcurve_rows'];woods={w['native_object']:D.objects[w['native_object']]for w in W};assert len({o.animation_data.action.as_pointer()for o in woods.values()})==len(woods)
 orig=proof_snapshot(S,woods);oldm={r['source_native_material']:D.materials[r['source_native_material']]for r in rows};gm={n:graph(m)for n,m in oldm.items()}
 # First establish every native input and physical geometry, exact old
 # owner source channels and local stationary material field prior to
 # assigning any material.
 nk=0;payload={}
 for r,w in zip(rows,W):
  o=woods[w['native_object']];assert r['axis']==w['id']and r['native_actor']==o.name and len(o.material_slots)==1 and o.material_slots[0].link=='DATA' and o.data.materials[0].name==r['source_native_material']
  assert owner_rna(o)==r['source_native_owner_channel_fingerprint_sha256'] and all(n not in o for n in PROPS)and all(n not in o.data.attributes for n in ATTRS)
  ff,n=read_native_geometry(o,r);nk+=n;field_arrays(r,ff);payload[o.name]=ff
 assert nk==b['keys']
 N=modules(shader);mats={kind:N['build'](D,slug,kind)for kind in ('root','body','twig')};newrows=[]
 for r in rows:
  o=woods[r['native_actor']];kind=r['kind']if r['kind'] in ('root','twig')else'body';f=payload[o.name]
  v=native_field_hashes(o,r,f,True);c1=new_curve(o,PROPS[0],r['candidate_living_tissue_age_keys']);c2=new_curve(o,PROPS[1],r['candidate_body_physical_radius_response_keys'])
  o.data.materials[0]=mats[kind];o.data.update();assert owner_rna(o,PATHS)==r['source_native_owner_channel_fingerprint_sha256']
  newrows.append([r['axis'],o.name,kind,v,c1,c2])
 for m in oldm.values():m.use_fake_user=True
 assert {n:graph(m)for n,m in oldm.items()}==gm
 assert all(validate_materials(D,slug,k,q['candidate_nominal_stack_total_budget_m'])==v for k,v in mats.items())
 # Actual native property animation and unchanged old actor geometry
 # at complete age snapshots; no source geometry/season change.
 evalrows=[]
 for f in q['source_dates']:
  S.frame_set(f);bpy.context.view_layer.update();row=[]
  for r in rows:
   o=woods[r['native_actor']];vals=[]
   for p,ks in zip(PROPS,[r['candidate_living_tissue_age_keys'],r['candidate_body_physical_radius_response_keys']]):
    k=np.asarray(ks,dtype='f4');want=float(np.interp(f,k[:,0],k[:,1]));v=float(o[p]);assert abs(v-want)<2.e-6;vals.append(v)
   row.append(vals)
  evalrows.append([f,hs(row)])
 S.frame_set(entry);bpy.context.view_layer.update()
 assert proof_snapshot(S,woods)==orig
 assert sha(P)==b['M']and sha(AP)==b['A']and sha(plan)==b['plan']and sha(stock)==b['stock']and sha(ind)==indsha
 report=dict(scope='Separate exact-input native material-only living periderm study. Original geometry, old owner/organ actions, cameras and opaque Jac ground retained, no new visible actor, no render or physical validation claim. Native new custom optical time channels and static exact local shape-derived reference fields only. Stock independent reopen and matched actual contrasts required.',source_master_sha256=b['M'],source_author_sha256=b['A'],exact_earlier_native_input_sha256=b['oldM'],exact_native_stock_sha256=b['stock'],exact_native_source_plan_sha256=b['plan'],exact_independent_pure_source_bound_sha256=indsha,exact_native_shader_source_sha256=SHADER,actual_original_wood_keys_exact=nk,actual_original_actor_geometry_camera_and_owner_signature=orig,actual_old_material_graphs_sha256=gm,actual_original_unused_bark_material_graphs_retained_fake_user=True,actual_new_actor_material_field_and_curve_rows_sha256=hs(newrows),actual_new_material_graphs_sha256={k:graph(v)for k,v in mats.items()},actual_native_optical_age_at_real_source_dates_sha256=hs(evalrows),actual_original_scene_objects=len(S.objects),actual_no_source_geometry_or_old_action_change=True,actual_original_existing_root_and_organ_seating_unchanged=True,actual_native_source_saved_no_render=True)
 assert 'separate_temporal_periderm_material_study'not in a;a['separate_temporal_periderm_material_study']=report;a['status']+=' Separate actual-source temporal living periderm material study';a['master']=out.name
 D.texts.new('Separate living periderm material study proof').write(json.dumps(report,ensure_ascii=False,indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 a['sha256']=sha(out);a['nbytes']=out.stat().st_size
 with out.with_suffix('.author.json').open('x',encoding='utf-8')as f:f.write(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
 print('EXACT SEPARATE LIVING PERIDERM MATERIAL-ONLY STUDY',slug,a['sha256'],a['nbytes'],flush=True)
if __name__=='__main__':run_author()
