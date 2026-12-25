"""Separate native pioneer-leaflet folding maturation study, not a new species or bud.
Only eight actually existing axis-0 first compound leaves are eligible; the
ninth early metadata row belongs to a late supported axis and is not modified.
Persian uses its exact existing folded donor KeyBlock as illustrative early
unfolding geometry; Jac derives a small rigid leaflet-fan fold around actual
native pinna axes, verifying inherited topology before any local mesh copy.
No new organs, root edits, flower timing edits, source transform/gate edits,
or claim of true species bud morphology. Current originals preserved.
"""
from pathlib import Path
import bpy,hashlib,json,sys,math
import numpy as np
PIN={
 'persian-silk-tree':dict(master='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',author='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',identity='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4',species='Albizia julibrissin Durazz.',version='v42',objects=5203,wood=576,organs=4607,key_count=22731,stock=('7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2','e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715','49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627','2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3')),
 'cerrado-jacaranda-study':dict(master='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb',author='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e',identity='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb',species='Jacaranda cuspidifolia Mart.',version='v31',objects=9914,wood=802,organs=9092,key_count=31427,stock=('558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04','9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932','a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde','6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d'))}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def h(b):return hashlib.sha256(b).hexdigest()
def j(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def cols(c,p,w,dtype='f4'):
 a=np.empty(len(c)*w,dtype=dtype);c.foreach_get(p,a);return a.reshape(-1,w)
def fcs(a):
 if a is None:return []
 return [(f.data_path,f.array_index,cols(f.keyframe_points,'co',2).tobytes().hex(),tuple(k.interpolation for k in f.keyframe_points),bool(f.mute))for f in sorted(a.fcurves,key=lambda f:(f.data_path,f.array_index))]
def action(o):
 q=o.animation_data
 if not q:return None
 return (q.action.name if q.action else None,h(j(fcs(q.action))),[(x.data_path,x.array_index,x.driver.type,x.driver.expression)for x in q.drivers])
def mesh_signature(m,with_keys=True):
 q=hashlib.sha256();q.update(j([len(m.vertices),len(m.edges),len(m.loops),len(m.polygons),[x.name for x in m.materials]]))
 for c,p,w,t in ((m.vertices,'co',3,'f4'),(m.edges,'vertices',2,'i4'),(m.loops,'vertex_index',1,'i4'),(m.polygons,'loop_start',1,'i4'),(m.polygons,'loop_total',1,'i4'),(m.polygons,'material_index',1,'i4'),(m.polygons,'use_smooth',1,'?')):q.update(cols(c,p,w,t).tobytes())
 for a in sorted(m.attributes,key=lambda v:v.name):
  # Native donor position/select attributes are retained exactly; all
  # renderer-facing geometry and source material/face data above are pinned.
  q.update(j((a.name,a.domain,a.data_type,len(a.data))))
 if with_keys and m.shape_keys:
  q.update(j(m.shape_keys.use_relative))
  for b in m.shape_keys.key_blocks:q.update(j([b.name,b.relative_key.name if b.relative_key else None]));q.update(cols(b.data,'co',3).tobytes())
  q.update(j(action(m.shape_keys)))
 return q.hexdigest()
def key_payloads(m):
 if not m.shape_keys:return []
 return [(b.name,h(cols(b.data,'co',3).tobytes()),b.relative_key.name if b.relative_key else None)for b in m.shape_keys.key_blocks]
def smooth(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def jac_fold_target(m,traits):
 # Exact inherited G.tube indexing: 4x5 rachis vertices; each pinna tube
 # 3x4; each original seven-point leaflet fan has six real ordered triangles.
 # Fold only real existing fan vertices around their own actual pinna axis.
 P=int(traits['pinna_pairs']);N=int(traits['leaflet_pairs_per_pinna'])
 src=cols(m.vertices,'co',3).astype('f8');expected=20+2*P*(12+14*N)
 assert len(src)==expected,(m.name,len(src),expected)
 faces={frozenset(p.vertices)for p in m.polygons};target=src.copy();changed=[];anchors=[];max_rigid=0.;start=20
 for _ in range(P):
  for side in range(2):
   q=src[start:start+12].reshape(3,4,3).mean(axis=1)
   u=q[-1]-q[0];u[2]=0.;u/=np.linalg.norm(u);assert np.isfinite(u).all()
   start+=12
   for leaf in range(2*N):
    i=start;start+=7
    assert all(frozenset((i+d,i+(d+1)%6,i+6))in faces for d in range(6))
    p=src[i];v=src[i:i+7]-p;sgn=float(np.sign(np.cross(u,v[3])[2]));assert sgn!=0.
    a=sgn*.66
    z=v*math.cos(a)+np.cross(u[None,:],v)*math.sin(a)+(v@u)[:,None]*u[None,:]*(1.-math.cos(a))
    assert np.max(np.abs(np.linalg.norm(z,axis=1)-np.linalg.norm(v,axis=1)))<1.e-10
    target[i:i+7]=p+z;anchors.append(i);changed.extend(range(i+1,i+7))
    max_rigid=max(max_rigid,float(np.max(np.abs(np.linalg.norm(z,axis=1)-np.linalg.norm(v,axis=1)))))
 assert start==len(src)and np.array_equal(src[anchors],target[anchors])
 fixed=np.ones(len(src),dtype=bool);fixed[changed]=False
 assert np.array_equal(src[fixed],target[fixed]) and np.max(np.linalg.norm(target-src,axis=1))>1.e-5
 return target.astype('f4'),dict(actual_leaflet_fans_folded=len(anchors),actual_anchors_and_rachis_pinna_vertices_unchanged=int(np.count_nonzero(fixed)),max_double_precision_rigid_leaflet_distance_error_m=max_rigid,actual_existing_fan_topology_verified=True,local_fold_radians=.66)
def native_fold_curve(o):
 assert o.animation_data and o.animation_data.action and not o.animation_data.drivers and o.parent is not None
 a=o.animation_data.action;curves=[a.fcurves.find('scale',index=k)for k in range(3)]
 r=a.fcurves.find('hide_render',index=0);v=a.fcurves.find('hide_viewport',index=0)
 assert all(c and not c.mute for c in curves)and r and v and not r.mute and not v.mute
 frames=np.arange(1,176,dtype='i4');local=np.asarray([[c.evaluate(float(f))for c in curves]for f in frames])
 gates=np.asarray([(r.evaluate(float(f))>=.5,v.evaluate(float(f))>=.5)for f in frames])
 assert np.array_equal(gates[:,0],gates[:,1])
 mass=np.max(local,axis=1);active=(~gates[:,0])&(mass>1.e-6)
 assert np.any(active)
 actual_first=int(frames[np.flatnonzero(active)[0]])
 peak=float(np.max(mass[active]));assert peak>0.
 progress=np.maximum.accumulate(np.where(active,mass,0.))/peak
 y=1.-smooth((progress-.04)/.73);y[-1]=0.
 assert np.all(np.diff(y)<=1.e-7)and y[-1]==0. and np.isfinite(y).all()
 end=int(frames[np.flatnonzero(y==0.)[0]])
 dates=np.r_[frames[frames<=end],840].astype('i4');values=np.r_[y[frames<=end],0.].astype('f4')
 assert dates[0]==1 and dates[-1]==840 and values[-2]==values[-1]==0.
 return dates,values,dict(first_actual_visible_positive_source_frame=actual_first,actual_local_scale_peak_before_175=peak,fully_unfolded_source_frame=end,source_gates_and_local_scale_fcurves_unchanged=True,actual_owner_axis=0)
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2
slug,outname=args;pin=PIN[slug];silk=slug=='persian-silk-tree';OUT=Path(outname)
D=bpy.data;S=bpy.context.scene;P=Path(D.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==pin['master']and sha(AP)==pin['author']and sha(IP)==pin['identity']
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
A=read(AP);assert A['species']==pin['species']and A['sha256']==pin['master']and len(S.objects)==pin['objects']and not D.libraries
if not silk:assert 'Provisional'in A['status']
stock={}
for phase,d in zip(('keys','young','emergence','season'),pin['stock']):
 rpath=P.parent/('independent-stock-'+pin['version']+'-'+phase+'-attempt1')/('native-'+pin['version']+'-'+phase+'-reopen.json')
 assert sha(rpath)==d;r=read(rpath);assert r['phase']==phase and r['native_master_sha256']==pin['master']and r['native_author_sha256']==pin['author'] and r['neutral_identity_sha256']==pin['identity']
 assert r['native_wood_axes']==pin['wood']and r['actual_native_organ_parents']==pin['organs']and r['original_absolute_wood_key_count']==pin['key_count']
 if phase=='keys':assert r['actual_all_'+str(pin['key_count'])+'_reopened_stored_wood_key_payloads_byte_equal']
 else:assert len(r['actual_reopened_native_pose_checks'])==5
 stock[phase]=d
W=A['stable_axis_history'];owner=D.objects[W[0]['native_object']];assert owner.parent is None
v=A['supported_juvenile_emergence_revision'];assert v['maximum_actual_adult_world_matrix_difference']==0.
assert S.camera.name==A['full_profile_camera']and(S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
rows=[w for w in A['leaf_anchor_witnesses']if int(w.get('first',999))<75];pioneers=[w for w in rows if w['axis']==0];assert len(rows)==9 and len(pioneers)==8
assert [w['name']for w in pioneers]==['Leaf %04d • 000 axis actual station'%i for i in range(8)]
assert all(w['axis']==0 and w['first']<=61 for w in pioneers)
names=set(o.name for o in S.objects);actors={w['name']:D.objects[w['name']]for w in pioneers};entry=S.frame_current
original_state={o.name:(o.data.as_pointer()if o.data else None,o.parent.name if o.parent else None,action(o))for o in S.objects}
donors={o.data.name:o.data for o in actors.values()};donor_sig={n:mesh_signature(m)for n,m in donors.items()}
camera_before={o.name:(action(o),action(o.data))for o in S.objects if o.type=='CAMERA'}
witness=[];new_ids={}
for w in pioneers:
 o=actors[w['name']];m=o.data;assert o.parent==owner and o.parent_type=='OBJECT'and not o.modifiers and not o.constraints
 variant=int(o['Compound morphology variant']);assert variant in(0,1)and m.name=='Native twice-divided compound leaf • %02d'%variant
 assert w['station']==float(o['Stable native station']) or abs(w['station']-float(o['Stable native station']))<2.e-7
 dates,values,detail=native_fold_curve(o);base=cols(m.vertices,'co',3)
 old_keys=key_payloads(m);old_key_action=fcs(m.shape_keys.animation_data.action)if m.shape_keys and m.shape_keys.animation_data and m.shape_keys.animation_data.action else []
 if silk:
  assert m.shape_keys and m.shape_keys.use_relative and len(m.shape_keys.key_blocks)==2
  basis=m.shape_keys.key_blocks[0];fold=m.shape_keys.key_blocks[1]
  assert basis.name=='Daylit expanded pairs'and fold.name.startswith('Nyctinasty illustration')and fold.relative_key==basis
  assert np.array_equal(cols(basis.data,'co',3),base)
  f=m.shape_keys.animation_data.action.fcurves.find(fold.path_from_id('value'))
  assert f and all(abs(f.evaluate(float(d)))<1.e-8 for d in range(1,176))
  target=cols(fold.data,'co',3).copy()
  target_detail=dict(actual_existing_folded_native_donor_sha256=h(target.tobytes()),actual_existing_fold_shape_name=fold.name,scope='Existing real nyctinasty geometry used solely as an illustrative juvenile folding proxy; no claim of distinct botanical bud anatomy.')
 else:
  assert m.shape_keys is None
  target,target_detail=jac_fold_target(m,A['real_leaf_traits'][variant])
 new=m.copy();new.name=pin['version']+' pioneer '+o.name
 assert new.as_pointer()!=m.as_pointer()and mesh_signature(new,False)==mesh_signature(m,False)
 if silk:
  assert new.shape_keys and new.shape_keys.as_pointer()!=m.shape_keys.as_pointer()and key_payloads(new)==old_keys
  oldact=m.shape_keys.animation_data.action;new.shape_keys.animation_data_create();new.shape_keys.animation_data.action=oldact.copy()
 else:assert new.shape_keys is None
 o.data=new
 if not silk:o.shape_key_add(name='Exact original expanded native compound leaf',from_mix=False)
 K=new.shape_keys;assert K and K.use_relative and np.array_equal(cols(K.key_blocks[0].data,'co',3),base)
 sk=o.shape_key_add(name='Early leaflet fold maturation proxy',from_mix=False);sk.relative_key=K.key_blocks[0]
 sk.data.foreach_set('co',target.reshape(-1));assert np.array_equal(cols(sk.data,'co',3),target)
 if not K.animation_data:K.animation_data_create()
 if not K.animation_data.action:K.animation_data.action=D.actions.new(pin['version']+' early leaf maturation '+o.name)
 act=K.animation_data.action;assert not K.animation_data.drivers
 path=sk.path_from_id('value');assert act.fcurves.find(path,index=0)is None
 f=act.fcurves.new(path,index=0);f.keyframe_points.add(len(dates));q=np.column_stack((dates,values)).astype('f4');f.keyframe_points.foreach_set('co',q.reshape(-1))
 for k in f.keyframe_points:k.interpolation='LINEAR'
 f.update();assert np.array_equal(cols(f.keyframe_points,'co',2),q)and all(f.evaluate(float(k))==0. for k in (175,451,534,738,840))
 # Original donor KeyBlock data/action content and local leaf transform/parent
 # action remain exactly unchanged. Only this one clone's extra early fold.
 if silk:
  assert key_payloads(new)[:-1]==old_keys
  assert [x for x in fcs(act)if x[0]!=path]==old_key_action
 else:assert len(K.key_blocks)==2
 assert mesh_signature(m)==donor_sig[m.name] and action(o)==original_state[o.name][2] and o.parent==owner
 new_ids[o.name]=new.as_pointer()
 witness.append(dict(actor=o.name,variant=variant,exact_original_donor=m.name,copied_existing_native_donor=new.name,original_basis_sha256=h(base.tobytes()),juvenile_fold_target_sha256=h(target.tobytes()),fold_action_sha256=h(q.tobytes()),**detail,**target_detail))
S.frame_set(entry);bpy.context.view_layer.update()
assert set(o.name for o in S.objects)==names and len(S.objects)==pin['objects']
assert all(mesh_signature(m)==donor_sig[n]for n,m in donors.items())
for o in S.objects:
 q=original_state[o.name];assert (o.parent.name if o.parent else None)==q[1]and action(o)==q[2]
 if o.name in actors:assert o.data.as_pointer()==new_ids[o.name]
 else:assert (o.data.as_pointer()if o.data else None)==q[0]
assert {o.name:(action(o),action(o.data))for o in S.objects if o.type=='CAMERA'}==camera_before
assert sha(P)==pin['master']and sha(AP)==pin['author']and sha(IP)==pin['identity']
r=dict(scope='Separate actual native pioneer-leaflet maturation study. Eight real axis-0 pioneer leaves use copied exact original donor mesh, no new organs, original native transform/scale/visibility/owner and every other actor preserved. Early leaflet fold fades with actual original local source growth, fully zero by f175; existing adult donor geometry and Persian nightly folding action retained. Illustrative early leaf posture, not a new verified botanical bud or flower-opening simulation. Optical and independent source phase review required.',
 exact_parent_master_sha256=pin['master'],exact_parent_author_sha256=pin['author'],exact_parent_neutral_sha256=pin['identity'],exact_required_stock_receipts=stock,
 original_only_eight_axis0_pioneers_refined=len(witness),excluded_actual_late_axis_early_metadata_row=[x['name']for x in rows if x['axis']!=0],original_native_wood_geometry_untouched=True,all_original_actor_names_and_native_transform_actions_retained=True,all_original_parent_bindings_retained=True,every_nonpioneer_mesh_assignment_unchanged=True,all_original_leaf_donor_data_and_shape_key_actions_preserved=True,original_adult_leaflet_geometry_and_source_clock_camera_preserved=True,original_flower_and_fruit_actors_unchanged=True,
 actual_pioneer_donor_and_fold_witnesses=witness)
A['pioneer_leaflet_maturation_study']=r;A['master']=OUT.name;A['status']+=' Separate pioneer-leaflet maturation study'
D.texts.new('Pioneer leaf maturation, original source retained').write(json.dumps(r,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE PIONEER LEAFLET MATURATION STUDY',slug,A['sha256'],A['nbytes'],flush=True)
