"""Distinct single connected Silk basal root crown, motivated by actual
same-camera visual rejection. Replace 11-sided stump with physically derived
six original-root dorsal arches and inter-root buried ground skin. Preserve
original upper trunk ring2 onward exactly, all original root-axis sources
untouched on disk. Fine mutually welded surface and closed underside; actual
six root centerline/radius profiles drive individual ridge positions/widths.
Refined strict root footprint and reduced inter-root shoulder, provisional mature source first; native, age keys and collision independent."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial import cKDTree
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
N=132;SUB=12;M=30
BASE_SHA='28607e05f14d1b585e96d311588eb3320fd1001d30f0b430ac80ba56113c8b8d'
CAND_SHA='0ce7fef927463379b7833d7eb8077c04f1b9621827b805ba5256c8280e346146'
GROUND_SHA='20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa'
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
 b=D/'actual-silk-physical-diagnostic-baseline-rootmacro-v1/actual-native-optic-receipt.json';c=D/'actual-silk-physical-diagnostic-candidate-rootmacro-v2/actual-native-optic-receipt.json'
 assert sha(b)==BASE_SHA and sha(c)==CAND_SHA
 Gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json';assert sha(Gp)==GROUND_SHA
 G=json.loads(Gp.read_bytes());V=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');o=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4')
 assert hd(V)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(o)==G['actual_original_ground_face_offsets_sha256']
 tri=[]
 for fan in(0,1):
  for j in range(len(o)-1):
   a=c[o[j]:o[j+1]].tolist();a=a if fan==0 else a[1:]+a[:1];tri.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1))
 gr=terrain(V[np.asarray(tri,dtype='i4')].astype('f8'));E=orig.binding(base,'silk');S={i:(E['original'][i][0],E['combined'].get(i,E['original'][i][1]))for i in range(7)}
 return E,S,gr
def roof_geometry(E,S,ground,f):
 a=E['sample'](*S[0],f).astype('f8');ct=a.mean(1);assert a.shape==(13,11,3)
 roots=[E['sample'](*S[i],f).astype('f8')for i in range(1,7)]
 center=ct[0,:2]
 # Physical age follows actual source stem radial growth, not calendar
 # paint. Mature f451 onward is EXACT V3 source; early arch emergence
 # smoothly fades in only after living root tissue has formed.
 aw=float(smooth((f-115.)/336.))
 g=1. if f>=451. else max(.028,min(1.,(float(np.linalg.norm(a[1]-ct[1],axis=1).mean())/.31561)**.45))
 emerge=float(smooth((f-115.)/145.))
 top=a[1].copy();top[:,:2]=ct[1,:2]+(top[:,:2]-ct[1,:2])*(1.-.12*aw)
 upper=np.concatenate([top[None],a[2:]],axis=0);assert np.array_equal(upper[1:],a[2:])
 p=top[:,:2]-ct[1,:2];az=np.unwrap(np.arctan2(p[:,1],p[:,0]));assert np.all(np.diff(az)>0)and az[-1]-az[0]<2*np.pi
 phi=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[az,az[0]+2*np.pi]);u=np.column_stack((np.cos(phi),np.sin(phi)))
 rtop=np.linalg.norm(p,axis=1);r0=np.linalg.norm(a[0,:,:2]-ct[0,:2],axis=1)
 rr=(1.-aw)*(.48*r0+.52*rtop)+aw*rtop*1.025
 rin=np.interp(np.arange(N)/SUB,np.arange(12),np.r_[rr,rr[0]])
 # In an early thin stem, unsupported moving polar centers fold narrow
 # circumferential cells. Keep the basal ring concentric with the real
 # root origin while its upper stem carries the original lateral lean.
 # The material shoulder thickening gradually permits mature eccentricity.
 # Mature aw=1 is exact V3 center; no contact threshold change.
 shift=.55*aw**6
 cin=center*.45+ct[1,:2]*.55 if aw==1. else center*(1.-shift)+ct[1,:2]*shift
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
 rout=rin+max(.105*g,1.2*float(np.linalg.norm(cin-center))+.002*g)
 for cc,rr,arc in rs:
  for s in range(len(cc)):
   p0=cc[s,:2]-center;pr=u@p0;perp2=np.maximum(0.,float(p0@p0)-pr*pr);capwidth=rr[s]*1.20+.034*g
   hit=(perp2<=capwidth*capwidth)&(pr>0.)
   reach=pr+np.sqrt(np.maximum(0.,capwidth*capwidth-perp2))+.018*g
   rout=np.maximum(rout,np.where(hit,reach,0.))
 # Smooth only outward to retain all real root capsule envelope points.
 raw=rout.copy();rout=np.maximum(raw,.10*np.roll(raw,-2)+.22*np.roll(raw,-1)+.36*raw+.22*np.roll(raw,1)+.10*np.roll(raw,2))
 assert np.all(rout>rin+.10*g)and float(rout.max())<maxroot+.12*g+float(np.linalg.norm(cin-center))
 w=np.linspace(0.,1.,M)**(1.+1.4*(1.-aw))
 xy=np.empty((M,N,2));xy[0]=innerxy
 for j,t in enumerate(w[1:],1):
  b=(1.-aw)*t+aw*smooth(t);cc=cin*(1.-b)+center*b;rad=rin*(1.-t)+rout*t;xy[j]=cc+u*rad[:,None]
 q=xy.reshape(-1,2);soil=ground(q);ridge=np.zeros(len(q))-.030*g;root_id=np.full(len(q),-1,dtype='i4')
 for ix,(cc,rr,arc)in enumerate(rs):
  best=np.full(len(q),np.inf);rad=np.zeros(len(q));station=np.zeros(len(q))
  for j,(v,z)in enumerate(zip(cc[:-1,:2],cc[1:,:2])):
   d=z-v;den=float(d@d)
   if den<1e-12:continue
   t=np.clip((q-v)@d/den,0.,1.);cl=v+t[:,None]*d;dist=np.linalg.norm(q-cl,axis=1);mask=dist<best;best[mask]=dist[mask];rad[mask]=rr[j]*(1-t[mask])+rr[j+1]*t[mask];station[mask]=arc[j]*(1-t[mask])+arc[j+1]*t[mask]
  # Physically irregular real-width arches, not decorative radial tabs.
  # Near bole cambial shoulder wider and higher than distal root tips.
  width=np.maximum(.002*g,rad*(1.30+.42*(1.-station))+ .007*g*(1.-station))
  blend=np.sqrt(np.maximum(0.,1.-(best/width)**2))
  # Distal burial is a real physical terminal distance, not a fixed
  # fraction that over-suppresses naturally shorter actual roots.
  length=float(np.linalg.norm(np.diff(cc[:,:2],axis=0),axis=1).sum())
  remaining=(1.-station)*length
  fade=smooth((remaining-.022*g)/(.095*g))*smooth((station-.16)/.20)
  height=-.030*g+(.030*g+(.88*rad+.016*g)*(1.-.32*station))*blend*fade*emerge
  mask=height>ridge;ridge[mask]=height[mask];root_id[mask]=ix
 # Trunk shoulder decays into actual root arches; all inter-root sectors
 # at distal radius are buried rather than a broad visible polygon skirt.
 d=np.linalg.norm(xy-innerxy[None],axis=2).reshape(-1)
 h0=np.broadcast_to((zi-innerground)[None],(M,N)).reshape(-1)
 shoulder=-.030*g+(h0+.030*g)*np.exp(-(d/(.045*g))**1.55)
 k=.012*g;blend=np.maximum(0.,k-np.abs(shoulder-ridge));height=np.maximum(shoulder,ridge)+blend**2/(4*k)
 z=(soil+height).reshape(M,N);z[0]=zi;z[-1]=soil.reshape(M,N)[-1]-.036*g
 roof=np.concatenate([xy,z[:,:,None]],axis=2);under=roof[-1].copy();under[:,2]=min(float(q[:,2].min())for q in roots)-.035*g;assert np.all(under[:,2]<roof[-1,:,2]-.015*g)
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
 if f>=451:assert all(x['actual_visible_dorsal_roof_points']>0 for x in root_regions)
 return v,F,dict(actual_original_upper_trunk_exact_ring_2_through_12=True,actual_original_upper_trunk_source_sha256=hd(a[2:].astype('f4')),actual_new_ring1_max_radial_shrink_m=float(np.linalg.norm(top-a[1],axis=1).max()),actual_refined_radial_sector_count=N,actual_roof_radial_ring_count=M,actual_roof_visible_points=int((rel>.002).sum()),actual_inter_root_distal_visible_points=int(np.count_nonzero(mask&(root_id<0))),actual_roof_outermost_surface_all_buried_max_m=float(rel.reshape(M,N)[-1].max()),actual_actual_root_regions=root_regions,actual_mature_root_crown_radius_m=[float(rout.min()),float(rout.max())],actual_basal_roof_vertices=M*N,actual_physical_age_radial_scale=g,actual_mature_shoulder_fraction=aw,actual_root_arch_emergence=emerge,actual_underground_radial_envelope_tracks_real_root_capsule_footprint=True,actual_distal_root_burial_real_terminal_run_m=[.022,.117])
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
