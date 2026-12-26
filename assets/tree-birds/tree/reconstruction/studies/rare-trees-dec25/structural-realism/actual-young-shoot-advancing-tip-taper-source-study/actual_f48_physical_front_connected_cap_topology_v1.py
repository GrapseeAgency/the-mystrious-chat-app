"""Distinct actual original f48 focal physical tip topology (not a
dynamic whole-age candidate). Retain existing actually formed old
source rings/faces, replace only intentionally unextended numerical
reserve tail with continuous closed apical skin sharing actual last
formed front ring. Original editable old mesh/absolute keys remain
unmodified. Both native face fans, every local non-adjacent candidate
triangle, coherent manifold edges, and positive cap volume. No whole
scene, dynamic growth/actual native/visual approval.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np,collections
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,slug):
 root=base/'structural-realism';study=root/'actual-young-shoot-advancing-tip-taper-source-study'
 dep=study/'actual_pioneer_growing_tip_local_taper_candidate_v1.py';assert sha(dep)=='06fe19f3ffe62e7dd19764c941fae826569a6832703c135189a66e7582bd9438'
 K0={'__name__':'source_actual_focal_cap'};exec(compile(dep.read_bytes(),dep.name,'exec'),K0);p=K0['P'][slug]
 a=base/p['author'];g=root/p['ring'];tr=root/p['trans'];stock=base/p['stock']
 assert tuple(sha(z)for z in (a,g,tr,stock))==(p['A'],p['R'],p['T'],p['S'])
 A=json.loads(a.read_text());axis=p['axis'];w=A['stable_axis_history'][axis]
 assert w['id']==axis and w['born']==31 and all(z['first']>=65 for z in A['leaf_anchor_witnesses']if z['axis']==axis)and all(x['born']>=132 for x in A['stable_axis_history']if x['parent']==axis)and not any(x['axis']==axis for key in ('flower_anchor_witnesses','fruit_anchor_witnesses')for x in A[key])
 t='axis_%04d_'%axis;G=np.load(g);T=np.load(tr);d=G[t+'dates'];V=G[t+'rings'];j=int(np.flatnonzero(d==48)[0]);v=V[j].astype('f8');center,rad=K0['rad'](v);seg=np.linalg.norm(np.diff(center,axis=0),axis=1);scale=float(np.interp(48,T[t+'dates'],T[t+'uniform_scale']))
 assert scale>.2 and len(v)==13
 active=np.flatnonzero(seg*scale>.001);k=int(active[-1]+1)
 reserve=float(np.sum(seg[k:])*scale);assert k==2 and reserve<.000080 and np.max(rad[k+1:])*scale<.000020 and rad[k]<.23*rad[k-1]
 target=min(.00020/scale,rad[k-1]*.43);assert target>rad[k]*2.5
 # Same angular old physical ring correspondence, tiny real cap only.
 tangent=center[k]-center[k-1];tangent/=np.linalg.norm(tangent)
 u=v[k]-center[k];u-=np.outer(u@tangent,tangent);u/=np.linalg.norm(u,axis=1)[:,None]
 rr=np.r_[target,target*np.array([.90,.66,.37,.10])];L=max(target*1.65,reserve/scale)
 cen=center[k]+np.array([0.,.24,.50,.77,1.])[:,None]*L*tangent[None,:]
 tip=cen[:,None,:]+rr[:,None,None]*u[None,:,:]
 new=np.concatenate([v[:k],tip],axis=0).astype('f4')
 assert np.array_equal(new[:k],V[j,:k]) and np.linalg.norm(new[k].astype('f8').mean(0)-center[k])<2.e-7
 Kp=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(Kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'
 K={};exec(compile(Kp.read_bytes(),Kp.name,'exec'),K)
 faces=K['faces'](len(new),11);E=collections.defaultdict(list)
 for z in faces:
  for x,y in zip(z,z[1:]+z[:1]):E[tuple(sorted((x,y)))].append((x,y))
 assert all(len(z)==2 and z[0]==z[1][::-1]for z in E.values()) and high_euler(len(new)*11,len(E),len(faces))==2
 xyz=new.reshape(-1,3).astype('f8')*scale;checks=[]
 for fan in (0,1):
  tt=K['indices'](len(new),11,fan);tri=xyz[tt];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(n,axis=1);assert np.min(area)>1.e-18
  vol=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6.);assert vol>0
  # Every possible non-adjacent candidate source triangle intersection,
  # not just those with edited radii. Old formed faces remain exact.
  lo=tri.min(1);hi=tri.max(1);ii,jj=np.nonzero(np.all((lo[:,None]<=hi[None,:]+K['TOL'])&(lo[None,:]<=hi[:,None]+K['TOL']),axis=2))
  m=(ii<jj)&~np.any(tt[ii,:,None]==tt[jj,None,:],axis=(1,2));ii=ii[m];jj=jj[m];hit=K['sat'](tri[ii],tri[jj]);pairs=np.column_stack([ii[hit],jj[hit]]).tolist()
  checks.append(dict(fan=fan,all_local_nonadjacent_aabb_pair_count=len(ii),all_local_nonadjacent_actual_candidate_intersection_pairs=pairs,actual_candidate_signed_solid_volume_m3=vol,actual_candidate_minimum_triangle_double_area_m2=float(area.min())))
 pass0=all(not x['all_local_nonadjacent_actual_candidate_intersection_pairs']for x in checks)
 out=dict(scope='Actual original first-life f48 old supported geometry archive; physical formed stem up to last existing live front retained, unextended numerical reserve tip replaced only in distinct focal local source topology with connected tapered cap. Retained source ring center unchanged; original source and native master untouched. Candidate local all non-adjacent triangles and both original fans; no dynamic growth transition, other tree contacts, actual native render or final visual proof.',species_slug=slug,actual_existing_source_axis_id=axis,actual_existing_original_native_owner_name=w['native_object'],actual_source_native_old_saved_frame=48,exact_old_native_current_author_sha256=p['A'],exact_original_native_ring_archive_sha256=p['R'],exact_original_native_owner_transform_sha256=p['T'],exact_original_native_emergence_stock_sha256=p['S'],actual_original_old_key_shape_sha256=hd(V[j]),actual_candidate_old_formed_source_outer_rings_exact_before_front=True,actual_original_old_front_ring_index=k,actual_original_old_live_front_local_radius_m=float(rad[k]),actual_original_old_previous_formed_ring_local_radius_m=float(rad[k-1]),actual_candidate_new_live_front_local_radius_m=target,actual_original_old_reserved_ring_count=len(v)-k-1,actual_original_old_reserved_ring_total_unextended_path_m=reserve,actual_original_old_reserved_ring_max_radius_m=float(np.max(rad[k+1:])*scale),actual_source_original_existing_first_leaf_date=65,actual_candidate_new_apical_cap_length_m=L*scale,actual_candidate_mesh_point_count=len(new)*11,actual_candidate_mesh_face_count=len(faces),actual_candidate_closed_orientable_manifold=True,actual_candidate_both_source_face_fan_full_local_triangle_checks=checks,actual_candidate_focal_local_no_nonadjacent_intersections=pass0,actual_candidate_full_source_native_or_dynamic_pass=False,actual_source_no_native_decode_or_launch=True)
 if pass0:out['actual_candidate_f48_local_xyz_float32_m']=new.tolist();out['actual_candidate_f48_local_xyz_sha256']=hd(new);out['actual_candidate_closed_source_face_indices']=faces
 return out
def high_euler(v,e,f):return v-e+f
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in ('jac','silk')
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
