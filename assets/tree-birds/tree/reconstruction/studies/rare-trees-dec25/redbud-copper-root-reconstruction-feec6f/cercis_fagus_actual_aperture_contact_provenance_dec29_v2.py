"""V2 source-ID serialization (integer cast only); classify current explicit local aperture strict holds by original source
face identities, preserving exact predicate and geometry. Not exemption:
if original wood or a clipped derivative intersects, it remains held.
"""
import argparse,json
from pathlib import Path
from collections import Counter
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','faa8ceadec15a8696931dfdad574899b7b1bb8ddf95d4fa62d94cf7de78edfa5'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','2264455d4e1fd32d69581688ff73365b36ae51de3267069ca7690bf8bd1e6bff')}
def original(P,ids,fi,offsets,flat,label,fan):
 _,b,j=label;ix=np.flatnonzero(fi==b);need(len(ix)==1,'actual original face unique');i=ix[0];f=list(flat[offsets[i]:offsets[i+1]]);f=f[fan:]+f[:fan];v=[int(f[0]),int(f[j+1]),int(f[j+2])];a=np.searchsorted(ids,v);need(np.array_equal(ids[a],v),'exact source triangle original IDs');return v,P[a]
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('triangulated',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.triangulated))==PINS[a.species],'exact source and newly held aperture')
 q=json.loads(a.receipt.read_text());r=json.loads(a.triangulated.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact all original source arrays');ids=d['original_ids']
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 out=[]
 for z in r['actualRows']:
  if not z.get('actualStrictNonincidentPairs'):continue
  f=z['frame'];fan=z['fan'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];V=np.asarray(z['actualWorldXYZDouble'],float);T=np.asarray(z['actualConstrainedSourceTriangles']);tokens=z['actualOriginalLocalVertexTokens'];rows=[]
  for i,j,l,m in z['actualStrictNonincidentPairs']:
   ai,A=original(P,ids,fi,off,flat,l,fan);bi,B=original(P,ids,fi,off,flat,m,fan)
   X=V[T[i]];Y=V[T[j]];now=bool(exact(X[None],Y[None])[0]);need(now,'same explicit strict current witness')
   old=bool(exact(A[None],B[None])[0]);shared=set(ai)&set(bi)
   xset={tokens[k] for k in T[i]};yset={tokens[k] for k in T[j]};sameX=xset=={f'v:{k}' for k in ai};sameY=yset=={f'v:{k}' for k in bi}
   kind=('original exact unchanged source nonincident strict' if old and not shared and sameX and sameY else 'original source strict pair contains clipped triangle' if old and not shared else 'original incident source pair now nonincident after exact partition' if shared else 'new strict source witness')
   rows.append({'actualCurrentTriangleIDs':[i,j],'actualOriginalSourceLabels':[l,m],'actualOriginalSourceVertexIDs':[ai,bi],'actualSharedOriginalIDs':sorted(shared),'actualOriginalStrictPredicate':old,'actualCurrentStrictPredicate':now,'actualCurrentTrianglesOriginalUnchangedTokens':[sameX,sameY],'actualContactClass':kind})
  out.append({'actualFrame':f,'fan':fan,'daughter':z['daughter'],'actualRows':rows,'actualClassificationCounts':dict(Counter(x['actualContactClass'] for x in rows)),'actualStrictHeld':True})
 result={'kind':'Exact current local aperture strict witness provenance against original source triangles. No exemption, tolerance change, native or contact-promotion.','species':a.species,'actualPins':PINS[a.species],'actualRows':out,'allStrictHoldsRetained':True}
 a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['fan'],x['daughter'],x['actualClassificationCounts']) for x in out])
if __name__=='__main__':main()
