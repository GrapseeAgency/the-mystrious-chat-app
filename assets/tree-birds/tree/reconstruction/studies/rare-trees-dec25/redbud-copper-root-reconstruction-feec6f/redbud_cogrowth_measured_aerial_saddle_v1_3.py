"""Cercis co-growth direct child saddle refinement based on actual held
transition-contact topology. Fit entire genuinely deformed shared host
aperture (not one abstract axial seat), transport unchanged child subtree
as rigid material, optionally millimetric outward seating measured from
actual new local host ring. Re-loft two actual existing saddle rings with
measured host edge tangents and actual deformed child shaft frame. No root,
primary shaft, donor clock, shape count or old topology change. Candidate
local contact validation mandatory, no acceptance from this primitive.
"""
import numpy as np
def unit(v):return np.asarray(v,float)/max(float(np.linalg.norm(v)),1e-15)
def fit_boundary(oldb,newb):
 O=oldb.mean(0);N=newb.mean(0);A=oldb-O;B=newb-N;U,s,Vt=np.linalg.svd(A.T@B);Q=Vt.T@U.T
 if np.linalg.det(Q)<0:Vt[-1]*=-1;Q=Vt.T@U.T
 if abs(np.linalg.det(Q)-1)>1e-9 or np.max(np.abs(Q@Q.T-np.eye(3)))>1e-9 or s[1]<=1e-13:raise RuntimeError('actual original shared aperture points cannot define material fit')
 err=float(np.sqrt(np.mean(np.sum((N+A@Q.T-newb)**2,axis=1))))
 return O,N,Q,err,s
class Saddle:
 def __init__(self,tree,L,faces,shape,G,ring):
  self.tree=tree;self.L=L;self.faces=faces;self.shape=shape;self.G=G;self.ring=ring
  for p in shape.prim:
   for k in shape.children[p]:
    if k not in L.sockets:continue
    s=L.sockets[k];b=np.asarray(s['boundary'],int);r1,r2=map(lambda z:np.asarray(z,int),s['transitionRings']);b0,n,u=L[k];shaft=np.arange(b0,b0+n);shaftnext=shaft+n;move=np.r_[r1,r2];local=sorted({f for i in move for f in G.vf[int(i)]});hostedges=[tuple(sorted((int(x),int(y)))) for x,y in zip(b,np.roll(b,-1))]
    G.roster[k]={'boundary':b,'first':r1,'second':r2,'shaft':shaft,'shaftNext':shaftnext,'moved':move,'localFaces':local,'rootface':set(local),'hostEdges':hostedges}
 def apply_child(self,old,current,k,frame,alpha,gamma,outward_factor,control_bias=0.):
  """Only this actual original direct child subtree and two saddle rings.
  Current parent already has validated source co-growth ring arithmetic.
  Existing primary host boundary remains byte-identical. Output shape
  candidate not eligible until actual original/nonadjacent contacts clear.
  """
  a=np.asarray(old,dtype='<f4');x=np.asarray(current,dtype='<f4');y=x.copy();s=self.L.sockets[k];parent=self.tree[k]['host']
  if parent not in self.shape.prim or k not in self.shape.desc or not float(s['switch'])<=frame:raise RuntimeError('actual active direct juvenile aerial collar only')
  if not (.05<=alpha<=.50 and .05<=gamma<=.50 and 0<=outward_factor<=1.0 and abs(control_bias)<=.03):raise ValueError('bounded actual measured child saddle policy')
  bd=np.asarray(s['boundary'],int);B0=a[bd].astype(float);B1=x[bd].astype(float);O,N,Q,err,sv=fit_boundary(B0,B1)
  cb,cn,ct=self.L[k];first=x[cb:cb+cn].astype(float);radius=float(np.mean(np.linalg.norm(first-first.mean(0),axis=1)))
  ring,_=self.ring(x,self.tree,self.L,parent,self.tree[k]['seat'],frame);hostcenter=ring.mean(0);pr=ring-hostcenter;hostaxis=unit(np.cross(pr[0],pr[len(pr)//4]));rad=N-hostcenter;rad=unit(rad-hostaxis*float(rad@hostaxis))
  if np.linalg.norm(rad)<.999:raise RuntimeError('actual measured host opening radial direction')
  shift=outward_factor*radius*rad;owners=self.shape.desc[k];ids=np.concatenate([self.shape.ids[z] for z in owners]);y[ids]=(N+shift+(a[ids].astype(float)-O)@Q.T).astype('<f4')
  b,r1,r2,end,T,N0,child,dist,edge=self.G.derive(k,y,frame)
  # Existing original two-ring topology; true new edge tangent and shaft
  # tangent from the actual co-grown indexed surface, no generic horn.
  ctrl0=b+T*np.minimum(alpha*dist,edge*1.25)+N0*(control_bias*dist)
  ctrl1=end-child*(gamma*dist)
  def bez(w):return (1-w)**3*b+3*(1-w)**2*w*ctrl0+3*(1-w)*w*w*ctrl1+w**3*end
  tr0,tr1=map(lambda z:np.asarray(z,int),s['transitionRings']);y[tr0]=bez(1/3).astype('<f4');y[tr1]=bez(2/3).astype('<f4')
  if not np.array_equal(y[bd],x[bd]) or not np.array_equal(y[self.shape.protected],a[self.shape.protected]):raise RuntimeError('original exact host shared aperture, stem and roots unchanged')
  other=np.setdiff1d(np.arange(len(y)),ids,assume_unique=False)
  if not np.array_equal(y[other],x[other]):raise RuntimeError('exact outside direct child subtree untouched')
  rigid_ids=np.setdiff1d(ids,np.r_[tr0,tr1]);expected=(N+shift+(a[rigid_ids].astype(float)-O)@Q.T).astype('<f4')
  if not np.array_equal(y[rigid_ids],expected):raise RuntimeError('exact original descendant rigid subtree points preserved')
  return y,{'child':k,'frame':frame,'actualHostSharedBoundaryPoints':len(bd),'actualOldNewBoundaryBestFitRMSResidualM':err,'actualOldNewBoundaryMaterialFitSingularValues':sv.tolist(),'actualOriginalChildShaftRadiusM':radius,'actualOutwardChildSeatShiftM':float(np.linalg.norm(shift)),'actualOriginalRigidDescendantPointsExact':len(rigid_ids),'actualOriginalTwoSaddleRingPoints':len(tr0)+len(tr1),'actualSourcePolicy':[alpha,gamma,outward_factor,control_bias],'actualOriginalPrimaryHostBoundaryExact':True,'actualOriginalSourceRootStemExact':True,'actualLocalContactPending':True}
