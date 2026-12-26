"""Measured primary aerial socket physical geometry, pure no bpy."""
import numpy as np
from root_collar_fairing import RootCollarGeometry,need,unit
class PrimaryAerialGeometry(RootCollarGeometry):
 def __init__(self,a,L,faces,targets):
  super().__init__(a,L,faces);self.roots=list(targets);self.roster={}
  for k in self.roots:
   s=L.sockets[k];b=np.asarray(s['boundary'],int);r1,r2=map(lambda x:np.asarray(x,int),s['transitionRings']);b0,n,t=L[k];shaft=np.arange(b0,b0+n);shaft1=shaft+n
   first=min(((i-b0)//n for key,s0 in L.sockets.items() if s0['host']==k for i in s0['boundary']),default=len(t)-1)
   move=min(first,len(t)-2);need(move>=2,'physical proximal interval before existing child shared boundaries')
   moved=np.r_[r1,r2,np.arange(b0,b0+n*move)]
   local=sorted({f for i in moved for f in self.vf[int(i)]});rootface=set(local)
   tiedges=[tuple(sorted((int(x),int(y)))) for x,y in zip(b,np.roll(b,-1))];shaftedges=[tuple(sorted((int(x),int(y)))) for x,y in zip(shaft,np.roll(shaft,-1))]
   localedges=sorted({tuple(sorted((int(i),int(j)))) for f in local for i,j in zip(self.face[f],np.roll(self.face[f],-1))})
   self.roster[k]={'boundary':b,'first':r1,'second':r2,'shaft':shaft,'shaftNext':shaft1,'moved':moved,'localFaces':local,'rootface':rootface,'hostEdges':tiedges,'shaftEdges':shaftedges,'localEdges':localedges,'protectedRing':move}
 def physical(self,k,x,f):
  g=self.roster[k];b,n,t=self.L[k];ns=self.L['stem'][1];base=self.L['stem'][0];num=g['protectedRing'];tube=x[b:b+n*len(t)].astype(float).reshape(-1,n,3);cen=tube.mean(1);B=x[g['boundary']].astype(float)
  host=x[base:base+ns*len(self.L['stem'][2])].astype(float).reshape(-1,ns,3)
  b0=int((g['boundary'].min()-base)//ns);b1=int((g['boundary'].max()-base)//ns);H=host[b0:b1+1];c0=H.mean((0,1));axis=unit(host[min(b1+1,len(host)-1)].mean(0)-host[max(0,b0-1)].mean(0));rad=B.mean(0)-c0;rad=unit(rad-axis*(rad@axis));branch=unit(cen[1]-cen[0]);normal=unit(np.cross(tube[0,1]-tube[0,0],tube[0,2]-tube[0,1]));normal=normal if normal@branch>0 else -normal
  # A source local parent aperture and neighboring two exact host rings.
  H0=host[max(0,b0-1):min(len(host),b1+2)].reshape(-1,3)
  arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]
  return tube,cen,B,axis,rad,branch,normal,H0,arc,num
 def report(self,k,x,f):
  tube,c,B,axis,rad,branch,normal,H0,arc,num=self.physical(k,x,f);q=B-B.mean(0);X=unit(tube[0,0]-c[0]);X=unit(X-branch*(X@branch));Y=unit(np.cross(branch,X));ang=np.arctan2(q@Y,q@X);step=np.arctan2(np.sin(np.roll(ang,-1)-ang),np.cos(np.roll(ang,-1)-ang));return {'axis':k,'actualHostRadial':rad.tolist(),'actualStemDirection':axis.tolist(),'actualBranchDirection':branch.tolist(),'normalBranchDot':float(normal@branch),'actualRadialBranchDot':float(rad@branch),'actualLocalHostOutwardSupportM':float((H0@rad).max()),'actualFirstRingMinimumProjectedM':float((tube[0]@rad).min()),'actualFixedRingMinimumProjectedM':float((tube[num]@rad).min()),'actualFirstFixedRing':num,'actualAvailablePhysicalArcM':float(arc[num]),'actualHostBoundaryProjectedAngleWindingRadians':float(step.sum()),'negativeAngleSteps':int((step<=0).sum()),'oldHostSeam':self.metrics(k,x,f)['sharedHostBoundaryDihedralDegrees'],'oldShaftSeam':self.metrics(k,x,f)['shaftBoundaryDihedralDegrees']}
