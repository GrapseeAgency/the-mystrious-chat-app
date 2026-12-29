"""Exact old outer tissue anchor stays representable float32. New 0.18mm
paired outer rind quantized only where original 100nm physical limit needs,
with no movement at literal existing root. Local f64 transport preserved."""
import hashlib,itertools
import numpy as np
def H(x):return hashlib.sha256(np.asarray(x).tobytes()).hexdigest()
def candidates(v):
 z=np.asarray(v,'f4');a=np.nextafter(z,np.float32(-np.inf));b=np.nextafter(z,np.float32(np.inf));a2=np.nextafter(a,np.float32(-np.inf));b2=np.nextafter(b,np.float32(np.inf));return np.asarray(list(itertools.product(*[(z[i],a[i],b[i],a2[i],b2[i])for i in range(3)])),'f8')
def quant(V,F,roots):
 V=np.asarray(V,'f8');h=len(V)//2;assert h==275 and len(V)==550;th=.00018;assert np.max(np.abs(np.linalg.norm(V[h:]-V[:h],axis=1)-th))<1e-10;W=V.astype('<f4').astype('f8');assert np.array_equal(V[roots],W[roots]);old=W.copy();before=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);changed=[]
 for i in np.flatnonzero(before>=1e-7):
  i=int(i);A=V[i][None,:]if i in roots else candidates(V[i]);B=candidates(V[h+i]);D=B[None,:,:]-A[:,None,:];length=np.linalg.norm(D,axis=2);err=np.abs(length-th);direction=V[h+i]-V[i];cost=np.sum((A-V[i])**2,axis=1)[:,None]+np.sum((B-V[h+i])**2,axis=1);ok=(err<1e-7)&(np.linalg.norm(A-V[i],axis=1)[:,None]<=1e-6)&(np.linalg.norm(B-V[h+i],axis=1)[None,:]<=1e-6)&((D@direction)/(length*np.linalg.norm(direction))>.99999);assert np.any(ok),(i,float(before[i]));cost=np.where(ok,cost,np.inf);j,k=np.unravel_index(np.argmin(cost),cost.shape);W[i]=A[j];W[h+i]=B[k];changed.append([i,float(before[i]),float(err[j,k])])
 after=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);assert after.max()<1e-7 and np.array_equal(W[roots],V[roots]) and np.array_equal(W,W.astype('<f4').astype('f8'));assert set(np.flatnonzero(np.any(W!=old,axis=1)))<={j for i,*_ in changed for j in (i,h+i)};disp=float(np.max(np.linalg.norm(W-V,axis=1)));assert disp<=1e-6
 F=np.asarray(F,'i4');E=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));ratio=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1)/np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);assert ratio.min()>.995 and ratio.max()<1.005;A=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);B=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]);dot=np.sum(A*B,axis=1)/(np.linalg.norm(A,axis=1)*np.linalg.norm(B,axis=1));assert dot.min()>.999
 return W,dict(actual_exact_root_count=len(roots),actual_nominal_layer_thickness_m=th,actual_f64_thickness_error_m=float(np.max(np.abs(np.linalg.norm(V[h:]-V[:h],axis=1)-th))),actual_nearest_f32_thickness_error_m=float(before.max()),actual_corrected_f32_thickness_error_m=float(after.max()),actual_changed_pairs=changed,actual_max_coordinate_displacement_m=disp,actual_edge_ratio=[float(ratio.min()),float(ratio.max())],actual_min_triangle_orientation_dot=float(dot.min()),actual_mapped_f64_sha256=H(V.astype('<f8')),actual_f32_sha256=H(W.astype('<f4')))
