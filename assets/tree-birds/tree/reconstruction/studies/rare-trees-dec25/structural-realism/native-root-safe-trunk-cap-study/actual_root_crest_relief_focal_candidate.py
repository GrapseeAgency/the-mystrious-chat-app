"""Conservative actual existing root crest relief candidate.
The real mature source root-toe exterior audit showed the conical bole
covers all Persian root surfaces above the local loam at the sampled
pose, and leaves few exposed Jacaranda root vertices. Restore only a
low upper root crest where each existing toe reaches the bole/soil
boundary. Root cap, first two rings, lower half, XY, terrain and distal
buried roots remain exact. This is a local pure source candidate, not a
native authored surface, rendered proof or claim of all visible roots.
"""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
folder=base/'structural-realism/actual-root-lateral-source-audit';src=folder/'actual_root_collar_and_lateral_structure_audit.py'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='6799c2df5dcbd0d9492513deaf29c1dc5d5765a205e08026a6bc715c2904eed3'
text=src.read_text();sep='\nwith np.load(npz,allow_pickle=False)as z:';assert text.count(sep)==1
sys.argv=[str(src),str(base),slug];exec(compile(text.split(sep)[0],src.name,'exec'))
pdir=base/'structural-realism/native-root-safe-trunk-cap-study'
patch=pdir/('jacaranda-v33-root-safe-trunk-cap-readable-patch.json'if slug=='jac'else'persian-v42-root-safe-trunk-cap-readable-patch.json')
prior=pdir/'actual-root-exterior-crest-attempt1'/(slug+'-actual-root-exterior-crest.json')
pins={'jac':('4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','706e481cad02a3ef42e5cc1324fff6c4b4b5ddff4052a71dc7d44dff959d9f9d'),'silk':('36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666','ccab5d81ef323ae2e9ec7a7eff4d85186023ec5da181a2c8300774299c1dc1f7')}
assert [sha(patch),sha(prior)]==list(pins[slug]);pt=json.loads(patch.read_text());pr=json.loads(prior.read_text())
assert pt['source_master_sha256']==pr['source_master_sha256']==M and pt['source_author_sha256']==pr['source_author_sha256']==A
assert pr['actual_source_frame']==frame and pr['actual_root_toe_geometry_unchanged']
def h(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def smooth(x):
 u=float(np.clip(x,0.,1.));return u*u*(3.-2.*u)
def candidate_root_crest(original,soil_upper,source_weight=1.):
 """Input actual closed native ring geometry and actual upper soil height
 at each unmodified XY point. Keep basal three and final four rings, all
 XY and untouched lower arc coordinates. Upper Z relief bounded by
 existing local root radius and a taper envelope. Source_weight is the
 actual developmental ramp, not a seasonal animation.
 """
 x=np.asarray(original,dtype='f8');assert x.shape==(13,11,3)
 soil_upper=np.asarray(soil_upper,dtype='f8').reshape(13,11)
 c=x.mean(1);r=np.sqrt(np.mean(np.sum((x-c[:,None,:])**2,axis=2),axis=1));assert np.all(r>0.)
 crest=x[:, :,2].max(1);ti=x[:,:,2].argmax(1);height=crest-soil_upper[np.arange(13),ti]
 caps=np.zeros(13);want=np.zeros(13)
 for j in range(3,9):
  envelope=smooth((j-2)/2.)*(1.-smooth((j-6)/3.))
  # Relative to actual real tissue. No root is enlarged along XY or lifted
  # off its ground. A few mm to 1 cm of crest is enough; larger buried
  # short roots stay under the soil when the physical bound cannot reach.
  caps[j]=min(.025,1.10*r[j])*envelope
  desired=min(.012,max(.003,.43*r[j]))
  want[j]=min(caps[j],max(0.,desired-height[j]))
 # One-ring blending no abrupt saw-tooth ridge, preserving the true
 # maximal local bound and avoiding any distal-tip propagation.
 q=want.copy()
 for j in range(3,9):q[j]=min(caps[j],max(want[j],.45*want[j-1],.45*want[j+1]))
 q*=float(source_weight)
 target=x.copy()
 for j in range(3,9):
  den=crest[j]-c[j,2];assert den>0.
  w=np.maximum(0.,(x[j,:,2]-c[j,2])/den)**2
  target[j,:,2]+=q[j]*w
 target=target.astype('f4')
 assert np.array_equal(target[:3],original[:3])and np.array_equal(target[9:],original[9:])and np.array_equal(target[:,:,:2],original[:,:,:2])
 assert np.array_equal(target[:,:,2][x[:,:,2]<=c[:,None,2]],original[:,:,2][x[:,:,2]<=c[:,None,2]])
 return target,q
def area_floor(old,new,faces):
 a=old.astype('f8').reshape(-1,3);b=new.astype('f8').reshape(-1,3);m=np.any(a!=b,axis=1);f0=1.
 for fan in (0,1):
  ids=[]
  for f in faces:
   q=f if fan==0 else f[1:]+f[:1]
   ids.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
  ids=np.array(ids,dtype='i4');ids=ids[np.any(m[ids],axis=1)]
  if not len(ids):continue
  x=a[ids];y=b[ids];u=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1);v=np.linalg.norm(np.cross(y[:,1]-y[:,0],y[:,2]-y[:,0]),axis=1)
  assert min(u)>0 and np.isfinite(v).all();f0=min(f0,float(np.min(v/u)))
 return f0
with np.load(npz,allow_pickle=False)as z:
 d=z['axis_0000_dates'];v=z['axis_0000_rings'];j=int(np.flatnonzero(d==frame)[0]);rr=next(q for q in pt['actual_source_patch_rows']if q['source_stored_frame']==frame)
 tr=v[j].copy();assert h(tr[0])==rr['exact_original_native_first_ring_float32_sha256'];tr[0,:,2]=np.array(rr['actual_target_new_Z_m'],dtype='f4');assert h(tr[0])==rr['exact_target_native_first_ring_float32_sha256']
 F,_,_=mesh_faces(0,*tr.shape[:2]);P1=[tris2(tr.astype('f8').reshape(-1,3),F,i)for i in (0,1)]
 rows=[]
 for i in roots:
  d=z['axis_%04d_dates'%i];r=sample(d,z['axis_%04d_rings'%i],frame).astype('f4');x=r.astype('f8').reshape(-1,3)
  F,_,_=mesh_faces(i,*r.shape[:2]);soil_levels=np.array([[soil_height(q,t)for t in soiltris]for q in x])
  soil_upper=soil_levels.max(1);soil_lower=soil_levels.min(1)
  b0=np.column_stack([skin_batch(x,p)for p in P1]);oldabove=x[:,2]-soil_upper
  oldext=(b0.min(1)>.0001)&(oldabove>.0001)
  previous=next(q for q in pr['actual_root_exterior_crest_rows']if q['root_axis']==i)
  assert int(oldext.sum())==previous['corrected_exterior_above_soil_vertex_count']
  target,delta=candidate_root_crest(r,soil_upper)
  tx=target.astype('f8').reshape(-1,3);b1=np.column_stack([skin_batch(tx,p)for p in P1]);above=tx[:,2]-soil_upper
  ext=(b1.min(1)>.0001)&(above>.0001)
  # Reject turning a wholly buried short toe into arbitrary ornament.
  # There must be a demonstrable actual source exterior crest gain.
  gain=int(ext.sum())-int(oldext.sum())
  oldheight=float(oldabove[oldext].max())if oldext.any()else 0.
  newheight=float(above[ext].max())if ext.any()else 0.
  if gain<=0 and newheight<=oldheight+.001:
   target=r.copy();delta=np.zeros(13);tx=x.copy();b1=b0.copy();above=oldabove.copy();ext=oldext.copy();gain=0;newheight=oldheight
  assert not np.any(ext[:33]&~oldext[:33])and not np.any(ext[99:]&~oldext[99:])
  assert np.array_equal(target[:3],r[:3])and np.array_equal(target[9:],r[9:])and np.array_equal(target[:,:,:2],r[:,:,:2])
  lower=(tx[:,2]<soil_lower-.0002).reshape(13,11)
  # Every changed source ring retains a buried underside under both soil
  # triangulations. No floating root or above-grade cap.
  changed=np.any(target!=r,axis=(1,2));assert np.all(lower[changed].any(1))
  ar=area_floor(r,target,F);assert ar>=.75
  rows.append(dict(root_axis=i,actual_old_exterior_above_soil_count=int(oldext.sum()),actual_candidate_exterior_above_soil_count=int(ext.sum()),actual_old_crest_height_m=oldheight,actual_candidate_crest_height_m=newheight,actual_changed_ring_ids=np.flatnonzero(changed).tolist(),actual_candidate_per_ring_crest_delta_m=delta.tolist(),actual_candidate_ext_rings=[j for j in range(13)if np.any(ext[j*11:(j+1)*11])],actual_max_source_vertex_z_lift_m=float(np.max(tx[:,2]-x[:,2])),actual_affected_native_triangle_area_ratio_floor=ar,actual_root_cap_and_distal_and_lower_xy_exact=True,actual_each_changed_ring_still_has_buried_underside=True,actual_old_root_key_sha256=h(r),actual_candidate_root_key_sha256=h(target)))
 print(json.dumps(dict(scope='Actual focal pure source root crest geometry candidate, not native author. Preserve exact root caps, first three rings, buried distal rings9–12, lower arc XY and soil. Exterior root improvement measured against both actual corrected trunk and pressure soils; full-age collision and optical acceptance pending.',source_master_sha256=M,source_author_sha256=A,actual_source_frame=frame,actual_source_original_root_exterior_audit_sha256=sha(prior),actual_source_root_foot_patch_sha256=sha(patch),actual_reference_root_candidate_rows=rows,actual_original_eligible_exterior_above_soil_vertex_count=sum(q['actual_old_exterior_above_soil_count']for q in rows),actual_candidate_eligible_exterior_above_soil_vertex_count=sum(q['actual_candidate_exterior_above_soil_count']for q in rows),actual_changed_root_count=sum(bool(q['actual_changed_ring_ids'])for q in rows),all_focal_root_caps_lower_and_distal_preserved=True),ensure_ascii=False,separators=(',',':')))
