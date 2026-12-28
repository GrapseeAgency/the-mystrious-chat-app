"""Actual original Fagus/Cercis bud donor body, distinct real thin protective
scale patches instead of detached decorative tubes. Preserve all original
99 ellipsoid body vertices/90 polygons and original actor clock/shape. Each
old scale supplies actual station, azimuth, length and terminal radius;
source chart clips every new lower/upper bract polygon to its actual old
body triangle. Thin closed tissue with real root contact, no texture-only
scale and no invented actor. Artist geometry, not specimen measurement.
"""
import numpy as np
BODY=99;BODY_FACES=90;N=11

def area(P):return .5*float(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))
def clip(P,T):
 # Clip a convex material polygon by actual source chart triangle.
 if area(T)<0:T=T[::-1]
 Q=[np.asarray(v,float) for v in P]
 for a,b in zip(T,np.roll(T,-1,axis=0)):
  R=[];d=b-a
  def side(v):return float(d[0]*(v[1]-a[1])-d[1]*(v[0]-a[0]))
  if not Q:return np.empty((0,2))
  for x,y in zip(Q,Q[1:]+Q[:1]):
   u,v=side(x),side(y);inx=u>=-1e-14;iny=v>=-1e-14
   if inx:R.append(x)
   if inx!=iny:R.append(x+(y-x)*u/(u-v))
  Q=R
 return np.asarray(Q,float)

def make(A,old_faces,bee):
 A=np.asarray(A,float);count=10 if bee else 5;assert len(A)==BODY+12*count and len(old_faces)==BODY_FACES+10*count;G=A[:BODY].reshape(9,N,3);z=G[:,:,2].mean(1);V=list(A[:BODY]);faces=[tuple(f) for f in old_faces[:BODY_FACES]];rows=[];stations=[]
 for scale in range(count):
  old=A[BODY+12*scale:BODY+12*(scale+1)].reshape(3,4,3);C=old.mean(1);root,tip=C[0],C[-1];a0=float(root[2]);a1=float(tip[2]);assert z[0]<a0<a1<z[-1];az=np.arctan2(root[1],root[0]);az%=2*np.pi;j0=float(az*N/(2*np.pi));thick=float(np.linalg.norm(old[-1]-tip,axis=1).mean());L=a1-a0;rm=float(np.interp((a0+a1)*.5,z,np.linalg.norm(G[:,0,:2],axis=1)));half=float(np.arctan2(.5*L,rm)*N/(2*np.pi));assert half>0
  # Source-specific actual old station and scale length set root/shoulder/
  # tapered lip. Width is an explicit artistic bract proportion from its
  # own existing axial length; actual body facet intersection exact.
  P=np.asarray(((a0,j0-.45*half),(a0+L*.34,j0-half),(a0+L*.73,j0-.62*half),(a1,j0),(a0+L*.73,j0+.62*half),(a0+L*.34,j0+half),(a0,j0+.45*half)))
  indices={};rem=[];newpts=[];material=[];tris=[];coverage=0.;root_count=0
  def get(U,Z0,ids):
   k=tuple(round(float(v),11) for v in U)
   if k in indices:return indices[k]
   a,b,c=Z0;w=np.linalg.solve(np.column_stack((b-a,c-a)),U-a);w=np.asarray((1-w.sum(),*w));w[np.abs(w)<1e-10]=0.;w/=w.sum();assert w.min()>-1e-7;P0=w@A[np.asarray(ids)];N0=P0.copy();N0[2]=0.;N0/=np.linalg.norm(N0);t=float(np.clip((U[0]-a0)/L,0,1));lower=P0+N0*thick*t;upper=lower+N0*thick;idx=len(newpts);indices[k]=idx;newpts.append((lower,upper));material.append({'actualOriginalFacetIDs':list(ids),'actualMaterialWeights':w.tolist(),'actualScaleStation':U.tolist(),'actualLowerLiftM':thick*t,'actualUpperThicknessM':thick});return idx
  for i in range(max(0,np.searchsorted(z,a0,side='right')-1),min(len(z)-2,np.searchsorted(z,a1,side='left'))+1):
   for j in range(int(np.floor(j0-half)),int(np.ceil(j0+half))+1):
    a=np.asarray((z[i],j));b=np.asarray((z[i],j+1));d=np.asarray((z[i+1],j));e=np.asarray((z[i+1],j+1));A0=i*N+j%N;B0=i*N+(j+1)%N;D0=(i+1)*N+j%N;E0=(i+1)*N+(j+1)%N
    for T,tid in ((np.asarray((a,b,e)),(A0,B0,E0)),(np.asarray((a,e,d)),(A0,E0,D0))):
     Q=clip(P,T)
     if len(Q)<3 or abs(area(Q))<1e-14:continue
     v=[]
     for s in Q:
      j1=get(s,T,tid)
      if not v or j1!=v[-1]:v.append(j1)
     if len(v)>1 and v[0]==v[-1]:v.pop()
     if len(set(v))<3:continue
     coverage+=abs(area(Q))
     if area(Q)<0:v=v[::-1]
     for k in range(1,len(v)-1):tris.append((v[0],v[k],v[k+1]))
  assert abs(coverage-abs(area(P)))<1e-9 and tris
  start=len(V);nv=len(newpts);V.extend([p[0] for p in newpts]);V.extend([p[1] for p in newpts]);F0=len(faces);ed={}
  # Chart orientation (axial z, azimuth) is inward when positively
  # oriented. Thus the outer layer reverses chart winding; inner retains.
  for t in tris:
   faces.append(tuple(start+i for i in t));faces.append(tuple(start+nv+i for i in t[::-1]));
   for a,b in zip(t,t[1:]+t[:1]):ed.setdefault(tuple(sorted((a,b))),[]).append((a,b))
  assert all(len(x) in (1,2) for x in ed.values())
  boundary=[vv[0] for vv in ed.values() if len(vv)==1]
  for a,b in boundary:faces.append((start+b,start+a,start+nv+a,start+nv+b))
  rows.append({'scale':scale,'actualOriginalDecorativeTubeVertexIDs':list(range(BODY+12*scale,BODY+12*(scale+1))),'actualOriginalRootCenter':root.tolist(),'actualOriginalTipCenter':tip.tolist(),'actualOriginalAxialLengthM':L,'actualOriginalTubeTipRadiusAsScaleThicknessM':thick,'actualScaleHalfChartWidth':half,'actualSourceChartCoverageError':abs(coverage-abs(area(P))),'actualNewVertexRange':[start,len(V)],'actualNewFaceRange':[F0,len(faces)],'actualMaterialRows':material})
 return np.asarray(V,float),faces,rows
