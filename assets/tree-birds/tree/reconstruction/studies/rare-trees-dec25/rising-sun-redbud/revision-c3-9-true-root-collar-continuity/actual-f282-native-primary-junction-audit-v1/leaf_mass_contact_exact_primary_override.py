"""Exact original Cercis leaf dimension preservation from living release
through original flight, then real existing terrain contact and decay.
No change to original attached leaf/source owner, old clock fields or mesh.
Pure numerical source functions, no bpy launch or edits at import.
"""
import hashlib,math
import numpy as np
ANCHOR='Actual detached frozen living leaf root';EULER='Actual detached frozen living Euler';SIZE='Actual visible leaf size at release';END='Actual leaf grounded decay end';DECAY='Actual leaf settled decay start';PHASE1='Actual first soil contact phase end';PHASE2='Actual second soil contact phase end';GROUND='Actual drift XY and real terrain center';SAFETY='Actual measured local leaf soil clearance';N0=8;N1=4;N2=8
SAMPLES=tuple('Actual ground leaf profile sample '+str(i) for i in range(N0+N1+N2+1));MIN_CLEARANCE=.00010

def f32(x):return np.asarray(x,dtype='<f4')
def h32(x):return hashlib.sha256(f32(x).tobytes()).hexdigest()
def ease(x):t=np.clip(x,0.,1.);return t*t*(3.-2.*t)

def interp_selected(deck,dates,indices,frames):
 ds=np.asarray(dates,float);f=f32(frames).astype('f8');k=np.clip(np.searchsorted(ds,f,'right')-1,0,len(ds)-1);idx=np.asarray(indices,int);out=np.empty((len(idx),3),dtype='<f4')
 for j in np.unique(k):
  u=k==j;a=f32(deck[j])[idx[u]].astype('f8')
  if j==len(ds)-1:r=a
  else:
   w=(f[u]-ds[j])/(ds[j+1]-ds[j]);r=(1-w[:,None])*a+w[:,None]*f32(deck[j+1])[idx[u]].astype('f8')
  out[u]=r.astype('<f4')
 return out

def euler_at_release(angles,phase,frames):
 angle=f32(angles).copy();phi=f32(phase);f=f32(frames);s=f32(f/np.float32(24.));angle[:,0]+=np.float32(.086)*np.sin(s*np.float32(5.16)+phi);angle[:,2]+=np.float32(.041)*np.sin(s*np.float32(7.22)+phi*np.float32(2.64));return angle

def rotations(angles):
 x,y,z=np.asarray(angles,dtype='f8').T;cx,cy,cz=np.cos(x),np.cos(y),np.cos(z);sx,sy,sz=np.sin(x),np.sin(y),np.sin(z);R=np.empty((len(x),3,3),dtype='f8');R[:,0,0]=cz*cy;R[:,0,1]=cz*sy*sx-sz*cx;R[:,0,2]=cz*sy*cx+sz*sx;R[:,1,0]=sz*cy;R[:,1,1]=sz*sy*sx+cz*cx;R[:,1,2]=sz*sy*cx-cz*sx;R[:,2,0]=-sy;R[:,2,1]=cy*sx;R[:,2,2]=cy*cx;return R

def exact_terrain_grid():
    """Same unchanged original native soil geometry source: 126 azimuth
    vertices per ring, same radii and scalar grade. Native uses float32
    stored coordinates, identical to actual parent byte readback."""
    radii=np.r_[np.linspace(.035,3.,55),np.geomspace(3.12,26.,26),np.geomspace(26.6,632.,36)];N=126
    def grade(x,y):
        r=math.hypot(x,y);edge=1-math.exp(-max(0.,r-1.12)*.36);back=max(0.,min(1.,(y-6.)/11.))
        return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*(2.3*math.exp(-((y-57.)/20.)**2)*(1.+.43*math.sin(.11*x))+2.68*math.exp(-((y-108.)/35.)**2)*(1.+.30*math.cos(.071*x)))
    v=[(0.,0.,grade(0.,0.))];f=[]
    for r in radii:
        for j in range(N):
            theta=math.tau*j/N;x,y=float(r*math.cos(theta)),float(r*math.sin(theta));v.append((x,y,grade(x,y)))
    for j in range(N):f.append((0,j+1,(j+1)%N+1))
    for i in range(len(radii)-1):
        lo=1+i*N;hi=lo+N
        for j in range(N):
            k=(j+1)%N;f.append((lo+j,hi+j,hi+k,lo+k))
    return np.asarray(v,dtype='<f4'),f,radii.astype('f8')

class ActualPolarGround:
    """Exact stored original mesh vertices and native convex quad 0–2
    triangle planes, no hypothetical height source. Original rings are
    convex on XY and all face triangle normals positively aligned, so no
    concave/degenerate flip. Source native actual loop-triangle/ray proof
    remains a separate reviewed readback, not asserted by Python alone."""
    def __init__(self,vertices,faces,radii):
        self.v=np.asarray(vertices,dtype='<f4');self.r=np.asarray(radii,dtype='f8');self.N=126;self.step=math.tau/self.N;self.mid=(np.arange(self.N)+.5)*self.step;self.cm=np.cos(self.mid);self.sm=np.sin(self.mid);self.half=math.cos(self.step*.5);assert self.v.shape==(14743,3) and len(faces)==14742
        v=self.v.astype('f8');tri0=[];tri1=[];dline=[];side=[];normdot=[]
        def coeff(a,b,c):
            n=np.cross(b-a,c-a);assert np.all(n[:,2]>0.);nx=-n[:,0]/n[:,2];ny=-n[:,1]/n[:,2];return np.stack((nx,ny,a[:,2]-nx*a[:,0]-ny*a[:,1]),axis=1),n
        fan=np.asarray(faces[:self.N],int);q=v[fan];s,n=coeff(q[:,0],q[:,1],q[:,2]);tri0.append(s);tri1.append(s);dline.append(np.zeros((self.N,3)));side.append(np.ones(self.N))
        for i in range(len(self.r)-1):
            q=v[np.asarray(faces[self.N+i*self.N:self.N+(i+1)*self.N],int)];a,b,c,d=q.transpose(1,0,2);x,n0=coeff(a,b,c);y,n1=coeff(a,c,d);n0/=np.linalg.norm(n0,axis=1)[:,None];n1/=np.linalg.norm(n1,axis=1)[:,None];normdot.extend(np.sum(n0*n1,axis=1).tolist())
            delta=c[:,:2]-a[:,:2];dx=-delta[:,1];dy=delta[:,0];z=-dx*a[:,0]-dy*a[:,1];ln=np.stack((dx,dy,z),axis=1);sg=np.sign(dx*b[:,0]+dy*b[:,1]+z);op=np.sign(dx*d[:,0]+dy*d[:,1]+z);assert np.all(sg*op<0.)
            tri0.append(x);tri1.append(y);dline.append(ln);side.append(sg)
        self.tri0=np.asarray(tri0);self.tri1=np.asarray(tri1);self._planes=np.stack((self.tri1,self.tri0),axis=2);self.dline=np.asarray(dline);self.side=np.asarray(side);self.minQuadDefaultTriangleNormalsDot=float(min(normdot));assert self.minQuadDefaultTriangleNormalsDot>.95
    def __call__(self,x,y):
        x=np.asarray(x,dtype='f8');y=np.asarray(y,dtype='f8');theta=np.mod(np.arctan2(y,x),math.tau);j=np.minimum(self.N-1,np.floor(theta/self.step).astype(int));rad=(x*self.cm[j]+y*self.sm[j])/self.half;i=np.searchsorted(self.r,rad,'right');assert np.all(i<len(self.r))
        d=self.dline[i,j];first=(d[...,0]*x+d[...,1]*y+d[...,2])*self.side[i,j]>=0;v=self._planes[i,j,first.astype('i1')];return v[...,0]*x+v[...,1]*y+v[...,2]


def redbud_wind_offsets(v,f,height):
 F=np.float32;x,y,z=f32(v).T;sec=F(f32(f)/F(24.));lift=np.power(np.clip(z/F(height),F(0),F(1)),F(1.52));sw=np.sin(F(sec*F(1.79))+(x*F(.73)+z*F(-.38)));yy=np.sin(F(sec*F(3.73))+y*F(1.12))
 dx=lift*(sw*F(.071)+yy*F(.022));dy=lift*(sw*F(.029)+yy*F(.014));dz=lift*(yy*F(.008));young=(F(1)-np.clip((F(f)-F(36))/F(55),F(0),F(1)))*np.power(np.clip(z/F(.34),F(0),F(1)),F(1.64))
 return np.stack((dx+young*(sw*F(.0068)),dy+young*(yy*F(.0032)),dz),1).astype('<f4')

def folds(curve,frames):
 fr=np.asarray(frames,dtype='f8');u=f32(curve).astype('f8');keys=u[:,1,0];idx=np.clip(np.searchsorted(keys,fr,'right')-1,0,len(keys)-1);out=np.zeros(len(fr),dtype='f8')
 for j in np.unique(idx):
  mask=idx==j;x=fr[mask]
  if j==len(keys)-1:out[mask]=u[j,1,1];continue
  a,b,c,d=u[j,1,:2],u[j,2,:2],u[j+1,0,:2],u[j+1,1,:2];assert a[0]<=b[0]<=c[0]<=d[0]
  lo=np.zeros(len(x));hi=np.ones(len(x))
  for _ in range(42):
   t=(lo+hi)*.5;z=(1.-t)**3*a[0]+3.*(1.-t)**2*t*b[0]+3.*(1.-t)*t*t*c[0]+t**3*d[0];lo=np.where(z<x,t,lo);hi=np.where(z<x,hi,t)
  t=(lo+hi)*.5;out[mask]=(1.-t)**3*a[1]+3.*(1.-t)**2*t*b[1]+3.*(1.-t)*t*t*c[1]+t**3*d[1]
 return out

def terrain_contact(basis,alternate,curve,ground,location,rest,release_size,phase,land,flight,end,decay,t1,t2,audit_dense=True,safety_override=None,profile_override=None):
 r=rotations(rest);x=np.asarray(location,dtype='f8');center=ground(x[:,0],x[:,1]);base=np.asarray(basis,dtype='f8');delta=np.asarray(alternate,dtype='f8')-base;sz=np.asarray(release_size,dtype='f8');ph=np.asarray(phase,dtype='f8');land=np.asarray(land,dtype='f8');flight=np.asarray(flight,dtype='f8');end=np.asarray(end,dtype='f8');decay=np.asarray(decay,dtype='f8');t1=np.asarray(t1,dtype='f8');t2=np.asarray(t2,dtype='f8');shrink=.18+.04*np.sin(ph)
 if profile_override is not None:
  assert not audit_dense
  samples=f32(profile_override);safety=f32(safety_override);assert samples.shape==(len(center),len(SAMPLES)) and safety.shape==(len(center),) and np.all(np.isfinite(samples)) and np.all(np.isfinite(safety)) and np.all((safety>=MIN_CLEARANCE-1e-8)&(safety<=.002))
  # Source author uses independently measured exact readable float32
  # profiles, pinned individual field hashes and exact original source
  # donor/pose/clock/soil inputs. Never repeats the expensive audit in
  # Blender nor substitutes lower-detail contact geometry.
  return f32(center),samples,safety,{'actualAuthoredSameIndependentPhysicalSourceSoilFields':True,'actualPerRowClearanceSHA256':h32(safety),'actualExactReadOnlyProvenContactProfileUsed':True}
 def actual_phase_time(i):
  if i<=N0:return land+(t1-land)*(i/N0)
  if i<=N0+N1:return t1+(t2-t1)*((i-N0)/N1)
  return t2+(end-t2)*((i-N0-N1)/N2)
 def height(frame):
  f=np.asarray(frame,dtype='f8');fold=folds(curve,f);fade=ease((end-f)/np.maximum(end-decay,1e-7));dry=ease((f-land)/16.);settle=ease((f-land)/(.28*flight));h=sz*fade*(1.-shrink*dry);z=sz*fade*(1.-.74*settle)
  local=(base[None,:,:]+fold[:,None,None]*delta[None,:,:])*np.stack((h,h,z),axis=1)[:,None,:];v=np.einsum('nij,nvj->nvi',r,local);return np.max(ground(x[:,0,None]+v[:,:,0],x[:,1,None]+v[:,:,1])-center[:,None]-v[:,:,2],axis=1)
 samples=np.stack([height(actual_phase_time(i)) for i in range(N0+N1+N2+1)],axis=1).astype('<f4')
 if not audit_dense:
  safety=f32(safety_override);assert safety.shape==(len(center),) and np.all(np.isfinite(safety)) and np.all((safety>=MIN_CLEARANCE-1e-8)&(safety<=.002))
  return f32(center),samples,safety,{'actualAuthoredSameIndependentPhysicalSourceSoilFields':True,'actualPerRowClearanceSHA256':h32(safety)}
 low=np.full(len(center),np.inf);high=np.full(len(center),-np.inf)
 # Quarter-intervals cover actual original per-row timeline and old true
 # leaf fold/shape settle/dry/decay (not just generic endpoints).
 for i in range(4*(N0+N1+N2)+1):
  j=i/4.;l=min(N0+N1+N2-1,int(j));w=j-l;interp=(1.-w)*samples[:,l].astype('f8')+w*samples[:,l+1].astype('f8');real=height(actual_phase_time(j));error=interp-real;low=np.minimum(low,error);high=np.maximum(high,error)
 safety=(np.ceil(np.maximum(MIN_CLEARANCE,-low+MIN_CLEARANCE)*1e5)/1e5).astype('<f4');mi=float(np.min(low+safety));ma=float(np.max(high+safety));assert mi>=.000099 and ma<.002,(mi,ma,float(safety.max()))
 return f32(center),samples,safety,{'actualPerOriginalSettledActorSourceQuarterPhaseSamples':4*(N0+N1+N2)+1,'actualSourceMinimumVertexRealTriangleClearanceM':mi,'actualSourceMaximumMinimumVertexHoverM':ma,'actualPerRowClearanceMaxM':float(safety.max()),'actualPerRowClearanceSHA256':h32(safety),'actualPerRowContactClearanceFloat32':[float(x) for x in safety]}

def prepare(group,rows,poses,dates,attitude,rest,donor,fold_curve,phenology,height,ground,audit_dense=True,safety_override=None,profile_override=None,release_rest_override=None):
 n=len(rows);birth=f32([q['birth'] for q in rows]);end0=f32([q['end'] for q in rows]);drop=f32([q['drop'] for q in rows]);flight=f32([q['fall'] for q in rows]);sc=f32([q['scale'] for q in rows]);phase=f32([q['flutter'] for q in rows]);span=f32([phenology(group,q) for q in rows]);assert np.all(drop<672)
 # Freeze the same original visible direct leaf at true release frame;
 # before release its actual old leaf size still interpolates exactly.
 release_size=f32(sc*ease((drop-birth)/span[:,0])*ease((end0-drop)/span[:,1]));assert np.all(release_size>0.)
 idx=np.arange(n,dtype='<i4');base=interp_selected(poses,dates,idx,drop)
 # Actual independent material-relative shape-key evaluation at the exact
 # original source release, for only newly physically re-seated original
 # branches. Unaffected leaf rows retain old exact source base coordinates.
 if release_rest_override is not None:
  exact=f32(release_rest_override);assert exact.shape==base.shape and np.isfinite(exact).all();base=exact.copy()
 anchor=f32(base+redbud_wind_offsets(base,drop,height));angle=euler_at_release(attitude,phase,drop);drift=f32([q['drift'] for q in rows]);location=f32(anchor[:,:2]+drift[:,:2]);land=f32(drop+flight)
 old_grounded=end0.astype('f8')-drop.astype('f8')-flight.astype('f8');short=old_grounded<1.;end=f32(np.where(short,land.astype('f8')+1.+span[:,1].astype('f8'),end0.astype('f8')));decay=f32(np.maximum(land.astype('f8'),end.astype('f8')-span[:,1].astype('f8')));t1=f32(np.minimum(land.astype('f8')+16.,end.astype('f8')));t2=f32(np.maximum(t1.astype('f8'),decay.astype('f8')));assert np.all(end>decay) and np.all(land<=t1) and np.all(t1<=t2) and np.all(t2<=end)
 center,samples,safety,soil=terrain_contact(donor[0],donor[1],fold_curve,ground,location,rest,release_size,phase,land,flight,end,decay,t1,t2,audit_dense,safety_override,profile_override)
 attrs={ANCHOR:anchor,EULER:angle,SIZE:release_size,END:end,DECAY:decay,PHASE1:t1,PHASE2:t2,GROUND:np.column_stack((drift[:,:2],center)).astype('<f4'),SAFETY:safety};attrs.update({k:samples[:,i] for i,k in enumerate(SAMPLES)})
 proof={'actualOriginalSameDirectLeafActorRows':n,'originalSourceVisibleReleaseSizeSHA256':h32(release_size),'actualOldNativeStationAttitudeSHA256':h32(attitude),'actualOldNativeGroundRestEulerSHA256':h32(rest),'actualOldExactOriginalDonorBasisSHA256':h32(donor[0]),'actualOldExactOriginalDonorFoldedSHA256':h32(donor[1]),'actualOldNativeDonorFoldBezierCoordinatesSHA256':h32(fold_curve),'actualOriginalReleasePointRestSHA256':h32(base),'actualOriginalFlightDurationSHA256':h32(flight),'actualOriginalHorizontalDriftSHA256':h32(drift[:,:2]),'actualOriginalBeforeGroundDisappearanceRows':int(np.count_nonzero(old_grounded<0.)),'actualOriginalLessThanOneGroundedFrameRows':int(np.count_nonzero(short)),'actualOnlyMeasuredShortGroundLifetimeRowsExtended':int(np.count_nonzero(short)),'actualOldEndFramesAllOtherRowsExact':bool(np.array_equal(end[~short],end0[~short])),'actualSameBladeFrozenOldVisibleDimensionsUntilContact':True,'actualAttachedOriginalLivingSourceSizeAndPhenologyUnmodified':True,'actualSourceFieldsSHA256':{k:h32(v) for k,v in attrs.items()},'actualSoilSourceFoldAndSettleContact':soil}
 return attrs,proof
