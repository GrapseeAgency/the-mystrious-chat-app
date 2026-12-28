"""Fresh actual Jac f15 grounded root axes, distinct from missing historical
merged host c5f01ca1... . Exact corrected source roots/leader, exact original
owner archive, exact old terrain and prior f15 physical height witness.
Preserve original root horizontal paths and cross-section offsets; lower
only lateral roots where true ground requires. Closed separate axes with
finite proximal contacts, not a welded historical/native/full lifecycle."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import D,need,sha,faces
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import sample,faces2tris,pairs,hits
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import K
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def point_segment(p,a,b):
 d=b-a;dd=float(d@d);assert dd>0;return a+np.clip(float((p-a)@d)/dd,0.,1.)*d
def point_triangle(p,t):
 a,b,c=t;u=b-a;v=c-a;n=np.cross(u,v);nn=float(n@n);assert nn>0
 q=p-n*float((p-a)@n)/nn;uu=float(u@u);uv=float(u@v);vv=float(v@v);d=uu*vv-uv*uv
 if d>0:
  w=q-a;wu=float(w@u);wv=float(w@v);x=(vv*wu-uv*wv)/d;y=(uu*wv-uv*wu)/d
  if x>=0 and y>=0 and x+y<=1:return q
 return min((point_segment(p,t[i],t[(i+1)%3])for i in range(3)),key=lambda q:float((q-p)@(q-p)))
def closest_triangle_pair(A,B):
 # Complete candidates for convex triangle-triangle nearest points:
 # vertex/face, and edge/edge including segment endpoints/interior.
 candidates=[]
 for p in A:candidates.append((p,point_triangle(p,B)))
 for p in B:candidates.append((point_triangle(p,A),p))
 for i in range(3):
  a=A[i];u=A[(i+1)%3]-a;uu=float(u@u)
  for j in range(3):
   b=B[j];v=B[(j+1)%3]-b;vv=float(v@v);uv=float(u@v);w=a-b;uw=float(u@w);vw=float(v@w);d=uu*vv-uv*uv
   if d>max(uu*vv*1e-14,1e-38):
    x=(uv*vw-vv*uw)/d;y=(uu*vw-uv*uw)/d
    if 0<=x<=1 and 0<=y<=1:candidates.append((a+x*u,b+y*v))
 return np.asarray(min(candidates,key=lambda ab:float((ab[0]-ab[1])@(ab[0]-ab[1]))))
def main(out):
 p=need(D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849')
 owner=need(D/'dec28-system-owner-curve-source-jac-v1/owner-curve-archive-reconstruction-candidate.npz','92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b')
 ownrec=need(owner.parent/'dec28-owner-archive-compatibility-receipt.json','2ad373fac8e92514c2279405bfea43d692dcc94b9081948f01f35c792743c36f')
 oldpre=need(D/'DEC28-JAC-FIRST-IMPARIPINNATE-GROUNDED-SEAT-PREFLIGHT-v2.json','e2aad82c23edc00030d0a4a42e61540c145ab3fc787f893c917c7e759d7cf7e7')
 oldbud=need(D/'actual-jac-early-apical-bud-local-delta-source-v1/actual-jac-early-apical-bud-local-delta-source-v1.json','9024037ee7625d062ffd20c78df608b8d45f3ea8c009a4d195cf90d8c9f7e251')
 Gp=need(D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/jac.json','b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352')
 pp=need(D.parent/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py','1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798')
 bio=need(D/'DEC28-JAC-PROVISIONAL-SEEDLING-REFERENCE-AND-CLOCK-CONSTRAINT-v1.json','2e23f9bf0e1838c99f4aeb8e6d559f5c87dc789b2b31b0c3446d197d51539bea')
 assert json.loads(ownrec.read_bytes())['actual_owner_archive_exact']
 O=np.load(owner,allow_pickle=False);first=min(float(O[f'axis_{i:04d}_dates'][1])for i in range(7,802));assert first==31.
 G=json.loads(Gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');P=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');o=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4');F=faces(c,o);gt=[faces2tris(F,k)for k in (0,1)]
 assert hd(B)==G['actual_original_ground_vertex_sha256'] and hd(P)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256'] and hd(c)==G['actual_original_ground_corner_vertices_sha256'] and hd(o)==G['actual_original_ground_face_offsets_sha256']
 NS={'__name__':'exact_prior_source_definitions'};exec(compile(pp.read_bytes(),pp.name,'exec'),NS);w=NS['eval_bezier'](np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f8'),np.arange(1.,840.01,.5));assert hd(w[::2])==G['actual_old_ground_pressure_values_sha256']
 f=15.;ground=B.astype('f8')+float(w[28])*(P.astype('f8')-B);g1=B.astype('f8')+float(w[0])*(P.astype('f8')-B)
 planes=[float(terrain(np.array([[0.,0.]]),g1,t)[0])for t in gt];assert planes[0]==planes[1]==-0.012000000104308128;plane=planes[0]
 grow=next(x['actual_young_height_field_scale']for x in json.loads(oldbud.read_bytes())['rows']if x['frame']==f);assert grow==float(np.float32(.16))
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);rt=[Q['indices'](13,11,k)for k in (0,1)];Z=np.load(p,allow_pickle=False)
 raw=[sample(Z[f'axis_{i:04d}_dates'],Z[f'axis_{i:04d}_rings'],f).astype('f8')for i in range(7)]
 stem=raw[0].copy();stem[...,2]=plane+np.minimum(stem[...,2]-plane,0.)+grow*np.maximum(stem[...,2]-plane,0.);stem=stem.astype('f4').astype('f8')
 assert np.array_equal(stem[...,:2],raw[0][...,:2].astype('f4').astype('f8')) and np.array_equal(stem[raw[0][...,2]<=plane],raw[0][raw[0][...,2]<=plane].astype('f4').astype('f8'))
 # All actual original source root radii and longitudinal paths in XY. The
 # old corrected roots rise 15-19mm through ground at f15; restore genuine
 # buried laterals by conservative true terrain envelope, not a polar skirt.
 # Distinct V2 uses the actual two active segments and caps at their
 # actual ring2, excluding clustered dormant rings from this static
 # topology only. Original full 13-ring corrected inputs remain exact.
 neg=need(D/'DEC28-JAC-f15-FRESH-GROUNDED-ACTUAL-ROOT-AXES-v1.json','fe5865c0b533bbedbe028326871d78f5701368a7650923477d9c19ea1e80cc35')
 assert not json.loads(neg.read_bytes())['actual_new_grounded_source_pass']
 rows=[];new=[];held=[];T=[ground[t]for t in gt];rt=[Q['indices'](3,11,k)for k in (0,1)]
 for i,full in enumerate(raw[1:],1):
  cc=full.mean(1);segments=np.linalg.norm(np.diff(cc,axis=0),axis=1);L=int(np.flatnonzero(segments>.015)[-1]+1);assert L==2 and float(segments[L:].max())<.00006
  a=full[:L+1];center=a.mean(1);r=np.linalg.norm(a-center[:,None],axis=2).mean(1);shift=np.zeros(3);last=[]
  for j in range(2):
   xy=a[j:j+2,:,:2].reshape(-1,2);lo=xy.min(0);hi=xy.max(0);mins=[]
   for t in T:
    ok=np.all((t[:,:,:2].max(1)>=lo)&(t[:,:,:2].min(1)<=hi),axis=1);assert ok.any();mins.append(float(t[ok,:,2].min()))
   h=min(mins);clear=max(.00010,.5*float(max(r[j:j+2])))
   for k in (j,j+1):shift[k]=max(shift[k],float(a[k,:,2].max()-h+clear))
   last.append(dict(segment=j,conservative_ground_lower_bound_m=h,measured_section_clearance_m=clear))
  shift[0]=0.;shift[1:]=max(shift[1:]);v=a.copy();v[...,2]-=shift[:,None];v=v.astype('f4').astype('f8')
  trueh=np.minimum(*[terrain(v[...,:2].reshape(-1,2),ground,t)for t in gt]).reshape(v.shape[:2]);clearance=trueh-v[...,2]
  oldh=np.minimum(*[terrain(full[...,:2].reshape(-1,2),ground,t)for t in gt]).reshape(full.shape[:2]);checks=[]
  for fan,t in enumerate(rt):
   for gf,tt in enumerate(gt):
    n,h=pairs(v.reshape(-1,3)[t],ground[tt],Q);checks.append(dict(root_fan=fan,ground_fan=gf,actual_narrow=n,actual_ground_contact_pairs=len(h)))
    if len(h):held.append([i,fan,gf,'root ground'])
   A=v.reshape(-1,3)[t];n,h=pairs(A,A,Q);aa,bb=h[:,0],h[:,1];keep=(aa<bb)&~np.any(t[aa,:,None]==t[bb,None,:],axis=(1,2));z=h[keep];checks.append(dict(root_fan=fan,actual_self_narrow_pairs=n,actual_active_root_nonadjacent_self_pairs=len(z),witness=z[:6].tolist()))
   if len(z):held.append([i,fan,'root active self'])
  assert np.array_equal(v[...,:2],a[...,:2].astype('f4').astype('f8')) and np.array_equal(v[0],a[0].astype('f4').astype('f8'));maxerr=float(np.max(abs((a-a.mean(1)[:,None])-(v-v.mean(1)[:,None]))));assert maxerr<2e-8
  if float(clearance.min())<=0:held.append([i,'root vertex above true ground'])
  rows.append(dict(axis=i,actual_original_complete_source_geometry_sha256=hd(full),actual_active_tip_ring=L,actual_source_latent_ring_count_excluded=10,actual_source_max_latent_segment_length_m=float(segments[L:].max()),actual_new_root_geometry_sha256=hd(v.astype('f4')),actual_source_ring_radius_m=r.tolist(),actual_ground_vertical_lowering_m=shift.tolist(),actual_max_ring_cross_section_offset_change_m=maxerr,actual_old_max_exposure_m=float((full[...,2]-oldh).max()),actual_new_min_true_ground_burial_m=float(clearance.min()),actual_proximal_original_ring_exact=True,checks=checks,actual_conservative_segment_ground_bounds=last));new.append(v)
 # Measure all actual proximal root/root contact points first. V1 showed
 # these beneath original root0 cap; genuine new basal continuation should
 # contain the contacts, determined from real source depths/radii.
 cp=[];near=[]
 for fan,t in enumerate(rt):
  for i in range(6):
   for j in range(i+1,6):
    A=new[i].reshape(-1,3)[t];B1=new[j].reshape(-1,3)[t];_,h=pairs(A,B1,Q)
    for ai,bi in h:
     q=Q['contact_points'](A[ai],B1[bi])
     if not len(q):
      q=closest_triangle_pair(A[ai],B1[bi]);near.append(dict(fan=fan,axes=[i+1,j+1],triangles=[int(ai),int(bi)],actual_nearest_distance_m=float(np.linalg.norm(q[1]-q[0])),actual_both_nearest_points_m=q.tolist()))
     cp.extend(q.tolist())
 cp=np.asarray(cp);assert len(cp)>0
 base=stem[0].copy();bc=base.mean(0);base_radius=np.linalg.norm(base[:,:2]-bc[:2],axis=1);rmax=max(float(x['actual_source_ring_radius_m'][0])for x in rows);rmean=float(base_radius.mean());extent=float(np.linalg.norm(cp[:,:2]-bc[:2],axis=1).max());assert extent<float(base_radius.min())
 lower_depth=float(cp[:,2].min()-rmax);delta=max(0.,float(base[:,2].max()-lower_depth));assert delta<rmean
 B1=base.copy();B1[:,2]-=delta;B2=bc+(B1-B1.mean(0))*.62;B2[:,2]+=B1[:,2].mean()-bc[2]-rmean
 hostv=np.concatenate([stem.reshape(-1,3),B1,B2]).astype('f4').astype('f8');assert np.array_equal(hostv[:143],stem.reshape(-1,3))
 HF=[list(x)for x in Q['faces'](13,11)];HF.pop(132)
 added=[]
 for lo,hi in ((154,143),(143,0)):
  for k in range(11):
   z=(k+1)%11;added.append([lo+k,lo+z,hi+z,hi+k])
 added.append(list(range(164,153,-1)));HF+=added
 contacts=[]
 for fan,t in enumerate(rt):
  ht=faces2tris(HF,fan);host=hostv[ht];start=len(ht)-len(faces2tris(added,fan))
  E=np.sort(np.concatenate((ht[:,[0,1]],ht[:,[1,2]],ht[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
  n,h=pairs(host[start:],host,Q);aa=h[:,0]+start;bb=h[:,1];keep=(aa!=bb)&~np.any(ht[aa,:,None]==ht[bb,None,:],axis=(1,2));z=np.unique(np.sort(np.column_stack((aa[keep],bb[keep])),axis=1),axis=0)
  contacts.append(dict(actor=0,fan=fan,actual_new_basal_collar_self_narrow_pairs=n,actual_new_basal_collar_nonadjacent_self_pairs=len(z),witness=z[:6].tolist()))
  if len(z):held.append([0,fan,'basal new self'])
  for gf,gftri in enumerate(gt):
   n,h=pairs(host,ground[gftri],Q);prox=np.all(ht[h[:,0]]<22,axis=1);bad=h[~prox];contacts.append(dict(actor=0,fan=fan,ground_fan=gf,actual_narrow=n,actual_collar_contacts=int(prox.sum()),actual_noncollar_contacts=len(bad)))
   if not prox.any()or len(bad):held.append([0,fan,gf,'stem collar'])
  roots=[x.reshape(-1,3)[t]for x in new]
  for i,A in enumerate(roots):
   n,h=pairs(A,host,Q);prox=np.all(t[h[:,0]]<22,axis=1)&np.all((ht[h[:,1]]<22)|(ht[h[:,1]]>=143),axis=1);bad=h[~prox];contacts.append(dict(axis=i+1,fan=fan,other_axis=0,actual_narrow=n,actual_proximal_finite_contacts=int(prox.sum()),actual_distal_contacts=len(bad)))
   if not prox.any()or len(bad):held.append([i+1,fan,'root0 finite seat'])
   for j in range(i+1,6):
    n,h=pairs(A,roots[j],Q);prox=np.all(t[h[:,0]]<22,axis=1)&np.all(t[h[:,1]]<22,axis=1);bad=h[~prox];outside=0;unknown=0
    for ai,bi in h[prox]:
     cp0=Q['contact_points'](A[ai],roots[j][bi])
     if not len(cp0):cp0=closest_triangle_pair(A[ai],roots[j][bi])
     for xyz in cp0:
      if len(hits(host,xyz,np.array([1.,0.,0.])))%2!=1:outside+=1
    contacts.append(dict(axis=i+1,other_axis=j+1,fan=fan,actual_narrow=n,actual_proximal_contacts=int(prox.sum()),actual_distal_contacts=len(bad),actual_contact_points_outside_new_basal_volume=outside,actual_proximal_unclassified_pairs=unknown))
    if len(bad)or outside or unknown:held.append([i+1,j+1,fan,'root/root outside new basal volume or unclassified'])
 basal=dict(actual_all_proximal_root_root_intersection_witness_points=len(cp),actual_sat_only_nearest_pair_rows=near,actual_witness_min_z_m=float(cp[:,2].min()),actual_witness_max_z_m=float(cp[:,2].max()),actual_witness_max_radius_m=extent,actual_original_root0_basal_min_radius_m=float(base_radius.min()),actual_measurement_derived_collar_extension_m=delta,actual_new_terminal_taper_depth_m=rmean,actual_original_aboveground_and_basal_ring_vertices_exact=True,actual_new_host_vertex_sha256=hd(hostv.astype('f4')),actual_new_host_face_sha256=hd(np.asarray([x for f0 in HF for x in f0],dtype='i4')),actual_new_host_vertices=len(hostv),actual_new_host_faces=len(HF))
 # Preserve original collapsed terminal root0 source and explicit old
 # inherited upper negative; no claim complete biological upper geometry.
 result=dict(scope='Fresh distinct provisional Jac f15 V3 grounded six active original corrected-root axes and true new basal collar and actual stem source under prior witnessed f15 physical growth. Original historical merged host archive and integrated crown missing; not recovered. Exact old root horizontal routes/radial cross-sections and proximal root rings, closed separate roots with actual finite basal contacts. New distal roots wholly buried in true terrain. No welded/native/continuous/full lifecycle or upper apex claim.',exact_sources={x.name:sha(x)for x in(p,owner,ownrec,oldpre,oldbud,Gp,pp,bio,neg)},actual_f15_original_source_factor=grow,actual_fixed_initial_original_terrain_plane_m=plane,actual_f15_pressure=float(w[28]),actual_first_nonroot_owner_source_date=first,actual_source_stem_height_m=float(stem[...,2].max()-plane),actual_source_stem_geometry_sha256=hd(stem.astype('f4')),actual_original_missing_historical_merged_source_sha256='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3',actual_original_missing_historical_integrated_crown_sha256='e1b932ef7afed49ea677aded877215fba1f7e519010b79728a43fde6e99c7f0e',actual_new_grounded_source_pass=not held,actual_held=held,actual_six_root_rows=rows,actual_root0_and_root_pair_checks=contacts,actual_new_basal_collar=basal,actual_new_root_pose_array_sha256=hd(np.asarray(new,dtype='f4')))
 assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(sha(out),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
