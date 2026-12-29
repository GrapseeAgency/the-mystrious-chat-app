"""Distinct original/corrected same-date union broad phase after broad two-frame envelope timeout. All source IDs and exact original SAT at 21 actual native key halfdates. Compiled exact sweep only candidate selection, no native Blender."""
import argparse,ctypes as C,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','8bff0c4aee9bad6b1662128e8942dc89d0e7c9f1ee6dbc66f38e46b5ebd53710','5ced71d430e2f95faade416e4420020afaf34b526f5655cd5cc9b2b67ff0988a','1612e9d114aa752a6e3c7f842328ee35d1cc3821563d438c383381ac2d4cfdc7','0ebf560a396a464eb216b1a2476cfe26a35dcc1dd2eea35914b0771c9fc7555f')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','halfdate','timeout_hold','cpp','binary','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.halfdate,a.timeout_hold,a.cpp,a.binary))==PINS,'exact actual source inputs and distinct compiled conservative broad phase')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original strict SAT');exact=onlyfn(sat,'exact_sat')
 lib=C.CDLL(str(a.binary.resolve()));fun=lib.copper_pairs;fun.argtypes=[C.POINTER(C.c_double),C.POINTER(C.c_int64),C.POINTER(C.c_uint8),C.c_int64,C.POINTER(C.c_int64)];fun.restype=C.POINTER(C.c_int64);free=lib.copper_free;free.argtypes=[C.POINTER(C.c_int64)];free.restype=None
 def pairs(box,T,ch):
  box=np.ascontiguousarray(box,dtype='<f8');T=np.ascontiguousarray(T,dtype='<i8');ch=np.ascontiguousarray(ch,dtype='u1');n=C.c_int64();ptr=fun(box.ctypes.data_as(C.POINTER(C.c_double)),T.ctypes.data_as(C.POINTER(C.c_int64)),ch.ctypes.data_as(C.POINTER(C.c_uint8)),len(T),C.byref(n));need(n.value>=0,'compiled broad dynamic allocation failure')
  try:return np.ctypeslib.as_array(ptr,shape=(n.value*2,)).copy().reshape(-1,2) if n.value else np.empty((0,2),int)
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
  need(np.array_equal(P[:,:2],Y[:,:2]) and np.array_equal(P[ix[d['original_aperture_vertex_ids']]],Y[ix[d['original_aperture_vertex_ids']]]),'actual source aperture and XY exact');old.append(P);new.append(Y)
 def pose(deck,t):return ((1-t)*deck[0]+t*deck[1]).astype('<f4')
 rows=[];witness=0
 for fan in (0,1):
  T,labels=triangles(poly,fan);J=ix[T];need((J>=0).all(),'literal source original local triangle IDs');ch=np.isin(T,list(changed)).any(1)
  for f in np.arange(18.,28.5,.5):
   t=(f-18.)/10.;P=pose(old,t)[J].astype(float);Y=pose(new,t)[J].astype(float);p0,p1=P.min(1),P.max(1);y0,y1=Y.min(1),Y.max(1);box=np.column_stack((np.minimum(p0,y0),np.maximum(p1,y1)));U=pairs(box,T,ch)
   need(len(U)==len(np.unique(U,axis=0)),'no duplicate broad candidate')
   # Independent literal actual subset oracle covering selected changed
   # roots, original neighbor, and sorted broad candidate endpoints.
   j0=np.unique(np.r_[np.flatnonzero(ch)[::max(1,int(ch.sum()/48))],np.flatnonzero(~ch)[::max(1,int((~ch).sum()/48))],U[::max(1,len(U)//64)].ravel()]);expected=brute(box[j0],T[j0],ch[j0]);actual=pairs(box[j0],T[j0],ch[j0]);need(expected==set(map(tuple,actual.tolist())),'compiled union AABB exact full literal subset oracle');witness+=len(expected)
   i,j=U.T
   def test(V,lo,hi):
    k=((lo[i]<=hi[j]+1e-9)&(hi[i]>=lo[j]-1e-9)).all(1);l=i[k];m=j[k];h=exact(V[l],V[m]);return int(len(l)),{tuple(x) for x in np.column_stack((l[h],m[h])).tolist()}
   n0,b0=test(P,p0,p1);n1,b1=test(Y,y0,y1);delta=sorted(b1-b0)
   rows.append({'fan':fan,'frame':float(f),'actualUnionBroadCandidatePairs':len(U),'actualOriginalStrictCandidatePairs':n0,'actualCorrectedStrictCandidatePairs':n1,'actualOriginalStrictContactCount':len(b0),'actualCorrectedStrictContactCount':len(b1),'actualNewStrictContactLabels':[[list(labels[i]),list(labels[j])] for i,j in delta],'held':bool(delta)})
  print('FAN',fan,len(rows),sum(x['held'] for x in rows),flush=True)
 q={'kind':'Actual Copper root00/04/05 same-date source halfdate strict collision checks, conservative original/corrected union AABB compiled sweep and original exact SAT. Full continuous swept contacts and other roots remain held. No native.','pins':PINS,'actualRows':rows,'actualCompiledSubsetBruteOraclePairs':witness,'actualPreviousStrictEnvelopeTimeoutUnchanged':True,'actualFullContinuousSweptCollisionPending':True,'actualOtherRootAndChronologyHoldsUnchanged':True,'nativeStarted':False};a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),sum(x['held'] for x in rows),flush=True)
if __name__=='__main__':main()
