"""Actual Jacaranda connected basal crown geometry source study from exact six grounded original Jac root centerline/radii and true terrain. No Jac optic or native claim; branch attachment and all-age source held. Species identification remains provisional Jacaranda. Avoid overgrown ornamental buttress; real lateral shallow wide taper and low irregular toe arches."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial import cKDTree
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
N=132;SUB=12;M=30
GROUND_SHA='b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def terrain(tris):
 cent=tris[:,:,:2].mean(1);rad=np.linalg.norm(tris[:,:,:2]-cent[:,None],axis=2).max(1);tree=cKDTree(cent);mx=float(rad.max())+1e-8
 def ground(xy):
  xy=np.asarray(xy,dtype='f8').reshape(-1,2);ans=np.full(len(xy),-np.inf)
  for k,ids in enumerate(tree.query_ball_point(xy,mx)):
   a=tris[ids];u=a[:,1,:2]-a[:,0,:2];v=a[:,2,:2]-a[:,0,:2];w=xy[k]-a[:,0,:2];den=u[:,0]*v[:,1]-u[:,1]*v[:,0];ok=np.abs(den)>1.e-12
   if not np.any(ok):continue
   a,u,v,w,den=a[ok],u[ok],v[ok],w[ok],den[ok];b=(w[:,0]*v[:,1]-w[:,1]*v[:,0])/den;d=(u[:,0]*w[:,1]-u[:,1]*w[:,0])/den;m=(b>=-1e-9)&(d>=-1e-9)&(b+d<=1+1e-9)
   if np.any(m):ans[k]=np.max(a[m,0,2]+b[m]*(a[m,1,2]-a[m,0,2])+d[m]*(a[m,2,2]-a[m,0,2]))
  assert np.isfinite(ans).all();return ans
 return ground
def source(base):
 plan=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-source-receipt.json';assert sha(plan)=='9104499655fb7e82a0c0ea40df9cfa5840cc602fa5ca5a2b291bd63cc60b319e'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)==P['actual_target_source_numeric_archive_sha256']and P['actual_continuous_combined_host_region_source_pass']
 Gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/jac.json';assert sha(Gp)==GROUND_SHA
 G=json.loads(Gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');Q=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');o=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4')
 assert hd(B)==G['actual_original_ground_vertex_sha256']and hd(Q)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(o)==G['actual_original_ground_face_offsets_sha256']
 U=D.parent/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py';assert sha(U)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798';H={'__name__':'exact_prior_source_definitions'};exec(compile(U.read_bytes(),U.name,'exec'),H)
 d=np.arange(1.,840.01,.5);weights=H['eval_bezier'](np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f8'),d);assert hd(weights[::2])==G['actual_old_ground_pressure_values_sha256']
 f=474.;w=float(weights[int(round((f-1)*2))]);V=B.astype('f8')+w*(Q.astype('f8')-B);tri=[]
 for fan in(0,1):
  for j in range(len(o)-1):
   a=c[o[j]:o[j+1]].tolist();a=a if fan==0 else a[1:]+a[:1];tri.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1))
 gr=terrain(V[np.asarray(tri,dtype='i4')]);E=orig.binding(base,'jac')
 with np.load(n,allow_pickle=False)as z:S={i:(z[f'axis_{i:04d}_dates'],z[f'axis_{i:04d}_rings'])for i in range(7)}
 for i in range(7):
  row=next(x for x in P['actual_source_host_axis_rows']if x['axis']==i);assert hd(S[i][1])==row['actual_new_full_stored_key_sha256']
 return E,S,gr,sha(plan),w
def roof_geometry(E,S,ground,f):
 a=E['sample'](*S[0],f).astype('f8');ct=a.mean(1);assert a.shape==(13,11,3)
 roots=[E['sample'](*S[i],f).astype('f8')for i in range(1,7)]
 center=ct[0,:2];top=a[1].copy();top[:,:2]=ct[1,:2]+(top[:,:2]-ct[1,:2])*.93
 upper=np.concatenate([top[None],a[2:]],axis=0);assert np.array_equal(upper[1:],a[2:])
 p=top[:,:2]-ct[1,:2];az=np.unwrap(np.arctan2(p[:,1],p[:,0]));assert np.all(np.diff(az)>0)and az[-1]-az[0]<2*np.pi
 phi=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[az,az[0]+2*np.pi]);u=np.column_stack((np.cos(phi),np.sin(phi)))
 rtop=np.linalg.norm(p,axis=1);rin=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[rtop,rtop[0]])*1.025
 cin=center*.45+ct[1,:2]*.55
 innerxy=cin+u*rin[:,None];innerground=ground(innerxy)
 ztop=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[top[:,2],top[0,2]])
 zi=innerground+(ztop-innerground)*.52
 rs=[];maxroot=0.
 for q in roots:
  cc=q.mean(1);rr=np.linalg.norm(q-cc[:,None],axis=2).mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cc[:,:2],axis=0),axis=1))];length=float(arc[-1]);maxroot=max(maxroot,float(np.linalg.norm(cc[:,:2]-center,axis=1).max()+rr.max()))
  rs.append((cc,rr,arc/length))
 # Underground crown perimeter traces actual root-axis capsule footprint,
 # rather than a buried uniform disk. Radius is conservative at every
 # old actual root station; narrow inter-root footprint remains connected.
 rout=rin+.105
 for cc,rr,arc in rs:
  for s in range(len(cc)):
   p0=cc[s,:2]-center;pr=u@p0;perp2=np.maximum(0.,float(p0@p0)-pr*pr);capwidth=rr[s]*1.17+.028
   hit=(perp2<=capwidth*capwidth)&(pr>0.)
   reach=pr+np.sqrt(np.maximum(0.,capwidth*capwidth-perp2))+.018
   rout=np.maximum(rout,np.where(hit,reach,0.))
 # Smooth only outward to retain all real root capsule envelope points.
 raw=rout.copy();rout=np.maximum(raw,.10*np.roll(raw,-2)+.22*np.roll(raw,-1)+.36*raw+.22*np.roll(raw,1)+.10*np.roll(raw,2))
 assert np.all(rout>rin+.10)and float(rout.max())<maxroot+.12
 w=np.linspace(0.,1.,M)
 xy=np.empty((M,N,2));xy[0]=innerxy
 for j,t in enumerate(w[1:],1):
  cc=cin*(1.-smooth(t))+center*smooth(t);rad=rin*(1.-t)+rout*t;xy[j]=cc+u*rad[:,None]
 q=xy.reshape(-1,2);soil=ground(q);ridge=np.zeros(len(q))-0.030;root_id=np.full(len(q),-1,dtype='i4')
 for ix,(cc,rr,arc)in enumerate(rs):
  best=np.full(len(q),np.inf);rad=np.zeros(len(q));station=np.zeros(len(q))
  for j,(v,z)in enumerate(zip(cc[:-1,:2],cc[1:,:2])):
   d=z-v;den=float(d@d)
   if den<1e-12:continue
   t=np.clip((q-v)@d/den,0.,1.);cl=v+t[:,None]*d;dist=np.linalg.norm(q-cl,axis=1);mask=dist<best;best[mask]=dist[mask];rad[mask]=rr[j]*(1-t[mask])+rr[j+1]*t[mask];station[mask]=arc[j]*(1-t[mask])+arc[j+1]*t[mask]
  # Physically irregular real-width arches, not decorative radial tabs.
  # Near bole cambial shoulder wider and higher than distal root tips.
  width=np.maximum(.002,rad*(1.30+.42*(1.-station))+ .007*(1.-station))
  blend=np.sqrt(np.maximum(0.,1.-(best/width)**2))
  # Distal burial is a real physical terminal distance, not a fixed
  # fraction that over-suppresses naturally shorter actual roots.
  length=float(np.linalg.norm(np.diff(cc[:,:2],axis=0),axis=1).sum())
  remaining=(1.-station)*length
  fade=smooth((remaining-.022)/.095)*smooth((station-.16)/.20)
  height=-.030+(.030+(.80*rad+.010)*(1.-.38*station))*blend*fade
  mask=height>ridge;ridge[mask]=height[mask];root_id[mask]=ix
 # Trunk shoulder decays into actual root arches; all inter-root sectors
 # at distal radius are buried rather than a broad visible polygon skirt.
 d=np.linalg.norm(xy-innerxy[None],axis=2).reshape(-1)
 h0=np.broadcast_to((zi-innerground)[None],(M,N)).reshape(-1)
 shoulder=-.030+(h0+.030)*np.exp(-(d/.050)**1.65)
 k=.010;blend=np.maximum(0.,k-np.abs(shoulder-ridge));height=np.maximum(shoulder,ridge)+blend**2/(4*k)
 z=(soil+height).reshape(M,N);z[0]=zi;z[-1]=soil.reshape(M,N)[-1]-.036
 roof=np.concatenate([xy,z[:,:,None]],axis=2);under=roof[-1].copy();under[:,2]=min(float(q[:,2].min())for q in roots)-.035;assert np.all(under[:,2]<roof[-1,:,2]-.015)
 bottom=np.array([[center[0],center[1],under[0,2]]]);v=np.concatenate([upper.reshape(-1,3),roof.reshape(-1,3),under,bottom],axis=0).astype('f4')
 # Original upper trunk exact point layout. New fine ring attaches to
 # coarse old ring1 via 11 explicit fans, then welded polar roof quads.
 U=len(upper)*11;F=[]
 for j in range(len(upper)-1):
  for i in range(11):F.append([j*11+i,j*11+(i+1)%11,(j+1)*11+(i+1)%11,(j+1)*11+i])
 F.append([(len(upper)-1)*11+i for i in range(11)])
 for i in range(11):
  start=i*SUB
  for s in range(SUB):F.append([i,U+(start+s)%N,U+(start+s+1)%N])
  F.append([i,U+(start+SUB)%N,(i+1)%11])
 for j in range(M-1):
  for i in range(N):F.append([U+j*N+i,U+(j+1)*N+i,U+(j+1)*N+(i+1)%N,U+j*N+(i+1)%N])
 under0=U+M*N;rooflast=U+(M-1)*N;cap=under0+N
 for i in range(N):
  a0=rooflast+i;a1=rooflast+(i+1)%N;b0=under0+i;b1=under0+(i+1)%N
  F.append([a0,b0,b1,a1]);F.append([b0,cap,b1])
 # Postproof physical visible geometry, actual real-root angular dominance.
 rel=z.reshape(-1)-soil;mask=(rel>.002)&(d>.09);root_regions=[]
 for ix,(cc,rr,arc)in enumerate(rs):
  ii=mask&(root_id==ix);jj=(d>.09)&(root_id==ix)
  root_regions.append(dict(root_axis=ix+1,actual_visible_dorsal_roof_points=int(ii.sum()),actual_visible_dorsal_max_height_m=float(rel[ii].max())if np.any(ii)else 0.,actual_visible_root_max_radius_m=float(np.linalg.norm(q[ii]-center,axis=1).max())if np.any(ii)else 0.,actual_real_root_terminal_radius_m=float(np.linalg.norm(cc[-1,:2]-center)),actual_distal_surface_max_height_m=float(rel.reshape(M,N)[-1].max())))
 assert all(x['actual_visible_dorsal_roof_points']>0 for x in root_regions)
 return v,F,dict(actual_original_upper_trunk_exact_ring_2_through_12=True,actual_original_upper_trunk_source_sha256=hd(a[2:].astype('f4')),actual_new_ring1_max_radial_shrink_m=float(np.linalg.norm(top-a[1],axis=1).max()),actual_refined_radial_sector_count=N,actual_roof_radial_ring_count=M,actual_roof_visible_points=int((rel>.002).sum()),actual_inter_root_distal_visible_points=int(np.count_nonzero(mask&(root_id<0))),actual_roof_outermost_surface_all_buried_max_m=float(rel.reshape(M,N)[-1].max()),actual_actual_root_regions=root_regions,actual_mature_root_crown_radius_m=[float(rout.min()),float(rout.max())],actual_basal_roof_vertices=M*N,actual_underground_radial_envelope_tracks_real_root_capsule_footprint=True,actual_distal_root_burial_real_terminal_run_m=[.022,.117])
def topology(v,F):
 edges={};adj=[set()for _ in v];tris=[];vol=0.
 for a in F:
  assert len(set(a))==len(a)
  for x,y in zip(a,a[1:]+a[:1]):edges.setdefault(tuple(sorted((x,y))),[]).append((x,y));adj[x].add(y);adj[y].add(x)
  tris.extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
 assert all(len(k)==2 and k[0]==tuple(reversed(k[1]))for k in edges.values())
 done={0};todo=[0]
 while todo:
  i=todo.pop()
  for j in adj[i]-done:done.add(j);todo.append(j)
 assert len(done)==len(v)and len(v)-len(edges)+len(F)==2
 t=v[np.asarray(tris,dtype='i4')].astype('f8');A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
 assert A.min()>1e-10
 vol=float(np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6);assert vol>0.
 return dict(actual_vertices=len(v),actual_polygon_faces=len(F),actual_edges=len(edges),actual_topology_closed_oriented_manifold_euler=2,actual_connected_components=1,actual_minimum_native_face_fan_area_m2=float(A.min()),actual_signed_closed_source_volume_m3=vol)
def main(base,out):
 assert not out.exists();out.mkdir();E,S,ground,prior,w=source(base);v,F,r=roof_geometry(E,S,ground,474);t=topology(v,F)
 ar=out/'actual-jac-integrated-root-crown-mature-f474-v1.npz';np.savez_compressed(ar,vertices=v,faces_flat=np.asarray([j for f in F for j in f],dtype='i4'),face_offsets=np.r_[0,np.cumsum([len(f)for f in F])].astype('i4'))
 j=out/'actual-jac-integrated-root-crown-mature-f474-source-v1.json';j.write_text(json.dumps(dict(scope='Actual Jac source mature f474 new genuine single welded root crown, original exact corrected six real roots and true soil. Original upper trunk rings2–12 unchanged, only root foot new; no Jac actual optical or native acceptance claimed. Full other-wood/self-contact and age proof held.',actual_merged_grounded_host_source_sha256=prior,actual_ground_pressure_weight=w,actual_mature_native_source_numeric_sha256=sha(ar),actual_mature_native_source_numeric_bytes=ar.stat().st_size,actual_native_and_full_contact_held=True,**r,**t),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
