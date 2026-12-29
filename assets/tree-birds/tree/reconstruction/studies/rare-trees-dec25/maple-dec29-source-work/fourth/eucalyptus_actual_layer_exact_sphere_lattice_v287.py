"""Fold physical mapped 0.18mm paired tissue into representable float32
without fixed ULP-range failure. Solve the true sphere length equation along
a fine lattice coordinate; exact old root immutable, original 1um coordinate,
100nm thickness and direction/edge/orientation thresholds unchanged.
Actual native parent saved paper source can be independently checked."""
import itertools,hashlib
import numpy as np
def H(x):return hashlib.sha256(np.asarray(x).tobytes()).hexdigest()
def ulps(value,n):
 a=np.float32(value);r=[float(a)];lo,hi=a,a
 for i in range(n):
  lo=np.nextafter(lo,np.float32(-np.inf));hi=np.nextafter(hi,np.float32(np.inf));r.extend([float(lo),float(hi)])
 return r
def solve_pair(a0,b0,root,th=.00018):
 nearest=np.asarray(a0,'f4').astype('f8');assert not root or np.array_equal(nearest,a0);D=b0-a0;length0=np.linalg.norm(D);assert abs(length0-th)<1e-10
 # Exact spherical shell candidate solve. Unlike ±2ULP Cartesian search,
 # a fine coordinate can move hundreds of tiny lattice steps where its
 # physical error still lies within the unchanged 1um absolute radius.
 candidates=[]
 def visit(A):
  for s in range(3):
   if abs(D[s])<1e-12:continue
   other=[k for k in range(3)if k!=s]
   for pair in itertools.product(*(ulps(b0[k],2)for k in other)):
    B=np.empty(3,'f8');B[other]=pair;delta=B[other]-A[other];rest=th*th-float(delta@delta)
    if rest<=0:continue
    exact=A[s]+np.copysign(np.sqrt(rest),D[s])
    for v in ulps(exact,1):
     B[s]=v;d=B-A;ll=np.linalg.norm(d);err=abs(ll-th);cost=float(np.sum((A-a0)**2)+np.sum((B-b0)**2));cos=float(d@D/(ll*length0))
     if err<1e-7 and np.linalg.norm(A-a0)<=1e-6 and np.linalg.norm(B-b0)<=1e-6 and cos>.99999:candidates.append((cost,err,-cos,s,A.copy(),B.copy()))
 visit(nearest)
 if not candidates and not root:
  for a in itertools.product(*(ulps(x,1)for x in a0)):
   A=np.asarray(a,'f8')
   if np.linalg.norm(A-a0)<=1e-6:visit(A)
 assert candidates,'actual exact spherical representability hold'
 candidates.sort(key=lambda q:q[:4]);cost,e,negcos,s,A,B=candidates[0];return A,B,dict(actual_solved_coordinate=s,actual_final_error_m=e,actual_direction_dot=-negcos,actual_original_absolute_move_a_m=float(np.linalg.norm(A-a0)),actual_original_absolute_move_b_m=float(np.linalg.norm(B-b0)),actual_candidate_count=len(candidates))
def quant(V,F,roots):
 V=np.asarray(V,'f8');h=len(V)//2;assert h==275 and len(V)==550;th=.00018;assert np.max(np.abs(np.linalg.norm(V[h:]-V[:h],axis=1)-th))<1e-10;W=V.astype('<f4').astype('f8');assert np.array_equal(V[roots],W[roots]);old=W.copy();before=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);changed=[]
 for i in np.flatnonzero(before>=1e-7):
  i=int(i);A,B,q=solve_pair(V[i],V[h+i],i in roots,th);W[i]=A;W[h+i]=B;changed.append(dict(actual_pair=i,actual_nearest_error_m=float(before[i]),**q))
 after=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);assert after.max()<1e-7 and np.array_equal(W[roots],V[roots]) and np.array_equal(W,W.astype('<f4').astype('f8'));assert set(np.flatnonzero(np.any(W!=old,axis=1)))<={j for q in changed for j in(q['actual_pair'],h+q['actual_pair'])};disp=float(np.max(np.linalg.norm(W-V,axis=1)));assert disp<=1e-6
 F=np.asarray(F,'i4');E=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));ratio=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1)/np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);assert ratio.min()>.995 and ratio.max()<1.005;A=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);B=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]);dot=np.sum(A*B,axis=1)/(np.linalg.norm(A,axis=1)*np.linalg.norm(B,axis=1));assert dot.min()>.999
 return W,dict(actual_exact_root_count=len(roots),actual_nominal_layer_thickness_m=th,actual_f64_thickness_error_m=float(np.max(np.abs(np.linalg.norm(V[h:]-V[:h],axis=1)-th))),actual_nearest_f32_thickness_error_m=float(before.max()),actual_corrected_f32_thickness_error_m=float(after.max()),actual_changed_pairs=changed,actual_max_coordinate_displacement_m=disp,actual_edge_ratio=[float(ratio.min()),float(ratio.max())],actual_min_triangle_orientation_dot=float(dot.min()),actual_mapped_f64_sha256=H(V.astype('<f8')),actual_f32_sha256=H(W.astype('<f4')))
