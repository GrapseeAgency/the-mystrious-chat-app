"""One actual Persian Silk V4.2 anatomy study, fresh author-only derivative.

NOT a production replacement. This source must wait for actual current
baseline macro/camera clearance, separate root-reviewed native slot, and
fresh independent readback. Only the data pointer of head 1286 changes.
No scene-wide bloom rework, no animation edits, no renderer, no source
overwrites. This is mature anatomy at the existing original scale dates;
it does not add a new opening/bud simulation. No native launch by worker.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
I='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
K='d35140e7bb8f8809bb123d82c236848f4c4923ca4cfb5f67be924002d5bb92e1'
PURE='5cc9e93200cc7943d4ddbea5f1e5d254b386f4935ecb6a3a03cbe145ae9bf043'
stock=dict(keys='7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2',young='e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715',emergence='49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627',season='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')
NAME='Silk V3 • true attached silk head 1286'
DONOR='Actual flowering anatomy variant 2'
NEW='V4.2 local true compact fused floret study • head 1286'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(x):return hashlib.sha256(x).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def read(p):return json.loads(Path(p).read_text())
def ptr(x):return x.as_pointer()if x else None
def cols(c,p,w,t='f4'):
 a=np.empty(len(c)*w,dtype=t);c.foreach_get(p,a);return a.reshape(-1,w)
def native_mesh(m):
 v=cols(m.vertices,'co',3);e=cols(m.edges,'vertices',2,'i4')
 loop=cols(m.loops,'vertex_index',1,'i4').reshape(-1)
 mat=cols(m.polygons,'material_index',1,'i4').reshape(-1)
 start=cols(m.polygons,'loop_start',1,'i4').reshape(-1)
 count=cols(m.polygons,'loop_total',1,'i4').reshape(-1)
 offsets=np.r_[start,np.array([len(loop)],dtype='i4')].astype('i4')
 sm=cols(m.polygons,'use_smooth',1,'?').reshape(-1)
 assert offsets[0]==0 and np.array_equal(np.diff(offsets),count)
 d=dict(position_sha256=h(v.tobytes()),edge_vertices_sha256=h(e.tobytes()),face_material_sha256=h(mat.tobytes()),corner_vertices_sha256=h(loop.tobytes()),face_offsets_sha256=h(offsets.tobytes()),smooth_face_sha256=h(sm.tobytes()),materials=[(x.name,ptr(x))for x in m.materials],shape_keys=ptr(m.shape_keys),attribute_layout=sorted((x.name,x.domain,x.data_type,len(x.data))for x in m.attributes))
 return v,mat,loop,offsets,sm,d
def action_digest(z):
 if not z:return None
 acc=hashlib.sha256()
 for f in sorted(z.fcurves,key=lambda x:(x.data_path,x.array_index)):
  acc.update(canon((f.data_path,f.array_index,bool(f.mute),f.extrapolation,tuple(k.interpolation for k in f.keyframe_points),tuple(k.handle_left_type for k in f.keyframe_points),tuple(k.handle_right_type for k in f.keyframe_points))))
  for k in ('co','handle_left','handle_right'):acc.update(cols(f.keyframe_points,k,2).tobytes())
  acc.update(canon(tuple((m.type,bool(m.mute),bool(m.use_restricted_range))for m in f.modifiers)))
 return acc.hexdigest()
def anim_ptr(o):
 q=o.animation_data
 return (ptr(q.action),tuple((f.data_path,f.array_index,f.driver.type,f.driver.expression)for f in q.drivers),len(q.nla_tracks))if q else None
def inventory(S):
 return {o.name:(ptr(o.data),ptr(o.parent),o.parent_type,tuple(tuple(a)for a in o.matrix_parent_inverse),anim_ptr(o),tuple(ptr(m)for m in o.modifiers),tuple(ptr(c)for c in o.constraints),tuple(c.name for c in o.users_collection),tuple((m.link,ptr(m.material))for m in o.material_slots))for o in S.objects}
def curve(o,k,i):
 q=o.animation_data;assert q and q.action and not q.drivers
 f=q.action.fcurves.find(k,index=i);assert f and not f.mute
 return f
def gate_scale(o):
 frames=range(1,841)
 def ev(k,i):return np.asarray([curve0.evaluate(float(f))for f in frames],dtype='f8')
 s=[]
 for i in range(3):
  curve0=curve(o,'scale',i);s.append(ev('scale',i))
 curve0=curve(o,'hide_viewport',0);hv=ev('hide_viewport',0)
 curve0=curve(o,'hide_render',0);hr=ev('hide_render',0)
 assert np.array_equal(hv>=.5,hr>=.5)
 return np.column_stack(s),hr<.5
def key_dates(a,lo,hi):
 e=a[lo-1:hi];m=float(e.max());assert m>.5
 i=int(np.argmax(e));j=np.flatnonzero(e>=m*.15)
 return m,[lo+int(np.flatnonzero(e[:i+1]>=m*t)[0])for t in (.15,.35,.65,.9)]+[lo+i,lo+int(j[-1])]
argv=sys.argv[sys.argv.index('--')+1:];assert len(argv)==3
out,kf,pf=map(Path,argv)
assert sha(kf)==K and sha(pf)==PURE
pure=read(pf);NS={};exec(compile(kf.read_bytes(),kf.name,'exec'),NS)
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()and not out.with_suffix('.author.json').exists()
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I and not D.libraries
au=read(AP);assert au['sha256']==M and au['species']=='Albizia julibrissin Durazz.'
assert pure['source_master_sha256']==M and pure['source_author_sha256']==A and pure['source_identity_sha256']==I and pure['source_kernel_sha256']==K and pure['source_stock_receipts']==stock
for phase,d in stock.items():
 p=P.parent/('independent-stock-v42-'+phase+'-attempt1')/('native-v42-'+phase+'-reopen.json')
 assert sha(p)==d;q=read(p);assert q['phase']==phase and q['native_master_sha256']==M and q['native_author_sha256']==A and q['neutral_identity_sha256']==I
 assert q['native_wood_axes']==576 and q['actual_native_organ_parents']==4607 and q['source_object_count']==5203
assert pure['actual_source_actor']==NAME and pure['actual_source_donor_mesh']==DONOR and len(S.objects)==5203
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
W=au['stable_axis_history'];w=next(x for x in au['flower_anchor_witnesses']if x['name']==NAME)
assert len(W)==576 and w['axis']==pure['actual_source_axis']==574 and w['station']==pure['actual_source_station']==.91
o=D.objects[NAME];owner=D.objects[W[574]['native_object']];assert owner.name==pure['actual_source_original_owner_object']
m=o.data;assert m.name==DONOR and o.parent==owner and o.parent_type=='OBJECT'and not o.constraints and not o.modifiers and not m.shape_keys
assert all(x.link=='DATA'for x in o.material_slots)and [q.name for q in m.materials]==pure['actual_source_donor_materials_in_order']
assert D.meshes.get(NEW)is None
# Candidate kernel sees exact actual loaded native Blender geometry, not
# a fabricated polygon list or substituted old master.
v,mat,loop,po,smooth,d=native_mesh(m)
for a,b in [('position_sha256','source_position_sha256'),('face_material_sha256','source_native_face_material_sha256'),('corner_vertices_sha256','source_native_corner_vertices_sha256'),('face_offsets_sha256','source_native_face_offsets_sha256'),('smooth_face_sha256','actual_source_smooth_face_sha256')]:
 assert d[a]==pure[b],a
assert len(v)==7068 and len(mat)==6293 and smooth[:14].tolist()==pure['source_peduncle_smooth_flags_original_first14']
V,F,MA,SM,R=NS['plan'](v,mat,loop,po,smooth)
# Exact float32 and topology digests from the independent actual SDNA replay.
for k in ('candidate_position_sha256','candidate_corner_vertices_sha256','candidate_face_material_sha256','candidate_face_offsets_sha256','candidate_smooth_face_sha256','candidate_vertices','candidate_faces','candidate_loops','original_stamen_paths','candidate_stamens','original_florets'):
 assert R[k]==pure[k],k
assert len(R['florets'])==15 and R['original_first_18_stalk_vertices_and_14_faces_exact'] and R['actual_one_fused_connected_organ_per_floret']
assert R['all_named_tissue_components_closed_oriented_connected_vertex_links'] and not R['actual_local_calyx_surface_contact']['actual_candidate_calyx_surface_contact_pairs']
assert R['actual_receptacle_lower_ring_max_outward_exact_terminal_stalk_face_distance_m']<=-.010e-3
assert R['all_fourteen_actual_peripheral_pedicels_and_sessile_central_calyx_basal_rings_receptacle_seated']
# No substitutions of old actors/actions. Snapshot actual action values
# and other references, camera pose/optics and the real native flow dates.
entry=S.frame_current
pre=inventory(S)
active_actions={ptr(x):x for x in D.actions if x.users>0}
ad={k:action_digest(x)for k,x in active_actions.items()}
cd={x.name:(ptr(x.data),anim_ptr(x),anim_ptr(x.data),x.data.type,float(x.data.lens),float(x.data.ortho_scale),float(x.data.shift_x),float(x.data.shift_y))for x in S.objects if x.type=='CAMERA'}
source_donors={x.name:ptr(x.data)for x in S.objects if x.name in {r['name']for r in au['flower_anchor_witnesses']}}
# A direct native curve check over the entire time domain; FCurve
# float evaluations can differ from pure linear interpolation by rounding,
# but the immutable source action digest must remain exactly unchanged.
sg,g=gate_scale(o);pg,pvis=gate_scale(owner)
assert np.allclose(pg[:,0],pg[:,1],atol=1.e-8,rtol=0)and np.allclose(pg[:,0],pg[:,2],atol=1.e-8,rtol=0)
obs=np.where((g&pvis)[:,None],sg*pg,0.)
p1,f1=key_dates(obs.max(axis=1),470,612);p2,f2=key_dates(obs.max(axis=1),787,840)
assert f1==pure['actual_source_first_threshold_dates'] and f2==pure['actual_source_return_threshold_dates']
assert abs(p1-pure['actual_source_first_peak_scale'])<2.e-6 and abs(p2-pure['actual_source_return_peak_scale'])<2.e-6 and np.max(obs[612:766])==0.
for f,xyz,gg,pp in pure['actual_source_effective_world_scale_components_at_sampled_dates']:
 assert np.allclose(obs[f-1],xyz,atol=2.e-6,rtol=0)and bool(g[f-1])==gg and bool(pvis[f-1])==pp
def pose():
 q={}
 for f in (498,510,534,840):
  S.frame_set(f);bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get();a=o.evaluated_get(dg);b=owner.evaluated_get(dg)
  wm=np.asarray(a.matrix_world,dtype='f8');pm=np.asarray(b.matrix_world,dtype='f8')
  actual=np.asarray(a.matrix_world.to_scale(),dtype='f8')
  assert np.max(np.abs(actual-obs[f-1]))<5.e-6
  q[str(f)]=dict(head_world_matrix=wm.tolist(),owner_world_matrix=pm.tolist(),seated_origin_m=list(a.matrix_world.translation),head_owner_scale_components=actual.tolist(),head_render_hidden=bool(a.hide_render),owner_render_hidden=bool(b.hide_render))
 return q
pose0=pose();S.frame_set(entry);bpy.context.view_layer.update()
# Sole scene-affecting edit: a new local datablock attached to the
# existing head. Original shared donor and all other actors stay intact.
new=D.meshes.new(NEW);new.from_pydata(V.tolist(),[],F)
new.update(calc_edges=True)
for x in m.materials:new.materials.append(x)
new.polygons.foreach_set('material_index',MA);new.polygons.foreach_set('use_smooth',SM)
new.update(calc_edges=True)
assert not new.validate(verbose=False,clean_customdata=False)
nv,nm,nl,np0,ns,dd=native_mesh(new)
assert np.array_equal(nv,V)and np.array_equal(nm,MA)and np.array_equal(ns,SM)
for a,b in [('position_sha256','candidate_position_sha256'),('face_material_sha256','candidate_face_material_sha256'),('corner_vertices_sha256','candidate_corner_vertices_sha256'),('face_offsets_sha256','candidate_face_offsets_sha256'),('smooth_face_sha256','candidate_smooth_face_sha256')]:
 assert dd[a]==pure[b],a
assert np.array_equal(nv[:18],v[:18])and np.array_equal(nm[:14],mat[:14])and np.array_equal(ns[:14],smooth[:14])and np.array_equal(nl[:po[14]],loop[:po[14]])and np.array_equal(np0[:15],po[:15])
assert dd['materials']==d['materials'] and not new.shape_keys
o.data=new
pose1=pose();assert pose0==pose1
S.frame_set(entry);bpy.context.view_layer.update()
# Preserve exact same inventory and all stored original source action
# values. A different native object identity or source clock is a fail.
after=inventory(S);assert set(after)==set(pre)
for k in pre:
 row=pre[k]
 assert after[k]==((ptr(new),)+row[1:]if k==NAME else row),k
assert {k:action_digest(x)for k,x in active_actions.items()}==ad
assert {ptr(x)for x in D.actions if x.users>0}==set(active_actions)
assert {x.name:(ptr(x.data),anim_ptr(x),anim_ptr(x.data),x.data.type,float(x.data.lens),float(x.data.ortho_scale),float(x.data.shift_x),float(x.data.shift_y))for x in S.objects if x.type=='CAMERA'}==cd
assert native_mesh(m)[-1]==d and D.meshes[DONOR]==m and o.parent==owner and o.data==new
assert len(source_donors)==1290
assert all(ptr(D.objects[k].data)==(ptr(new)if k==NAME else old)for k,old in source_donors.items())
assert sum(1 for old in source_donors.values()if old==ptr(m))==218
sg1,g1=gate_scale(o);pg1,pvis1=gate_scale(owner)
assert np.array_equal(sg1,sg)and np.array_equal(g1,g)and np.array_equal(pg1,pg)and np.array_equal(pvis1,pvis)
assert len(S.objects)==5203 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.frame_current==entry
assert sha(P)==M and sha(AP)==A and sha(IP)==I
r=dict(scope='Separate mature local native anatomy study for existing head 1286 only. No production replacement, new developmental animation, anthers/pollen, species-accession scan, whole-head/crown collision or optical claim. Existing clock and all previous native source retained. Independent stock readback and actual matched macro needed.',source_master_sha256=M,source_author_sha256=A,source_identity_sha256=I,source_stock_receipts=stock,source_kernel_sha256=K,source_exact_pure_proof_sha256=PURE,actual_bound_actor=NAME,actual_bound_axis=574,actual_bound_station=.91,actual_original_donor=DONOR,actual_new_local_mesh=NEW,actual_source_actors=5203,actual_unmodified_other_actors=5202,actual_source_bloom_actors=1290,actual_original_donor_other_bloom_users=217,actual_all_source_actor_inventory_parent_data_action_pointers_exact_except_one_mesh=True,actual_all_source_active_action_digests_exact=True,actual_target_and_owner_full_840_native_scale_gate_values_exact=True,actual_original_camera_actions_and_optics_exact=True,actual_native_same_world_poses_before_after=pose1,actual_original_peduncle_mesh_vertices_faces_smooth_and_materials_exact=True,actual_target_geometry_digest={k:dd[k]for k in ('position_sha256','edge_vertices_sha256','face_material_sha256','corner_vertices_sha256','face_offsets_sha256','smooth_face_sha256')},actual_local_geometry_kernel_full_proof_sha256=h(canon(R)),actual_geometry_candidate_vertices=len(nv),actual_geometry_candidate_faces=len(nm),actual_original_florets=15,actual_original_filament_paths=318,actual_candidate_stamens=425,actual_candidate_compact_receptacle_diameter_m=R['candidate_compact_receptacle_diameter_m'],actual_local_calyx_triangle_contact=R['actual_local_calyx_surface_contact'])
au['local_true_compact_floret_anatomy_study']=r;au['master']=out.name;au['status']+=' Separate one-head local anatomy study'
D.texts.new('Separate local bloom anatomy study • head 1286').write(json.dumps(r,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
au['sha256']=sha(out);au['nbytes']=out.stat().st_size
with out.with_suffix('.author.json').open('x')as fo:fo.write(json.dumps(au,ensure_ascii=False,indent=2)+'\n')
print('ACTUAL NATIVE ONE-HEAD LOCAL ANATOMY STUDY AUTHOR',au['sha256'],au['nbytes'],flush=True)
