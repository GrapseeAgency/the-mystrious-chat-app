"""Actual anatomically asymmetric proximal root01 neighbor correction.

Original measured root00/root02 ring centroids define opposite physical
material directions within each true root01 circumferential ring plane.
On the root00-facing side, restore original signed material offsets from
three actual original contact faces. The opposite root02-facing side
stays exactly V4, since whole-ring depression caused contacts there.
No arbitrary per-vertex offsets or search: use original local circumferential
frame and smooth compact directional basis, with measured fitted magnitude.
First bridge amplitude follows actual original center arclength.
"""
import numpy as np
from copper_fagus_cold_root01_neighbor_material_neck_dec28_v5 import face_normal
def sector(raw,current,original_ids,aperture,poly):
 a=np.asarray(raw,dtype='<f4');x=np.asarray(current,dtype='<f4');ix=np.full(221272,-1,int);ix[original_ids]=np.arange(len(original_ids))
 groups={};r0=np.arange(212780,212802);r1=np.arange(212802,212824);s0=np.arange(6768,6792)
 for name,row,left,right in [('first',r0,np.arange(212736,212758),np.arange(212824,212846)),('second',r1,np.arange(212758,212780),np.arange(212846,212868)),('shaft',s0,np.arange(5952,5976),np.arange(7584,7608))]:
  P=a[ix[row]].astype(float);c=P.mean(0);rad=P-c;_,sv,vt=np.linalg.svd(rad,full_matrices=False);n=vt[-1]
  if sv[1]<=1e-10:raise RuntimeError('actual original cambial ring plane insufficient')
  def project(v):
   z=v-n*(v@n);return z/max(np.linalg.norm(z),1e-20)
  A=project(a[ix[left]].astype(float).mean(0)-c);B=project(a[ix[right]].astype(float).mean(0)-c)
  if A@B>-.8:raise RuntimeError('actual adjacent root directions not distinct opposite material sectors')
  radial=rad/np.linalg.norm(rad,axis=1)[:,None]
  # Smooth compact directional support, exactly zero along root02-facing
  # side. Two physical neighbor half-plane constraints, not angle tuning.
  W=np.maximum(0.,np.minimum(radial@A,-radial@B))**2
  groups[name]={'ids':row,'weights':W,'opposedPhysicalDirectionDot':float(A@B),'root00Direction':A.tolist(),'root02Direction':B.tolist(),'center':c}
 pairs=((6574,7477),(6575,7476),(6576,7476));equations={k:{} for k in ('second','shaft')};records=[]
 for l,r in pairs:
  m,n=poly[l][:3],poly[r][:3];A=a[ix[list(m)]].astype(float);B=a[ix[list(n)]].astype(float);C=x[ix[list(m)]].astype(float);D=x[ix[list(n)]].astype(float);n0=face_normal(A);n1=face_normal(C)
  old=(B-A[0])@n0;now=(D-C[0])@n1
  for j,v in enumerate(n):
   k=next((k for k in equations if v in groups[k]['ids']),None)
   if k is None:raise RuntimeError('actual root01 neighboring ring not found')
   w=float(groups[k]['weights'][np.where(groups[k]['ids']==v)[0][0]])
   if w<=0.:raise RuntimeError('original contact outside true root00-facing sector')
   equations[k][(l,v)]=(float(n1[2])*w,float(old[j]-now[j]))
  records.append({'originalPair':[l,r],'originalRoot00Face':list(m),'originalRoot01Face':list(n),'originalMaterialSignedDistancesM':old.tolist(),'currentSignedDistancesM':now.tolist()})
 amps={}
 for k,eq in equations.items():
  M=np.asarray(list(eq.values()),float);amps[k]=float(np.dot(M[:,0],M[:,1])/np.dot(M[:,0],M[:,0]))
 if not amps['shaft']<=amps['second']<0.:raise RuntimeError('physical material amplitudes not monotone')
 b=aperture.reshape(6,22)[1];c0=a[ix[b]].astype(float).mean(0);centers=np.asarray([c0,*[groups[k]['center'] for k in ('first','second','shaft')]]);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))];u=float(arc[1]/arc[2]);amps['first']=amps['second']*u*u*(3.-2.*u)
 y=x.copy();moved=[]
 for k,q in groups.items():
  rr=q['ids'];w=q['weights'];sel=rr[w>0];moved.extend(sel.tolist())
  y[ix[sel],2]=(x[ix[sel],2].astype(float)+amps[k]*w[w>0]).astype('<f4')
  q.pop('center');q['ids']=rr.tolist();q['weights']=w.tolist();q['actualRoot00SectorVerticalAmplitudeM']=amps[k];q['ringOppositeRoot02ExactRows']=int(np.count_nonzero(w==0))
 outside=~np.isin(original_ids,moved)
 if not np.array_equal(y[outside],x[outside]) or not np.array_equal(y[:,:2],x[:,:2]):raise RuntimeError('outside actual root00-facing source sector altered')
 return y,{'actualOriginalMaterialFaceWitnesses':records,'actualOriginalCenterArclengthM':arc.tolist(),'actualOriginalRootNeighborSectors':groups,'actualChangedOriginalRows':int(np.count_nonzero(np.any(y!=x,axis=1))),'actualAllOutsideSectorRowsExact':int(outside.sum()),'actualOriginalApertureAndDistalExact':True}
