"""Fresh adult Albizia habitat with true original grade, physically rooted
small grass blades, actual crown shade proxy and distant ground continuation.
Original root/wood/ground and five selected source states unchanged."""
import json,sys,math,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 A=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';a=need(A/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32');ar=need(A/'fresh-silk-complete-adult-seasonal-source-assembly-receipt.json','22c016ec120306390117e76bb739c3ce5348d08abe303ca8d5d92561cb238992')
 C=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';c=need(C/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a')
 W=np.load(a,allow_pickle=False);Z=np.load(c,allow_pickle=False);J=json.loads(ar.read_bytes());v=W['exact_original_ground_selected_world'];assert np.array_equal(v,v[0,None].repeat(len(v),axis=0));G=v[0].astype('f8');corn=W['exact_original_ground_face_corners'];off=W['exact_original_ground_face_offsets'];faces=[corn[off[i]:off[i+1]].tolist()for i in range(len(off)-1)];assert all(len(x)in(3,4) for x in faces) and sum(len(x)==3 for x in faces)==96;alltri=[];buckets=[]
 for fan in(0,1):
  T=[]
  for f in faces:
   g=f[fan:]+f[:fan];T.extend((g[0],g[i],g[i+1])for i in range(1,len(g)-1))
  T=G[np.asarray(T,dtype='i4')];alltri.append(T);b=collections.defaultdict(list)
  for i,t in enumerate(T):
   lo=np.floor(t[:,:2].min(0)*2).astype(int);hi=np.floor(t[:,:2].max(0)*2).astype(int)
   for x in range(lo[0],hi[0]+1):
    for y in range(lo[1],hi[1]+1):b[x,y].append(i)
  buckets.append(b)
 def heights(q):
  xyz=[]
  for T,b in zip(alltri,buckets):
   X=T[b[tuple(np.floor(q*2).astype(int))]];e=X[:,1,:2]-X[:,0,:2];f=X[:,2,:2]-X[:,0,:2];p=q-X[:,0,:2];det=e[:,0]*f[:,1]-e[:,1]*f[:,0];good=abs(det)>1e-12;det=np.where(good,det,1.);u=(p[:,0]*f[:,1]-p[:,1]*f[:,0])/det;t=(e[:,0]*p[:,1]-e[:,1]*p[:,0])/det;m=good&(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9)
   if not m.any():return
   zz=X[:,0,2]+u*(X[:,1,2]-X[:,0,2])+t*(X[:,2,2]-X[:,0,2]);xyz.append(float(max(zz[m])))
  return xyz
 def heights_batch(q):
  # Same exact source fan triangles and barycentric tests, grouped
  # by identical existing bucket only; no relaxed/tolerance change.
  q=np.asarray(q,dtype='f8');result=np.full((len(q),2),np.nan)
  groups=collections.defaultdict(list)
  for i,key in enumerate(np.floor(q*2).astype(int)):groups[tuple(key)].append(i)
  for fan,(T,b)in enumerate(zip(alltri,buckets)):
   for key,ix in groups.items():
    X=T[b[key]];e=X[:,1,:2]-X[:,0,:2];f=X[:,2,:2]-X[:,0,:2];p=q[ix,None,:]-X[None,:,0,:2];det=e[:,0]*f[:,1]-e[:,1]*f[:,0];good=abs(det)>1e-12;det=np.where(good,det,1.)
    u=(p[:,:,0]*f[None,:,1]-p[:,:,1]*f[None,:,0])/det[None,:];t=(e[None,:,0]*p[:,:,1]-e[None,:,1]*p[:,:,0])/det[None,:]
    m=good[None,:]&(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9)
    zz=X[None,:,0,2]+u*(X[:,1,2]-X[:,0,2])[None,:]+t*(X[:,2,2]-X[:,0,2])[None,:]
    assert np.all(m.any(1));result[ix,fan]=np.where(m,zz,-np.inf).max(1)
  assert np.isfinite(result).all();return result
 # Real prior root candidate and original source low wood: conservative
 # bounding envelope across ALL five existing poses, not radial guess.
 root=W['separate_old_integrated_root_candidate_world'];w=Z['actual_wood_ring_world'];low=np.concatenate((root[root[...,2]<.24],w[w[...,2]<.24]),axis=0);lo=low[:,:2].min(0)-.028;hi=low[:,:2].max(0)+.028
 # Actual source camera orthographic screen rays hit grade far beyond
 # original 22m edge. Preserve original edge exactly, add only the new
 # distant ground apron with a smooth shallow, low frequency relief.
 M=W['fresh_whole_adult_compare_camera_world'];scale=J['fresh_whole_adult_diagnostic_camera']['ortho_scale_m'];right=M[:3,0];up=M[:3,1];direction=-M[:3,2];origin=M[:3,3];rays=[]
 for x in (-1,0,1):
  for y in (-1,0,1):
   q=origin+right*x*scale*.5*384/682+up*y*scale*.5;tt=-q[2]/direction[2];p0=q+tt*direction;rays.append([x,y,tt,*p0.tolist()])
 boundary=collections.Counter(tuple(sorted((a,b)))for f0 in faces for a,b in zip(f0,f0[1:]+f0[:1]));boundary_edges={x for x,n in boundary.items()if n==1};edge=np.asarray(sorted({i for e in boundary_edges for i in e}),dtype='i4');assert len(edge)==96 and np.max(abs(np.linalg.norm(G[edge,:2],axis=1)-22))<3e-6;edge=edge[np.argsort(np.arctan2(G[edge,1],G[edge,0]))];assert {tuple(sorted((int(a),int(b))))for a,b in zip(edge,np.roll(edge,-1))}==boundary_edges;E=G[edge];N=len(E);rings=[E.copy()]
 # Radial square continuation exactly follows old outer polygon, not
 # an overlapping plane. Boundary positions are byte-exact old vertices.
 for s in (1.45,2.5,4.25):
  P=E.copy();P[:,:2]*=s;t=(s-1)/3.25;P[:,2]+=t*t*(.025*np.sin(P[:,0]*.13)+.038*np.cos(P[:,1]*.17)+.02*np.sin((P[:,0]+P[:,1])*.11));rings.append(P)
 Vext=np.concatenate(rings).astype('f4');Fext=[]
 for i in range(3):
  for j in range(N):
   k=(j+1)%N;Fext.extend(((i*N+j,(i+1)*N+j,(i+1)*N+k),(i*N+j,(i+1)*N+k,i*N+k)))
 assert np.array_equal(Vext[:N],v[0,edge])
 # Source projected foliage center shade proxy, NOT light simulation.
 # A continuous spatial field reduces grass beneath crown, allowing
 # more vegetation in actual sunward gaps, stable tuft positions.
 loc=Z['source_actor_world_locations'][0];lens=Z['source_actor_donor_lengths'];rng=np.random.default_rng(56921);positions=[];blades=[];records=[]
 for candidate in range(9500):
  x,y=rng.uniform(-8,8),rng.uniform(-7,7);q=np.asarray([x,y]);rr=np.linalg.norm(q)
  if rr>8.0 or np.all(q>=lo-.18)&np.all(q<=hi+.18):continue
  if len(positions)>=1250:break
  dist2=((loc[:,:2]-q)**2).sum(1);shade=float(1-np.exp(-np.sum(np.exp(-dist2/(2*(lens*.9+.20)**2)))*.11));patch=.55+.25*np.sin(.62*x+.19*y)+.20*np.sin(.75*y-.31*x);accept=(.24+.58*(1-shade))*(.45+.55*patch)
  if rng.random()>accept:continue
  # Avoid regular grids and exact stacked roots.
  if positions and np.min(np.linalg.norm(np.asarray(positions)-q,axis=1))<.06:continue
  if heights(q) is None:continue
  positions.append(q.tolist());tuft=len(positions)-1;nb=int(rng.integers(3,7));green=.7+.3*rng.random()
  for j in range(nb):
   ang=2*math.pi*(j/nb+rng.uniform(-.11,.11));d=np.asarray([math.cos(ang),math.sin(ang)]);s=np.asarray([-d[1],d[0]]);base=q+rng.uniform(.002,.014)*d
   if np.all(base>=lo-.12)&np.all(base<=hi+.12):continue
   hz=heights(base)
   if hz is None:continue
   # Root buried in both true original fan surfaces, not sitting on top.
   z=min(hz)-.0008;L=rng.uniform(.055,.145)*(1-.27*shade);width=rng.uniform(.0028,.0058);bend=rng.uniform(.24,.52)*L
   blades.append((tuft,base,z,L,width,bend,d,s,green,shade,max(hz)-min(hz)))
 assert len(positions)>800 and len(blades)>3200
 # Generic grass habitat, not species-specific groundcover claim. Five
 # selected same actual source phases, each blade remains same rooted
 # identity with seasonal physical lengths and pigment, no random pop.
 PV=[];F=[];colors=[];rootpts=[];stats=[]
 for i,(tuft,b,z,L,width,bend,d,s,green,shade,gap)in enumerate(blades):
  start=i*28;rootpts.append([b[0],b[1],z]);rings=7
  for n in range(rings-1):
   q=4*n+start;w0=q+4
   for j in range(4):k=(j+1)%4;F.extend(((q+j,q+k,w0+k),(q+j,w0+k,w0+j)))
  F.extend(((start,start+2,start+1),(start,start+3,start+2),(start+24,start+25,start+26),(start+24,start+26,start+27)))
  records.append([tuft,L,width,bend,green,shade,gap])
 for fi,(height,pig)in enumerate(((1.,1.),(1.04,.94),(.87,.45),(.58,.14),(.86,.90))):
  V=[];minalt=1.;checks=[]
  for i,(tuft,b,z,L,width,bend,d,s,green,shade,gap)in enumerate(blades):
   L0=L*height;B=bend*height
   for n,t in enumerate(np.linspace(0,1,7)):
    C0=np.r_[b+d*(B*t*t),z+L0*(t-.21*t*t)];ww=width*.5*max(.045,(math.sin(math.pi*(.16+.84*t)))**.62);th=.00011*max(.18,1-t*.7)
    for a0,b0 in ((-1,-1),(1,-1),(1,1),(-1,1)):
     V.append(C0+np.r_[s*(a0*ww),b0*th])
    if n:
     checks.append([*C0[:2],C0[2]-th])
   # per blade source material factor green dry; preserve identity.
  K0=np.asarray(checks);h=heights_batch(K0[:,:2]);minalt=float(np.min(K0[:,2]-h.max(1)));vv=np.asarray(V,dtype='f4');assert np.isfinite(vv).all() and minalt>0;PV.append(vv);colors.append(np.asarray([max(0.,min(1.,pig*x[8]*(.90+.10*(1-x[9]))))for x in blades],dtype='f4'));stats.append(dict(source_frame=float(Z['source_frames'][fi]),actual_min_nonbase_blade_clearance_m=minalt,actual_average_green_factor=float(colors[-1].mean())))
 F=np.asarray(F,dtype='i4');PV=np.asarray(PV,dtype='f4');ar0=np.linalg.norm(np.cross(PV[0,F[:,1]]-PV[0,F[:,0]],PV[0,F[:,2]]-PV[0,F[:,0]]),axis=1)*.5;assert ar0.min()>1e-12
 Z0=dict(source_frames=Z['source_frames'],exact_ground_edge_indices=edge.astype('i4'),fresh_distant_apron_vertices=Vext,fresh_distant_apron_triangles=np.asarray(Fext,dtype='i4'),fresh_grass_vertices=PV,fresh_grass_triangles=F,fresh_grass_green_factor=np.asarray(colors),fresh_grass_actual_root_points=np.asarray(rootpts,dtype='f4'),fresh_grass_tuft_positions=np.asarray(positions,dtype='f4'),fresh_grass_blade_trait_rows=np.asarray(records,dtype='f4'))
 assert not out.exists();out.mkdir();p=out/'fresh-silk-mature-graded-habitat.npz';np.savez_compressed(p,**Z0);r=out/'fresh-silk-mature-graded-habitat-receipt.json';r.write_text(json.dumps(dict(scope='Fresh adult source habitat on EXACT prior ground (all five selected states same grade), actual root/low wood conservative XY exclusion, actual canopy projected shade proxy (not full radiance), same stable tiny closed grass blade identities and separate seasonal color/height. Genuine original outer edge untouched and connected distant apron. Source selected geometry only, no blade-blade/actual full soil microrelief/optics, old root candidate remains held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(a,ar,c)},actual_ground_edge_count=N,actual_outer_edge_coordinates_exact=True,actual_camera_level_grade_screen_rays=rays,actual_root_low_wood_exclusion_bounds=[lo.tolist(),hi.tolist()],actual_tuft_count=len(positions),actual_grass_blade_count=len(blades),actual_min_blade_triangle_area_m2=float(ar0.min()),actual_max_two_fan_root_grade_difference_m=max(x[-1]for x in blades),actual_selected_source_states=stats,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Z0.items()}),indent=2)+'\n');print(sha(r),len(positions),len(blades),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
