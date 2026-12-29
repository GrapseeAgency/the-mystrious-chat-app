"""Distinct original/corrected same-date union broad phase after broad two-frame envelope timeout. All source IDs and exact original SAT at 21 actual native key halfdates. Compiled exact sweep only candidate selection, no native Blender."""
import argparse,ctypes as C,json,hashlib
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a','6601ecb98678ed68fb342a19941cde5bfc69ffda75991af6875c9a8c9f3bf091','aea3689ef882d75b29be68f48205878b1b04c3cc0f77d6dc879f34f21b93cd5d','68c16f48ace935d3a9b4f26f7c9e819493124687148022e23e307acf03b30f26','3d4e43a6e54446cbcac40a34d326c83e6104f53de41c1185b5e3566db6f3d96d','66ea9329c0a9b76d98aaa414f0d68dfce7c98bf0e0cd1b847683c3512577cb8d','3b60404765f7d6a23da091148071c4459007beed0d0c1478f1a7a5ccc24ee343')

def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','taper','corner','f18','f28','cpp','binary','prior_hold','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and H(a.prior_hold)==hashlib.sha256((D/'COPPER-ACTUAL-ROOT01-F18-F28-COMBINED-HALFDATE-CHRONOLOGY-V1-HOLD-DEC29.json').read_bytes()).hexdigest() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01,a.taper,a.corner,a.f18,a.f28,a.cpp,a.binary))==PINS,'exact actual source inputs and distinct compiled conservative broad phase')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original strict SAT');exact=onlyfn(sat,'exact_sat')
 lib=C.CDLL(str(a.binary.resolve()));fun=lib.copper_temporal;fun.argtypes=[C.POINTER(C.c_double),C.POINTER(C.c_int64),C.POINTER(C.c_uint8),C.c_int64,C.c_int64,C.POINTER(C.c_int64)];fun.restype=C.POINTER(C.c_int64);free=lib.copper_free;free.argtypes=[C.POINTER(C.c_int64)];free.restype=None
 def pairs(box,T,ch):
  box=np.ascontiguousarray(box,dtype='<f8');T=np.ascontiguousarray(T,dtype='<i8');ch=np.ascontiguousarray(ch,dtype='u1');n=C.c_int64();ptr=fun(box.ctypes.data_as(C.POINTER(C.c_double)),T.ctypes.data_as(C.POINTER(C.c_int64)),ch.ctypes.data_as(C.POINTER(C.c_uint8)),len(T),len(box),C.byref(n));need(n.value>=0,'compiled broad dynamic allocation failure')
  try:return np.ctypeslib.as_array(ptr,shape=(n.value*3,)).copy().reshape(-1,3) if n.value else np.empty((0,3),int)
  finally:free(ptr)
 def brute(box,T,ch):
  lo=box[:,:3];hi=box[:,3:];i,j=np.nonzero(((lo[:,None]<=hi[None]+1e-9)&(hi[:,None]>=lo[None]-1e-9)).all(2));k=(i<j)&(ch[i]|ch[j]);i=i[k];j=j[k];k=~(T[i,:,None]==T[j,None,:]).any((1,2));return set(map(tuple,np.column_stack((i[k],j[k])).tolist()))
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);old=[];new=[];changed=set()
 for f in (18,28):
  P=d[f'original_raw_f{f}'];Y=P.copy()
  for path in (a.roots45,a.root0):
   r=next(z for z in json.loads(path.read_text())['actualRows'] if z['actualFrame']==f);need(not r['held'],'qualified actual original endpoint')
   for z in r['actualRootRecords']:
    I=np.asarray(z['actualRootOriginalIDs']);W=np.asarray(z['actualCorrectedWorldXYZ'],dtype='<f4');Y[ix[I]]=W;changed.update(I[np.any(P[ix[I]]!=W,axis=2)].tolist())
  r=next(x for x in json.loads(a.root01.read_text())['actualRows'] if x['actualFrame']==f);I=np.asarray(r['actualOriginalRoot01VertexIDs']);W=np.asarray(r['actualCorrectedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualCorrectedRoot01XYZSHA256'],'literal original prior physical root01 source');Y[ix[I]]=W
  if f==18:
   r=next(x for x in json.loads(a.taper.read_text())['actualRows'] if x['actualFrame']==18);I=np.concatenate([z['actualOriginalRingIDs'] for z in r['actualMaterialRingRecords']]);W=np.asarray(r['actualChangedRoot01XYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedRoot01XYZSHA256'],'actual taper');Y[ix[I]]=W
   for path in (a.corner,a.f18):
    r=json.loads(path.read_text());I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'actual root01 bridge corner stages');Y[ix[I]]=W
  else:
   r=json.loads(a.f28.read_text());I=np.asarray(r['actualChangedOriginalSourceIDs']);W=np.asarray(r['actualChangedWorldXYZ'],dtype='<f4');need(F(W,'<f4')==r['actualChangedXYZSHA256'],'actual f28 qualified source');Y[ix[I]]=W
  need(not r['held'] and np.array_equal(P[ix[d['original_aperture_vertex_ids']]],Y[ix[d['original_aperture_vertex_ids']]]),'qualified endpoint and original physical stem aperture exact');old.append(P);new.append(Y)
 changed=set(np.r_[np.arange(6768,7584),np.arange(212780,212824)].tolist())
 def pose(deck,t):return ((1-t)*deck[0]+t*deck[1]).astype('<f4')
 rows=[];witness=0
 for fan in (0,1):
  T,labels=triangles(poly,fan);J=ix[T];need((J>=0).all(),'literal source original local triangle IDs');ch=np.isin(T,list(changed)).any(1)
  dates=np.arange(18.,28.5,.5);Ps=np.asarray([pose(old,(f-18.)/10.)[J] for f in dates],dtype='<f4');Ys=np.asarray([pose(new,(f-18.)/10.)[J] for f in dates],dtype='<f4')
  pmin,pmax=Ps.min(2).astype(float),Ps.max(2).astype(float);ymin,ymax=Ys.min(2).astype(float),Ys.max(2).astype(float);boxes=np.concatenate((ymin,ymax),axis=2)
  U=pairs(boxes,T,ch);order=np.argsort(U[:,0],kind='stable');U=U[order];split=np.searchsorted(U[:,0],np.arange(len(dates)+1))
  # Independent full literal original triangle subset and actual
  # per-date candidates via direct vectorized AABB oracle.
  sub=np.unique(np.r_[np.flatnonzero(ch)[::max(1,int(ch.sum()/48))],np.flatnonzero(~ch)[::max(1,int((~ch).sum()/48))],U[::max(1,len(U)//64),1:].ravel()]);oracle=pairs(boxes[:,sub],T[sub],ch[sub])
  for z,f in enumerate(dates):
   ex=brute(boxes[z,sub],T[sub],ch[sub]);actual=oracle[oracle[:,0]==z,1:];need(ex==set(map(tuple,actual.tolist())),'compiled temporal AABB exact literal subset oracle');witness+=len(ex)
   i,j=U[split[z]:split[z+1],1:].T;P=Ps[z].astype(float);Y=Ys[z].astype(float);p0,p1=pmin[z],pmax[z];y0,y1=ymin[z],ymax[z]
   def test(V,lo,hi):
    k=((lo[i]<=hi[j]+1e-9)&(hi[i]>=lo[j]-1e-9)).all(1);l=i[k];m=j[k];h=exact(V[l],V[m]);return int(len(l)),{tuple(x) for x in np.column_stack((l[h],m[h])).tolist()}
   cnt1,b1=test(Y,y0,y1);actual=sorted(b1)
   N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);M=np.cross(Y[:,1]-Y[:,0],Y[:,2]-Y[:,0]);n0=np.linalg.norm(N,axis=1);n1=np.linalg.norm(M,axis=1);k0=(n0>1e-14)&ch;dot0=(N[k0]*M[k0]).sum(1)/np.maximum(n0[k0]*n1[k0],1e-30);orient=[list(labels[i]) for i in np.flatnonzero(k0)[dot0<=0]]
   rows.append({'actualDirectOriginalOrientationMinimumDot':float(dot0.min()),'actualDirectOriginalOrientationHolds':orient,'fan':fan,'frame':float(f),'actualUnionBroadCandidatePairs':len(i),'actualCorrectedStrictCandidatePairs':cnt1,'actualCorrectedStrictContactCount':len(b1),'actualAbsoluteCorrectedContactLabels':[[list(labels[i]),list(labels[j])] for i,j in actual],'held':bool(actual or orient)})
  print('FAN',fan,len(rows),sum(x['held'] for x in rows),flush=True)
 q={'kind':'Actual Copper root01 on qualified root00/04/05 physical compound; source halfdate strict collision checks, corrected-only absolute collision source single temporal sparse compiled exact AABB envelope and original exact SAT. Full continuous swept contacts and other roots remain held. No native.','pins':PINS,'actualRows':rows,'actualCompiledSubsetBruteOraclePairs':witness,'actualPriorQualifiedRoot00_04_05Unchanged':True,'actualRoot01BothEndpointPhysicalQualified':True,'actualPriorOriginalCorrectedUnionTimeoutPreserved':True,'actualFullContinuousSweptCollisionPending':True,'actualOtherRootAndChronologyHoldsUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),sum(x['held'] for x in rows),flush=True)
if __name__=='__main__':main()
