"""Physical patchy temperate generic herbaceous habitat for Albizia
mature selected source dates. Exact original pressure grade and root
candidate conserved. Irregular rooted tussocks, stable identities, true
metric season length/color, not species identification or optical claim."""
import json,sys,collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d')
 G=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 H=need(D/'dec29-silk-asymmetric-root-two-qualified-collars-v1/silk-asymmetric-root-two-qualified-collars.npz','c330250d7b414dfe1fc6d16d5deab538112c42a7e65fd2a26cc6e92a4e5c9a87')
 HC=need(D/'dec29-silk-asymmetric-root-two-qualified-collars-contacts-v1/silk-asymmetric-root-two-qualified-collars-contact-receipt.json','a6b00f6ec460a6ac72f801f714c89f46c9d708e9e8cae292cfd3be614c6de320')
 assert json.loads(HC.read_bytes())['actual_combined_local_contacts_pass'];Z=np.load(C,allow_pickle=False);A=np.load(G,allow_pickle=False);B=np.load(H,allow_pickle=False);V0=A['exact_original_ground_selected_world'].astype('f8');corn=A['exact_original_ground_face_corners'];off=A['exact_original_ground_face_offsets'];F=[corn[off[i]:off[i+1]].tolist()for i in range(len(off)-1)]
 def terrain(V):
  alltri=[];buckets=[]
  for fan in(0,1):
   tri=[]
   for f in F:
    f=f[fan:]+f[:fan];tri.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
   T=V[np.asarray(tri,dtype='i4')];alltri.append(T);b=collections.defaultdict(list)
   for i,t in enumerate(T):
    lo=np.floor(t[:,:2].min(0)*2).astype(int);hi=np.floor(t[:,:2].max(0)*2).astype(int)
    for x in range(lo[0],hi[0]+1):
     for y in range(lo[1],hi[1]+1):b[x,y].append(i)
   buckets.append(b)
  def heights(q):
   q=np.asarray(q,dtype='f8');result=np.full((len(q),2),np.nan);groups=collections.defaultdict(list)
   for i,key in enumerate(np.floor(q*2).astype(int)):groups[tuple(key)].append(i)
   for fan,(T,b)in enumerate(zip(alltri,buckets)):
    for key,ix in groups.items():
     X=T[b[key]];e=X[:,1,:2]-X[:,0,:2];f=X[:,2,:2]-X[:,0,:2];p=q[ix,None,:]-X[None,:,0,:2];det=e[:,0]*f[:,1]-e[:,1]*f[:,0];good=abs(det)>1e-12;det=np.where(good,det,1.)
     u=(p[:,:,0]*f[None,:,1]-p[:,:,1]*f[None,:,0])/det[None,:];t=(e[None,:,0]*p[:,:,1]-e[None,:,1]*p[:,:,0])/det[None,:];m=good[None,:]&(u>=-1e-9)&(t>=-1e-9)&(u+t<=1+1e-9)
     zz=X[None,:,0,2]+u*(X[:,1,2]-X[:,0,2])[None,:]+t*(X[:,2,2]-X[:,0,2])[None,:];assert np.all(m.any(1));result[ix,fan]=np.where(m,zz,-np.inf).max(1)
   assert np.isfinite(result).all();return result
  return heights
 heights0=terrain(V0[0])
 # Root candidate and all original actual low wood geometries exact.
 root=B['vertices'];wood=Z['actual_wood_ring_world'].reshape(-1,3);low=np.concatenate((root[root[:,2]<.48],wood[wood[:,2]<.48]));lo=low[:,:2].min(0)-.25;hi=low[:,:2].max(0)+.25
 rng=np.random.default_rng(290733);root_locations=[];rows=[];rootspec=[]
 # Stable physical habitat patches, distinct sizes and local densities.
 # General shade-tolerant temperate grass form, not claimed exact species. Actual crown
 # shade proxy discourages tall dense grass under closed canopy.
 loc=Z['source_actor_world_locations'][0];lens=Z['source_actor_donor_lengths'];cent=rng.uniform([-10,-8],[10,8],(23,2));sizes=rng.uniform(.7,2.7,23);strength=rng.uniform(.38,1.,23)
 candidates=rng.uniform([-11.,-10.],[11.,10.],(14500,2));radii=np.linalg.norm(candidates,axis=1);good=(radii<12.)&~np.all((candidates>=lo-.35)&(candidates<=hi+.35),axis=1);candidates=candidates[good];patch=np.max(np.exp(-((candidates[:,None,:]-cent[None,:,:])**2).sum(2)/(2*sizes[None,:]**2))*strength[None,:],axis=1)
 # Bounded vectorized actual canopy centre field, not measured light.
 shade=[]
 for k in range(0,len(candidates),96):
  q=candidates[k:k+96];r=((q[:,None,:]-loc[None,:,:2])**2).sum(2);shade.extend((1-np.exp(-np.sum(np.exp(-r/(2*(lens*.9+.20)**2)),axis=1)*.07)).tolist())
 shade=np.asarray(shade);accept=(.018+.61*patch**1.5)*(1-.42*shade);mask=rng.uniform(0,1,len(candidates))<accept
 for q,pa,sh in zip(candidates[mask],patch[mask],shade[mask]):
  if len(root_locations)>=1400:break
  # Stable irregular clumps, no coincident root bases. Min 9cm tuft
  # centres; blades emerge with natural narrow basal width and bending.
  if root_locations and np.min(np.linalg.norm(np.asarray(root_locations)-q,axis=1))<.09:continue
  root_locations.append(q);tuft=len(root_locations)-1;nb=int(rng.integers(4,9));length=rng.uniform(.11,.29)*(1-.28*sh);green=rng.uniform(.65,1.);angle=rng.uniform(0,2*np.pi)
  for i in range(nb):
   ang=angle+2*np.pi*(i/nb+rng.uniform(-.10,.10));direction=np.array([np.cos(ang),np.sin(ang)]);side=np.array([-direction[1],direction[0]]);base=q+direction*rng.uniform(.005,.025);L=length*rng.uniform(.64,1.2);width=rng.uniform(.0035,.0085);bend=L*rng.uniform(.27,.62);rootspec.append((tuft,base,L,width,bend,direction,side,green,sh))
 assert len(root_locations)==1400 and len(rootspec)>5600
 bases=np.asarray([x[1]for x in rootspec]);basegrade=heights0(bases);z0=basegrade.min(1)-.0010;L=np.asarray([x[2]for x in rootspec]);width=np.asarray([x[3]for x in rootspec]);bend=np.asarray([x[4]for x in rootspec]);direc=np.asarray([x[5]for x in rootspec]);side=np.asarray([x[6]for x in rootspec]);pig=np.asarray([x[7]for x in rootspec]);sh=np.asarray([x[8]for x in rootspec]);N=len(bases);rings=np.linspace(0,1,7);fac=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]);F0=[]
 for i in range(N):
  start=i*28
  for j in range(6):
   a=start+j*4;b=a+4
   for p in range(4):
    q=(p+1)%4;F0.extend(((a+p,a+q,b+q),(a+p,b+q,b+p)))
  F0.extend(((start,start+2,start+1),(start,start+3,start+2),(start+24,start+25,start+26),(start+24,start+26,start+27)))
 PV=[];COLOR=[];stats=[];ROOTS=[]
 phases=[(1.,.93),(1.05,.91),(.91,.62),(.65,.25),(.87,.82)]
 assert len(phases)==len(Z['source_frames'])
 for fi,(height,green) in enumerate(phases):
  heights=terrain(V0[fi]);basegrade=heights(bases);z0=basegrade.min(1)-.0010;ROOTS.append(np.column_stack((bases,z0)).astype('f4'))
  rr=rings[None,:];LL=L[:,None]*height;BB=bend[:,None]*height;centerxy=bases[:,None,:]+direc[:,None,:]*(BB*rr**2)[:,:,None];centerz=z0[:,None]+LL*(rr-.19*rr**2);ww=width[:,None]*.5*np.maximum(.035,np.sin(np.pi*(.14+.86*rr))**.63);th=.00014*np.maximum(.18,1-rr*.72)
  v=np.empty((N,7,4,3));v[:,:,:,:2]=centerxy[:,:,None,:]+side[:,None,None,:]*ww[:,:,None,None]*fac[None,None,:,0,None];v[:,:,:,2]=centerz[:,:,None]+th[:,:,None]*fac[None,None,:,1];assert np.isfinite(v).all()
  # Every non-base blade surface corner physically above both actual
  # ground fans. The tiny below-grade continuity roots remain fixed.
  flat=v[:,1:,:,:].reshape(-1,3);g=heights(flat[:,:2]);clear=float(np.min(flat[:,2]-g.max(1)));assert clear>0
  PV.append(v.reshape(-1,3).astype('f4'));COLOR.append(np.clip(green*pig*(.88+.12*(1-sh)),0,1).astype('f4'));stats.append(dict(frame=int(Z['source_frames'][fi]),actual_min_nonbase_corner_clearance_m=clear,actual_average_green=float(COLOR[-1].mean())))
 # Actual closed nonzero leaf/blade mesh topology; static continuous
 # source identity, no arbitrary vegetation density popping.
 F0=np.asarray(F0,dtype='i4');P0=PV[0][F0];area=np.linalg.norm(np.cross(P0[:,1]-P0[:,0],P0[:,2]-P0[:,0]),axis=1)*.5;assert area.min()>1e-12
 Y=dict(source_frames=Z['source_frames'],actual_grass_vertices=np.asarray(PV),actual_grass_triangles=F0,actual_grass_green_factor=np.asarray(COLOR),actual_tuft_centres=np.asarray(root_locations,dtype='f4'),actual_blade_root_points=np.asarray(ROOTS),actual_blade_tuft_ids=np.asarray([x[0]for x in rootspec],dtype='i4'))
 assert not out.exists();out.mkdir();p=out/'fresh-silk-mature-graded-patchy-habitat.npz';np.savez_compressed(p,**Y);r=out/'fresh-silk-mature-graded-patchy-habitat-receipt.json';r.write_text(json.dumps(dict(scope='Actual ground-rooted new generic patchy temperate herbaceous habitat for Albizia study; real stable source geometry five selected age stages and actual pressure grade per frame, original grade and root unchanged. Actual physically anchored 1400 irregular tufts, moderate true 11–29cm nominal blade lengths, root and low wood conservative exclusion. Not measured local exact plant species, blade/peer contact or native/optical acceptance.',source_hashes={str(x.relative_to(R)):sha(x)for x in(C,G,H,HC)},actual_source_pass=True,actual_tuft_count=len(root_locations),actual_blade_count=N,actual_root_low_wood_exclusion=[lo.tolist(),hi.tolist()],actual_min_triangle_area_m2=float(area.min()),actual_selected_source_rows=stats,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Y.items()}),indent=2)+'\n');print(sha(r),sha(p),N,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
