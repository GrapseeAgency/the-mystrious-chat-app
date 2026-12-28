"""Fagus adjoining proximal root neck separation at the original f18 key.
V4 restored the true root01 initial collar, but the adjacent root00 neck
descends by its measured 1.5–2.0mm in V2, causing three actual new contacts.
The original original root00 signed material offsets define a single
least-squares *vertical* descent of the root01 neck rings, not arbitrary
vertex jitter or a new root. The first bridge receives its measured center
travel fraction of second-bridge descent; original aperture and distal
root/grade are held. f28 endpoint remains exactly V4.
"""
import numpy as np
R0=np.arange(212780,212802);R1=np.arange(212802,212824);S0=np.arange(6768,6792)
def unit(v):
 n=float(np.linalg.norm(v))
 if n<1e-14:raise RuntimeError('actual original root face collapsed')
 return v/n
def face_normal(p):return unit(np.cross(p[1]-p[0],p[2]-p[0]))
def neighboring_material_neck(raw,v4,original_ids,aperture,poly):
 a=np.asarray(raw,dtype='<f4');x=np.asarray(v4,dtype='<f4');ix=np.full(221272,-1,int);ix[original_ids]=np.arange(len(original_ids))
 pairs=((6574,7477),(6575,7476),(6576,7476));groups={'second':set(R1.tolist()),'shaft':set(S0.tolist())};equations={k:{} for k in groups};records=[]
 for l,r in pairs:
  m,n=poly[l],poly[r];A=a[ix[list(m[:3])]].astype(float);B=a[ix[list(n[:3])]].astype(float);C=x[ix[list(m[:3])]].astype(float);D=x[ix[list(n[:3])]].astype(float)
  n0=face_normal(A);n1=face_normal(C);old=(B-A[0])@n0;now=(D-C[0])@n1
  if n0@n1<=0 or n1[2]<=1e-5:raise RuntimeError('actual neighboring parent orientation unclear')
  for j,v in enumerate(n[:3]):
   k=next((k for k,g in groups.items() if v in g),None)
   if k is None:raise RuntimeError('expected original actual second bridge or first shaft row')
   equations[k][(l,v)]=(float(n1[2]),float(old[j]-now[j]))
  records.append({'originalPair':[l,r],'sourceRoot00Triangle':list(m[:3]),'sourceRoot01Triangle':list(n[:3]),'originalSignedDistancesM':old.tolist(),'actualV4SignedDistancesM':now.tolist()})
 desc={}
 for k,eq in equations.items():
  M=np.asarray(list(eq.values()),float);desc[k]=float(np.dot(M[:,0],M[:,1])/np.dot(M[:,0],M[:,0]))
 if not desc['shaft']<=desc['second']<0.:raise RuntimeError('original measured neighboring descent is not smooth monotone')
 # Uniform along each genuine whole ring: same original root diameter and
 # radial profile, no new lobe. Actual original aperture and two bridge
 # ring centers measure smooth onset of that tiny neighboring descent.
 bd=np.asarray(aperture,int).reshape(6,22)[1];centers=np.asarray([a[ix[v]].astype(float).mean(0) for v in (bd,R0,R1,S0)])
 dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
 if not 0.<dist[1]<dist[2]<dist[3]:raise RuntimeError('actual local center arclength')
 u=float(dist[1]/dist[2]);first=desc['second']*u*u*(3.-2.*u)
 y=x.copy()
 for rr,d in ((R0,first),(R1,desc['second']),(S0,desc['shaft'])):
  y[ix[rr],2]=(x[ix[rr],2].astype(float)+d).astype('<f4')
 moved=np.r_[R0,R1,S0];outside=~np.isin(original_ids,moved)
 if not np.array_equal(y[outside],x[outside]) or not np.array_equal(y[:,:2],x[:,:2]):raise RuntimeError('original outside proximal neck moved')
 return y,{'actualSourcePairMaterialWitnesses':records,'actualOriginalCenterArclengthM':dist.tolist(),'actualMeasuredRingVerticalDeltaM':[first,desc['second'],desc['shaft']],'actualOriginalApertureAndDistalExact':True,'actualAllOtherRowsExact':int(outside.sum()),'actualChangedOriginalRows':len(moved)}
