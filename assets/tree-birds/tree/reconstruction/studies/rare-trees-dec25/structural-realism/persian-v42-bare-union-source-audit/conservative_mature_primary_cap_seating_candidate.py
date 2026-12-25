"""Actual-source conservative mature primary cap-seating feasibility.
No mesh edit, no native run, no opaque output. Only potential first-cap ring
redistribution preserving its centroid and all other original wood ring
vertices. Two exact native polygon-loop shell triangulations; actual optics
must determine whether a cap-seat correction is useful.
"""
from pathlib import Path
import ast,hashlib,json,math,sys
import numpy as np
base=Path(sys.argv[1]);st=Path(sys.argv[2])
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=st/'actual_bare_primary_union_shell_audit.py';wit=st/'actual_bare_primary_union_shell_audit-compact.json'
assert sha(src)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'
assert sha(wit)=='bb9bf5dcddaa0439777f14af97e1948aab528d4fec83cca1c31f48ba476cfad0'
w=json.loads(wit.read_text());assert w['native_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert w['source_frame']==738 and w['actual_primary_nonroot_branches']==12
# Reuse only exact reviewed pure triangle/shell functions, not its earlier
# top-level native file survey. No arbitrary source execution.
names={'sample','triangles','nearest','classify'}
parts=[x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names]
assert {x.name for x in parts}==names
ns={'np':np,'math':math};exec(compile(ast.Module(body=parts,type_ignores=[]),src.name,'exec'),ns)
sample=ns['sample'];triangles=ns['triangles'];classify=ns['classify']
array=base/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
assert sha(array)=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
M=w['native_master_sha256'];A=w['native_author_sha256']
ap=base/'persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json'
assert sha(ap)==A
author=json.loads(ap.read_text());assert author['supported_juvenile_emergence_revision']['maximum_actual_adult_world_matrix_difference']==0.
W=author['stable_axis_history'];primary=[q['axis']for q in w['actual_primary_bare_union_rows']if q['actual_primary_class']=='mature_crown_scaffold']
assert len(primary)==7 and 246 in primary
F=[(j*11+k,j*11+(k+1)%11,(j+1)*11+(k+1)%11,(j+1)*11+k)for j in range(12)for k in range(11)]
F.extend([tuple(range(10,-1,-1)),tuple(12*11+k for k in range(11))])
def at(a,t):
 u=float(t)*(len(a)-1);i=min(len(a)-2,int(u));return a[i]*(1-u+i)+a[i+1]*(u-i)
def signed(p,surfaces):
 d=[]
 for t,n,_ in surfaces:
  inside,dist,_=classify(p,t,n);d.append(-dist if inside else dist)
 return max(d)
def area_ratio(before,after):
 z=[]
 for mode in (0,1):
  a,_,_=triangles(before.reshape(-1,3),F,mode);b,_,_=triangles(after.reshape(-1,3),F,mode)
  def area(x):return np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)
  v=area(b)/area(a);assert np.isfinite(v).all()
  z.append(float(v.min()))
 return min(z)
def attempt(parent,child,station):
 surfaces=[triangles(parent.reshape(-1,3),F,k)for k in (0,1)]
 ring=child[0].astype('f8');centroid=ring.mean(0);target=ring.copy();seat=at(parent.mean(1),station)
 orig=np.array([signed(v,surfaces)for v in ring]);margin=.00045
 # Keep this fully conservative. Do not change an already well-buried cap.
 if np.max(orig)<=-margin:return child.copy(),dict(changed=False,original_max_skin_clearance_m=float(np.max(orig)),candidate_max_skin_clearance_m=float(np.max(orig)),centroid_residual_m=0.,max_vertex_shift_m=0.,minimum_triangle_area_ratio=1.)
 # Cap vertex displacement remains <= 15% original mean cap radius and
 # 12 millimetres. No global collar expansion, no moved branch axis.
 radius=float(np.sqrt(np.mean(np.sum((ring-centroid)**2,axis=1))))
 cap=min(.012,.15*radius)
 changed=np.flatnonzero(orig>-margin)
 for i in changed:
  ray=seat-ring[i];dist=float(np.linalg.norm(ray));assert dist>0.
  q=ring[i]+ray*min(1.,cap/dist)
  if signed(q,surfaces)>-margin:return None,dict(reason='bounded inward cap move cannot bury actual exposed vertex',vertex=int(i),actual_offending_skin_clearance_m=float(orig[i]),shift_limit_m=cap)
  lo=0.;hi=min(1.,cap/dist)
  for _ in range(18):
   u=(lo+hi)*.5
   if signed(ring[i]+ray*u,surfaces)<=-margin:hi=u
   else:lo=u
  target[i]=ring[i]+ray*hi
 # Counterbalance the total displacement only among genuinely deeper
 # original cap vertices, whose two triangle shell tests admit that move.
 correction=-np.sum(target-ring,axis=0);length=float(np.linalg.norm(correction));free=sorted(set(range(11))-set(changed))
 if length>1.e-12:
  d=correction/length;capacity=[]
  for i in free:
   if signed(ring[i],surfaces)>-margin:capacity.append(0.);continue
   if signed(ring[i]+d*cap,surfaces)<=-margin:capacity.append(cap);continue
   lo=0.;hi=cap
   for _ in range(18):
    u=(lo+hi)*.5
    if signed(ring[i]+d*u,surfaces)<=-margin:lo=u
    else:hi=u
   capacity.append(lo)
  total=float(sum(capacity))
  if total<length*1.05:return None,dict(reason='insufficient genuinely buried cap vertices to retain original centroid',need_centroid_counterbalance_m=length,total_safe_counterbalance_m=total)
  for i,c in zip(free,capacity):target[i]+=correction*(c/total)
 assert np.linalg.norm(target.mean(0)-centroid)<1.e-10
 out=child.copy();out[0]=target.astype('f4').astype('f8')
 if np.max(np.linalg.norm(out[0]-ring,axis=1))>cap+1.e-7:return None,dict(reason='float32 cap displacement exceeded bounded correction')
 signed_after=[signed(v,surfaces)for v in out[0]];cent=float(np.linalg.norm(out[0].mean(0)-centroid))
 assert cent<2.e-7 and np.array_equal(out[1:],child[1:])
 ar=area_ratio(child,out)
 if max(signed_after)>-.00025 or ar<.75:return None,dict(reason='candidate native polygon skin clearance or triangle area gate',candidate_max_skin_clearance_m=float(max(signed_after)),minimum_triangle_area_ratio=ar)
 return out,dict(changed=True,original_max_skin_clearance_m=float(np.max(orig)),candidate_max_skin_clearance_m=float(max(signed_after)),centroid_residual_m=cent,max_vertex_shift_m=float(np.max(np.linalg.norm(out[0]-ring,axis=1))),minimum_triangle_area_ratio=ar,changed_ring_vertex_count=int(np.count_nonzero(np.any(out[0]!=ring,axis=1))),first_cap_candidate_float32_sha256=hashlib.sha256(out[0].astype('f4').tobytes()).hexdigest())
out=[]
with np.load(array,allow_pickle=False)as z:
 pd=z['axis_0000_dates'];pa=z['axis_0000_rings'];dates=pd[pd>=451]
 # Exact current bare proof and all supported mature keys; no candidate
 # alteration prior to f451, no source array write. Midpoint checks detect
 # interpolation-only cap escape. Entire young transition not claimed.
 for i in primary:
  d=z['axis_%04d_dates'%i];a=z['axis_%04d_rings'%i];assert np.array_equal(d[d>=451],dates)
  rows=[];states={};failures=[]
  for f in dates:
   p=sample(pd,pa,int(f));c=sample(d,a,int(f));target,q=attempt(p,c,W[i]['parent_station'])
   if target is None:failures.append(dict(frame=int(f),**q));continue
   states[int(f)]=target;rows.append(dict(frame=int(f),**q))
  mids=[]
  if len(states)==len(dates):
   for f,g in zip(dates[:-1],dates[1:]):
    mid=(int(f)+int(g))/2.;p=sample(pd,pa,mid);a0=sample(d,a,mid)
    c=(states[int(f)]+states[int(g)])*.5
    surfaces=[triangles(p.reshape(-1,3),F,k)for k in(0,1)]
    s=max(signed(v,surfaces)for v in c[0]);e=float(np.linalg.norm(c[0].mean(0)-a0[0].mean(0)))
    if s>-.00015 or e>2.e-7:failures.append(dict(frame=mid,reason='intermediate interpolation cap-seat gate',max_skin_clearance_m=s,centroid_residual_m=e))
    mids.append(dict(frame=mid,maximum_candidate_skin_clearance_m=s,centroid_residual_m=e))
  out.append(dict(axis=i,existing_native_parent_material_station=W[i]['parent_station'],actual_mature_stored_source_dates=len(dates),candidate_key_successful_dates=len(states),candidate_modified_dates=sum(q['changed']for q in rows),candidate_failed_dates=failures,all_candidate_mature_key_and_midpoints_passed=(not failures and len(states)==len(dates)),actual_f738_candidate=next((q for q in rows if q['frame']==738),None),actual_mature_source_key_original_max_skin_clearance_m=max([q['original_max_skin_clearance_m']for q in rows]or [0.]),candidate_max_displacement_m=max([q['max_vertex_shift_m']for q in rows]or [0.]),candidate_max_centroid_residual_m=max([q['centroid_residual_m']for q in rows]or [0.]),candidate_minimum_triangle_area_ratio=min([q['minimum_triangle_area_ratio']for q in rows]or [1.]),actual_candidate_midpoint_count=len(mids),candidate_max_midpoint_skin_clearance_m=max([q['maximum_candidate_skin_clearance_m']for q in mids]or [0.])))
print(json.dumps(dict(scope='Actual pure conservative cap-seating feasibility; separate optional candidate only, no authored output or render. Every other original branch vertex/ring unchanged, local cap centroid retained and two triangulations tested. Original earlier growth source intact; actual all-integer/interstage joint check and optical review still needed before any native author.',source_master_sha256=M,source_author_sha256=A,exact_native_shell_audit_sha256=sha(wit),source_stored_rings_sha256=sha(array),actual_mature_primary_axes=out,all_mature_cap_key_and_midpoint_tests_passed=all(q['all_candidate_mature_key_and_midpoints_passed']for q in out)),ensure_ascii=False,separators=(',',':')))
