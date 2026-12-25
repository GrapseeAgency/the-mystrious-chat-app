"""Future pure all-integer and actual youth→mature cap seating validation.
Uses the already successful exact current native mature cap feasibility;
no source edits, no native execution. Recompute valid targets and evaluate
actual V4.2 supported owner transforms during earlier interpolation; no
branch centerline or stored early source key changes.
"""
from pathlib import Path
import ast,hashlib,json,math,sys
import numpy as np
base=Path(sys.argv[1]);folder=Path(sys.argv[2])
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
audit=folder/'actual_bare_primary_union_shell_audit.py'
candidate=folder/'conservative_mature_primary_cap_seating_candidate.py'
wit=folder/'actual-mature-primary-cap-seating-feasibility.json'
census=folder/'actual_bare_primary_union_shell_audit-compact.json'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'
assert sha(candidate)=='aa3a64d464d39d97083f15c507bf5de568c03fbfd9ce6e01add43aa12d279c09'
assert sha(wit)=='b013b77f079bba7b593f314690f9295e0182127b72425bb94058c6d665f4c4b8'
assert sha(census)=='bb9bf5dcddaa0439777f14af97e1948aab528d4fec83cca1c31f48ba476cfad0'
previous=json.loads(wit.read_text());assert previous['all_mature_cap_key_and_midpoint_tests_passed']
assert previous['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
ap=base/'persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json'
assert sha(ap)=='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
author=json.loads(ap.read_text());W=author['stable_axis_history']
array=base/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
transform=base/'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz'
assert sha(array)=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert sha(transform)=='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
assert author['supported_juvenile_emergence_revision']['exact_transform_archive_sha256']==sha(transform)
ns={'np':np,'math':math,'hashlib':hashlib}
for p,names in [(audit,{'sample','triangles','nearest','classify'}),(candidate,{'at','signed','area_ratio','attempt'})]:
 rows=[x for x in ast.parse(p.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in rows}==names
 exec(compile(ast.Module(body=rows,type_ignores=[]),p.name,'exec'),ns)
faces=[(j*11+k,j*11+(k+1)%11,(j+1)*11+(k+1)%11,(j+1)*11+k)for j in range(12)for k in range(11)]
faces.extend([tuple(range(10,-1,-1)),tuple(12*11+k for k in range(11))]);ns['F']=faces
sample=ns['sample'];tri=ns['triangles'];attempt=ns['attempt'];area_ratio=ns['area_ratio']
def batch_distance(points,t):
 # Vectorized equivalent of exact nearest triangle and closed orientation
 # winding tests, independently checked against single point source samples.
 a,b,c=t[:,0],t[:,1],t[:,2];u=b-a;v=c-a;x=points[:,None,:]-a[None,:,:]
 dot=lambda x,y:np.einsum('...j,...j->...',x,y)
 ul=dot(u,u);vl=dot(v,v);uv=dot(u,v);ux=np.einsum('ptj,tj->pt',x,u);vx=np.einsum('ptj,tj->pt',x,v)
 denom=ul*vl-uv*uv;assert min(denom)>0.
 r=(vl*ux-uv*vx)/denom;s=(ul*vx-uv*ux)/denom
 q=a[None,:,:]+r[:,:,None]*u[None,:,:]+s[:,:,None]*v[None,:,:]
 dr=q-points[:,None,:];d=np.where((r>=0)&(s>=0)&(r+s<=1),dot(dr,dr),np.inf)
 for x0,x1 in ((a,b),(b,c),(c,a)):
  e=x1-x0;x=points[:,None,:]-x0[None,:,:];t0=np.clip(np.einsum('ptj,tj->pt',x,e)/dot(e,e),0.,1.)
  q=x0[None,:,:]+t0[:,:,None]*e[None,:,:];dr=q-points[:,None,:];d=np.minimum(d,dot(dr,dr))
 dist=np.sqrt(np.maximum(0.,np.min(d,axis=1)))
 t0=a[None,:,:]-points[:,None,:];t1=b[None,:,:]-points[:,None,:];t2=c[None,:,:]-points[:,None,:]
 ll=[np.linalg.norm(x,axis=2)for x in (t0,t1,t2)]
 det=dot(t0,np.cross(t1,t2));den=ll[0]*ll[1]*ll[2]+dot(t0,t1)*ll[2]+dot(t1,t2)*ll[0]+dot(t2,t0)*ll[1]
 wind=np.abs(np.sum(2*np.arctan2(det,den),axis=1)/(4*math.pi))
 assert np.all(np.minimum(abs(wind[dist>2.e-6]),abs(wind[dist>2.e-6]-1.))<1.e-5)
 return np.where(wind>.5,-dist,dist)
def skin(ring,parent):
 surfaces=[tri(parent.reshape(-1,3),faces,m)for m in(0,1)]
 return np.maximum(batch_distance(ring,surfaces[0][0]),batch_distance(ring,surfaces[1][0]))
rows=[];prior={x['axis']:x for x in previous['actual_mature_primary_axes']}
with np.load(array,allow_pickle=False)as z,np.load(transform,allow_pickle=False)as U:
 pd=z['axis_0000_dates'];pa=z['axis_0000_rings']
 for i,old in prior.items():
  d=z['axis_%04d_dates'%i];a=z['axis_%04d_rings'%i];target=a.copy()
  t0=U['axis_%04d_dates'%i];g=U['axis_%04d_uniform_scale'%i];L=U['axis_%04d_location'%i]
  born=W[i]['born'];assert born<=425
  # Prior pure feasibility succeeded at these exact current mature source
  # dates. Independent reconstruction checks exact f738 target hash.
  for j,f in enumerate(d):
   if f<451:continue
   p=sample(pd,pa,float(f));r,q=attempt(p,a[j].astype('f8'),W[i]['parent_station'])
   assert r is not None,(i,int(f),q)
   target[j]=r.astype('f4')
   if f==738:assert q=={k:v for k,v in old['actual_f738_candidate'].items()if k!='frame'}
  assert np.array_equal(target[d<451],a[d<451])and np.array_equal(target[:,1:],a[:,1:])
  # Actual original earlier shape keys retain every byte. After previous
  # key at425, interpolation to first edited 451 may move only cap vertices;
  # check exact original vs candidate with actual audited owner transforms.
  failures=[];adult_worst=-1.;transition_extra=-1.;max_mean=0.;max_displacement=0.;min_area=1.
  for f in range(425,841):
   p=sample(pd,pa,f);before=sample(d,a,f);after=sample(d,target,f)
   scale=float(np.interp(f,t0,g));l=np.array([np.interp(f,t0,L[:,j])for j in range(3)])
   if f>=451:assert abs(scale-1.)<1.e-7 and np.max(np.abs(l))<1.e-7
   oldworld=before*scale+l;newworld=after*scale+l
   assert np.array_equal(oldworld[1:],newworld[1:])
   center=float(np.linalg.norm(oldworld[0].mean(0)-newworld[0].mean(0)));max_mean=max(center,max_mean)
   if center>3.e-7:failures.append(dict(frame=f,reason='actual source owner-aware centerline motion',error_m=center))
   move=float(np.max(np.linalg.norm(oldworld[0]-newworld[0],axis=1)));max_displacement=max(max_displacement,move)
   if f==738:
    a0=skin(oldworld[0],p)
    a1=np.array([ns['signed'](q,[tri(p.reshape(-1,3),faces,m)for m in(0,1)])for q in oldworld[0]])
    assert np.max(np.abs(a0-a1))<1.e-9
   clear=skin(newworld[0],p);before_clear=skin(oldworld[0],p)
   q=float(np.max(clear));oldq=float(np.max(before_clear))
   # During juvenile→mature interpolation never increase the worst exposed
   # shell point beyond existing source, rather than invent a fully buried
   # juvenile source cap or edit actual prior living anatomy.
   if f<451:
    transition_extra=max(transition_extra,q-oldq)
    if q-oldq>1.e-4:failures.append(dict(frame=f,reason='interstage original source cap exposure increased',original_m=oldq,candidate_m=q))
   else:
    adult_worst=max(adult_worst,q)
    if q>-.00015:failures.append(dict(frame=f,reason='mature all-integer cap skin clearance',candidate_m=q))
   ar=area_ratio(oldworld,newworld);min_area=min(min_area,ar)
   if ar<.75:failures.append(dict(frame=f,reason='native ring surface triangle area ratio',ratio=ar))
  rows.append(dict(axis=i,source_key_count=len(d),unchanged_original_young_key_count=int(np.sum(d<451)),actual_existing_owner_transform_knots=len(t0),candidate_native_cap_payload_sha256=hashlib.sha256(target[:,0].astype('f4').tobytes()).hexdigest(),all_other_native_ring_payloads_and_young_keys_byte_equal=True,actual_transition_integer_dates=26,actual_mature_integer_dates=390,actual_mature_max_candidate_skin_clearance_m=adult_worst,actual_transition_max_added_skin_exposure_m=transition_extra,actual_max_world_cap_center_delta_m=max_mean,actual_max_world_cap_vertex_displacement_m=max_displacement,actual_min_native_triangle_area_ratio=min_area,failures=failures))
print(json.dumps(dict(scope='Pure exact conservative full integer cap-seat verification against existing native source and actual V4.2 supported transforms. Candidate only first cap ring at mature stored keys, earlier keys unchanged; no native file save, no source edit or optical/fused bark claim.',source_master_sha256=previous['source_master_sha256'],source_author_sha256=previous['source_author_sha256'],actual_original_native_cap_feasibility_sha256=sha(wit),exact_source_transform_archive_sha256=sha(transform),exact_source_ring_archive_sha256=sha(array),actual_all_integer_mature_and_interstage_candidate_axes=rows,actual_all_integer_and_interstage_passed=all(not q['failures']for q in rows)),ensure_ascii=False,indent=2))
