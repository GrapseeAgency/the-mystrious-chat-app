"""Actual old supported source, small pre-leaf advancing physical apex
topology only. Tube retains exactly all originally formed rings before
the current physical front, replaces only future unextended tip reserve.
Same actual source key/owner path remains intact. Focal f48 topology
must reproduce previous source exactly. Every actual pre-leaf quarter
date candidate local both-fan contact/volume, source frontier envelope
step measured. No new native scene/save or continuous topology proof.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def main(base,slug):
 root=base/'structural-realism';study=root/'actual-young-shoot-advancing-tip-taper-source-study'
 dep=study/'actual_pioneer_growing_tip_local_taper_candidate_v1.py';focal=study/'actual-f48-formed-growth-connected-cap-local-topology-attempt1'/(slug+'.json')
 assert sha(dep)=='06fe19f3ffe62e7dd19764c941fae826569a6832703c135189a66e7582bd9438'and sha(focal)=={'jac':'591fc95861b6cf8fde1403457e6b6d86db47a0b6ee87e05b2ffee253b3fb905e','silk':'0743bbfd97ea9ddf77c7b675e4022a7baf76bba5849c55d0285361358cf895c8'}[slug]
 F={'__name__':'actual_preleaf_cap'};exec(compile(dep.read_bytes(),dep.name,'exec'),F);p=F['P'][slug];R=json.loads(focal.read_text())
 assert R['actual_candidate_focal_local_no_nonadjacent_intersections']
 a=base/p['author'];g=root/p['ring'];tr=root/p['trans'];s=base/p['stock'];assert tuple(sha(z)for z in (a,g,tr,s))==(p['A'],p['R'],p['T'],p['S'])
 A=json.loads(a.read_text());ax=p['axis'];w=A['stable_axis_history'][ax];assert w['born']==31
 assert all(z['first']>=65 for z in A['leaf_anchor_witnesses']if z['axis']==ax)and all(x['born']>=132 for x in A['stable_axis_history']if x['parent']==ax)and not any(x['axis']==ax for key in ('flower_anchor_witnesses','fruit_anchor_witnesses')for x in A[key])
 pre='axis_%04d_'%ax;G=np.load(g);T=np.load(tr);d=G[pre+'dates'];v=G[pre+'rings'];td=T[pre+'dates'];sc=T[pre+'uniform_scale']
 kp=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(kp)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';K={};exec(compile(kp.read_bytes(),kp.name,'exec'),K)
 ref0=F['interp'](d,v,48.);cc,rr=F['rad'](ref0);ll=np.linalg.norm(np.diff(cc,axis=0),axis=1);k0=2;arc=np.r_[0.,np.cumsum(ll[:k0])];s0=float(np.interp(48,td,sc));rref=float(np.interp(max(0.,arc[-1]-.020/s0),arc,rr[:k0+1]));factor=R['actual_candidate_new_live_front_local_radius_m']/rref
 assert .3<factor<1.
 H=np.arange(36.,64.01,.25);old_geom=[];state=[]
 # Actual V1 failures at the very smallest earliest world-scale cap,
 # and at the tiny terminal ring polygon against its final side fan.
 # Existing early source before f38 stays original; the new genuine
 # cap uses a SINGLE shared apex instead of a tiny closing ring polygon.
 # Same source all quarter dates and unchanged exact SAT tolerance.
 # Single source compact amplitude envelope, exact old source before
 # first real existing leaf. Topology only on genuinely physical stages.
 for t in H:
  old=F['interp'](d,v,t);s=float(np.interp(t,td,sc));center,rad=F['rad'](old);seg=np.linalg.norm(np.diff(center,axis=0),axis=1);phase=float(smooth((t-38.)/10.)*smooth((64.-t)/16.))
  live=np.flatnonzero(seg*s>.00005)
  if phase==0. or len(live)<1 or live[-1]>=len(old)-2:
   state.append(dict(source_date=float(t),native_original_stock_geometry_retained=True,actual_source_old_true_tip_centerline_m=center[-1].tolist(),candidate_tip_center_offset_world_m=[0.,0.,0.],candidate_source_new_nonadjacent_intersections=0))
   continue
  k=int(live[-1]+1);reserve=float(np.sum(seg[k:])*s)
  # Replace only genuine near-unextended old reserve ribs. At actual
  # old f48 reserve ~13um. If a different source interval has meaningful
  # remaining extended length, don't discard it or claim a full pass.
  if reserve>.00030 or float(np.max(rad[k+1:])*s)>.00012:
   state.append(dict(source_date=float(t),candidate_held_old_source_reserve_not_negligible=True,actual_old_reserve_path_m=reserve,actual_old_reserve_max_radius_m=float(np.max(rad[k+1:])*s),candidate_tip_center_offset_world_m=[0.,0.,0.]))
   continue
  arc=np.r_[0.,np.cumsum(seg[:k])];rref=float(np.interp(max(0.,arc[-1]-.020/max(.1,s)),arc,rad[:k+1]))
  target=max(rad[k],min(.00020/max(.2,s),rref*factor,rad[k-1]*.82));r0=rad[k]+phase*(target-rad[k])
  tangent=center[k]-center[k-1];tangent/=np.linalg.norm(tangent)
  u=old[k]-center[k];u-=np.outer(u@tangent,tangent);u/=np.linalg.norm(u,axis=1)[:,None]
  # Cam/owner shape original physical formed center exact except
  # deliberately corrected radius at physical front. The compact cap
  # length smoothly tends to the old reserve envelope as phase->0.
  oldL=float(np.sum(seg[k:]));L=max(1.e-6,oldL+phase*(max(oldL,r0*1.65)-oldL))
  ratios=(1-phase)+phase*np.array([1.,.90,.66,.37]);cen=center[k]+np.array([0.,.24,.50,.77])[:,None]*L*tangent[None,:]
  tip=cen[:,None,:]+r0*ratios[:,None,None]*u[None,:,:]
  new=np.concatenate([old[:k],tip],axis=0).astype('f4');apex=(center[k]+L*tangent).astype('f4')
  assert np.array_equal(new[:k],old[:k].astype('f4')) and np.linalg.norm(new[k].astype('f8').mean(0)-center[k])<2.e-7
  if t==48.:
   # SAME focal formed geometry, actual source root, new candidate cap
   # equal through its existing side rings; last local ring+small cap
   # replaced by one shared genuine apex, not a weaker collision gate.
   previous=np.asarray(R['actual_candidate_f48_local_xyz_float32_m'],dtype='f4')
   assert np.array_equal(new,previous[:-1])and np.max(abs(apex-previous[-1].mean(0)))<1.e-7
  full=np.concatenate([new.reshape(-1,3),apex[None,:]],axis=0);xyz=full.astype('f8')*s;newcount=0;oldcount=0;fans=[];deg=0
  faces=K['faces'](len(new),11)[:-1];i0=(len(new)-1)*11;ia=len(new)*11
  faces.extend((i0+j,i0+(j+1)%11,ia)for j in range(11))
  for fan in (0,1):
   ts=[]
   for f in faces:
    z=f if fan==0 else f[1:]+f[:1]
    ts.extend((z[0],z[m],z[m+1])for m in range(1,len(z)-1))
   tt=np.asarray(ts,dtype='i4');tri=xyz[tt];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(n,axis=1)
   changed=(np.max(tt//11,axis=1)>=k);deg+=int(np.sum(changed&(area<1.e-18)))
   volume=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6.)
   if volume<=0.:deg+=1
   lo=tri.min(1);hi=tri.max(1);ii,jj=np.nonzero(np.all((lo[:,None]<=hi[None,:]+K['TOL'])&(lo[None,:]<=hi[:,None]+K['TOL']),axis=2))
   m=(ii<jj)&~np.any(tt[ii,:,None]==tt[jj,None,:],axis=(1,2));ii=ii[m];jj=jj[m];hit=K['sat'](tri[ii],tri[jj]);i=ii[hit];j=jj[hit];edit=changed[i]|changed[j]
   newcount+=int(edit.sum());oldcount+=int((~edit).sum())
   fans.append(dict(fan=fan,local_candidate_nonadjacent_pair_tests=len(ii),source_new_changed_cap_local_pairs=int(edit.sum()),source_preexisting_exact_formed_body_contacts=int((~edit).sum()),source_candidate_positive_volume_m3=volume))
  off=((apex.astype('f8')-center[-1])*s)
  state.append(dict(source_date=float(t),actual_source_physical_front_idx=k,actual_old_formed_ring_coords_exact=True,source_new_reserve_cap_alpha=phase,actual_old_reserve_path_m=reserve,actual_old_reserve_max_radius_m=float(np.max(rad[k+1:])*s),actual_old_physical_tip_local_radius_m=float(rad[k]),source_new_tip_local_radius_m=r0,candidate_source_local_point_count=len(full),candidate_tip_center_offset_world_m=off.tolist(),candidate_source_new_nonadjacent_intersections=newcount,actual_new_changed_triangle_degeneracy_or_nonpositive_volume_count=deg,source_candidate_both_fan_proof=fans,source_local_topology_xyz_float32_m=full.tolist(),source_local_topology_faces=faces,source_true_terminal_single_shared_apex=True))
 bad=[x for x in state if x.get('candidate_source_new_nonadjacent_intersections',0)>0 or x.get('actual_new_changed_triangle_degeneracy_or_nonpositive_volume_count',0)>0 or x.get('candidate_held_old_source_reserve_not_negligible',False)]
 jump=max(float(np.linalg.norm(np.asarray(a['candidate_tip_center_offset_world_m'])-np.asarray(b['candidate_tip_center_offset_world_m'])))for a,b in zip(state,state[1:]))
 return dict(scope='Actual original young axis geometry archives and exact original old supported owner trajectory; distinct candidate dynamic preleaf topology through actual source quarter dates, old formed skin and actual first leaf protected. Existing old master unchanged, true original closed topology at phase zero. Candidate sampled local proof only, transition/native scene contact and real optical acceptance separate. A held interval is never accepted.',species_slug=slug,actual_original_axis_id=ax,source_exact_old_ring_archive_sha256=p['R'],source_exact_old_owner_transform_archive_sha256=p['T'],source_exact_original_stock_emergence_sha256=p['S'],exact_original_focal_f48_connected_cap_source_proof_sha256=sha(focal),actual_source_candidate_zero_original_stock_geometry_dates=[38,64],actual_original_first_existing_leaf_date=65,actual_source_focal_f48_formed_and_side_ring_geometry_exact_previous_new_shared_apex=True,actual_candidate_source_full_quarter_dates=len(H),actual_candidate_bad_local_source_date_count=len(bad),actual_source_candidate_max_apex_correction_step_over_quarter_frame_world_m=jump,actual_local_candidate_source_dynamic_gate_pass=not bad and jump<.00020,source_candidate_all_local_states=state,actual_native_no_save_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in ('jac','silk')
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
