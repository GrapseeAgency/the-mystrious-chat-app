"""Fresh physically measured Albizia f451 connected basal envelope.
Actual raw roots retained/original stem ring1 onward exact. Correct explicit moving-ray coordinate, not mismatched fixed-origin radius. Root arch
elevation follows original real section crest rather than synthetic
all-six exposed buttresses. Original old merged source still missing."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from derive_actual_jac_integrated_root_crown_mature_v1 import topology
import collections
def terrain(tris):
 # Exact old triangle barycentric acceptance/max height. XY buckets
 # only exclude triangles whose exact XY bounds cannot contain a query.
 b=collections.defaultdict(list)
 for i,t in enumerate(tris):
  lo=np.floor(t[:,:2].min(0)*2).astype(int);hi=np.floor(t[:,:2].max(0)*2).astype(int)
  for x in range(lo[0],hi[0]+1):
   for y in range(lo[1],hi[1]+1):b[x,y].append(i)
 def ground(q):
  q=np.asarray(q,dtype='f8');res=np.full(len(q),np.nan);groups=collections.defaultdict(list)
  for i,key in enumerate(np.floor(q*2).astype(int)):groups[tuple(key)].append(i)
  for key,ix in groups.items():
   X=tris[b[key]];e=X[:,1,:2]-X[:,0,:2];f=X[:,2,:2]-X[:,0,:2];p=q[ix,None,:]-X[None,:,0,:2];det=e[:,0]*f[:,1]-e[:,1]*f[:,0];good=abs(det)>1e-12;det=np.where(good,det,1.)
   u=(p[:,:,0]*f[None,:,1]-p[:,:,1]*f[None,:,0])/det[None,:];t=(e[None,:,0]*p[:,:,1]-e[None,:,1]*p[:,:,0])/det[None,:];m=good[None,:]&(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9)
   z=X[None,:,0,2]+u*(X[:,1,2]-X[:,0,2])[None,:]+t*(X[:,2,2]-X[:,0,2])[None,:]
   assert m.any(1).all();res[ix]=np.where(m,z,-np.inf).max(1)
  assert np.isfinite(res).all();return res
 return ground
def main(out):
 G=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';p=need(G/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32');pr=need(G/'fresh-silk-complete-adult-seasonal-source-assembly-receipt.json','22c016ec120306390117e76bb739c3ce5348d08abe303ca8d5d92561cb238992')
 C0=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';cpth=need(C0/'fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 Q=np.load(p,allow_pickle=False);O=np.load(cpth,allow_pickle=False);J=json.loads(pr.read_bytes());assert Q['source_frames'][0]==O['source_frames'][0]==451
 W=O['actual_wood_ring_world'][0];off0=O['actual_wood_ring_offsets'];sh=O['actual_wood_ring_shapes'];raw=[W[off0[i]:off0[i+1]].reshape(*sh[i],3).astype('f8')for i in range(7)];a=raw[0];roots=raw[1:];C=a.mean(1);assert a.shape==(13,11,3)
 V=Q['exact_original_ground_selected_world'][0];co=Q['exact_original_ground_face_corners'];off=Q['exact_original_ground_face_offsets'];FF=[co[off[i]:off[i+1]].tolist()for i in range(len(off)-1)];soil=[]
 for fan in(0,1):
  tt=[]
  for f in FF:
   f=f[fan:]+f[:fan];tt.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
  soil.append(terrain(V[np.asarray(tt,dtype='i4')].astype('f8')))
 # Actual upper trunk including ring1 exactly; connect a finer physical
 # shoulder whose visible height is controlled by old basal ring0 and
 # actual ambient grade, without invented inflated root arches.
 N=132;SUB=12;M=30;center=C[0,:2];top=a[1].copy();upper=a[1:].copy();assert np.array_equal(upper,a[1:])
 P=top[:,:2]-C[1,:2];az=np.unwrap(np.arctan2(P[:,1],P[:,0]));assert np.all(np.diff(az)>0)
 phi=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[az,az[0]+2*np.pi]);u=np.column_stack((np.cos(phi),np.sin(phi)))
 rt=np.linalg.norm(P,axis=1);rtop=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[rt,rt[0]])
 P0=a[0,:,:2]-center;az0=np.unwrap(np.arctan2(P0[:,1],P0[:,0]));assert np.all(np.diff(az0)>0)
 ph0=(phi-az0[0])%(2*np.pi)+az0[0];r0=np.interp(ph0,np.r_[az0,az0[0]+2*np.pi],np.r_[np.linalg.norm(P0,axis=1),np.linalg.norm(P0[0])]);z0=np.interp(ph0,np.r_[az0,az0[0]+2*np.pi],np.r_[a[0,:,2],a[0,0,2]])
 ztop=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[top[:,2],top[0,2]])
 # actual original bole grade transition shoulder from ring1 toward
 # ring0; true ring0 mostly buried. Inner ring follows first 20%.
 # Actual six raw root trajectories set asymmetric near-grade
 # shoulder. The old uniform broad subterranean ring0 stays in
 # source custody; new visible inter-root bays do not inherit its
 # full bell diameter in directions without shallow root support.
 r0_original=r0.copy();probe=center+u*(.91*r0)[:,None];supports=[]
 for root in roots:
  cc=root.mean(1);rr=np.linalg.norm(root-cc[:,None],axis=2).mean(1);score=np.zeros(N)
  for j,(v,b) in enumerate(zip(cc[:-1],cc[1:])):
   d=b[:2]-v[:2];t=np.clip(((probe-v[:2])*d).sum(1)/np.dot(d,d),0,1);dist=np.linalg.norm(probe-(v[:2]+t[:,None]*d),axis=1);r=rr[j]*(1-t)+rr[j+1]*t;h=v[2]*(1-t)+b[2]*t+r
   g0=np.maximum(soil[0](probe),soil[1](probe));shallow=np.clip((h-g0+.075)/.095,0,1);score=np.maximum(score,np.exp(-.5*(dist/(r*1.2+.012))**2)*shallow)
  supports.append(score)
 support=np.max(supports,axis=0);support=.62*support+.19*np.roll(support,1)+.19*np.roll(support,-1)
 r0=rtop+(r0-rtop)*(.38+.62*support)
 # Measured ring2-to-ring1 tangent, monotone axial taper to physically
 # narrower inter-root near-grade ring. Root crest paths unchanged.
 a2=a[2];P2=a2[:,:2]-C[2,:2];az2=np.unwrap(np.arctan2(P2[:,1],P2[:,0]));assert np.all(np.diff(az2)>0)
 ph2=(phi-az2[0])%(2*np.pi)+az2[0];r2=np.interp(ph2,np.r_[az2,az2[0]+2*np.pi],np.r_[np.linalg.norm(P2,axis=1),np.linalg.norm(P2[0])]);z2=np.interp(ph2,np.r_[az2,az2[0]+2*np.pi],np.r_[a2[:,2],a2[0,2]])
 sec=r0-rtop;assert np.min(sec)>0 and np.min(z2-ztop)>0
 tangent=np.clip((rtop-r2)/(z2-ztop)*(ztop-z0),0,3*sec);terminal=sec
 def radial_at(t):
  t=np.asarray(t);return (2*t**3-3*t**2+1)*rtop+(t**3-2*t**2+t)*tangent+(-2*t**3+3*t**2)*r0+(t**3-t**2)*terminal
 sample=np.linspace(0,1,129)[:,None];radial_profile=radial_at(sample);assert np.min(np.diff(radial_profile,axis=0))>=-1e-12
 cin=.8*C[1,:2]+.2*center;rin=radial_at(.2);zi=.8*ztop+.2*z0
 rs=[];rout=np.maximum(r0+.075,rin+.075)
 for root in roots:
  cc=root.mean(1);rr=np.linalg.norm(root-cc[:,None],axis=2).mean(1);rs.append((cc,rr))
  for i,(c,r) in enumerate(zip(cc,rr)):
   v=c[:2]-center;projection=(u*v).sum(1);dist2=np.maximum(0,np.dot(v,v)-projection**2);wid=r*1.13+.015;on=(projection>0)&(dist2<=wid*wid);reach=projection+np.sqrt(np.maximum(0.,wid**2-dist2))+.015;rout=np.maximum(rout,np.where(on,reach,0))
 raw=rout.copy();rout=np.maximum(raw,.10*np.roll(raw,-2)+.22*np.roll(raw,-1)+.36*raw+.22*np.roll(raw,1)+.10*np.roll(raw,2))
 w=np.linspace(0,1,M);xy=np.empty((M,N,2))
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 for j,t in enumerate(w):
  c=cin*(1-smooth(t))+center*smooth(t);r=rin+(rout-rin)*t;xy[j]=c+u*r[:,None]
 q=xy.reshape(-1,2);ground=np.maximum(soil[0](q),soil[1](q));ridge=ground-.041;rid=np.full(len(q),-1,dtype='i4')
 # Actual surface heights derive physical centreline z and cross
 # section radius on original root; no forced above-ground minima.
 for ix,(cc,rr) in enumerate(rs):
  best=np.full(len(q),np.inf);height=np.full(len(q),-np.inf)
  for i,(v,b) in enumerate(zip(cc[:-1],cc[1:])):
   d=b[:2]-v[:2];t=np.clip(((q-v[:2])*d).sum(1)/np.dot(d,d),0,1);dist=np.linalg.norm(q-(v[:2]+t[:,None]*d),axis=1);r=rr[i]*(1-t)+rr[i+1]*t;centerZ=v[2]*(1-t)+b[2]*t;inside=dist<r
   val=np.where(inside,centerZ+np.sqrt(np.maximum(0.,r*r-dist*dist)),-np.inf);height=np.maximum(height,val);best=np.minimum(best,dist)
  better=height>ridge;ridge[better]=height[better];rid[better]=ix
 # Real lower ring0 is z0 and the first finer ring is zi. Interpolate
 # actual taper to ring0, then smoothly bury inter-root skin. No
 # arbitrary all-root visible requirement.
 radial=rin[None,:]+(rout-rin)[None,:]*w[:,None];
 # Each radial profile is relative to its own moving center; the old
 # fixed-ground origin norm mixed up profile and translated ring coordinates.
 # At ring0 this radial coordinate equals the actual rin exactly.
 assert np.array_equal(radial[0],rin) and np.all(np.diff(radial,axis=0)>0)
 t=np.column_stack([np.interp(radial[:,i],radial_profile[:,i],sample[:,0])for i in range(N)]);shoulder=ztop[None,:]*(1-t)+z0[None,:]*t
 beyond=np.maximum(radial-r0,0);shoulder=shoulder.reshape(-1);fade=smooth(beyond.reshape(-1)/.06);shoulder=shoulder*(1-fade)+(ground-.041)*fade
 # Smooth max of real shoulder and measured physical root ridge only
 # below 3mm skin blend. Envelope outside old root footprint buried.
 k=.003;z=np.maximum(shoulder,ridge)+np.maximum(0,k-abs(shoulder-ridge))**2/(4*k);z=z.reshape(M,N);z[0]=zi;z[-1]=ground.reshape(M,N)[-1]-.042
 roof=np.concatenate((xy,z[:,:,None]),axis=2);under=roof[-1].copy();under[:,2]=min(float(r[:,:,2].min())for r in roots)-.024;assert np.all(under[:,2]<roof[-1,:,2]-.015)
 bottom=np.array([[center[0],center[1],under[0,2]]]);v=np.concatenate((upper.reshape(-1,3),roof.reshape(-1,3),under,bottom)).astype('f4');U=len(upper)*11;F=[]
 for j in range(len(upper)-1):
  for i in range(11):F.append([j*11+i,j*11+(i+1)%11,(j+1)*11+(i+1)%11,(j+1)*11+i])
 F.append([(len(upper)-1)*11+i for i in range(11)])
 for i in range(11):
  st=i*SUB
  for j in range(SUB):F.append([i,U+(st+j)%N,U+(st+j+1)%N])
  F.append([i,U+(st+SUB)%N,(i+1)%11])
 roof_start=len(F)
 for j in range(M-1):
  for i in range(N):F.append([U+j*N+i,U+(j+1)*N+i,U+(j+1)*N+(i+1)%N,U+j*N+(i+1)%N])
 roof_end=len(F);under0=U+M*N;last=U+(M-1)*N;cap=under0+N
 for i in range(N):
  a0=last+i;a1=last+(i+1)%N;b0=under0+i;b1=under0+(i+1)%N;F.append([a0,b0,b1,a1]);F.append([b0,cap,b1])
 # Existing closed oriented manifold gate; both source roof side
 # diagonals and local original upper face topology verified.
 tproof=topology(v,F);fans=[]
 for fan in(0,1):
  tri=[];rooftri=[]
  for i,f in enumerate(F):
   f=f[fan:]+f[:fan];tt=[(f[0],f[j],f[j+1])for j in range(1,len(f)-1)];tri.extend(tt)
   if roof_start<=i<roof_end:rooftri.extend(tt)
  T=v[np.asarray(tri,dtype='i4')].astype('f8');rT=v[np.asarray(rooftri,dtype='i4')].astype('f8');A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*.5;RA=np.cross(rT[:,1]-rT[:,0],rT[:,2]-rT[:,0])[:,2];assert A.min()>1e-10 and RA.min()>0;fans.append(dict(fan=fan,min_triangle_area_m2=float(A.min()),min_roof_xy_double_area_m2=float(RA.min())))
 assert np.array_equal(v[:U],a[1:].astype('f4').reshape(-1,3))
 rel=z.reshape(-1)-ground;root_regions=[]
 for i in range(6):
  mask=(rid==i)&(rel>.002)&(radial.reshape(-1)>r0.repeat(M).reshape(N,M).T.reshape(-1))
  root_regions.append(dict(axis=i+1,visible_exact_measured_crest_region_points=int(mask.sum()),actual_visible_height_max_m=float(rel[mask].max())if mask.any()else 0.))
 assert not out.exists();out.mkdir();ar=out/'silk-mature-measured-root-shoulder.npz';np.savez_compressed(ar,vertices=v,faces_flat=np.asarray([k for f in F for k in f],dtype='i4'),face_offsets=np.r_[0,np.cumsum([len(x)for x in F])].astype('i4'))
 rec=out/'silk-mature-measured-root-shoulder-receipt.json';rec.write_text(json.dumps(dict(scope='Distinct physically measured Albizia f451 (actual Silk f451 measured asymmetric inter-root shoulder and continuous measured taper, earlier source retained; actual moving-center ray parameter used) connected basal source candidate only. Actual original upper rings1–12 exact and original raw root axes preserved separately, new envelope uses actual root centre elevations/radii and old basal taper, not forced six ornamental buttresses. Closed local topology/roof orientation both fans. Previous integrated roof remains separate; full root-to-wood/global contact/continuous/native/optics remain held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,pr,cpth)},actual_source_local_topology_pass=True,actual_upper_rings_1_through_12_exact=True,actual_original_uniform_bell_lower_radius_range=[float(r0_original.min()),float(r0_original.max())],actual_new_interroot_radius_range=[float(r0.min()),float(r0.max())],actual_real_root_support_range=[float(support.min()),float(support.max())],actual_measured_tangent_monotonic=True,actual_moving_ray_coordinate_used=True,actual_old_fixed_origin_profile_mismatch_removed=True,actual_old_raw_root_axes_retained=True,actual_root_crest_regions=root_regions,actual_root_outer_boundary_max_above_grade=float(rel.reshape(M,N)[-1].max()),actual_topology=tproof,actual_both_fans=fans,actual_archive_sha256=sha(ar),actual_archive_bytes=ar.stat().st_size),indent=2)+'\n');print(sha(rec),sha(ar),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
