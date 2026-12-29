"""Thickness-preserving nearest representable float32 coordinates for actual
mapped 0.38mm paired paper. Original chart transport remains exact f64;
physical native pair thickness original <100nm tolerance retained.
Only offending independent roundoff pairs move by ≤1µm, orientation and
edge ratios preserved; real native host/self/peer verification still required."""
import argparse,hashlib,itertools,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def candidates(v):
 z=np.asarray(v,'f4');a=np.nextafter(z,np.float32(-np.inf));b=np.nextafter(z,np.float32(np.inf));return np.asarray(list(itertools.product(*[(z[i],a[i],b[i])for i in range(3)])),'f8')
def paired_quantize(V,faces):
 V=np.asarray(V,'f8');h=len(V)//2;assert len(V)==550 and h==275;th=.00038;assert np.max(np.abs(np.linalg.norm(V[h:]-V[:h],axis=1)-th))<1e-10;W=V.astype('<f4').astype('f8');old=W.copy();before=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);changed=[]
 for i in np.flatnonzero(before>=1e-7):
  i=int(i);A=candidates(V[i]);B=candidates(V[h+i]);D=B[None,:,:]-A[:,None,:];length=np.linalg.norm(D,axis=2);err=np.abs(length-th);direction=V[h+i]-V[i];cost=np.sum((A-V[i])**2,axis=1)[:,None]+np.sum((B-V[h+i])**2,axis=1);ok=(err<9e-8)&(np.linalg.norm(A-V[i],axis=1)[:,None]<=1e-6)&(np.linalg.norm(B-V[h+i],axis=1)[None,:]<=1e-6)&((D@direction)/(length*np.linalg.norm(direction))>.99999);assert np.any(ok);cost=np.where(ok,cost,np.inf);j,k=np.unravel_index(np.argmin(cost),cost.shape);W[i]=A[j];W[h+i]=B[k];changed.append([i,float(before[i]),float(err[j,k])])
 after=np.abs(np.linalg.norm(W[h:]-W[:h],axis=1)-th);assert after.max()<1e-7 and np.array_equal(W,W.astype('<f4').astype('f8'));assert set(np.flatnonzero(np.any(W!=old,axis=1)))<={j for i,*_ in changed for j in (i,h+i)};disp=float(np.max(np.linalg.norm(W-V,axis=1)));assert disp<=1e-6
 F=np.asarray(faces,'i4');E=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));ratio=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1)/np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);assert ratio.min()>.995 and ratio.max()<1.005;A=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);B=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]);dot=np.sum(A*B,axis=1)/(np.linalg.norm(A,axis=1)*np.linalg.norm(B,axis=1));assert dot.min()>.999
 q=dict(actual_nominal_thickness_m=th,actual_original_strict_f32_thickness_limit_m=1e-7,actual_prequantization_mapped_f64_sha256=H(V.astype('<f8').tobytes()),actual_nearest_independent_f32_sha256=H(old.astype('<f4').tobytes()),actual_corrected_paired_f32_sha256=H(W.astype('<f4').tobytes()),actual_original_independent_max_error_m=float(before.max()),actual_corrected_max_error_m=float(after.max()),actual_changed_pairs=changed,actual_max_coordinate_displacement_m=disp,actual_edge_ratio=[float(ratio.min()),float(ratio.max())],actual_min_triangle_orientation_dot=float(dot.min()))
 return W,q
def main(source,out):
 b=source.read_bytes();assert H(b)=='58160b5c0f7a7f1367a8c0bc09dfc0ac239aa3de337dedee8c3118e043e07580';rows=[]
 for r in json.loads(b):
  V=np.asarray(r['actual_vertices'],'f8');W,q=paired_quantize(V,r['faces']);q['id']=r['id'];rows.append(q)
 out.write_bytes(raw(dict(scope='Exact source own f64 geometry quantization representability proof for both V765 ribbons. Original strict100nm thickness retained, only offending pair chosen nearest f32. Actual native mapped recipient physical geometry checks still required.',actual_source_sha256=H(b),actual_rows=rows)));print(json.dumps(rows,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
