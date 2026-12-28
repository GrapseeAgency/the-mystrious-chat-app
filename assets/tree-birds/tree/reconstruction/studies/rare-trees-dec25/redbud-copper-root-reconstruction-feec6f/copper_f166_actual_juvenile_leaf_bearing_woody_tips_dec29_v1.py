"""Fagus young existing leaf-bearing tertiary shoots: original woody tip
caps are flat hexagons. Round the true source terminal wood without adding
a fictional growing/dormant bud or extending its reach. One measured tip
radius of axial shoulder is taken only where the actual final segment can
support it; tiny newly born collapsed tips remain unchanged. All existing
branches, roots, true foliage clocks and other source rows stay unchanged.
"""
import numpy as np
TOTAL=221272

def make(X,ids,faces,records,actorrows):
 Y=X.copy();V=[];out=[];selected=[];held=[]
 # Exact original source species order-3 geometry and actual living leaf
 # evidence, rather than thousands of invented dormant branch candidates.
 owners={a['originalRow']['owner'] for a in actorrows if a['originalScale']>0}
 for owner,r in records.items():
  if owner not in owners or not r['currentlySwitched'] or len(r['originalFirstShaftIDs'])!=6:continue
  b=r['originalFirstShaftIDs'][0];n=6;end=np.arange(b+36,b+42);pre=end-n;j=np.searchsorted(ids,np.r_[pre,end]);assert np.array_equal(ids[j],np.r_[pre,end]);P=X[j[:n]].astype(float);Q=X[j[n:]].astype(float);c=Q.mean(0);p=P.mean(0);d=c-p;length=float(np.linalg.norm(d));axis=d/length;rho=Q-c;rad=float(np.linalg.norm(rho,axis=1).mean())
  if length<2*rad:held.append({'actualOwner':owner,'actualOriginalLastSegmentM':length,'actualOriginalTipRadiusM':rad,'reason':'actual current shoot cannot yet support one-radius terminal cap with half its final source interval preserved'});continue
  scope=set(end);hit=[i for i,f in enumerate(faces) if scope.intersection(f)];cap=[i for i in hit if tuple(faces[i])==tuple(end)];assert len(hit)==7 and len(cap)==1,'actual original terminal shaft has six sides and one cap, no child aperture at tip'
  start=c-rad*axis;Y[j[n:]]=(start+rho).astype(X.dtype);new0=TOTAL+len(V);new=[]
  for theta in (np.pi/6,np.pi/3):V.extend((start+rad*np.sin(theta)*axis+np.cos(theta)*rho).astype(X.dtype))
  V.append(c.astype(X.dtype));rings=(end,np.arange(new0,new0+n),np.arange(new0+n,new0+2*n));tip=new0+2*n
  for A,B in zip(rings[:-1],rings[1:]):
   for k in range(n):l=(k+1)%n;new.append((int(A[k]),int(A[l]),int(B[l]),int(B[k])))
  for k in range(n):new.append((int(rings[-1][k]),int(rings[-1][(k+1)%n]),tip))
  selected.extend(end.tolist());out.append({'actualOwner':owner,'actualCapFaceLocalIndex':cap[0],'actualOriginalTerminalIDs':end.tolist(),'actualOriginalFirstShaftIDs':r['originalFirstShaftIDs'],'actualSourceSwitch':r['originalSwitch'],'actualTipRadiusM':rad,'actualLastSegmentM':length,'actualNewTipCenterCoordinateErrorM':float(np.linalg.norm(V[-1].astype(float)-c)),'actualNewFaces':new,'actualNewRows':list(range(new0,new0+2*n+1))})
 outside=~np.isin(ids,selected);assert np.array_equal(Y[outside],X[outside]);return Y,np.asarray(V,dtype=X.dtype),out,held

