"""Conservative continuous real-linear source physical separation of changed Copper juvenile root triangles. Exact original halfdate strict receipts retained; every corrected interval candidate bounded by endpoint AABB and same original SAT fixed-axis family. Numerical unresolved pairs held; no native or floating implementation claim."""
import argparse,ctypes as C,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','990613916a68a518c1c00f346b9a198c5f6d1764b76847ae44ed78877e28e68a','6601ecb98678ed68fb342a19941cde5bfc69ffda75991af6875c9a8c9f3bf091','aea3689ef882d75b29be68f48205878b1b04c3cc0f77d6dc879f34f21b93cd5d','68c16f48ace935d3a9b4f26f7c9e819493124687148022e23e307acf03b30f26','3d4e43a6e54446cbcac40a34d326c83e6104f53de41c1185b5e3566db6f3d96d','b34b3042b8a97a0900b579860712cb0ce80ea5b7bceab6da1195b779da0f29b4','27f488e816a8ed856edd75bcc8c176397e1227d194157abd35c70495c4f1390d','47b83afec8c20bdbd8b390dbe828465383e1d226d836a984dfdb48a454399723','2759821719817e61caa96adbfcccd6ecbf421c8103fd5c6151a92c036d33b590','dbc32c1563ec38f58cfd90803de648e82f52addaedee26d815753c85eca14002')

def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','root01','taper','corner','f18','f28','strict_halfdate','broad_cpp','broad_binary','cert_cpp','cert_binary','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.root01,a.taper,a.corner,a.f18,a.f28,a.strict_halfdate,a.broad_cpp,a.broad_binary,a.cert_cpp,a.cert_binary))==PINS,'exact original source trajectory and compiled conservative interval certificates')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original SAT predicate');exact=onlyfn(sat,'exact_sat')
 lib=C.CDLL(str(a.broad_binary.resolve()));fun=lib.copper_continuous_prune;fun.argtypes=[C.POINTER(C.c_double),C.POINTER(C.c_int64),C.POINTER(C.c_uint8),C.c_int64,C.c_int64,C.POINTER(C.c_int64),C.POINTER(C.c_int64),C.POINTER(C.c_int64),C.POINTER(C.c_double)];fun.restype=C.POINTER(C.c_int64);free=lib.copper_free;free.argtypes=[C.POINTER(C.c_int64)];free.restype=None
 c0=C.CDLL(str(a.cert_binary.resolve())).copper_interval_certificate;c0.argtypes=[C.POINTER(C.c_double),C.POINTER(C.c_double),C.POINTER(C.c_int64),C.c_int64,C.c_int64,C.POINTER(C.c_double)];c0.restype=None
 def pairs(box,T,ch):
  box=np.ascontiguousarray(box,dtype='<f8');T=np.ascontiguousarray(T,dtype='<i8');ch=np.ascontiguousarray(ch,dtype='u1');n=C.c_int64();broad=C.c_int64();pruned=C.c_int64();margin=C.c_double();ptr=fun(box.ctypes.data_as(C.POINTER(C.c_double)),T.ctypes.data_as(C.POINTER(C.c_int64)),ch.ctypes.data_as(C.POINTER(C.c_uint8)),len(T),len(box),C.byref(n),C.byref(broad),C.byref(pruned),C.byref(margin));need(n.value>=0,'compiled broad dynamic allocation failure')
  try:return (np.ctypeslib.as_array(ptr,shape=(n.value*3,)).copy().reshape(-1,3) if n.value else np.empty((0,3),int)),broad.value,pruned.value,margin.value
  finally:free(ptr)
 def certificate(P,Q,Z):
  P=np.ascontiguousarray(P,dtype='<f8');Q=np.ascontiguousarray(Q,dtype='<f8');Z=np.ascontiguousarray(Z,dtype='<i8');R=np.zeros((len(Z),6),dtype='<f8');c0(P.ctypes.data_as(C.POINTER(C.c_double)),Q.ctypes.data_as(C.POINTER(C.c_double)),Z.ctypes.data_as(C.POINTER(C.c_int64)),len(P),len(Z),R.ctypes.data_as(C.POINTER(C.c_double)));return R
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));poly=polygons(d['original_aperture_vertex_ids'],ids);deck=[];changed=set()
 for f in (18,28):
  P=d[f'original_raw_f{f}'];Y=P.copy()
  for path in (a.roots45,a.root0):
   r=next(x for x in json.loads(path.read_text())['actualRows'] if x['actualFrame']==f);need(not r['held'],'actual qualified source endpoint')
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
  deck.append(Y.astype(float))
 changed=set(np.r_[np.arange(6768,7584),np.arange(212780,212824)].tolist())
 rows=[]
 for fan in (0,1):
  T,labels=triangles(poly,fan);J=ix[T];need((J>=0).all(),'actual literal local source polygon IDs');ch=np.isin(T,list(changed)).any(1);P=deck[0][J];Q=deck[1][J]
  lo=[];hi=[]
  for k in range(21):
   t=k*.05;X=P*(1-t)+Q*t;lo.append(X.min(1));hi.append(X.max(1))
  lo=np.asarray(lo);hi=np.asarray(hi);box=np.concatenate((lo,hi),axis=2);Z,total,pruned,margin=pairs(box,T,ch);need(total==len(Z)+pruned,'complete original interval candidate accounting');R=certificate(P,Q,Z)
  good=R[:,0]>=1;bad=Z[~good];br=R[~good];need(np.all(R[good,3]>0),'strict separating margin')
  # Independently replay original exact SAT at literal actual midpoints
  # of a deterministic sample of certified intervals, plus all unresolved
  # midpoint brackets. No native acceptance from this numerical proof.
  S=Z[good][::max(1,int(good.sum()/4096))];t=(S[:,0]+.5)*.05;A=P[S[:,1]]*(1-t[:,None,None])+Q[S[:,1]]*t[:,None,None];B=P[S[:,2]]*(1-t[:,None,None])+Q[S[:,2]]*t[:,None,None];need(not exact(A,B).any(),'original exact SAT midpoint certificate sample')
  u=(br[:,4]+br[:,5])*.5;A=P[bad[:,1]]*(1-u[:,None,None])+Q[bad[:,1]]*u[:,None,None];B=P[bad[:,2]]*(1-u[:,None,None])+Q[bad[:,2]]*u[:,None,None];hits=exact(A,B)
  rows.append({'fan':fan,'actualContinuousLinearPairIntervalCandidates':total,'actualCertifiedPhysicalSeparationIntervals':int(good.sum())+pruned,'actualRelativeCoordinateBroadCertified':pruned,'actualOriginalAxisCertified':int((R[:,0]==1).sum()),'actualRelativeCoordinateMinimumMarginM':margin,'actualOriginalPredicateMidpointSampleCount':len(S),'actualRequiredSubdivisionIntervalTests':int(R[:,1].sum()),'actualMaxDepth':int(R[:,2].max()),'actualMinCertifiedSeparationMarginBeyondOriginalEpsM':float(R[good,3].min()) if good.any() else None,'actualHeldPairs':[[list(labels[i]),list(labels[j]),[float(18+10*b[4]),float(18+10*b[5])],bool(h)] for (_,i,j),b,h in zip(bad,br,hits)],'held':bool(len(bad))})
  print('INTERVAL_FAN',fan,total,pruned,len(bad),flush=True)
 out={'kind':'Actual continuous real-linear source root00/04/05 conservative physical separation over all half-frame intervals, relative-coordinate conservative broad bounds, fixed original SAT axis family and endpoint linear projection. Any unresolved candidate retained. Float32/native wind and other roots/intervals not claimed.','pins':PINS,'actualRows':rows,'actualPriorHalfdateStrictAndOrientationPreserved':True,'actualPreviousThreeRootContinuousCertificatePreserved':True,'actualRelativeAxisConservativeBroadNotOriginalPredicateChange':True,'actualOtherRootAndChronologyHoldsPreserved':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['fan'],x['held']) for x in rows])
if __name__=='__main__':main()
