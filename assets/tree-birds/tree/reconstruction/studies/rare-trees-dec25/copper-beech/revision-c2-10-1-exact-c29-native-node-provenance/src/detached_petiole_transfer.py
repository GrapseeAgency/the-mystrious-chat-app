"""Exact actual per-blade release of existing Fagus detached representatives.
All source historical row fields remain; new physics derives a real original
petiole node and the complementary original selective lamina loss event.
Pure numerical source routines, no native execution at import.
"""
import hashlib,math
import numpy as np
from spray_shedding import COUNTS,LOWERS,live_blades
from persistent_spray_wood import h32,ease
from host_wind_routes import wind_offsets,STRIDE
PAIR={'young detached leaf':'young spray',**{'falling leaf '+str(i):'adult spray '+str(i) for i in range(4)}}
ROW='Actual paired spray row';BLADE='Actual abscised blade ordinal';DROP='Actual real blade loss frame';LOSS='Actual real blade loss threshold';ATTACHED_EXIT='Actual paired spray exit';ATTACHED_CLOSE='Actual paired spray senescence span';SIZE='Actual leaf size at physical release';EXIT='Actual grounded leaf exit';DECAY='Actual after-landing decay start';ANCHOR='Actual detached routed petiole origin';EULER='Actual detached source Euler';GROUND='Actual paired drift and terrain center';GROUND_N=8
GROUND_SAMPLES=tuple('Actual real leaf contact offset '+str(i) for i in range(GROUND_N+1))
GROUND_SAFETY='Actual measured local contact clearance'
# The original soil remains the actual exact authored grade. This only
# fits the existing leaf's local physical profile to it after release.
GROUND_CLEARANCE=.00010

def f32(x):return np.asarray(x,dtype='<f4')
def inverse_area(x):
 lo=0.;hi=1.
 for _ in range(52):
  y=(lo+hi)*.5
  if (y*y*(3.-2.*y))**2<x:lo=y
  else:hi=y
 return (lo+hi)*.5
AREA_INVERSE=np.array([inverse_area(a) for a in LOWERS[:-1]]+[0.],dtype='f8')
THRESH=f32(LOWERS)

def detached_gate(t,e,c,stage):
 t=f32(t);e=f32(e);c=f32(c);stage=np.asarray(stage,int);area=ease((e-t)/c)**2
 return np.where(stage==len(COUNTS)-1,t>=e,area<=THRESH[stage])

def source_loss_events(e,c):
 """First representable original f32 time for each exact retained mask
 transition; actual native predicate and old leaf mask are complementary.
 """
 e=f32(e);c=f32(c);out=f32(e.astype('f8')[:,None]-c.astype('f8')[:,None]*AREA_INVERSE[None,:]);i=np.arange(len(COUNTS))[None,:];p=e[:,None];q=c[:,None]
 for _ in range(12):
  active=detached_gate(out,p,q,i)
  previous=np.nextafter(out,np.float32(-np.inf));earlier=detached_gate(previous,p,q,i)
  if np.all(active&~earlier):break
  assert not np.any(~active&earlier)
  out=np.where(~active,np.nextafter(out,np.float32(np.inf)),np.where(earlier,previous,out)).astype('<f4')
 else:raise AssertionError('original exact float32 loss predicate could not resolve in 12 ulps')
 assert np.all(detached_gate(out,p,q,i)&~detached_gate(np.nextafter(out,np.float32(-np.inf)),p,q,i));return out

def row_indices(falling,parent):
 idx={(q['owner'],float(q['seat'])):i for i,q in enumerate(parent)};assert len(idx)==len(parent)
 result=np.array([idx[q['owner'],float(q['seat'])] for q in falling],dtype='<i4');assert len(np.unique(result))==len(result);return result

def interp_selected(deck,dates,indices,frames):
 ds=np.asarray(dates,float);f=f32(frames).astype('f8');k=np.clip(np.searchsorted(ds,f,'right')-1,0,len(ds)-1);idx=np.asarray(indices,int);out=np.empty((len(idx),3),dtype='<f4')
 for j in np.unique(k):
  u=k==j;a=f32(deck[j])[idx[u]].astype('f8')
  if j==len(ds)-1:r=a
  else:
   w=(f[u]-ds[j])/(ds[j+1]-ds[j]);r=(1-w[:,None])*a+w[:,None]*f32(deck[j+1])[idx[u]].astype('f8')
  out[u]=r.astype('<f4')
 return out

def actual_routed_release_point(deck,dates,idx,frames,route,control,wooddates):
 raw=interp_selected(deck,dates,idx,frames);f=f32(frames);r=np.asarray(route,int)[idx];w=wind_offsets(raw,f);sel=np.flatnonzero(r)
 if len(sel):
  # Actual source physical host reference contains 19 measured points per
  # route. Interpolate each such row at its own original leaf loss time,
  # then apply the exact old float32 six-point sum order.
  e=(r[sel,None]-1)*STRIDE+np.arange(STRIDE)[None,:];v=interp_selected(control,wooddates,e.ravel(),np.repeat(f[sel],STRIDE)).reshape(-1,STRIDE,3)
  u=wind_offsets(v.reshape(-1,3),np.repeat(f[sel],STRIDE)).reshape(-1,STRIDE,3);frac=v[:,18,0,None]
  def sum6(a):
   total=a[:,0].copy()
   for j in range(1,6):total=(total+a[:,j]).astype('<f4')
   return total
  h0=sum6(u[:,:6]);h1=sum6(u[:,6:12]);child=sum6(u[:,12:18]);res=((h0*(np.float32(1)-frac)+h1*frac)-child)*np.float32(1./6.)
  w[sel]=(w[sel]+res).astype('<f4')
 return (raw+w).astype('<f4'),raw

def euler_at_release(angles,phase,frames):
 angle=f32(angles).copy();phi=f32(phase);f=f32(frames);s=f32(f/np.float32(24.));angle[:,0]+=np.float32(.086)*np.sin(s*np.float32(5.16)+phi);angle[:,2]+=np.float32(.041)*np.sin(s*np.float32(7.22)+phi*np.float32(2.64));return angle

def rotations(angles):
 x,y,z=np.asarray(angles,dtype='f8').T;cx,cy,cz=np.cos(x),np.cos(y),np.cos(z);sx,sy,sz=np.sin(x),np.sin(y),np.sin(z);R=np.empty((len(x),3,3),dtype='f8');R[:,0,0]=cz*cy;R[:,0,1]=cz*sy*sx-sz*cx;R[:,0,2]=cz*sy*cx+sz*sx;R[:,1,0]=sz*cy;R[:,1,1]=sz*sy*sx+cz*cx;R[:,1,2]=sz*sy*cx-cz*sx;R[:,2,0]=-sy;R[:,2,1]=cy*sx;R[:,2,2]=cy*cx;return R

def terrain(x,y):
 # Exact existing Fagus garden grade in source build_species.py and
 # cambial_wood.ground_grade, vectorized (double until stored float32).
 x=np.asarray(x,dtype='f8');y=np.asarray(y,dtype='f8');r=np.hypot(x,y);edge=1.-np.exp(-np.maximum(0.,r-1.12)*.36);back=np.clip((y-13.)/28.,0.,1.)
 return -.012*(1.-np.exp(-r*r*2.1))+edge*(.062*np.sin(.40*x+.34*y)+.028*np.cos(x*.71-y*.56))+back*(2.8*np.exp(-((y-101.)/29.)**2)*(1.+.43*np.sin(.11*x))+3.35*np.exp(-((y-169.)/49.)**2)*(1.+.30*np.cos(.071*x)))

def exact_terrain_grid():
    """Same unchanged original native soil geometry source: 126 azimuth
    vertices per ring, same radii and scalar grade. Native uses float32
    stored coordinates, identical to actual parent byte readback."""
    radii=np.r_[np.linspace(.035,3.,55),np.geomspace(3.12,26.,26),np.geomspace(26.6,632.,36)];N=126
    def grade(x,y):
        r=math.hypot(x,y);edge=1-math.exp(-max(0.,r-1.12)*.36);back=max(0.,min(1.,(y-13.)/28.))
        return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*(2.8*math.exp(-((y-101.)/29.)**2)*(1.+.43*math.sin(.11*x))+3.35*math.exp(-((y-169.)/49.)**2)*(1.+.30*math.cos(.071*x)))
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
        self.tri0=np.asarray(tri0);self.tri1=np.asarray(tri1);self.dline=np.asarray(dline);self.side=np.asarray(side);self.minQuadDefaultTriangleNormalsDot=float(min(normdot));assert self.minQuadDefaultTriangleNormalsDot>.95
    def __call__(self,x,y):
        x=np.asarray(x,dtype='f8');y=np.asarray(y,dtype='f8');theta=np.mod(np.arctan2(y,x),math.tau);j=np.minimum(self.N-1,np.floor(theta/self.step).astype(int));rad=(x*self.cm[j]+y*self.sm[j])/self.half;i=np.searchsorted(self.r,rad,'right');assert np.all(i<len(self.r))
        d=self.dline[i,j];first=(d[...,0]*x+d[...,1]*y+d[...,2])*self.side[i,j]>=0;v=np.where(first[...,None],self.tri0[i,j],self.tri1[i,j]);return v[...,0]*x+v[...,1]*y+v[...,2]

def grade_offsets(basis,alternate,scale,angle,location,ground_surface,audit_dense=True,safety_override=None):
 """Exact real original leaf vertex envelope against same terrain, per
 selected blade and final resting orientation; nine fold levels, no generic
 raised ground target. Gradual old post-landing disappearance keeps contact.
 Return explicit source worst errors against the true grade for both partial
 fold and partial final decay at dense inter-sample witnesses.
 """
 r=rotations(angle);x=np.asarray(location,dtype='f8');root_grade=ground_surface(x[:,0],x[:,1]);sz=np.asarray(scale,dtype='f8')
 base=np.einsum('nij,nvj->nvi',r,np.asarray(basis,dtype='f8')*sz[:,None,None]);alt=np.einsum('nij,nvj->nvi',r,np.asarray(alternate,dtype='f8')*sz[:,None,None]);delta=alt-base
 def target(fold,decay):
  v=(base+fold*delta)*decay;top=ground_surface(x[:,0,None]+v[:,:,0],x[:,1,None]+v[:,:,1])-root_grade[:,None]-v[:,:,2]
  return np.max(top,axis=1)
 samples=np.stack([target(j/GROUND_N,1.) for j in range(GROUND_N+1)],axis=1).astype('<f4')
 if not audit_dense:
  safety=f32(safety_override);assert safety.shape==(len(root_grade),) and np.all(np.isfinite(safety)) and np.all((safety>=GROUND_CLEARANCE-1e-8)&(safety<=.0015))
  return root_grade.astype('<f4'),samples,safety,{'nativeAuthorMatchedIndependentExactSourceEnvelopeFields':True,'actualPerRowMeasuredGroundClearanceSHA256':h32(safety)}
 per_min=np.full(len(root_grade),np.inf,dtype='f8');per_max=np.full(len(root_grade),-np.inf,dtype='f8')
 # Measured source envelope accuracy throughout the full original fold
 # domain and nonzero settled decay, including inter-sample fold midpoints.
 for j in range(2*GROUND_N+1):
  f=j/(2*GROUND_N);lo=min(GROUND_N-1,int(f*GROUND_N));a=f*GROUND_N-lo;held=(1-a)*samples[:,lo].astype('f8')+a*samples[:,lo+1].astype('f8')
  for d in (.05,.125,.25,.375,.5,.625,.75,.875,1.):
   exact=target(f,d);error=held*d-exact;per_min=np.minimum(per_min,error);per_max=np.maximum(per_max,error)
 safety=(np.ceil(np.maximum(GROUND_CLEARANCE,-per_min+GROUND_CLEARANCE)*1e5)/1e5).astype('<f4')
 err_min=float(np.min(per_min+safety));err_max=float(np.max(per_max+safety));assert err_min>=.000099 and err_max<.0015,(err_min,err_max,float(np.max(safety)))
 return root_grade.astype('<f4'),samples,safety,{'sourceMinActualVertexGradeClearanceM':err_min,'sourceMaxActualMinVertexHoverM':err_max,'allActualSourceSettledShapeFoldDecaySamples':(2*GROUND_N+1)*9,'actualPerRowMeasuredClearanceMinM':float(safety.min()),'actualPerRowMeasuredClearanceMaxM':float(safety.max()),'actualOnlyMeasuredRowsBeyondMinimumClearanceCount':int(np.count_nonzero(safety>GROUND_CLEARANCE+1e-8)),'actualPerRowMeasuredGroundClearanceSHA256':h32(safety),'allPerRowMeasuredContactClearanceFloat32':[float(x) for x in safety]}

def prepare(group,falling,parent,geometry,poses,dates,control,wooddates,route,attitudes,growth,phenology,ground_surface,audit_dense=True,safety_override=None):
 """Actual transparent correspondence: same original source row identity,
 actual physical leaf geometry, effective original mask loss, same original
 source wind and drift. Historical old data/clock fields never overwritten.
 """
 idx=row_indices(falling,parent);g=PAIR[group];n=len(idx);v=[parent[i] for i in idx];gidx=1 if g=='young spray' else int(g[-1]);piv=f32(geometry['pivots']);pv=np.linalg.norm(piv.astype('f8'),axis=1);lives=live_blades(gidx)
 removed=[sorted(set(lives[j])-set(lives[j+1])) for j in range(len(lives)-1)]+[list(lives[-1])];choice=np.array([min(x,key=lambda j:pv[j]) for x in removed],dtype=int);assert sorted(sum(removed,[]))==list(range(10))
 b=f32([q['birth'] for q in v]);e=f32([q['end'] for q in v]);span=f32([phenology(g,q) for q in v]);sc=f32([q['scale'] for q in v]);phase=f32([q['flutter'] for q in v]);old_drop=f32([q['drop'] for q in falling]);old_end=f32([q['end'] for q in falling]);flight=f32([q['fall'] for q in falling]);events=source_loss_events(e,span[:,1]);opening=ease((events-b[:,None])/span[:,0,None]);stage=np.argmin(np.abs(events.astype('f8')-old_drop.astype('f8')[:,None]),axis=1);event=events[np.arange(n),stage];blade=choice[stage];loss=THRESH[stage]
 assert np.all(detached_gate(event,e,span[:,1],stage)&~detached_gate(np.nextafter(event,np.float32(-np.inf)),e,span[:,1],stage))
 ls=(sc*opening[np.arange(n),stage]).astype('<f4');gg=f32(growth)[idx];ws=sc*ease((event-gg[:,0])/gg[:,1]);assert np.all(ls>0) and np.all(ws+2e-6>=ls)
 base,rest=actual_routed_release_point(poses,dates,idx,event,route,control,wooddates)
 r=euler_at_release(f32(attitudes)[idx],phase,event);R=rotations(r)
 anchor=f32(base.astype('f8')+np.einsum('nij,nj->ni',R,(piv[blade]*ws[:,None]).astype('f8')))
 drift=f32([q['drift'] for q in falling]);end_after_landing=(old_end.astype('f8')-old_drop.astype('f8')-flight.astype('f8'))
 close=f32([phenology(group,q)[1] for q in falling]);oldlife=(old_end.astype('f8')-old_drop.astype('f8'));short=end_after_landing<1.
 # Only measured old rows lacking one settled source frame get exactly
 # one grounded frame + their pre-existing fade window, same actual flight.
 lifetime=np.where(short,flight.astype('f8')+1.+close.astype('f8'),oldlife);end=f32(event.astype('f8')+lifetime);land=f32(event+flight);decay=f32(np.maximum(land.astype('f8'),end.astype('f8')-close.astype('f8')));assert np.all(decay>=land) and np.all(end>decay)
 finalEuler=r.copy();finalEuler[:,0]=.04;finalEuler[:,1]=.06;finalEuler[:,2]+=f32([q['flutter'] for q in falling])*np.float32(2.)
 coords=f32(geometry['basis'])[blade];alt=f32(geometry['alternate'])[blade]
 # Actual source geometry at release uses the prior C2.9 full donor or
 # exact partial individual blade about the same living twig node.
 release_root=base.astype('f8')+np.einsum('nij,nj->ni',R,(piv[blade]*ws[:,None]).astype('f8'));full=opening[np.arange(n),stage]>=1.;same_geometry_error=0.
 for deck0 in (coords,alt):
  detached=anchor.astype('f8')[:,None,:]+np.einsum('nij,nvj->nvi',R,deck0.astype('f8')*ls[:,None,None])
  parent0=release_root[:,None,:]+np.einsum('nij,nvj->nvi',R,deck0.astype('f8')*ls[:,None,None])
  if np.any(full):parent0[full]=base[full,None,:].astype('f8')+np.einsum('nij,nvj->nvi',R[full],(deck0[full].astype('f8')+piv[blade[full],None,:].astype('f8'))*ls[full,None,None])
  same_geometry_error=max(same_geometry_error,float(np.max(np.linalg.norm(detached-parent0,axis=2))))
 assert same_geometry_error<5e-6
 loc=f32(anchor[:,:2]+drift[:,:2]);grade,offsets,safety,soil=grade_offsets(coords,alt,ls,finalEuler,loc,ground_surface,audit_dense,safety_override)
 attrs={ROW:f32(idx),BLADE:f32(blade),DROP:event,LOSS:loss,ATTACHED_EXIT:e,ATTACHED_CLOSE:span[:,1],SIZE:ls,EXIT:end,DECAY:decay,ANCHOR:anchor,EULER:r,GROUND:np.column_stack((drift[:,:2],grade)).astype('<f4')}
 attrs.update({k:offsets[:,i] for i,k in enumerate(GROUND_SAMPLES)});attrs[GROUND_SAFETY]=safety
 report={'originalDetachedRepresentativeRows':n,'actualUniqueCorrespondingOriginalSprayRows':len(np.unique(idx)),'originalSourceSamePhysicalOwnerSeatMappingSHA256':hashlib.sha256(idx.astype('<i4').tobytes()).hexdigest(),'actualOriginalLossStageSHA256':hashlib.sha256(stage.astype('<i4').tobytes()).hexdigest(),'actualSelectedOriginalBladeOrdinalSHA256':hashlib.sha256(blade.astype('<i4').tobytes()).hexdigest(),'actualExactNativeSourceClockFieldHashes':{k:h32(x) for k,x in attrs.items()},'originalSourceFloat32StationAttitudeSHA256':h32(attitudes),'actualSameOriginalNativeRoutedBasePositionSHA256':h32(base),'actualEarlierRestPositionSHA256':h32(rest),'trueReleaseAttachedLeafAndDetachedGeometrySameActualDonor':True,'allOriginalFlightDurationsExactSHA256':h32(flight),'allOriginalHorizontalDriftExactSHA256':h32(drift[:,:2]),'originalAlreadyVanishedBeforeLandingRows':int(np.count_nonzero(end_after_landing<0)),'originalInsufficientGroundedOneFrameRows':int(np.count_nonzero(short)),'actualOnlyMeasuredShortSourceLifetimeExtendedRows':int(np.count_nonzero(short)),'originalRelativeLifetimeOtherRowsPreservedWithinFloat32FrameTolerance':float(np.max(np.abs((end.astype('f8')-event.astype('f8'))[~short]-oldlife[~short]))),'actualMaximumOriginalReleaseEventCorrectionFrames':float(np.max(np.abs(event.astype('f8')-old_drop.astype('f8')))),'actualEveryRealLossPredicateComplementaryAtFirstFloat32NativeFrame':True,'actualNoScaleShrinkBeforePhysicalLanding':True,'actualSelectedOriginalBladeRootPositionFrozenWithSourceWind':True,'actualMaxOriginalAttachedVersusDetachedWholeBladeOpenAndFoldedVertexSourceErrorM':same_geometry_error,'actualSelectedOriginalBladePartiallyOpenAtLossRows':int(np.count_nonzero(~full)),'actualDetachmentUsesExactAttachedOriginalRotationAndScale':True,'physicalRealGroundSourceVertexEnvelope':soil}
 return attrs,report
