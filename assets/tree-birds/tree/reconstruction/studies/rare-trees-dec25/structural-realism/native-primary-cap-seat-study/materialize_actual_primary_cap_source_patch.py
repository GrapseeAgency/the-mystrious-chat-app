"""Pure actual source mature-primary branch-cap feasibility and readable
native patch payload for Jacaranda, exact existing Persian cap replay.
No native execution, no mesh/scene save, no invented new branch support.
For each source axis, current local cap exposure must be replayed; only
first-ring mature stored coordinates may be edited. Every all-integer
mature and earlier interpolation, exact owner transforms, centroid,
surface clearance and positive affected triangle area remain gated.
"""
from pathlib import Path
import ast,hashlib,json,math,sys
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('silk','jac')
f=base/'structural-realism/persian-v42-bare-union-source-audit'
audit=f/'actual_bare_primary_union_shell_audit.py';candidate=f/'conservative_mature_primary_cap_seating_candidate.py';inter=f/'verify_primary_cap_seating_all_integer_interstage.py'
assert sha(audit)=='eb8e324f73547cb669d963119d1c4bb13e509a586430da56e9da424192fae658'and sha(candidate)=='aa3a64d464d39d97083f15c507bf5de568c03fbfd9ce6e01add43aa12d279c09'and sha(inter)=='a1bcb8e3fe46d4b68d0173d394e721c84129c621606580acedf65bb67611f4f8'
roots=base/'structural-realism/actual-root-lateral-source-audit';common=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'
if slug=='silk':
 M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57';A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
 ap=base/'persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json'
 ring=common/'persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz';R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
 transform=base/'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz';T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
 cp=roots/'persian-v42-f738-actual-root-lateral-proof.json';C='aeba7acb0396d8ccadbc38275eeea45b64987fc1cfa4cff1941dd80d5217a73c';date=738;want=[7,71,122,190,246,311,376]
 old=f/'actual-mature-primary-cap-seating-feasibility.json';assert sha(old)=='b013b77f079bba7b593f314690f9295e0182127b72425bb94058c6d665f4c4b8'
 prev=base/'structural-realism/persian-v42-all-integer-primary-cap-seat-source/actual-all-integer-primary-cap-seating-proof.json';assert sha(prev)=='c0a5fbecb9891d2f35f18b7f620f2add7a40f79b5579b4cef4bcab84633d29d0'
 before={q['axis']:q for q in read(old)['actual_mature_primary_axes']};earlier={q['axis']:q for q in read(prev)['actual_all_integer_mature_and_interstage_candidate_axes']}
else:
 M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369';A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f'
 ap=base/'cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json'
 ring=common/'jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz';R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
 transform=base/'structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz';T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
 cp=roots/'jacaranda-v33-f474-actual-root-lateral-proof.json';C='1523f30c2bc12b329edaa780d7bb59c2169a555031d3fdde0b2c31c0304ec4a6';date=474;want=[7,75,137,219,307,393,439,510]
 before={};earlier={}
assert sha(ap)==A and sha(ring)==R and sha(transform)==T and sha(cp)==C
au=read(ap);W=au['stable_axis_history'];q=read(cp)
assert q['source_master_sha256']==M and q['source_author_sha256']==A and q['actual_source_native_frame']==date
assert [r['axis']for r in q['actual_primary_native_join_rows']]==want
assert au['supported_juvenile_emergence_revision']['maximum_actual_adult_world_matrix_difference']==0. and au['supported_juvenile_emergence_revision']['exact_transform_archive_sha256']==T
source={r['axis']:r for r in q['actual_primary_native_join_rows']}
ns={'np':np,'math':math,'hashlib':hashlib}
for p,names in [(audit,{'sample','triangles','nearest','classify'}),(candidate,{'at','signed','area_ratio','attempt'}),(inter,{'batch_distance'})]:
 parts=[x for x in ast.parse(p.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names]
 assert {x.name for x in parts}==names;exec(compile(ast.Module(body=parts,type_ignores=[]),p.name,'exec'),ns)
F=[(j*11+k,j*11+(k+1)%11,(j+1)*11+(k+1)%11,(j+1)*11+k)for j in range(12)for k in range(11)]
F.extend([tuple(range(10,-1,-1)),tuple(12*11+k for k in range(11))]);ns['F']=F
sample=ns['sample'];attempt=ns['attempt'];tri=ns['triangles'];dist=ns['batch_distance'];area=ns['area_ratio']
def shell(points,parent):
 t=[tri(parent.reshape(-1,3),F,m)[0]for m in(0,1)]
 return np.maximum(dist(points,t[0]),dist(points,t[1]))
result=[]
with np.load(ring,allow_pickle=False)as z,np.load(transform,allow_pickle=False)as tr:
 pd=z['axis_0000_dates'];pv=z['axis_0000_rings']
 for i in want:
  assert W[i]['parent']==0 and W[i]['born']<=425 and source[i]['source_first_cap_vertex_count']==11 and source[i]['parent_axis']==0
  d=z['axis_%04d_dates'%i];a=z['axis_%04d_rings'%i];target=a.copy()
  td=tr['axis_%04d_dates'%i];scale=tr['axis_%04d_uniform_scale'%i];loc=tr['axis_%04d_location'%i]
  assert a.shape[1:]==(13,11,3)and np.array_equal(pd[pd>=451],d[d>=451])
  p=sample(pd,pv,date);c=sample(d,a,date);orig=float(np.max(shell(c[0],p)))
  assert abs(orig-source[i]['actual_first_cap_max_conservative_parent_skin_distance_m'])<1.e-7,(i,orig,source[i]['actual_first_cap_max_conservative_parent_skin_distance_m'])
  failures=[];patch=[];adult=-1.;extra=-1.;centre=0.;move=0.;minarea=1.
  for j,f0 in enumerate(d):
   f0=int(f0)
   if f0<451:continue
   p=sample(pd,pv,f0);x,why=attempt(p,a[j].astype('f8'),W[i]['parent_station'])
   if x is None:
    failures.append(dict(source_frame=f0,**why));continue
   target[j]=x.astype('f4')
   if slug=='silk'and f0==738:assert why=={k:v for k,v in before[i]['actual_f738_candidate'].items()if k!='frame'}
   if np.array_equal(target[j,0],a[j,0]):continue
   patch.append(dict(stored_key_index=j,stored_source_frame=f0,old_first_cap_sha256=h(a[j,0]),new_first_cap_sha256=h(target[j,0]),new_exact_float32_cap_xyz_m=target[j,0].tolist()))
  assert np.array_equal(target[d<451],a[d<451])and np.array_equal(target[:,1:],a[:,1:])
  for f0 in range(425,841):
   p=sample(pd,pv,f0);a0=sample(d,a,f0);a1=sample(d,target,f0)
   s=float(np.interp(f0,td,scale));l=np.array([np.interp(f0,td,loc[:,j])for j in range(3)])
   if f0>=451:assert abs(s-1.)<1.e-7 and np.max(np.abs(l))<1.e-7
   b=a0*s+l;c=a1*s+l;assert np.array_equal(b[1:],c[1:])
   q0=float(np.max(shell(b[0],p)));q1=float(np.max(shell(c[0],p)))
   err=float(np.linalg.norm(c[0].mean(0)-b[0].mean(0)));shift=float(np.max(np.linalg.norm(c[0]-b[0],axis=1)));ar=area(b,c)
   centre=max(centre,err);move=max(move,shift);minarea=min(minarea,ar)
   if err>3.e-7:failures.append(dict(source_frame=f0,reason='owner-aware cap centroid displaced',error_m=err))
   if ar<.75:failures.append(dict(source_frame=f0,reason='affected native ring triangle ratio',ratio=ar))
   if f0<451:
    extra=max(extra,q1-q0)
    if q1-q0>1.e-4:failures.append(dict(source_frame=f0,reason='interstage cap exposure increased',old_m=q0,new_m=q1))
   else:
    adult=max(adult,q1)
    if q1>-.00015:failures.append(dict(source_frame=f0,reason='mature all-integer cap shell clearance',new_m=q1))
  pp=h(target[:,0]);r=dict(axis=i,actual_native_actor=W[i]['native_object'],native_parent_axis=0,exact_parent_material_station=W[i]['parent_station'],source_native_first_cap_key_count=len(d),unchanged_original_young_key_count=int(np.sum(d<451)),actual_original_reference_cap_clearance_m=orig,actual_reference_pose_frame=date,original_fp32_first_cap_payload_sha256=h(a[:,0]),candidate_fp32_first_cap_payload_sha256=pp,all_young_native_keys_and_noncap_vertices_byte_equal=True,actual_mature_integer_dates=390,actual_interstage_integer_dates=26,maximum_mature_cap_clearance_m=adult,maximum_interstage_added_exposure_m=extra,maximum_actual_world_centroid_delta_m=centre,maximum_actual_world_cap_move_m=move,minimum_native_ring_triangle_area_ratio=minarea,failures=failures)
  if slug=='silk':
   x=earlier[i]
   assert not failures and pp==x['candidate_native_cap_payload_sha256'] and len(patch)==before[i]['candidate_modified_dates']
   assert adult==x['actual_mature_max_candidate_skin_clearance_m'] and extra==x['actual_transition_max_added_skin_exposure_m'] and move==x['actual_max_world_cap_vertex_displacement_m'] and minarea==x['actual_min_native_triangle_area_ratio']
  if not failures:r['exact_readable_mature_cap_patch_rows']=patch
  else:r['candidate_patch_not_released_due_to_source_gate']=True
  result.append(r)
 print(json.dumps(dict(scope='Actual pure conservative mature branch-cap seat feasibility/replay, with readable source patch rows only for fully passed axes. Prior native tree and all later organ/owner geometry untouched; native author and optics remain separate. Not fused bark or photographic quality.',source_master_sha256=M,source_author_sha256=A,source_exact_local_current_native_join_audit_sha256=C,source_exact_ring_archive_sha256=R,source_exact_transform_archive_sha256=T,source_candidate_function_sha256=sha(candidate),source_exact_native_shell_function_sha256=sha(audit),source_integer_shell_check_sha256=sha(inter),species=au['species'],actual_all_checked_primary_axes=result,actual_reference_pose=date,actual_all_mature_and_transition_source_checks_passed=all(not r['failures']for r in result),actual_fully_passed_patch_axis_count=sum(not r['failures']and len(r['exact_readable_mature_cap_patch_rows'])>0 for r in result),actual_failed_axis_count=sum(bool(r['failures'])for r in result)),ensure_ascii=False,separators=(',',':')))
