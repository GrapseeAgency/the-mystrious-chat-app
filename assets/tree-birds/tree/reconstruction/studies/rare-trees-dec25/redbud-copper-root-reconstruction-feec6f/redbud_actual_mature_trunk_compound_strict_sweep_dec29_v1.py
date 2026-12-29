"""Distinct source-check continuation of exact topology-only mature
compound. Conservative sorted AABB sweep (unchanged 1nm separation
predicate, no arbitrary pair cap) and exact original strict SAT.
Both age rows are evaluated separately unless complete byte-identical
source geometry, labels, external triangles and IDs prove identical.
Preserve timeout and prior holds, no source mutation or native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','7dbd578c7cca181df0d5b57a5248469befbec4fc3a1e5f31216d1330671710e7','edfb592b873b2232a26a4f2fd7feefc5d880b0e9586ee2813fc81ad0ba1813a8')
def sweep(A,B,AI,BI,selftest=False):
 amin=A.min(1);amax=A.max(1);bmin=B.min(1);bmax=B.max(1);order=np.argsort(bmin[:,0],kind='stable');bound=bmin[order,0];left=[];right=[];broad=0
 for i in range(len(A)):
  # Every possible intersecting B has min-x<=Amax-x+1nm. Check
  # remaining five exact AABB bounds without radius heuristic.
  J=order[:np.searchsorted(bound,amax[i,0]+1e-9,side='right')]
  if selftest:J=J[J>i]
  if not len(J):continue
  m=((amin[i]<=bmax[J]+1e-9)&(amax[i]>=bmin[J]-1e-9)).all(1);J=J[m];broad+=len(J)
  if not len(J):continue
  incident=(AI[i,:,None]==BI[J,None,:]).any((1,2));J=J[~incident]
  left.extend([i]*len(J));right.extend(J.tolist())
 return np.asarray(left,dtype=int),np.asarray(right,dtype=int),broad
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','topology','timeout','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.topology,a.timeout))==PINS,'exact originally held topology and timeout audit')
 q=json.loads(a.receipt.read_text());r=json.loads(a.topology.read_text());need(all(x['held'] for x in r['actualRows']),'previous compound remains held')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged original strict predicate');exact=onlyfn(sat,'exact_sat')
 results=[];cache={}
 for z in r['actualRows']:
  f=z['frame']
  if not z.get('actualTopologyOnlyPassed'):
   results.append({'frame':f,'held':True,'reason':'earlier physical/topology hold unchanged'});continue
  fan=z['fan'];P=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];ret=set(z['actualRetiredOriginalLocalFaceIDs']);X=[];XL=[];XV=[]
  for v,j in zip(fi,range(len(fi))):
   if int(v) in ret:continue
   p0=flat[off[j]:off[j+1]].tolist();p0=p0[fan:]+p0[:fan]
   for l in range(1,len(p0)-1):
    t=[p0[0],p0[l],p0[l+1]];X.append(P[np.searchsorted(ids,t)]);XL.append([int(v),l-1]);XV.append(t)
  X=np.asarray(X,dtype='<f4');XV=np.asarray(XV,dtype='<i4');need(F(X,'<f4')==z['actualExternalOriginalTrianglesSHA256'] and F(XV,'<i4')==z['actualExternalOriginalSourceVertexIDsSHA256'],'literal original external triangles and IDs exact')
  W=np.asarray(z['actualLocalXYZFloat32'],dtype='<f4');T=np.asarray(z['actualLocalTriangles'],dtype='<i4');tok=z['actualSourceVertexTokens'];L=z['actualOriginalSourceTriangleLabels'];need(F(W,'<f4')==z['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==z['actualLocalTrianglesSHA256'],'literal complete local compound geometry exact')
  VI=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -1 for x in tok])[T]
  # All geometry and incident identity inputs hashed, plus labels/tokens
  # exact equality before reuse. No reuse just from frame or species.
  key=(F(W,'<f4'),F(T,'<i4'),F(X,'<f4'),F(XV,'<i4'),F(VI,'<i8'))
  if key in cache:
   old=cache[key];need(old['labels']==L and old['tokens']==tok and old['externalLabels']==XL,'same exact geometry and contact identity labels')
   rr={**old['result'],'frame':f,'fan':fan,'actualIdenticalInputReusedFromFrame':old['result']['frame'],'actualLiteralInputHashTuple':key};results.append(rr);continue
  A=W[T].astype(float);B=X.astype(float);i,j,broad=sweep(A,A,T,T,True);h=exact(A[i],A[j]);self0=[[int(u),int(v),L[u],L[v]] for u,v in zip(i[h],j[h])]
  ii,jj,broad2=sweep(A,B,VI,XV);hit=exact(A[ii],B[jj]);ext=[[int(u),XL[v],L[u],XV[v].tolist()] for u,v in zip(ii[hit],jj[hit])]
  rr={'frame':f,'fan':fan,'held':bool(self0 or ext),'actualTopologyPrequalified':True,'actualLiteralInputHashTuple':key,'actualLocalTriangleCount':len(A),'actualExternalOriginalTriangleCount':len(B),'actualSelfAABBBroadPairs':broad,'actualSelfStrictNonincidentPairsTested':len(i),'actualExternalAABBBroadPairs':broad2,'actualExternalStrictNonincidentPairsTested':len(ii),'actualStrictNonincidentSelfPairs':self0,'actualStrictExternalPairs':ext,'actualNewPhysicalContactResultScopedOnly':True,'actualOriginalGeometryUnchanged':True}
  cache[key]={'result':rr,'labels':L,'tokens':tok,'externalLabels':XL};results.append(rr)
 out={'kind':'Distinct exact sweep source proof of actual mature trunk compound geometry. Original strict predicate and time limit unchanged; all prior timeout and younger holds retained. Local source only, no native/whole crown optics.','actualPins':PINS,'actualRows':results,'actualUniqueExactInputPairsEvaluated':len(cache),'actualPriorTimeoutUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(x['frame'],x.get('fan'),x['held'],x.get('actualIdenticalInputReusedFromFrame'),len(x.get('actualStrictNonincidentSelfPairs',[])),len(x.get('actualStrictExternalPairs',[]))) for x in results])
if __name__=='__main__':main()
