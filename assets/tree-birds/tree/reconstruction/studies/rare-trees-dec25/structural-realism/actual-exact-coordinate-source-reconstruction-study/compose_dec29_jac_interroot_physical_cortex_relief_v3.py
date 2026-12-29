"""Actual provisional Jac V5 asymmetric root and four old connected collar
geometry, crack-free physical refinement and measured-direction metric
cortex relief geometry (not just shader). Source cap and original radius/
material chart bound the irregular shallow relief; prospective illustrative
cortical microgeometry, not measured specimen reflectance."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec29_silk_actual_settled_leaf_rachis_habitat_litter_v1 import terrain

def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def noise(q,seed):
 q=np.asarray(q,'f8');i=np.floor(q).astype(np.int64);f=smooth(q-i);v=np.zeros(len(q))
 for a in (0,1):
  for b in(0,1):
   for c in(0,1):
    j=i+np.array([a,b,c]);h=np.mod(j[:,0]*73856093+j[:,1]*19349663+j[:,2]*83492791+seed*2654435761,2147483647).astype(np.uint64);h^=h>>np.uint64(13);h*=np.uint64(1274126177);h^=h>>np.uint64(16);r=(h%np.uint64(16777213)).astype('f8')/16777213;w=(f[:,0]if a else 1-f[:,0])*(f[:,1]if b else 1-f[:,1])*(f[:,2]if c else 1-f[:,2]);v+=w*r
 return v

def main(out):
 H=D/'dec29-jac-interroot-asymmetric-four-qualified-collars-v1';p=need(H/'jac-interroot-asymmetric-four-qualified-collars.npz','8a57643b38d872e1582abffeaf15606ddd567bd0584a050c9163c9c034037173');pr=need(H/'jac-interroot-asymmetric-four-qualified-collars-receipt.json','25c1b3e21d4180c0038ffe10625594ded0350ad0bd9ded7efc755f8178299108');pc=need(D/'dec29-jac-interroot-asymmetric-four-qualified-collars-contacts-v1/jac-interroot-asymmetric-four-qualified-collars-contact-receipt.json','3fcf2fa997dcc5ad1cf9c86acfb4e7b1bcb4f4c546ce0b0c2d081aeb0825c635');B=D/'dec29-jac-interroot-asymmetric-collar-directional-bark-v1';bp=need(B/'jac-interroot-asymmetric-collar-directional-bark.npz','56fd068f9094a51609976f301dbe1943636618ea6626ac9cd6a9f5225cfdccdf');br=need(B/'jac-interroot-asymmetric-collar-directional-bark-receipt.json','57fb9fdd5dd90895a13424fcd774bcab6a973a3b8f5260848c9a9dc813293a3b');assert json.loads(pc.read_bytes())['actual_combined_local_contacts_pass']and json.loads(br.read_bytes())['actual_source_pass'];Z=np.load(p);Y=np.load(bp);V=Z['vertices'].astype('f8');F=Z['triangles'].copy();G=need(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f');q=np.load(G);co=q['actual_ground_corners'];off=q['actual_ground_offsets'];faces=[co[a:b].tolist()for a,b in zip(off[:-1],off[1:])];ground=terrain(q['actual_ground_f451'],faces);h=V[:,2]-ground(V[:,:2]).max(1);K={k:Z[k].astype('f8')for k in('actual_wood_bark_color_linear','actual_wood_roughness','actual_wood_relief_cap_m','actual_wood_old_cortex_weight')};K.update({k:Y[k].astype('f8')for k in('actual_bark_longitudinal_tangent','actual_bark_source_local_radius_m','actual_bark_axial_texture_scale','actual_bark_detail_strength','actual_bark_relief_max_m')});K['actual_bark_trunk_root_support_weight']=(Y['actual_bark_source_nearest_axis']<=6).astype('f8');K['actual_grade_height_estimate']=h;K['actual_old_smooth_normals']=Z['actual_continuous_vertex_normals'].astype('f8');orig_count=len(V);origF=len(F);parents=np.arange(len(F),dtype='i4');stages=[];t0=V[F];cross0=np.linalg.norm(np.cross(t0[:,1]-t0[:,0],t0[:,2]-t0[:,0]),axis=1);edge0=np.linalg.norm(t0-np.roll(t0,1,axis=1),axis=2).max(1);original_protected_sliver=(cross0/(edge0*edge0))<.003;assert int(original_protected_sliver.sum())==170;protected_vertices=np.unique(F[original_protected_sliver]);protected_tree=cKDTree(V[protected_vertices]);
 for step in range(5):
  edges=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));e,iv=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True);length=np.linalg.norm(V[e[:,1]]-V[e[:,0]],axis=1);mid=(V[e[:,0]]+V[e[:,1]])*.5;mh=(K['actual_grade_height_estimate'][e[:,0]]+K['actual_grade_height_estimate'][e[:,1]])*.5;active=(mh>.005)&(mid[:,2]<2.55)&(mid[:,2]>-.02);blocked=np.zeros(len(e),bool);ef=iv.reshape(3,len(F)).T;blocked[np.unique(ef[original_protected_sliver[parents]])]=True;split=(length>.017)&active&~blocked;I=np.flatnonzero(split)
  if not len(I):break
  index=np.full(len(e),-1,dtype='i4');index[I]=np.arange(len(V),len(V)+len(I),dtype='i4');M=index[iv].reshape(3,len(F)).T;marked=M>=0;fresh=[];pnew=[]
  for i,(f,m,fl)in enumerate(zip(F,M,marked)):
   num=int(fl.sum());par=int(parents[i])
   if not num:fresh.append(f.tolist());pnew.append(par);continue
   if num==1:
    k=int(np.flatnonzero(fl)[0]);a,b,c=np.roll(f,-k);m0=np.roll(m,-k)[0];rows=[[a,m0,c],[m0,b,c]]
   elif num==2:
    k=(int(np.flatnonzero(~fl)[0])+1)%3;a,b,c=np.roll(f,-k);m0,m1,_=np.roll(m,-k);rows=[[b,m1,m0],[a,m0,m1],[a,m1,c]]
   else:
    a,b,c=f;m0,m1,m2=m;rows=[[a,m0,m2],[m0,b,m1],[m2,m1,c],[m0,m1,m2]]
   fresh.extend(rows);pnew.extend([par]*len(rows))
  V=np.concatenate((V,mid[I]));
  for k,a in K.items():
   start=a[e[I,0]];end=a[e[I,1]]
   if k=='actual_bark_longitudinal_tangent':end=end*np.where(np.sum(start*end,axis=1)<0,-1.,1.)[:,None]
   K[k]=np.concatenate((a,(start+end)*.5))
  F=np.array(fresh,'i4');parents=np.asarray(pnew,'i4');stages.append(dict(refinement=step+1,actual_vertices=len(V),actual_triangles=len(F),actual_new_edges=len(I)));print(stages[-1],flush=True);assert len(F)<350000
 # Actual continuous old-source tissue direction and geometric normal.
 d=K['actual_bark_longitudinal_tangent'];d/=np.linalg.norm(d,axis=1)[:,None];gn=K['actual_old_smooth_normals'];gn/=np.linalg.norm(gn,axis=1)[:,None];ax=np.sum(V*d,axis=1);along=d*ax[:,None];across=V-along;h=V[:,2]-ground(V[:,:2]).max(1);old=K['actual_wood_old_cortex_weight'];
 # True metric anisotropic irregular grooves: nonperiodic 3D value-noise
 # at 8–18mm across material, 34–65mm along source measured axial flow.
 q0=across*94.+along*23.;q1=across*175.+along*42.;n0=noise(q0,11);n1=noise(q1,43);groove=np.exp(-((n0-.47+.10*(n1-.5))/.080)**2);micro=noise(across*255.+along*71.,79)-.5
 # Actual source material cap stays <=1.3mm. Strong depth only old
 # cortex away actual branch collars and intentional buried terrain.
 # Exact old source sliver seams and existing external-contact raw branches
 # protected geometrically, not by loosening strict tolerance. Texture
 # fades physically before those true original contact regions.
 protected_gap=protected_tree.query(V)[0];Z0=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');oldW=np.load(Z0);W=oldW['actual_wood_ring_world'];OO=oldW['actual_wood_ring_offsets'];SS=oldW['actual_wood_ring_shapes'];seam_gate=np.ones(len(V))
 for ax in(7,591):
  w=W[OO[ax]:OO[ax+1]].reshape(*SS[ax],3).astype('f8');cc=w.mean(1);rr=np.linalg.norm(w-cc[:,None],axis=2).mean(1);dist=np.full(len(V),999.)
  for k in range(len(cc)-1):
   a=cc[k];b=cc[k+1];d=b-a;tt=np.clip(((V-a)*d).sum(1)/(d@d),0,1);q=a+tt[:,None]*d;rad=rr[k]*(1-tt)+rr[k+1]*tt;dist=np.minimum(dist,np.linalg.norm(V-q,axis=1)-rad)
  seam_gate*=smooth((dist-.018)/.035)
 gate=smooth((h-.007)/.032)*smooth((2.50-V[:,2])/.23)*smooth(K['actual_bark_trunk_root_support_weight'])*smooth((protected_gap-.004)/.018)*seam_gate;cap=K['actual_bark_relief_max_m'];disp=cap*gate*(.52+.48*old)*(-.82*groove+.30*micro);assert np.max(abs(disp))<=.0013;initial=V.astype('f4').astype('f8');T0=initial[F];N0=np.cross(T0[:,1]-T0[:,0],T0[:,2]-T0[:,0]);ar0=np.linalg.norm(N0,axis=1);assert np.min(ar0)*.5>1e-12;edge=np.linalg.norm(T0-np.roll(T0,1,axis=1),axis=2).max(1);alt=ar0/edge;safe=np.full(len(V),np.inf)
 for kk in range(3):np.minimum.at(safe,F[:,kk],alt)
 rawdisp=disp.copy();disp=np.sign(disp)*np.minimum(abs(disp),.14*safe);deformation_reduction=np.count_nonzero(abs(disp)<abs(rawdisp));rounds=[]
 for iteration in range(12):
  VV=(initial+gn*disp[:,None]).astype('f4').astype('f8');T1=VV[F];N1=np.cross(T1[:,1]-T1[:,0],T1[:,2]-T1[:,0]);bad=np.flatnonzero((np.linalg.norm(N1,axis=1)*.5<=1e-12)|(np.einsum('ij,ij->i',N1,N0)<=0));rounds.append(int(len(bad)))
  if not len(bad):break
  points=np.unique(F[bad]);disp[points]*=.5
 assert not len(bad);V=VV;K['actual_wood_bark_color_linear']*=((1-.28*groove*gate)+.035*micro*gate)[:,None];K['actual_wood_roughness']=np.clip(K['actual_wood_roughness']+.06*groove*gate,0,1);V=V.astype('f4');T=V.astype('f8')[F];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);area=np.linalg.norm(N,axis=1)*.5;V0=initial[F];N0=np.cross(V0[:,1]-V0[:,0],V0[:,2]-V0[:,0]);orientation=np.einsum('ij,ij->i',N,N0);assert area.min()>1e-12 and np.all(orientation>0);E=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));U,im,count=np.unique(np.sort(E,axis=1),axis=0,return_inverse=True,return_counts=True);bal=np.bincount(im,weights=np.where(E[:,0]<E[:,1],1,-1));vol=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6);assert np.all(count==2)and np.all(bal==0)and len(V)-len(U)+len(F)==2 and vol>0;norm=np.zeros_like(V,'f8');
 for k in range(3):np.add.at(norm,F[:,k],N)
 assert np.min(np.linalg.norm(norm,axis=1))>1e-12;norm/=np.linalg.norm(norm,axis=1)[:,None];changed=np.flatnonzero(np.max(abs(V.astype('f8')-initial.astype('f4').astype('f8')),axis=1)>0);faces_changed=np.flatnonzero(np.any(np.isin(F,changed),axis=1));assert not out.exists();out.mkdir();a=out/'jac-interroot-physical-cortex-relief.npz';arr=dict(vertices=V,triangles=F,actual_unrelieved_subdivision_vertices=initial.astype('f4'),actual_original_face_parent=parents,actual_changed_relief_points=changed.astype('i4'),actual_changed_relief_triangle_indices=faces_changed.astype('i4'),actual_physical_signed_relief_m=disp.astype('f4'),actual_continuous_vertex_normals=norm.astype('f4'));arr.update({k:v.astype('f4')for k,v in K.items()if k not in ('actual_old_smooth_normals','actual_grade_height_estimate')});np.savez_compressed(a,**arr);r=out/'jac-interroot-physical-cortex-relief-receipt.json';r.write_text(json.dumps(dict(scope='Distinct V3 source preserves exact old sliver seam topology (original aspect <.003) and physical existing raw axis7/591 contact regions; prior V2 source self and external baseline comparisons preserved, same original tolerance. Actual V5 root/four living collar crack-free adaptive physical refinement and irregular relief on remaining true tissue, original exact pre-relief tissue surface retained in archive. Genuine shallow irregular directional cortical groove geometry and source-derived pigment variation on old visible trunk/root tissue, no displacement above prior source cap, exact original historical source separately preserved. Physical contact, full native and optical/art held pending.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,pc,bp,br,G,Z0)},actual_original_preserved_sliver_face_count=int(original_protected_sliver.sum()),actual_existing_raw_contact_axial_ids_protected=[7,591],actual_original_vertices=orig_count,actual_original_triangles=origF,actual_refinement_steps=stages,actual_final_vertices=len(V),actual_final_triangles=len(F),actual_changed_relief_points=len(changed),actual_changed_relief_faces=len(faces_changed),actual_local_altitude_limited_point_count=int(deformation_reduction),actual_orientation_repair_by_physical_displacement_reduction_counts=rounds,actual_unreduced_candidate_max_relief_m=float(np.max(abs(rawdisp))),actual_max_absolute_physical_relief_m=float(np.max(abs(disp))),actual_closed_oriented_positive_volume=True,actual_min_triangle_area_m2=float(area.min()),actual_signed_volume_m3=vol,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(a),len(V),len(F),len(changed),a.stat().st_size,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
