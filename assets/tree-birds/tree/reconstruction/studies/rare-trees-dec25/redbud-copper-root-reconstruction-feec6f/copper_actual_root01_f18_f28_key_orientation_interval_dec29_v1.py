"""Actual f18/f28 linear source key trajectory: quartic old/new oriented area dot positive over each active face's continuous original clock interval, conservative Bernstein numerical certificate, distinct from held sampled strict contacts. No source mutation, no native."""
import argparse,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a','6601ecb98678ed68fb342a19941cde5bfc69ffda75991af6875c9a8c9f3bf091','aea3689ef882d75b29be68f48205878b1b04c3cc0f77d6dc879f34f21b93cd5d','68c16f48ace935d3a9b4f26f7c9e819493124687148022e23e307acf03b30f26','3d4e43a6e54446cbcac40a34d326c83e6104f53de41c1185b5e3566db6f3d96d','b34b3042b8a97a0900b579860712cb0ce80ea5b7bceab6da1195b779da0f29b4')

def normals(P,Q):
 E=P[:,1:]-P[:,:1];D=(Q-P)[:,1:]-(Q-P)[:,:1]
 return np.stack((np.cross(E[:,0],E[:,1]),np.cross(E[:,0],D[:,1])+np.cross(D[:,0],E[:,1]),np.cross(D[:,0],D[:,1])),axis=1)
def bernstein(P,Q):
 A=normals(*P);B=normals(*Q);co=np.zeros((len(A),5))
 for i in range(3):
  for j in range(3):co[:,i+j]+=np.sum(A[:,i]*B[:,j],axis=1)
 be=np.zeros_like(co)
 for k in range(5):
  for j in range(k+1):be[:,k]+=co[:,j]*math.comb(k,j)/math.comb(4,j)
 return be
def divide(B):
 x=B.copy();L=[x[:,0]];R=[x[:,-1]]
 for i in range(4):
  x=(x[:,1:]+x[:,:-1])*.5;L.append(x[:,0]);R.append(x[:,-1])
 return np.stack(L,1),np.stack(R[::-1],1)
def positive(B):
 # Scale-dependent guard for numerical cancellation; no sign claim
 # when lower coefficient is not above 128 machine eps * magnitude.
 scale=np.max(np.abs(B),axis=1);return B.min(1)>128*np.finfo(float).eps*scale
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','taper','corner','f18','f28','halfdate','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01,a.taper,a.corner,a.f18,a.f28,a.halfdate))==PINS,'exact actual original shape keys and sampled qualification')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));old=[];new=[];changed=set()
 for f in (18,28):
  P=d[f'original_raw_f{f}'];Y=P.copy()
  for path in (a.roots45,a.root0):
   r=next(z for z in json.loads(path.read_text())['actualRows'] if z['actualFrame']==f);need(not r['held'],'qualified endpoint actual source only')
   for z in r['actualRootRecords']:
    I=np.asarray(z['actualRootOriginalIDs']);W=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4');Y[ix[I]]=W;changed.update(I[np.any(P[ix[I]]!=W,axis=2)].tolist())
  r=next(x for x in json.loads(a.root01.read_text())['actualRows'] if x['actualFrame']==f);I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'literal prior root01');Y[ix[I]]=W
  if f==18:
   r=next(x for x in json.loads(a.taper.read_text())['actualRows'] if x['actualFrame']==18);I=np.concatenate([z['actualOriginalRingIDs'] for z in r['actualMaterialRingRecords']]);W=np.asarray(r['actualChangedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedRoot01XYZSHA256'],'actual taper');Y[ix[I]]=W
   for path in (a.corner,a.f18):
    r=json.loads(path.read_text());I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'actual root01 bridge');Y[ix[I]]=W
  else:
   r=json.loads(a.f28.read_text());I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'actual f28 root01');Y[ix[I]]=W
  need(not r['held'],'actual final root01 endpoint qualified')
  old.append(P.astype(float));new.append(Y.astype(float))
 changed=set(np.r_[np.arange(6768,7584),np.arange(212780,212824)].tolist())
 rows=[]
 for fan in (0,1):
  T=d['original_fan_vertex_ids'][fan];J=ix[T];start=d['original_fan_start'][fan];end=d['original_fan_end'][fan];sel=(start<28)&(end>18)&np.isin(T,list(changed)).any(1);j=np.flatnonzero(sel);J=J[j];a0=np.maximum(start[j],18.);b0=np.minimum(end[j],28.);u=(a0-18.)/10.;v=(b0-18.)/10.
  def state(deck,t):return deck[0][J]*(1-t[:,None,None])+deck[1][J]*t[:,None,None]
  B=bernstein((state(old,u),state(old,v)),(state(new,u),state(new,v)))
  ok=positive(B);margins=[float(x) for x in B[ok].min(1)];held=j[~ok];R=B[~ok];index=held.copy();depth=0
  # Strictly conservative sign certificate via subdivision; any
  # unresolved numerical/degenerate face remains held.
  while len(R) and depth<8:
   L0,R0=divide(R);tmp=np.r_[L0,R0];ii=np.r_[index,index];good=positive(tmp);margins.extend(map(float,tmp[good].min(1)));R=tmp[~good];index=ii[~good];depth+=1
  bad=sorted(set(map(int,index)));rows.append({'fan':fan,'actualActiveMaterialTriangleCount':len(j),'actualDirectPositiveBernsteinCount':int(ok.sum()),'actualSubdivisionDepth':depth,'actualCertifiedPositiveContinuousTriangles':len(j)-len(bad),'actualHeldOriginalFaceIDs':[int(d['original_fan_face_ids'][fan,n]) for n in bad],'actualHeldOriginalTriangleIDs':[T[n].tolist() for n in bad],'actualPositiveBernsteinLowerBoundM4':min(margins) if margins else None})
 out={'kind':'Actual Copper root01 f18–28 linear original source keys; numerical quartic area-vector orientation certification across active triangle time intervals. No continuous terrain or strict collision success claimed.','pins':PINS,'actualRows':rows,'actualStrictHalfdateCollisionQualified':True,'actualOtherRootAndChronologyHeld':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(r['fan'],r['actualActiveMaterialTriangleCount'],len(r['actualHeldOriginalFaceIDs'])) for r in rows])
if __name__=='__main__':main()
