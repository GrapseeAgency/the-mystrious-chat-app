"""Future independent stock readback of exact provisional Jacaranda V3, keys-only.
Require actual neutral source and actual structural receipt/array pins after V3 author.
Every native KeyBlock and existing organ source action/ownership seat is checked;
no age/season acceptance, save or render. Root separately grants one bounded slot.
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
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==8
phase='keys'
dest,master_sha,author_sha,proof_sha,pre_arg,PRE_SHA,ARRAY_SHA,prior_arg=a
out=Path(dest);P=Path(bpy.data.filepath);ap=P.with_suffix('.author.json');proof=P.parent/'neutral-factory-ui-identity-proof.json'
assert out.parent.is_dir()and not out.exists()and not out.is_symlink()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(proof)==proof_sha
clean=read(proof);assert clean['clean_master_sha256']==master_sha
assert clean['author_receipt_sha256']==author_sha
assert clean['actual_private_browser_path_count']==0
PRE=Path(pre_arg);assert sha(PRE)==PRE_SHA
pre=read(PRE);assert pre['slug']=='cerrado-jacaranda-study' and pre['array_archive_filename']=='corrected-native-ring-arrays.npz'
ARRAYS=PRE.parent/pre['array_archive_filename']
assert ARRAYS.stat().st_size==pre['array_archive_bytes'] and sha(ARRAYS)==ARRAY_SHA==pre['array_archive_sha256']
assert pre['source_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert pre['source_author_sha256']=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
prior=Path(prior_arg);assert sha(prior)==pre['source_author_sha256']
A=read(ap);old=read(prior);rev=A['structural_living_junction_revision']
assert A['sha256']==master_sha and A['master']==P.name and A['nbytes']==P.stat().st_size
assert rev['exact_prior_native_master_sha256']==pre['source_master_sha256']
assert rev['exact_prior_native_author_sha256']==pre['source_author_sha256']
assert rev['exact_offline_full_stored_key_precompute_receipt_sha256']==PRE_SHA
assert rev['exact_offline_corrected_array_archive_sha256']==ARRAY_SHA
assert A['species']==old['species']=='Jacaranda cuspidifolia Mart.'
assert 'Provisional' in A['status'] and A['physical_pose_frames']==old['physical_pose_frames'] and A['summary']==old['summary']
assert A['summary']==dict(owned_wood_axis_count=802,real_compound_leaf_count=6128,native_flowering_cohorts=2644,native_persistent_and_green_fruit_actors=320)
for key in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','full_profile_camera','native_macro_optics','life_camera_rows'):
 assert A[key]==old[key],key
F=np.asarray(A['physical_pose_frames'],dtype='i4');W=A['stable_axis_history']
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
assert S.camera.name==A['full_profile_camera'] and len(S.objects)>=802+9092+6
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
 assert len(W)==len(old['stable_axis_history'])==len(pre['axes'])==802
 assert set(z.files)=={k for i in range(802)for k in ('axis_%04d_dates'%i,'axis_%04d_rings'%i)}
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
assert total==31427 and sum(x['root']for x in nodes.values())==6
# No native mesh/path reconstruction in the review. Every actual existing organ name is read from the prior author.
org={kind:[(w,D.objects[w['name']])for w in A[key]]for kind,key in
 [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]}
assert len({o.name for rows in org.values()for _,o in rows})==9092
assert all(o.type=='MESH'and o.parent is None and not o.modifiers and not o.constraints for rows in org.values()for _,o in rows)
root=nodes[0]['o'];grass=D.objects['Native uneven grass and shallow pebbles'];bed=D.objects['Jacaranda V2 • seamless planted bed']
assert grass.data.shape_keys.use_relative and bed.data.shape_keys.use_relative
assert len(grass.data.shape_keys.key_blocks)==2 and len(bed.data.shape_keys.key_blocks)==2
assert not bed.hide_render
assert all(D.objects[n].hide_render for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil'))
result=dict(phase=phase,native_master_sha256=master_sha,native_author_receipt_sha256=author_sha,neutral_identity_proof_sha256=proof_sha,
 native_stock_version=bpy.app.version_string,exact_precompute_receipt_sha256=PRE_SHA,exact_corrected_arrays_sha256=ARRAY_SHA,
 camera_native_action_sha256=camera_sha,source_object_count=len(S.objects),retained_woody_axes=802,retained_organs=9092,
 retained_key_count=total,retained_frame_clock=[1,840,24],
 scope='Independent reopened actual provisional Jacaranda V3 keys-only native audit: exact stored coordinate and action knots; all 9092 organ station rows and zero-size gates. Known earlier juvenile support issue is separate V3.1; no age/season or visual approval, native save/render, or species photo identification.')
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
 result.update(actual_reopened_key_payload_equality_count=total,all_actual_organ_location_knots_checked=9092*len(F)*3,
  actual_organ_scale_knots_checked=all_scale_knots,all_organs_seated_to_exact_key_stations=True,
  max_actual_action_station_residual_m=worst,zero_scale_native_visibility_hinge_counts=hinges)
 # Transition/count proof is not trajectory proof beyond the piecewise native interpolation; the latter is tested separately.
S.frame_set(entry);bpy.context.view_layer.update()
assert sha(P)==master_sha and sha(ap)==author_sha and sha(proof)==proof_sha and sha(PRE)==PRE_SHA and sha(ARRAYS)==ARRAY_SHA and axis_fk()==camera_sha
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('PROVISIONAL JAC V3 INDEPENDENT STOCK NATIVE KEYS PASS',phase,out.name,flush=True)
