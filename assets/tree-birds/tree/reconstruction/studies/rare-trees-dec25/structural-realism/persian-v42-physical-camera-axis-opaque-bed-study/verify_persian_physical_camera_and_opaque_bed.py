"""Exact read-only Persian V4.2 physical camera/opaque ground candidate.
Reuses the prior actual source bed audit prefix, matches its independently
sealed Persian witness, and proves all 840 source ray lines and unchanged
orthographic framing. No native execution or source writes.
Usage: python -B verify_persian_physical_camera_and_opaque_bed.py ROOT CORRECTION_KERNEL (or '-' stdin)
"""
from pathlib import Path
import hashlib,json,struct,math,sys,collections
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);cp=sys.argv[2];data=sys.stdin.buffer.read()if cp=='-'else Path(cp).read_bytes()
PIN='4045622c0810f9d0032a6856ade0f1ec1118c5cee4dada9784d27b15d32917a2'
assert hashlib.sha256(data).hexdigest()==PIN
C={};exec(compile(data,'persian_physical_camera_axis_kernel.py','exec'),C)
oldbase=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study'
prev=oldbase/'audit_actual_bed_and_camera_rays.py';oldk=oldbase/'opaque_continued_bed_kernel.py';oldproof=oldbase/'persian-v42-actual-bed-and-camera-limit-proof.json'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def h(x):return hashlib.sha256(x).hexdigest()
assert sha(prev)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
assert sha(oldk)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
assert sha(oldproof)=='a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad'
code=prev.read_text();split="\nif slug=='jac':\n fix="
assert code.count(split)==1
sys.argv=[str(prev),str(base),'silk',str(oldk)]
G={};exec(compile(code.split(split)[0],prev.name,'exec'),G)
prior=json.loads(oldproof.read_text());out=G['out']
assert all(prior[k]==v for k,v in out.items())
assert out['actual_source_camera_origin_below_plane_frame_count']==498 and out['actual_source_below_plane_frames']==list(range(343,841))
# Independent conservative source-plant depth envelope. All genuine
# native wood/leaf/flower/fruit meshes and actual source transform curves,
# even hidden organs, included. No invented actor boxes.
raw=G['raw'];T=G['T'];by=G['by'];objs=G['objs'];auth=G['auth'];K=G['K'];val=G['val'];iv=G['ints'];txt=G['txt'];seq=G['seq'];floats=G['floats']
OB,ME,ID,CD,CL,KEY,KB,AD,AC,FC=(T[n]for n in ('Object','Mesh','ID','CustomData','CustomDataLayer','Key','KeyBlock','AnimData','bAction','FCurve'))
W=auth['stable_axis_history'];group={x['native_object']:'wood'for x in W}
for kind,field in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 for x in auth[field]:
  assert x['name']not in group
  group[x['name']]=kind
assert collections.Counter(group.values())=={'wood':576,'leaf':3081,'flower':1290,'fruit':236}
def animcurves(b,t):
 p=val(b,t,'*adt')
 if not p:return []
 d=by[p];assert not val(d,AD,'drivers') and not val(d,AD,'nla_tracks')
 action=val(d,AD,'*action')
 if not action:return []
 a=by[action];rows=[]
 for fc in seq(val(a,AC,'curves'),FC):
  x=by[val(fc,FC,'*rna_path')];path=raw[x['off']:x['off']+x['length']].split(b'\0',1)[0].decode()
  n=iv(fc,FC,'totvert');z=by[val(fc,FC,'*bezt')];assert n>0 and z['length']==n*72
  ary=np.array([struct.unpack_from('<9f',raw,z['off']+j*72)for j in range(n)],dtype='f8').reshape(n,3,3)
  ip=[raw[z['off']+j*72+48]for j in range(n)];assert set(ip)<={0,1,2} and np.isfinite(ary).all()
  assert not val(fc,FC,'modifiers')
  rows.append((path,iv(fc,FC,'array_index'),ary,ip))
 return rows
def pos(m):
 n=iv(m,ME,'totvert');o=ME['fields']['vdata']['offset'];q=by[val(m,CD,'*layers',shift=o)];a=[]
 for j in range(iv(m,CD,'totlayer',o)):
  t=j*CL['sdna_size']
  if txt(q,CL,'name[68]',t)=='position':
   assert iv(q,CL,'type',t)==48
   d=by[val(q,CL,'*data',shift=t)];assert d['length']==n*12
   a.append(np.frombuffer(raw,dtype='<f4',count=n*3,offset=d['off']).reshape(n,3))
 assert len(a)==1;return a[0]
def nr(a):
 return float(np.max(np.linalg.norm(a.astype('f8'),axis=1)))
mesh_cache={};absolute_count=0;relative_count=0
def mesh_radius(m,kind):
 global absolute_count,relative_count
 ix=m['addr']
 if ix in mesh_cache:return mesh_cache[ix]
 x=pos(m);r=nr(x);p=val(m,ME,'*key');record=dict(mesh=txt(m,ID,'name[66]')[2:],native_basis_vertices=len(x),native_basis_radius_m=r)
 if p:
  key=by[p];kbs=list(seq(val(key,KEY,'block'),KB));assert len(kbs)>=2
  kt=iv(key,KEY,'type');arr=[]
  for k in kbs:
   n=iv(k,KB,'totelem');d=by[val(k,KB,'*data')];assert n==len(x)and d['length']==n*12
   a=np.frombuffer(raw,dtype='<f4',count=n*3,offset=d['off']).reshape(n,3);arr.append(a)
  if kt==0:
   # Absolute native linear keys: any supported interpolated coordinate
   # lies within the convex combinations of these exact stored payloads.
   assert kind=='wood' and all(iv(k,KB,'type')==0 for k in kbs)
   absolute_count+=len(kbs);r=max(r,max(nr(a)for a in arr))
   record.update(native_absolute_linear_key_count=len(kbs),actual_bounds_from_all_absolute_stored_key_payloads=True)
  elif kt==1:
   assert kind=='leaf'and len(kbs)==2 and iv(kbs[1],KB,'relative')==0
   relative_count+=1;b0,b1=arr;k=kbs[1];name=txt(k,KB,'name[64]')
   w=max(abs(val(k,KB,x,'<f'))for x in ('curval','slidermin','slidermax'))
   for path,i,ary,ip in animcurves(key,KEY):
    assert path=='key_blocks["'+name+'"].value'and i==0
    w=max(w,float(np.max(np.abs(ary[:,:,1]))))
   r=max(r,nr(b0)+w*nr(b1.astype('f8')-b0.astype('f8')))
   record.update(native_relative_shape_donor=True,conservative_max_absolute_relative_key_weight=w,relative_delta_local_radius_m=nr(b1.astype('f8')-b0.astype('f8')))
  else:raise AssertionError(kt)
 record['conservative_native_local_radius_m']=r;mesh_cache[ix]=record;return record
def max_transform(o):
 assert iv(o,OB,'rotmode')==1 and iv(o,OB,'partype')==0 and not val(o,OB,'constraints')and not val(o,OB,'modifiers')
 assert floats(o,OB,'dloc[3]')==[0.]*3 and floats(o,OB,'drot[3]')==[0.]*3 and floats(o,OB,'dscale[3]')==[1.]*3
 L=np.abs(np.asarray(floats(o,OB,'loc[3]'),dtype='f8'));S=np.abs(np.asarray(floats(o,OB,'size[3]'),dtype='f8'))
 # Any actual Bezier coordinate is bounded by the convex hull of its
 # co and handle values, also covers native linear/constant interpolation.
 for path,i,a,ip in animcurves(o,OB):
  assert path in ('location','scale','rotation_euler','hide_render','hide_viewport','color'),path
  if path=='location':assert 0<=i<3;L[i]=max(L[i],float(np.max(np.abs(a[:,:,1]))))
  if path=='scale':assert 0<=i<3;S[i]=max(S[i],float(np.max(np.abs(a[:,:,1]))))
 return float(np.linalg.norm(L)),float(np.max(S))
bound={};records=[]
for kind in ('wood','leaf','flower','fruit'):
 for name,k in group.items():
  if kind!=k:continue
  o=objs[name];Me=by[val(o,OB,'*data')];local=mesh_radius(Me,kind);lt,ls=max_transform(o)
  p=val(o,OB,'*parent')
  if p:
   owner=txt(by[p],ID,'name[66]')[2:]
   assert group[owner]=='wood'and owner in bound
   T0,S0=bound[owner]
   m=np.asarray(floats(o,OB,'parentinv[4][4]'),dtype='f8').reshape(4,4).T
   assert np.array_equal(m[-1],[0.,0.,0.,1.])
   pt=float(np.linalg.norm(m[:3,3]));sn=float(np.linalg.norm(m[:3,:3],ord=2))
   wt=T0+S0*(pt+sn*lt);ws=S0*sn*ls
  else:
   assert kind=='wood';owner=None;wt=lt;ws=ls
  bound[name]=(wt,ws);rw=wt+ws*local['conservative_native_local_radius_m']
  assert np.isfinite(rw) and rw>=0.
  records.append(dict(actor=name,kind=kind,owner=owner,source_mesh=local['mesh'],conservative_native_local_radius_m=local['conservative_native_local_radius_m'],conservative_world_translation_radius_m=wt,conservative_world_linear_operator_norm=ws,conservative_native_world_vertex_radius_m=rw))
assert absolute_count==22731 and relative_count==7 and len(records)==5183
world_rad=max(x['conservative_native_world_vertex_radius_m']for x in records)
summary=dict(scope='Mathematical conservative source geometry depth bound, not rendered camera crop acceptance. Actual all 22,731 absolute linear wood key meshes, seven relative leaf mesh donors and every native transform FCurve co/handle interval; all physical wood/leaf/bloom/fruit actors, including hidden, bounded. Object rotations preserve norm; actual parent matrices included. No source actor omissions.',actual_native_bounded_actors=len(records),actual_absolute_linear_wood_key_payloads_count=absolute_count,actual_relative_leaf_donor_count=relative_count,actual_unique_native_mesh_bound_count=len(mesh_cache),actual_global_conservative_world_vertex_radius_m=world_rad,actual_per_organ_world_radius_m={k:max(x['conservative_native_world_vertex_radius_m']for x in records if x['kind']==k)for k in ('wood','leaf','flower','fruit')},actual_source_actor_bound_rows_sha256=h(canon(records)),actual_largest_source_bound_rows=sorted(records,key=lambda q:q['conservative_native_world_vertex_radius_m'],reverse=True)[:12])
ground0=G['basis'];ground1=G['pressure'];max_ground=float(max(np.max(ground0[:,2]),np.max(ground1[:,2])))
new,corrected,cp=C['correction'](K,G['ob'],G['ca'],G['projections'],float(G['plane']),max_ground,world_rad)
V,F,SM,geo=K['plan'](G['v'],G['e'],G['l'],G['off'],G['smooth'],ground1,corrected)
material=K['material_plan']([x['rgba']for x in G['ramp']],G['sky']['Color'])
# Exact corrected-control hashes retained in compact receipt; future
# reviewed native author recreates every control from original source.
full_cam_hash=h(canon(cp))
cp['full_native_corrected_control_and_projection_proof_sha256']=full_cam_hash
for row in cp['native_corrected_location_key_arrays']:del row['corrected_key_control_points']
result=dict(scope='Actual native source Persian Silk physically consistent camera-axis relief plus independent opaque exterior ground candidate. No source Blender launch or saved revised scene. Original camera and all tree/pressure native assets retained. Corrected camera and one annulus only future separate additive native derivative. Projection and ground ray proof are mathematical/source-native; later actual stock reopen and genuine young/bloom/dry native image review required.',source_master_sha256=out['source_master_sha256'],source_author_sha256=out['source_author_sha256'],source_identity_sha256=out['source_identity_sha256'],source_stock_receipts=out['source_stock_receipts'],prior_actual_ground_audit_source_sha256=sha(prev),prior_exact_ground_kernel_sha256=sha(oldk),prior_exact_ground_and_camera_limit_proof_sha256=sha(oldproof),source_physical_camera_correction_kernel_sha256=PIN,actual_all_prior_native_ground_camera_and_shape_proof_rows_reproduced=True,actual_source_original_camera_name=out['actual_source_profile_camera_name'],actual_source_original_camera_object_curve_sha256=out['actual_source_camera_object_curve_sha256'],actual_source_original_camera_data_curve_sha256=out['actual_source_camera_data_curve_sha256'],actual_original_below_plane_frames=[343,840],actual_original_below_plane_frame_count=498,actual_source_ground_actor=out['actual_source_ground_actor'],actual_source_ground_mesh=out['actual_source_ground_mesh'],actual_source_ground_material=out['actual_source_ground_material'],actual_source_ground_material_graph_sha256=out['actual_original_ground_material_graph_sha256'],actual_source_hidden_prior_floor_restrict_flags=out['actual_source_hidden_prior_floor_restrict_flags'],actual_source_native_relative_soil_shape_proof=out['actual_source_native_relative_soil_shape_proof'],actual_source_plant_clip_bound=summary,actual_corrected_camera_framing_and_ground_ray_proof=cp,actual_corrected_camera_all_840_projection_rows_sha256=h(canon(corrected)),actual_corrected_opaque_exterior_annulus_geometry_proof=geo,actual_opaque_material_proposal=material)
print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',end='')
