"""Jacaranda actual native trunk-foot disc burial with measured interval
soil-floor correction before independent all-840 root/geometry validation.
Source relative bed keys, all old root and cambial source preserved. Only
first trunk ring Z is eligible. No native scene edit or optical claim.
"""
from pathlib import Path
import ast,hashlib,json,sys,math
import numpy as np
assert len(sys.argv)==2
base=Path(sys.argv[1]);slug='jac'
d=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study'
src=d/'audit_actual_bed_and_camera_rays.py';gk=d/'opaque_continued_bed_kernel.py';prior=d/('jacaranda-v33-actual-opaque-bed-candidate-proof.json'if slug=='jac'else'persian-v42-actual-bed-and-camera-limit-proof.json')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
assert sha(src)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c' and sha(gk)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798'
assert sha(prior)==('b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4'if slug=='jac'else'a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad')
s=src.read_text();sep="\nif slug=='jac':\n fix=";assert s.count(sep)==1
sys.argv=[str(src),str(base),slug,str(gk)]
G={};exec(compile(s.split(sep)[0],src.name,'exec'),G)
old=json.loads(prior.read_text());assert all(old[k]==v for k,v in G['out'].items())
M=G['M'];A=G['A'];W=G['auth']['stable_axis_history']
# Existing closed native trunk and root topology from current same source.
# Independent stock source proof all prior required position rings retained.
npz=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
assert sha(npz)==('1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'if slug=='jac'else'2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
assert G['auth']['supported_juvenile_emergence_revision']['maximum_actual_adult_world_matrix_difference']==0.
# Reuse exact source-tested pure shell distance functions, not native calls.
directory=base/'structural-realism/persian-v42-bare-union-source-audit'
audit=directory/'actual_bare_primary_union_shell_audit.py';ver=directory/'verify_primary_cap_seating_all_integer_interstage.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(ver)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
ns={'np':np,'math':math}
for p,names in [(audit,{'sample','triangles'}),(ver,{'batch_distance'})]:
 rows=[x for x in ast.parse(p.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names]
 assert {x.name for x in rows}==names;exec(compile(ast.Module(body=rows,type_ignores=[]),p.name,'exec'),ns)
sample=ns['sample'];tri=ns['triangles'];dist=ns['batch_distance']
rfaces=[(j*11+k,j*11+(k+1)%11,(j+1)*11+(k+1)%11,(j+1)*11+k)for j in range(12)for k in range(11)];rfaces.extend([tuple(range(10,-1,-1)),tuple(12*11+k for k in range(11))])
# Verify actual wood mesh loop topology for all seven axes, not merely
# use an assumed ideal cylinder.
OB,ME,ID,CD,CL=(G['T'][k]for k in ('Object','Mesh','ID','CustomData','CustomDataLayer'))
raw=G['raw'];by=G['by'];val=G['val'];iv=G['ints'];txt=G['txt'];objs=G['objs']
def exact_faces(i):
 o=objs[W[i]['native_object']];m=by[val(o,OB,'*data')];nv,nf,nl=iv(m,ME,'totvert'),iv(m,ME,'totpoly'),iv(m,ME,'totloop');assert nv==143
 z0=ME['fields']['ldata']['offset'];q=by[val(m,CD,'*layers',shift=z0)];L=[]
 for j in range(iv(m,CD,'totlayer',z0)):
  a=j*CL['sdna_size']
  if txt(q,CL,'name[68]',a)=='.corner_vert':
   assert iv(q,CL,'type',a)==11;db=by[val(q,CL,'*data',shift=a)];assert db['length']==nl*4;L.append(np.frombuffer(raw,dtype='<i4',count=nl,offset=db['off']))
 assert len(L)==1;l=L[0];db=by[val(m,ME,'*poly_offset_indices')];assert db['length']==4*(nf+1)
 off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=db['off']);F=[tuple(l[off[j]:off[j+1]].tolist())for j in range(nf)];assert F==rfaces
 return h(l),h(off)
roots=[i for i,w in enumerate(W)if 'root toe'in w['native_object']]
assert roots==list(range(1,7))
topology={str(i):exact_faces(i)for i in [0]+roots}
# Exact source shape-key pressure bed interpolation. Surface position
# Z at any XY is linear inside each chosen native triangle.
basis=G['basis'].astype('f8');press=G['pressure'].astype('f8');assert np.array_equal(basis[:,:2],press[:,:2])
weights=G['relief_weight'];faces=G['faces'];soil_rows=[]
for mode in (0,1):
 fs=[]
 for f in faces:
  q=f if mode==0 else f[1:]+f[:1];fs.extend((q[0],q[k],q[k+1])for k in range(1,len(q)-1))
 ix=np.asarray(fs,dtype='i4');xy=basis[ix,:2];lo=xy.min(1);hi=xy.max(1)
 z=basis[ix,2];dz=(press-basis)[ix,2]
 # All root caps near the original tree base; cull far irrelevant
 # triangles conservatively once, and verify every query has coverage.
 keep=np.all((lo<=1.5)&(hi>=-1.5),axis=1)
 xy=xy[keep];lo=lo[keep];hi=hi[keep];z=z[keep];dz=dz[keep]
 aa=xy[:,0];bb=xy[:,1]-aa;cc=xy[:,2]-aa;den=bb[:,0]*cc[:,1]-bb[:,1]*cc[:,0];assert min(den)>0.
 soil_rows.append((xy,lo,hi,z,dz,aa,bb,cc,den))
def soil_floor_bounds(x,w):
 lo=np.min(x[:,:2],axis=0);hi=np.max(x[:,:2],axis=0);mins=[];maxs=[]
 assert np.max(np.abs(x[:,:2]))<1.4
 for xy,tl,th,z,dz,*_ in soil_rows:
  use=np.all((tl<=hi+1.e-10)&(th>=lo-1.e-10),axis=1);assert np.any(use)
  values=z[use]+w*dz[use];mins.append(float(values.min()));maxs.append(float(values.max()))
 return min(mins),max(maxs)
def soil_at_points(x,w):
 assert np.max(np.abs(x[:,:2]))<1.4
 result=[]
 for xy,tl,th,z,dz,a,b,c,det in soil_rows:
  q=x[:,None,:2]-a[None,:,:]
  u=(q[:,:,0]*c[:,1]-q[:,:,1]*c[:,0])/det
  v=(b[:,0]*q[:,:,1]-b[:,1]*q[:,:,0])/det
  mask=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
  assert np.all(mask.any(axis=1))
  zz=z+w*dz;p=zz[:,0]+u*(zz[:,1]-zz[:,0])+v*(zz[:,2]-zz[:,0])
  zmin=np.where(mask,p,np.inf).min(axis=1);zmax=np.where(mask,p,-np.inf).max(axis=1)
  assert np.max(zmax-zmin)<1.e-7
  result.append((zmin+zmax)*.5)
 return np.minimum(*result),np.maximum(*result)
def closed_triangles(r,mode):
 out=[]
 for f in rfaces:
  q=f if mode==0 else f[1:]+f[:1]
  out.extend((q[0],q[k],q[k+1])for k in range(1,len(q)-1))
 ids=np.asarray(out,dtype='i4');t=r.reshape(-1,3)[ids]
 return ids,t
def areas(before,after):
 if np.array_equal(before,after):return 1.
 # Only triangles incident to the modified first cap can change.
 # Original distant/latent tip degeneracy must not contaminate or
 # mask the actual modified-root area proof. Every unaffected vertex
 # and face is byte-equal by construction.
 assert np.array_equal(before[1:],after[1:])
 ratios=[]
 for k in (0,1):
  ids,a=closed_triangles(before,k);j,b=closed_triangles(after,k);assert np.array_equal(ids,j)
  use=np.any(ids<11,axis=1);a=a[use];b=b[use]
  A=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);B=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)
  assert np.min(A)>1.e-20 and np.isfinite(B).all()
  ratios.append(float(np.min(B/A)))
 return min(ratios)
def signed_shell_robust(points,r,mode):
 # Actual source mature/juvenile parent with possible latent zero-area
 # distal triangles. Zero-area triangles contribute exactly zero surface
 # area; use all actual positive area triangles, no fabricated cap.
 _,t=closed_triangles(r,mode)
 u=t[:,1]-t[:,0];v=t[:,2]-t[:,0]
 cr=np.cross(u,v);det0=np.einsum('ij,ij->i',cr,cr)
 use=det0>0.;assert np.count_nonzero(use)>.5*len(t)
 t=t[use];a,b,c=t[:,0],t[:,1],t[:,2];u=b-a;v=c-a;x=points[:,None,:]-a
 dot=lambda x,y:np.einsum('...j,...j->...',x,y)
 ul=dot(u,u);vl=dot(v,v);uv=dot(u,v);ux=np.einsum('ptj,tj->pt',x,u);vx=np.einsum('ptj,tj->pt',x,v)
 denom=det0[use];r=(vl*ux-uv*vx)/denom;s=(ul*vx-uv*ux)/denom
 q=a[None,:,:]+r[:,:,None]*u[None,:,:]+s[:,:,None]*v[None,:,:]
 dr=q-points[:,None,:];d=np.where((r>=0)&(s>=0)&(r+s<=1),dot(dr,dr),np.inf)
 for x0,x1 in ((a,b),(b,c),(c,a)):
  e=x1-x0;z=points[:,None,:]-x0
  norm=dot(e,e);t0=np.divide(np.einsum('ptj,tj->pt',z,e),norm,out=np.zeros(z.shape[:2]),where=norm>0.)
  t0=np.clip(t0,0.,1.);q=x0+t0[:,:,None]*e[None,:,:];dr=q-points[:,None,:];d=np.minimum(d,dot(dr,dr))
 dist=np.sqrt(np.maximum(0.,np.min(d,axis=1)))
 t0=a-points[:,None,:];t1=b-points[:,None,:];t2=c-points[:,None,:];ls=[np.linalg.norm(q,axis=2)for q in (t0,t1,t2)]
 det=dot(t0,np.cross(t1,t2));den=ls[0]*ls[1]*ls[2]+dot(t0,t1)*ls[2]+dot(t1,t2)*ls[0]+dot(t2,t0)*ls[1]
 wind=np.abs(np.sum(2*np.arctan2(det,den),axis=1)/(4*math.pi))
 assert np.all(np.minimum(abs(wind[dist>2.e-6]),abs(wind[dist>2.e-6]-1.))<1.e-5)
 return np.where(wind>.5,-dist,dist)
def max_skin(points,p):
 return np.maximum(signed_shell_robust(points,p,0),signed_shell_robust(points,p,1))
def candidate(r,w,interval_floor=None):
 x=r[0].astype('f8');target=x.copy();floor,roof=soil_floor_bounds(x,w)
 if interval_floor is not None:floor=min(floor,float(interval_floor))
 center=x.mean(0);rad=float(np.sqrt(np.mean(np.sum((x-center)**2,axis=1))))
 margin=min(.0015,max(.0002,.02*rad));bound=floor-margin
 z=x[:,2];lim=min(.04,.18*rad)
 info=dict(conservative_min_actual_soil_footprint_height_m=floor,original_cap_max_clearance_above_conservative_floor_m=float(z.max()-floor),required_cap_burial_margin_m=margin,original_cap_centroid_z_m=float(center[2]),bounded_single_vertex_Z_displacement_m=lim)
 if z.max()<=bound:return r.copy(),dict(info,changed=False,actual_candidate_max_Z_displacement_m=0.,actual_candidate_centroid_residual_m=0.,min_triangle_area_ratio=1.)
 if center[2]>bound+1.e-9:return None,dict(info,reason='Original trunk cap centroid above strict whole-footprint burial bound; cannot preserve material center')
 target[:,2]=np.minimum(z,bound);need=float(np.sum(z-target[:,2]))
 free=z<bound;capac=np.where(free,np.minimum(bound-z,lim),0.)
 if capac.sum()<need*1.015:return None,dict(info,reason='Insufficient truly buried cap vertices for unchanged centroid',needed_Z_counterbalance_m=need,total_safe_counterbalance_m=float(capac.sum()))
 target[:,2]+=capac*(need/capac.sum())
 y=r.copy();y[0]=target.astype('f4')
 assert np.array_equal(y[0,:,:2],r[0,:,:2])and np.array_equal(y[1:],r[1:])
 move=float(np.max(np.abs(y[0,:,2].astype('f8')-z)));err=float(np.linalg.norm(y[0].astype('f8').mean(0)-center))
 ar=areas(r.astype('f8'),y.astype('f8'))
 if move>lim+1.e-7 or err>2.e-7 or y[0,:,2].max()>bound+2.e-7 or ar<.75:return None,dict(info,reason='Bounded displacement/centroid/actual polygon area gate',max_Z_shift_m=move,centroid_residual_m=err,min_area_ratio=ar)
 return y,dict(info,changed=True,actual_candidate_max_Z_displacement_m=move,actual_candidate_centroid_residual_m=err,min_triangle_area_ratio=ar,candidate_cap_payload_sha256=h(y[0]))
with np.load(npz,allow_pickle=False)as z:
 d=z['axis_0000_dates'];old=z['axis_0000_rings'];assert old.shape[1:]==(13,11,3)
 target=old.copy();key_rows=[];fails=[]
 for j,f in enumerate(d):
  x,rec=candidate(old[j],weights[int(f)-1]);key_rows.append(dict(source_native_key_frame=int(f),**rec))
  if x is None:fails.append(dict(frame=int(f),**rec))
  else:target[j]=x
 # Initial pure geometry prepass finds only actual interstage failures.
 # Tighten the real terrain lower bound of both endpoints of each
 # failing interval (same policy as verified Persian f380/f401 fix).
 # Do not invent a broader global lowering or change untouched keys.
 initial=target.copy();initial_exposure=[];floors=[]
 for f in range(1,841):
  r0=sample(d,old,f);n0=sample(d,initial,f);floor,roof=soil_floor_bounds(r0[0],weights[f-1]);floors.append(floor)
  initial_exposure.append(float(n0[0,:,2].max()-floor))
 initial_bad=[f for f,x in enumerate(initial_exposure,1)if x>-.00008]
 intervals={};override={}
 for f in initial_bad:
  j=int(np.searchsorted(d,f,side='right'))-1
  if j>=len(d)-1:continue
  a,b=int(d[j]),int(d[j+1])
  if f==a:continue # a true failed stored key cannot be hidden by interpolation changes
  m0=min(floors[a-1:b]);intervals[(a,b)]=float(m0)
  for k in (j,j+1):override[k]=min(override.get(k,float('inf')),m0)
 stricter=[]
 for j,floor in sorted(override.items()):
  f=int(d[j]);r,info=candidate(old[j],weights[f-1],floor)
  if r is None:fails.append(dict(frame=f,reason='Stricter measured interval key could not preserve source center',detail=info))
  else:
   target[j]=r;stricter.append(dict(source_native_key_frame=f,actual_derived_interval_floor_m=floor,initial_candidate_key_sha256=h(initial[j,0]),corrected_candidate_key_sha256=h(r[0]),actual_corrected_geometry=info))
 assert np.array_equal(target[:,:, :, :2],old[:,:,:,:2])and np.array_equal(target[:,1:],old[:,1:])
 rt={i:(z[f'axis_{i:04d}_dates'],z[f'axis_{i:04d}_rings'])for i in roots}
 old_exposure=[];new_exposure=[];worsened=[];root_counts=[];root_unchanged_axes_checked=0;minarea=1.;maxcent=0.;maxdisp=0.;maxgap=0.;danger=[]
 for f in range(1,841):
  w=weights[f-1];r=sample(d,old,f);n=sample(d,target,f);floor,roof=soil_floor_bounds(r[0],w)
  old_exposure.append(float(r[0,:,2].max()-floor));new_exposure.append(float(n[0,:,2].max()-floor))
  # Whole cap triangulated surface lower than conservative minimum actual
  # terrain vertex over its entire XY footprint, not merely its corners.
  if new_exposure[-1]>-.00008:fails.append(dict(frame=f,reason='Actual interpolated whole-footprint cap burial gate',candidate_max_clearance_m=new_exposure[-1]))
  cen=np.linalg.norm(n[0].mean(0)-r[0].mean(0));maxcent=max(maxcent,float(cen));maxdisp=max(maxdisp,float(np.max(np.abs(n[0,:,2]-r[0,:,2]))))
  if cen>3.e-7:fails.append(dict(frame=f,reason='Original trunk attachment material center moved',error_m=float(cen)))
  ar=areas(r,n);minarea=min(minarea,ar)
  if ar<.75:fails.append(dict(frame=f,reason='Actual source/interpolated trunk triangle area ratio',ratio=ar))
  O=r.mean(1);N=n.mean(1);OR=np.sqrt(np.mean(np.sum((r-O[:,None,:])**2,axis=2),axis=1));NR=np.sqrt(np.mean(np.sum((n-N[:,None,:])**2,axis=2),axis=1))
  toes={i:sample(*rt[i],f) for i in roots}
  # One genuine shared soil and parent-shell batch per scene date.
  # Exact same per-root gates; no threshold relaxation or skipped
  # modified geometry. This avoids recomputing six identical parent
  # triangle arrays and repeated soil triangle coordinate arrays.
  allcap=np.concatenate([toes[i][0]for i in roots],axis=0)
  lo,hi=soil_at_points(allcap,w);above=allcap[:,2]>lo+2.e-6
  same=np.array_equal(r,n)
  aa=np.zeros(len(allcap));bb=aa.copy()
  if not same and np.any(above):
   aa[above]=max_skin(allcap[above],r);bb[above]=max_skin(allcap[above],n)
  for ix,i in enumerate(roots):
   toe=toes[i];u0=slice(ix*11,(ix+1)*11);av=above[u0]
   if same:
    root_unchanged_axes_checked+=1
   elif np.any(av):
    a=aa[u0][av];b=bb[u0][av]
    oldout=a>2.e-6;newout=b>2.e-6
    if np.any(newout&~oldout)or float(np.max(np.maximum(0.,b)-np.maximum(0.,a)))>1.e-4:
     worsened.append(dict(frame=f,root_axis=i,original_above_soil_cap_outside_count=int(np.count_nonzero(oldout)),candidate_above_soil_cap_outside_count=int(np.count_nonzero(newout)),max_original_parent_skin_distance_m=float(a.max()),max_candidate_parent_skin_distance_m=float(b.max())))
    root_counts.append([f,i,int(np.count_nonzero(av)),int(np.count_nonzero(oldout)),int(np.count_nonzero(newout))])
   t=float(W[i]['parent_station'])*12;j=min(11,int(t));u=t-j;os=O[j]*(1-u)+O[j+1]*u;ns=N[j]*(1-u)+N[j+1]*u
   oldrad=OR[j]*(1-u)+OR[j+1]*u;newrad=NR[j]*(1-u)+NR[j+1]*u
   a0=toe[0].mean(0);gap=max(0.,np.linalg.norm(a0-os)-oldrad);gap1=max(0.,np.linalg.norm(a0-ns)-newrad);maxgap=max(maxgap,float(gap1-gap))
   if gap1-gap>1.e-4:danger.append(dict(frame=f,root_axis=i,original_source_radius_margin_gap_m=float(gap),candidate_gap_m=float(gap1)))
   assert np.linalg.norm(os-ns)<3.e-7
 scope='Pure actual source conservative trunk-foot cap Z-only feasibility. Exact actual native relative soil pressure key, original trunk and six actual root toe ring arrays. Whole cap under conservative actual terrain footprint floor if pass; no optical/fused bark claim. All 840 source integers tested; native author still pending.'
 import hashlib,json
 report=dict(scope=scope,source_species=G['auth']['species'],source_master_sha256=M,source_author_sha256=A,exact_current_ground_witness_sha256=sha(prior),exact_native_ring_archive_sha256=sha(npz),actual_original_ground_relative_key_and_clock_untouched=True,actual_trunk_and_root_native_topology_hashes=topology,actual_trunk_native_source_key_count=len(d),actual_original_trunk_first_ring_payload_sha256=h(old[:,0]),candidate_first_ring_payload_sha256=h(target[:,0]),actual_all_source_noncap_positions_and_cap_xy_exact=True,actual_candidate_modified_stored_key_count=int(sum(not np.array_equal(target[j,0],old[j,0])for j in range(len(d)))),actual_candidate_initial_stored_key_rows=key_rows,actual_initial_cap_geometry_bad_integer_frames=initial_bad,actual_measured_interval_floor_rows=[dict(source_native_key_interval=list(k),minimum_actual_conservative_soil_floor_m=v)for k,v in sorted(intervals.items())],actual_stricter_source_key_rows=stricter,actual_stricter_candidate_key_values_changed_count=sum(x['initial_candidate_key_sha256']!=x['corrected_candidate_key_sha256']for x in stricter),actual_all_source_integer_frames=840,actual_source_original_worst_cap_clearance_above_conservative_soil_floor_m=max(old_exposure),actual_candidate_worst_cap_clearance_above_conservative_soil_floor_m=max(new_exposure),actual_source_original_frames_with_possible_cap_exposure_count=sum(x>0. for x in old_exposure),actual_candidate_frames_with_possible_cap_exposure_count=sum(x>0. for x in new_exposure),actual_source_original_exposure_range_frames=[i+1 for i,x in enumerate(old_exposure)if x>0],actual_candidate_min_trunk_triangle_area_ratio=minarea,actual_candidate_max_centroid_residual_m=maxcent,actual_candidate_max_single_vertex_vertical_shift_m=maxdisp,actual_root_cap_above_soil_changed_frame_axis_checks_count=len(root_counts),actual_root_frame_axes_parent_shell_byte_equal_cases=root_unchanged_axes_checked,actual_root_cap_above_soil_frame_axis_checks_digest=hashlib.sha256(json.dumps(root_counts,separators=(',',':')).encode()).hexdigest(),actual_original_root_cap_above_soil_parent_outside_point_frame_total=sum(x[3]for x in root_counts),actual_candidate_root_cap_above_soil_parent_outside_point_frame_total=sum(x[4]for x in root_counts),actual_max_added_root_parent_radius_margin_gap_m=maxgap,actual_root_above_soil_cap_added_exposure_failures=worsened,actual_root_parent_radius_margin_failures=danger,actual_candidate_shape_clearance_failures=fails,actual_all_root_safe_trunk_cap_feasibility_passed=not(fails or worsened or danger))
 print(json.dumps(report,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False))
