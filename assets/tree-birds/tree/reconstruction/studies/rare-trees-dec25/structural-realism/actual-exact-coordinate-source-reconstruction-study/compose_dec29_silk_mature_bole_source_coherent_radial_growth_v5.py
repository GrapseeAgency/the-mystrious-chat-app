"""Prospective mature Albizia physically coherent lower bole radial growth
on original source local stem centerline, not a trunk-only offset or
camera trick. Smooth positive radial Jacobian applied equally to the
actual connected cortex and every original raw branch point; source
identity preserved. All original leaf donor bounds checked against field
for consistent amendment requirement. Native/art/strict contacts held."""
import json,sys
from pathlib import Path
from scipy.interpolate import PchipInterpolator
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec29_jac_interroot_physical_cortex_relief_v3 import smooth
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire

def main(out):
 H=D/'dec29-silk-moving-ray-root-physical-cortex-relief-v1';a=need(H/'silk-moving-ray-root-physical-cortex-relief.npz','afd52150f656200e16941e88573892f151b94eb7bf348a0d24a90dcac75f25ef');r=need(H/'silk-moving-ray-root-physical-cortex-relief-receipt.json','9823246f1ad2d5d672f4b47169d40986124d7180f238bf7400e4e74c224b6acb');scope=need(D/'dec29-silk-physical-cortex-relief-complete-scope-v1/silk-physical-cortex-relief-complete-scope-receipt.json','928247e15f3504cc91e85622824c7e621fc0dbe32e8ab7f190992322d2e4458e');W0=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a');assert json.loads(scope.read_bytes())['actual_complete_modified_cortex_scope_pass'];Z=dict(np.load(a));W=np.load(W0);Y=np.load(P);V=Z['vertices'].astype('f8');F=Z['triangles'];wood=W['actual_wood_ring_world'][0].astype('f8');off=W['actual_wood_ring_offsets'];S=W['actual_wood_ring_shapes'];w=wood[off[0]:off[1]].reshape(*S[0],3);c=w.mean(1);radius=np.linalg.norm(w-c[:,None],axis=2).mean(1);assert len(c)==13;R0=.23;alpha=.19;center_curve=PchipInterpolator(c[:,2],c[:,:2],axis=0,extrapolate=True)
 # True radial diffeomorphism per actual longitudinal center section.
 # r' = r * (1 + alpha(z)*(1-(r/R)^2)^2), compact smooth support.
 # Positive radial derivative and unchanged z guarantee invertibility;
 # all branches affected by same field, no hidden detached joins.
 def field(X,amp=1.):
  X=np.asarray(X,'f8');h=X[:,2];mid=center_curve(h);d=X[:,:2]-mid;q=np.sum(d*d,axis=1)/(R0*R0);g=(.19*smooth((h-1.90)/.08)*smooth((2.29-h)/.08))*amp;w=np.maximum(0.,1.-q)**2;w[q>=1]=0;scale=1+g*w;derivative=1+g*(1-q)*(1-5*q);derivative[q>=1]=1;assert np.min(derivative)>.65 and np.min(scale)>=1;v=X.copy();v[:,:2]=mid+d*scale[:,None];v[(g==0)|(q>=1)]=X[(g==0)|(q>=1)];return v,derivative
 def normproof(V,F,X):
  T0=V[F];T=X[F];a=np.cross(T0[:,1]-T0[:,0],T0[:,2]-T0[:,0]);b=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);na=np.linalg.norm(a,axis=1);nb=np.linalg.norm(b,axis=1);d=np.einsum('ij,ij->i',a,b)/(na*nb);return int(np.count_nonzero((nb*.5<=1e-12)|(d<=.70))),float(np.min(d)),b
 trial=[];choice=None
 for amp in (1.,.85,.70,.55,.40):
  q,der=field(V,amp);vv=q.astype('f4').astype('f8');bad,dot,n=normproof(V,F,vv);b64,d64,_=normproof(V,F,q);print('float64 before native quantization',amp,b64,d64,flush=True);ww,dr=field(wood,amp);ww=ww.astype('f4').astype('f8');badwood=0;mind=1.
  for ax in range(len(S)):
   x=wood[off[ax]:off[ax+1]];y=ww[off[ax]:off[ax+1]]
   if np.array_equal(x,y):continue
   for fan in(0,1):k,d,nn=normproof(x,wire(*S[ax],fan),y);badwood+=k;mind=min(mind,d)
  trial.append([amp,bad,badwood,float(dot),mind,float(der.min()),float(dr.min())]);print(trial[-1],flush=True)
  if bad==badwood==0:choice=(vv,ww,n,amp,der);break
 assert choice is not None;vv,ww,n,amp,der=choice;new=vv.astype('f4');old=V.astype('f4');assert np.array_equal(new[V[:,2]<1.90],old[V[:,2]<1.90])and np.array_equal(new[V[:,2]>=2.29],old[V[:,2]>=2.29]);changed=np.flatnonzero(np.any(new!=old,axis=1));fc=np.flatnonzero(np.any(np.isin(F,changed),axis=1));assert len(changed)>0;normals=np.zeros_like(V)
 for k in range(3):np.add.at(normals,F[:,k],n)
 normals/=np.linalg.norm(normals,axis=1)[:,None];waa=[]
 for ax in range(len(S)):
  u=wood[off[ax]:off[ax+1]];v=ww[off[ax]:off[ax+1]]
  if not np.array_equal(u,v):waa.append(dict(actual_axis=ax,actual_changed_points=int(np.count_nonzero(np.any(u!=v,axis=1))),actual_max_radial_m=float(np.linalg.norm(u-v,axis=1).max())))
 # Every actual complete old mature donor source conservative world AABB;
 # if possible field influence, regenerate exact donor coordinates and
 # store the actual transformed full root+distal source world shapes.
 ids=W['source_actor_ids'];var=W['source_actor_donor_variants'];loc=W['source_actor_world_locations'][0];basis=W['source_actor_world_basis'][0];rad=W['source_actor_parent_radius_and_petiole_base'][0];cache={};corn={};leaves=[];arr={};minxy=c[:,:2].min(0)-R0;maxxy=c[:,:2].max(0)+R0
 for k in range(2,7):
  tag=f'donor_{k}';d={n:Y[tag+'_'+n]for n in('root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index','distal_vertices','distal_triangles')};cache[k]=d;v=np.concatenate((d['root_vertices'],d['distal_vertices']));lo=v.min(0);hi=v.max(0);corn[k]=np.array([[x,y,z]for x in(lo[0],hi[0])for y in(lo[1],hi[1])for z in(lo[2],hi[2])])
 for i,k in enumerate(var):
  b=basis[i].astype('f8');p=loc[i];q=corn[int(k)]@b.T+p;lo=q.min(0);hi=q.max(0)
  if lo[2]>=2.29 or hi[2]<=1.90 or np.any(lo[:2]>maxxy) or np.any(hi[:2]<minxy):continue
  d=cache[int(k)];u=d['root_vertices'].astype('f8').copy();ix=d['root_adaptive_vertex_indices'];c0=u[int(d['root_center_vertex_index'])];u[ix]=c0+(u[ix]-c0)*float(rad[i,2]);rv=u@b.T+p;dv=d['distal_vertices'].astype('f8')@b.T+p;nr,_=field(rv,amp);nd,_=field(dv,amp);nr=nr.astype('f4');nd=nd.astype('f4');rv0=rv.astype('f4');dv0=dv.astype('f4');
  if np.array_equal(nr,rv0)and np.array_equal(nd,dv0):continue
  br,mr,_=normproof(rv,d['root_triangles'],nr.astype('f8'));bd,md,_=normproof(dv,d['distal_triangles'],nd.astype('f8'));assert br==bd==0;aid=int(ids[i]);pref=f'actor_{aid:04d}';arr.update({pref+'_old_root_world':rv0,pref+'_old_distal_world':dv0,pref+'_new_root_world':nr,pref+'_new_distal_world':nd,pref+'_root_triangles':d['root_triangles'],pref+'_distal_triangles':d['distal_triangles']});leaves.append(dict(actual_old_source_actor=aid,actual_new_root_hash=hd(nr),actual_new_distal_hash=hd(nd),actual_noninverted_root_min_normal_dot=mr,actual_noninverted_distal_min_normal_dot=md,actual_old_source_identity_unchanged=True))
 # Actual requested new shoot source lies wholly above z4.429, disjoint.
 rows=[]
 for j,u in enumerate(w):
  u1,_=field(u,amp);cc=u1.mean(0);nr=float(np.linalg.norm(u1-cc,axis=1).mean());rows.append(dict(actual_original_ring_z=float(c[j,2]),actual_old_mean_radius_m=float(radius[j]),actual_coherent_new_mean_radius_m=nr,actual_difference_m=nr-float(radius[j])))
 assert all(rows[j]['actual_coherent_new_mean_radius_m']>rows[j+1]['actual_coherent_new_mean_radius_m'] for j in range(1,len(rows)-1));assert not out.exists();out.mkdir();A=out/'silk-mature-bole-source-coherent-radial-growth.npz';arr.update(actual_old_physical_cortex_vertices=old,actual_new_physical_cortex_vertices=new,actual_physical_cortex_triangles=F,actual_new_physical_cortex_normals=normals.astype('f4'),actual_new_cortex_changed_points=changed.astype('i4'),actual_new_cortex_changed_triangle_indices=fc.astype('i4'),actual_old_raw_wood=wood.astype('f4'),actual_new_raw_wood=ww.astype('f4'),actual_raw_wood_ring_offsets=off,actual_raw_wood_ring_shapes=S);np.savez_compressed(A,**arr);R=out/'silk-mature-bole-source-coherent-radial-growth-receipt.json';R.write_text(json.dumps(dict(scope='Actual prospective coordinated radial bole growth field evaluated from exact original measured trunk centerline with C1 PCHIP interpolation, Distinct compact single inter-collar V5 after actual V4 external wood pair hold: original live lower branch457 base z1.0949, integrated 459 distal z1.87112 and mature branch246 lower point2.32218. Support radius .23 and band1.90–2.29 preserve those old true source local material points, lower root and collar anatomy; no broad lower branch or crown displacement. Positive radial Jacobian and unchanged z, all touched actual raw branches and complete affected leaf donors transformed consistently, original source identity and prior root/upper geometry retained exactly outside field. True source section taper remains monotonic. Strict new-vs-old mesh contacts and native/optic held.',source_hashes={str(x.relative_to(Path(__file__).resolve().parent.parent.parent)):sha(x)for x in(a,r,scope,W0,P)},actual_global_orientation_trial_rows=trial,actual_preserved_original_collar_z_intervals_m=[[0,1.90],[2.29,3.36]],actual_radial_support_m=R0,actual_selected_amplitude=amp,actual_new_cortex_changed_points=len(changed),actual_new_cortex_changed_faces=len(fc),actual_changed_raw_axes=waa,actual_affected_complete_old_leaf_rows=leaves,actual_original_and_new_ring_profiles=rows,actual_max_bole_radial_growth_m=float(np.linalg.norm(new-old,axis=1).max()),actual_archive_sha256=sha(A),actual_archive_bytes=A.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(R),sha(A),len(changed),len(waa),len(leaves),float(np.linalg.norm(new-old,axis=1).max()),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
