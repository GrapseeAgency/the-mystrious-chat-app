"""Independent native V4 stock readback, no save/render. Root separately pins actual clean source.

Run one phase per separately approved native slot: keys, age, or season.
All exact previous source keys, actor identities, dates and camera are verified.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import living_structural_axes as K
def sha(p):
 p=Path(p)
 assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def coords(c,a,n):
 x=np.empty(len(c)*n,dtype='f4');c.foreach_get(a,x);return x.reshape(len(c),n)
def coord_sha(v,dtype):return hashlib.sha256(np.asarray(v,dtype=dtype).tobytes()).hexdigest()
assert sha(Path(__file__).with_name('living_structural_axes.py'))=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==7 and a[0]in ('keys','age','season')
phase,dest,master_sha,author_sha,proof_sha,pre_arg,prior_arg=a
out=Path(dest);P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');proof=P.parent/'neutral-factory-ui-identity-proof.json'
assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(proof)==proof_sha
clean=read(proof);assert clean['clean_master_sha256']==master_sha
assert clean['author_receipt_sha256']==author_sha
assert clean['actual_private_browser_path_count']==0
PRE=Path(pre_arg);PRE_SHA='820a36b788efb42574314b1ffb2bdcd46238b3643cdbbfa0e1be98dd165842b4'
assert sha(PRE)==PRE_SHA
pre=read(PRE);assert pre['slug']=='persian-silk-tree' and pre['array_archive_filename']=='corrected-native-ring-arrays.npz'
ARRAYS=PRE.parent/pre['array_archive_filename'];ARRAY_SHA='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert ARRAYS.stat().st_size==19016638 and sha(ARRAYS)==ARRAY_SHA
assert pre['source_master_sha256']=='846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3'
prior=Path(prior_arg);assert sha(prior)=='cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583'
A=read(ap);old=read(prior);rev=A['structural_living_junction_revision']
assert A['sha256']==master_sha and A['master']==P.name and A['nbytes']==P.stat().st_size
assert rev['exact_prior_native_master_sha256']==pre['source_master_sha256']
assert rev['exact_prior_native_author_sha256']==pre['source_author_sha256']
assert rev['exact_offline_full_stored_key_precompute_receipt_sha256']==PRE_SHA
assert rev['exact_offline_corrected_array_archive_sha256']==ARRAY_SHA
assert A['species']==old['species']=='Albizia julibrissin Durazz.'
assert A['physical_pose_frames']==old['physical_pose_frames'] and A['summary']==old['summary']
assert A['summary']==dict(owned_wood_axis_count=576,real_compound_leaf_count=3081,native_flowering_cohorts=1290,native_persistent_and_green_fruit_actors=236)
for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','full_profile_camera','native_macro_optics','life_camera_rows'):
 assert A[key]==old[key],key
F=np.asarray(A['physical_pose_frames'],dtype='i4');W=A['stable_axis_history']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==A['full_profile_camera'] and len(S.objects)==5203
def action(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def fcget(o,path,i):
 f=action(o).fcurves.find(path,index=i);assert f is not None,(o.name,path,i);return f
def curve(o,path,i):
 fc=fcget(o,path,i);v=coords(fc.keyframe_points,'co',2)
 assert np.array_equal(v[:,0],F) and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
 return v[:,1].astype('f8')
def axis_fk():
 rows=[]
 for o in sorted((v for v in S.objects if v.type=='CAMERA'),key=lambda v:v.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for fc in sorted(ac.fcurves,key=lambda fc:(fc.data_path,fc.array_index)):
     vals.append((fc.data_path,fc.array_index,coords(fc.keyframe_points,'co',2).tobytes().hex(),tuple(k.interpolation for k in fc.keyframe_points)))
  rows.append((o.name,o.data.name,tuple(vals)))
 assert len(rows)==6
 return hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()
camera_sha=axis_fk();assert camera_sha==rev['camera_native_action_sha256']
nodes={};keys={};total=0
with np.load(ARRAYS,allow_pickle=False)as z:
 assert len(W)==len(old['stable_axis_history'])==len(pre['axes'])==576
 assert set(z.files)=={k for i in range(576)for k in ('axis_%04d_dates'%i,'axis_%04d_rings'%i)}
 for i,(w,prior_w,r)in enumerate(zip(W,old['stable_axis_history'],pre['axes'])):
  for k in ('id','parent','parent_station','born','native_object'):
   assert w[k]==prior_w[k],(i,k)
  assert w['id']==r['axis']==i and w['native_object']==r['native_object'] and w['parent']==r['parent']
  o=D.objects[w['native_object']];assert o.type=='MESH' and not o.modifiers and not o.constraints
  assert o.data.shape_keys and not o.data.shape_keys.use_relative
  assert int(o['Parent axis ID'])==(w['parent']if w['parent']is not None else -1)
  assert abs(float(o['Fixed parent material station'])-w['parent_station'])<2.e-7
  d=0 if i==0 else nodes[w['parent']]['depth']+1
  n=13 if d<=2 else 9;k=11 if d<=1 else 7
  f=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i]
  assert f.tolist()==r['frames'] and v.shape==(len(f),n,k,3) and list(v.shape)==r['shape']
  assert coord_sha(f,'<i4')==r['date_bytes_sha256'] and coord_sha(v,'<f4')==r['corrected_coordinate_bytes_sha256']
  assert len(o.data.vertices)==n*k and len(o.data.shape_keys.key_blocks)==len(f)
  fc=o.data.shape_keys.animation_data.action.fcurves.find('eval_time')
  assert fc and np.array_equal(coords(fc.keyframe_points,'co',2)[:,0],f) and all(t.interpolation=='LINEAR'for t in fc.keyframe_points)
  assert np.max(np.abs(coords(fc.keyframe_points,'co',2)[:,1]-np.array([b.frame for b in o.data.shape_keys.key_blocks])))<.0001
  if phase=='keys':
   for j,b in enumerate(o.data.shape_keys.key_blocks):
    assert b.name==('Persistent topology • seed frame'if j==0 else 'Native continuity | '+str(int(f[j])).zfill(4)) or (j>0 and b.name.startswith('Native continuity | ')and int(b.name.rsplit(' ',1)[-1])==int(f[j]))
    assert j==0 or b.interpolation=='KEY_LINEAR'
    # Reopened actual Blender native coordinate bytes must match the independent exact offline archive, no sampled approximation.
    assert coords(b.data,'co',3).tobytes()==v[j].tobytes(),(i,j)
   assert coords(o.data.vertices,'co',3).tobytes()==v[0].tobytes(),i
  keys[i]=(f,v);nodes[i]=dict(w=w,o=o,n=n,k=k,depth=d,root='root toe'in o.name)
  total+=len(f)
assert total==22731 and sum(x['root']for x in nodes.values())==6
# No native mesh/path reconstruction in the review. Every actual existing organ name is read from the prior author.
org={kind:[(w,D.objects[w['name']])for w in A[key]]for kind,key in
 [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]}
assert len({o.name for rows in org.values()for _,o in rows})==4607
assert all(o.type=='MESH'and o.parent is None and not o.modifiers and not o.constraints for rows in org.values()for _,o in rows)
root=nodes[0]['o'];grass=D.objects['Native uneven grass and shallow pebbles'];bed=D.objects['Silk V3 • seamless planted bed']
assert grass.data.shape_keys.use_relative and bed.data.shape_keys.use_relative
assert len(grass.data.shape_keys.key_blocks)==2 and len(bed.data.shape_keys.key_blocks)==2
assert not bed.hide_render
assert all(D.objects[n].hide_render for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil'))
result=dict(phase=phase,native_master_sha256=master_sha,native_author_receipt_sha256=author_sha,neutral_identity_proof_sha256=proof_sha,
 native_stock_version=bpy.app.version_string,exact_precompute_receipt_sha256=PRE_SHA,exact_corrected_arrays_sha256=ARRAY_SHA,
 camera_native_action_sha256=camera_sha,source_object_count=len(S.objects),retained_woody_axes=576,retained_organs=4607,
 retained_key_count=total,retained_frame_clock=[1,840,24],
 scope='Independent reopened native scene; exact stored coordinates and action knots checked in keys phase; actual evaluated native surface and supported organ transforms checked in age and season phases. Three separate receipts required. No native save or render, field mechanics, photorealism or collision certification.')
if phase=='keys':
 C={i:np.asarray([K.centers(K.sample(rows,int(f)))for f in F],dtype='f8')for i,rows in keys.items()}
 worst=0.;hinges={};all_scale_knots=0
 for kind,rows in org.items():
  hcount=0
  for w,o in rows:
   p=np.column_stack([curve(o,'location',axis)for axis in range(3)])
   scale=np.column_stack([curve(o,'scale',axis)for axis in range(3)])
   c=C[w['axis']];station=float(w['station']);u=station*(c.shape[1]-1);j=min(c.shape[1]-2,int(u))
   expect=c[:,j]*(1-(u-j))+c[:,j+1]*(u-j)
   err=float(np.max(np.linalg.norm(expect-p,axis=1)));worst=max(worst,err)
   assert err<2.5e-6 and np.isfinite(scale).all()and np.min(scale)>=0.,o.name
   fc=fcget(o,'hide_render',0);hv=fcget(o,'hide_viewport',0)
   a0=coords(fc.keyframe_points,'co',2);a1=coords(hv.keyframe_points,'co',2)
   assert np.array_equal(a0,a1)and all(k.interpolation=='CONSTANT'for k in fc.keyframe_points)and all(k.interpolation=='CONSTANT'for k in hv.keyframe_points)
   assert int(a0[0,0])==1 and all(int(x)in F for x in a0[:,0])
   live=np.max(scale,axis=1)>0
   on=live|np.r_[live[1:],False]
   expected=np.asarray([(int(F[0]),float(not on[0]))]+[(int(F[i]),float(not on[i]))for i in range(1,len(F))if on[i]!=on[i-1]],dtype='f4')
   assert np.array_equal(a0,expected),o.name
   for j in range(1,len(F)):
    if on[j]!=on[j-1]:assert np.max(scale[j])==0.,(o.name,int(F[j]))
   hcount+=len(a0);all_scale_knots+=scale.size
  hinges[kind]=hcount
 result.update(actual_reopened_key_payload_equality_count=total,all_actual_organ_location_knots_checked=4607*len(F)*3,
  actual_organ_scale_knots_checked=all_scale_knots,all_organs_seated_to_exact_key_stations=True,
  max_actual_action_station_residual_m=worst,zero_scale_native_visibility_hinge_counts=hinges)
 # Transition/count proof is not trajectory proof beyond the piecewise native interpolation; the latter is tested separately.
else:
 dates=(1,30,160,175,380)if phase=='age'else(534,594,665,738,822)
 witnesses={}
 def evaluated_ring(i,g):
  v=nodes[i];e=v['o'].evaluated_get(g)
  co=coords(e.data.vertices,'co',3).reshape(v['n'],v['k'],3).astype('f8')
  m=np.asarray(e.matrix_world,dtype='f8')
  return co@m[:3,:3].T+m[:3,3]
 def top_seat(r,station):
  c=r.mean(axis=1);u=station*(len(c)-1);j=min(len(c)-2,int(u))
  return c[j]*(1-(u-j))+c[j+1]*(u-j)
 def ground_witness(actual,g):
  # Native evaluated soil after actual relative pressure key, not merely analytic generating law.
  b=bed.evaluated_get(g);tree=BVHTree.FromObject(bed,g)
  inv=b.matrix_world.inverted()
  def ray(x,y,z):
   src=inv@Vector((float(x),float(y),3.0));direction=(inv.to_3x3()@Vector((0.,0.,-1.))).normalized()
   hit,normal,index,distance=tree.ray_cast(src,direction,10.)
   assert hit is not None
   return float((b.matrix_world@hit).z)
  ring=actual[0][0];center=ring.mean(axis=0);below=ray(*center)-float(center[2])
  cap_above=sum(float(p[2])-ray(*p)>.001 for p in ring)
  toes=[]
  for i,v in nodes.items():
   if not v['root']:continue
   assert i in actual;r=actual[i]
   p=r[np.arange(len(r)),np.argmax(r[:,:,2],axis=1)]
   heights=[float(q[2])-ray(*q)for q in p]
   toes.append(dict(axis=i,visible_middle_top_clearance_m=max(heights[2:-3]),last_ring_top_clearance_m=heights[-1]))
  return dict(foot_center_burial_m=below,foot_cap_vertices_above_native_soil=cap_above,
   root_toes_with_surface_middle=sum(x['visible_middle_top_clearance_m']>.002 for x in toes),
   root_toes_with_buried_distal_top=sum(x['last_ring_top_clearance_m']<-.006 for x in toes),actual_radial_root_toes=toes)
 for f in dates:
  S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  actual={};max_err=0.;max_gap=0.
  for i,n in nodes.items():
   o=n['o']
   if i and (n['w']['born']>f or o.hide_render):continue
   r=evaluated_ring(i,g);q=K.sample(keys[i],f)
   err=float(np.max(np.abs(r-q)));max_err=max(max_err,err)
   assert err<3.e-5,(f,i,err)
   actual[i]=r
  for i in actual:
   if i==0:continue
   n=nodes[i];p=n['w']['parent'];assert p in actual
   c=actual[i].mean(axis=1)
   if K.arc(c)[1]<.001:continue
   seat,pr,_=K.seat(actual[p],0. if n['root']else n['w']['parent_station'])
   gap=max(0.,float(np.linalg.norm(c[0]-seat))-pr);max_gap=max(max_gap,gap)
  assert max_gap<.035,(f,max_gap)
  t=actual[0];c=t.mean(axis=1)
  st=dict(wood_axis_count=len(actual),trunk_tip_z_m=float(c[-1,2]),base_rms_diameter_mm=2000*float(K.radii(t)[0]),max_native_ring_coordinate_residual_m=max_err,max_native_parent_seat_gap_m=max_gap,
   portrait_ortho_scale_m=float(S.camera.data.ortho_scale),organs={})
  for kind,rows in org.items():
   count=0;checked=0;resid=0.
   for w,o in rows:
    if o.hide_render or max(o.scale)<=0.:continue
    i=w['axis'];assert i in actual,(f,o.name,i)
    e=o.evaluated_get(g);seat=top_seat(actual[i],float(w['station']))
    err=float(np.linalg.norm(np.asarray(e.matrix_world.translation,dtype='f8')-seat));resid=max(err,resid)
    checked+=1
    if max(e.scale)>.06:count+=1
   assert resid<5.e-5,(f,kind,resid)
   st['organs'][kind]=dict(evaluated_live_occurrences_checked=checked,visible_geometry_count_above_06=count,max_actual_world_station_residual_m=resid)
  if f==534:
   st['actual_native_root_soil']=ground_witness(actual,g)
   q=st['actual_native_root_soil'];assert q['foot_center_burial_m']>.01 and q['root_toes_with_surface_middle']>=4 and q['root_toes_with_buried_distal_top']>=5,q
  witnesses[str(f)]=st
  print('ACTUAL REOPENED NATIVE STRUCTURAL POSE',f,json.dumps(st),flush=True)
 if phase=='age':
  assert 1.<witnesses['30']['base_rms_diameter_mm']<18.
  assert witnesses['30']['base_rms_diameter_mm']<witnesses['175']['base_rms_diameter_mm']<witnesses['380']['base_rms_diameter_mm']
  assert witnesses['30']['trunk_tip_z_m']<witnesses['160']['trunk_tip_z_m']<witnesses['175']['trunk_tip_z_m']<witnesses['380']['trunk_tip_z_m']
  assert witnesses['30']['wood_axis_count']<witnesses['175']['wood_axis_count']<witnesses['380']['wood_axis_count']
 else:
  assert witnesses['534']['organs']['flower']['visible_geometry_count_above_06']>100
  leaves=lambda f:witnesses[str(f)]['organs']['leaf']['visible_geometry_count_above_06']
  assert leaves(594)>120 and leaves(738)<.25*leaves(594) and leaves(822)>.65*leaves(594)
  assert witnesses['738']['organs']['fruit']['visible_geometry_count_above_06']>0
  assert witnesses['534']['wood_axis_count']==witnesses['738']['wood_axis_count']==576
 result.update(actual_evaluated_native_dates=witnesses)
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(proof)==proof_sha and sha(PRE)==PRE_SHA and sha(ARRAYS)==ARRAY_SHA and axis_fk()==camera_sha
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('PERSIAN V4 INDEPENDENT STOCK NATIVE PASS',phase,out.name,flush=True)
