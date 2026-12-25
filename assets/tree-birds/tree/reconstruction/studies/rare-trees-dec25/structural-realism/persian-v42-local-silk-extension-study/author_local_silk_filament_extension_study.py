"""Additive exact local Albizia V4.2 silk anthesis study.
Six already-seated heads, one actual existing morphology each. Stalk/calyx and
every filament's first ring remain exact. Native head parent/transform, scale,
visibility, leaf/fruit/wood, original donors, timeline and cameras untouched.
This is not a botanical bud/anther model or whole-canopy acceptance."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
stock=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
C='39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389'
KERN='bb8387404ad74bd488ea8f307021ee209803df10c3e7e57210e91ca6b65c2027'
PURE='ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def h(a):return hashlib.sha256(a).hexdigest()
def j(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def cols(c,p,w,t='f4'):
 a=np.empty(len(c)*w,dtype=t);c.foreach_get(p,a);return a.reshape(-1,w)
def action(o):
 q=o.animation_data
 if not q:return None
 z=q.action
 if not z:return (None,[(x.data_path,x.array_index,x.driver.type,x.driver.expression)for x in q.drivers])
 d=hashlib.sha256()
 for f in sorted(z.fcurves,key=lambda x:(x.data_path,x.array_index)):
  d.update(j((f.data_path,f.array_index,bool(f.mute),tuple(k.interpolation for k in f.keyframe_points))))
  for path in ('co','handle_left','handle_right'):d.update(cols(f.keyframe_points,path,2).tobytes())
 return (z.name,d.hexdigest(),[(x.data_path,x.array_index,x.driver.type,x.driver.expression)for x in q.drivers])
def mesh(m):
 v=cols(m.vertices,'co',3);e=cols(m.edges,'vertices',2,'i4');l=cols(m.loops,'vertex_index',1,'i4').reshape(-1)
 mat=cols(m.polygons,'material_index',1,'i4').reshape(-1)
 start=cols(m.polygons,'loop_start',1,'i4').reshape(-1);total=cols(m.polygons,'loop_total',1,'i4').reshape(-1)
 po=np.r_[start,np.array([len(l)],dtype='i4')].astype('i4')
 assert np.array_equal(np.diff(po),total) and po[0]==0
 sign=dict(native_position_sha256=h(v.tobytes()),native_edge_vertices_sha256=h(e.tobytes()),native_face_material_sha256=h(mat.tobytes()),native_corner_vertices_sha256=h(l.tobytes()),native_face_offsets_sha256=h(po.tobytes()))
 extra=dict(material_names=[x.name for x in m.materials],smooth_face_sha256=h(cols(m.polygons,'use_smooth',1,'?').tobytes()),attribute_layout=sorted((a.name,a.domain,a.data_type,len(a.data))for a in m.attributes))
 return v,mat,l,po,sign,extra
def curve(o,path,index):
 a=o.animation_data;assert a and a.action and not a.drivers
 f=a.action.fcurves.find(path,index=index);assert f and not f.mute
 return f
def actual_scale(o):
 frames=np.arange(1,841,dtype='f8')
 def eval(f):return np.asarray([f.evaluate(float(x))for x in frames],dtype='f8')
 c=np.column_stack([eval(curve(o,'scale',i))for i in range(3)])
 hv=eval(curve(o,'hide_viewport',0));hr=eval(curve(o,'hide_render',0))
 assert np.array_equal(hv>=.5,hr>=.5)and np.min(c)>=0.
 return c,hr<.5
def growth(a,start,end):
 q=a[start-1:end];p=float(q.max());assert p>.25
 ix=int(np.argmax(q));inds=np.flatnonzero(q>=.15*p)
 def edge(c):return start+int(np.flatnonzero(q[:ix+1]>=c*p)[0])
 return p,[edge(.15),edge(.35),edge(.65),edge(.90),start+ix,start+int(inds[-1])]
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
out,kfile,cfile,pfile=map(Path,args)
assert sha(kfile)==KERN and sha(cfile)==C and sha(pfile)==PURE
kernel={};exec(compile(kfile.read_text(),kfile.name,'exec'),kernel)
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()and not out.with_suffix('.author.json').exists()
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I and not D.libraries
au=read(AP);census=read(cfile);pure=read(pfile)
assert au['species']=='Albizia julibrissin Durazz.' and au['sha256']==M and len(S.objects)==5203
assert census['source_master_sha256']==M and census['source_author_sha256']==A and census['flowers']==1290
assert pure['source_master_sha256']==M and pure['census_sha256']==C and pure['native_source_kernel_sha256']==KERN
assert au['supported_juvenile_emergence_revision']['maximum_actual_adult_world_matrix_difference']==0.
for phase,d in stock.items():
 file=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert sha(file)==d;q=read(file);assert q['phase']==phase and q['native_master_sha256']==M and q['native_author_sha256']==A and q['neutral_identity_sha256']==I
 assert q['source_object_count']==5203 and q['native_wood_axes']==576 and q['actual_native_organ_parents']==4607
 if phase=='keys':assert q['actual_all_22731_reopened_stored_wood_key_payloads_byte_equal']
 else:assert len(q['actual_reopened_native_pose_checks'])==5
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
W=au['stable_axis_history'];B={x['name']:x for x in au['flower_anchor_witnesses']}
assert len(W)==576 and len(B)==1290
CAND={}
for q in census['potential_front_flower_macro_sources']:
 CAND.setdefault(q['variant'],q)
assert len(CAND)==6
pr={x['actor']:x for x in pure['actual_candidate_rows']}
assert set(pr)=={x['name']for x in CAND.values()}
byvariant={x['variant']:x for x in census['actual_donors']}
entry=S.frame_current
obs={o.name:(o.data.as_pointer()if o.data else None,o.parent.name if o.parent else None,action(o))for o in S.objects}
cams={o.name:(action(o),action(o.data))for o in S.objects if o.type=='CAMERA'}
old={};fresh={};audit=[]
for variant,w in CAND.items():
 name=w['name'];row=B[name];assert row['axis']==w['axis']and row['station']==w['station']
 o=D.objects[name];owner=D.objects[W[row['axis']]['native_object']];m=o.data
 assert o.parent==owner and o.parent_type=='OBJECT'and not o.modifiers and not o.constraints
 assert m.name==byvariant[variant]['native_mesh_name']and not m.shape_keys
 src,mat,loops,po,sign,extra=mesh(m)
 assert all(byvariant[variant][k]==v for k,v in sign.items())
 old[m.name]=(m,sign,extra)
 xyz,g=actual_scale(o);p,pg=actual_scale(owner);assert np.allclose(p[:,0],p[:,1],atol=1.e-7)and np.allclose(p[:,0],p[:,2],atol=1.e-7)
 eff=np.where(g&pg,xyz.max(axis=1)*p[:,0],0.)
 p1,f1=growth(eff,470,612);p2,f2=growth(eff,787,840)
 assert f1==w['first_growth_15_35_65_90_peak_last']and f2==w['return_growth_15_35_65_90_peak_last']
 assert abs(p1-w['first_peak_scale'])<2.e-6 and abs(p2-w['return_peak_scale'])<2.e-6
 assert np.max(eff[612:766])==0. # all genuine hidden source dates in restore interval
 targets,proof=kernel['plan'](src,variant,mat,loops,po)
 pre=pr[name];expected=pre['actual_donor_native_topology']
 assert pre['variant']==variant and proof['native_source_position_sha256']==expected['native_source_position_sha256']
 assert proof['total_changed_filament_vertices']==expected['total_changed_filament_vertices']and proof['native_total_filament_tubes']==expected['native_total_filament_tubes']
 assert proof['all_first_stamen_rings_exact']and proof['original_peduncle_and_calyx_vertices_exact']and proof['all_target_cohorts_disjoint']
 for proved,reference in zip(proof['group_rows'],expected['group_rows']):
  assert proved['native_compact_target_sha256']==reference['native_compact_target_sha256']
  assert proved['floret_indices']==reference['floret_indices']and proved['changed_vertices']==reference['changed_vertices']
 assert np.allclose(proof['minimum_relative_triangle_area_through_local_blend'],expected['minimum_relative_triangle_area_through_local_blend'],atol=1.e-8)
 dates,vals=kernel['timing'](f1,f2);assert h(vals.tobytes())==pre['actual_native_timing_target_sha256']
 new=m.copy();new.name='V4.2 separate silk extension head '+str(variant)
 assert not new.shape_keys and new.as_pointer()!=m.as_pointer()
 _,_,_,_,newsig,newextra=mesh(new);assert newsig==sign and newextra==extra
 o.data=new;k0=o.shape_key_add(name='Exact original fully expanded silk geometry',from_mix=False)
 assert np.array_equal(cols(k0.data,'co',3),src)
 K=new.shape_keys;assert K.use_relative
 for k in range(3):
  b=o.shape_key_add(name='Existing floret extension group '+str(k+1),from_mix=False);b.relative_key=k0
  b.data.foreach_set('co',targets[k].reshape(-1))
  assert np.array_equal(cols(b.data,'co',3),targets[k])
 K.animation_data_create();act=D.actions.new('Albizia exact current head opening study '+str(variant));K.animation_data.action=act
 for k in range(3):
  b=K.key_blocks[k+1];path=b.path_from_id('value')
  fc=act.fcurves.new(path,index=0);fc.keyframe_points.add(len(dates))
  pairs=np.column_stack((dates,vals[k])).astype('f4');fc.keyframe_points.foreach_set('co',pairs.reshape(-1))
  for x in fc.keyframe_points:x.interpolation='LINEAR'
  fc.update()
  assert np.array_equal(cols(fc.keyframe_points,'co',2),pairs)
  assert all(abs(fc.evaluate(float(f))-float(vals[k,f-1]))<1.e-6 for f in range(1,841))
  assert fc.evaluate(534.)==0. and fc.evaluate(840.)==0.
 assert o.parent==owner and action(o)==obs[name][2]and o.data==new
 assert np.array_equal(cols(K.key_blocks[0].data,'co',3),src)
 fresh[name]=new.as_pointer()
 audit.append(dict(actor=name,owner_axis=row['axis'],original_station=row['station'],original_native_donor=m.name,new_local_study_mesh=new.name,actual_native_first_threshold_dates=f1,actual_native_return_threshold_dates=f2,actual_native_original_peak_scale=p1,actual_native_original_return_peak_scale=p2,original_scale_gate_action_unchanged=True,actual_original_mature_basis_sha256=h(src.tobytes()),actual_native_extension_key_targets=proof,actual_key_schedule_sha256=h(vals.tobytes()),source_f534_and_f840_shape_all_mature_zero=True))
S.frame_set(entry);bpy.context.view_layer.update()
assert len(S.objects)==5203 and set(o.name for o in S.objects)==set(obs)
for o in S.objects:
 q=obs[o.name];assert (o.parent.name if o.parent else None)==q[1]and action(o)==q[2]
 assert (o.data.as_pointer()if o.data else None)==fresh.get(o.name,q[0])
for name,(m,sg,ex) in old.items():
 _,_,_,_,x,y=mesh(m);assert x==sg and y==ex and not m.shape_keys
assert {o.name:(action(o),action(o.data))for o in S.objects if o.type=='CAMERA'}==cams
assert sha(P)==M and sha(AP)==A and sha(IP)==I
r=dict(scope='Separate actual native six-head local Albizia filament extension study, not whole crown, native bloom camera, pollination or measured bud claim. All existing original donor mesh and mother scaffold preserved. Native clock and owner seats remain untouched. Independent reopening and actual matched optical review required.',source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_receipts=stock,source_census_sha256=C,source_kernel_sha256=KERN,source_pure_target_witness_sha256=PURE,actual_actors_retained=5203,actual_only_six_existing_heads_local_study=len(audit),unmodified_other_actors=5197,original_mesh_donors_all_retained=True,source_wood_leaf_fruit_and_other_bloom_data_untouched=True,all_original_actor_transform_visibility_actions_and_parent_bindings_exact=True,original_camera_actions_and_source_frames_exact=True,actual_study_rows=audit)
assert len(audit)==6
au['local_silk_floret_extension_study']=r;au['master']=out.name;au['status']+=' Separate six-head silk extension study'
D.texts.new('Separate exact native six-head extension study').write(json.dumps(r,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x')as f:f.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE LOCAL SILK FILAMENT EXTENSION STUDY',au['sha256'],au['nbytes'],flush=True)
