"""Actual mature locally closed primary attachment prospective source
float32 and external local-original contacts. No native or art claim.
Keep old folded bridge explicitly retired in derivative, retain all
other original source faces/vertices and attached actor identities.
Strict original predicate on literal new and original source triangles,
both original triangulations. Any new or preexisting contact remains held.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','57da27050de6896de5ebf3b75ddd3234f280c9b37e89e8a9888ab757ece44af7')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','triangulated','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.triangulated))==PINS,'exact actual source and qualified local topology')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());qr=json.loads(a.triangulated.read_text());rec={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};target=q['target'];host=target.rsplit('/',1)[0];r=rec[target];h=rec[host];base=r['originalFirstShaftIDs'][0];b=h['originalFirstShaftIDs'][0];n=len(h['originalFirstShaftIDs']);oldtr=set(np.asarray(r['originalTransitionIDs']).ravel())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for z in qr['actualRows']:
  f=z['frame']
  if z['held']:
   rows.append({'frame':f,'held':True,'reason':'prior early physical hold unchanged'});continue
  fan=z['fan'];P=d[f'raw_{f}'];V=np.asarray(z['actualWorldXYZDouble'],float);need(F(V,'<f8')==z['actualWorldXYZSHA256'],'literal exact local derivative source')
  T=np.asarray(z['actualConstrainedSourceTriangles']);tok=z['actualOriginalLocalVertexTokens'];W=V.astype('<f4');A=W[T].astype(float);D=np.linalg.norm(W.astype(float)-V,axis=1)
  # Compare every surviving original atlas face outside the replacement
  # scope, without altering any excluded old contact witnesses.
  stations=next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==host);parent=set(range(b,b+len(stations['actualMaterialStationCenters'])*n));child=set(range(base,base+42))
  fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];X=[];XL=[];XV=[];retired=[]
  for v,ii in zip(faces,fi):
   p=set(v)
   if p&oldtr or p<=parent or p<=child:retired.append(int(ii));continue
   k=v[fan:]+v[:fan]
   for i in range(1,len(k)-1):
    t=[k[0],k[i],k[i+1]];X.append(P[np.searchsorted(ids,t)]);XL.append([int(ii),i-1]);XV.append(t)
  X=np.asarray(X,float);XV=np.asarray(XV)
  # Any shared literal original source vertex denotes an incident edge,
  # otherwise strict contact. Seam and derivative-only tokens never
  # disguise a shared original vertex.
  VI=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -1 for x in tok])[T]
  i,j=np.nonzero(((A.min(1)[:,None]<=X.max(1)[None]+1e-9)&(A.max(1)[:,None]>=X.min(1)[None]-1e-9)).all(2));sel=~(VI[i,:,None]==XV[j,None,:]).any((1,2));i=i[sel];j=j[sel];hit=exact(A[i],X[j]);ext=[[int(u),XL[v],z['actualOriginalSourceTriangleLabels'][u],XV[v].tolist()] for u,v in zip(i[hit],j[hit])]
  # Same strict nonincident contact inside float32 complete local root.
  u,v=np.nonzero(((A.min(1)[:,None]<=A.max(1)[None]+1e-9)&(A.max(1)[:,None]>=A.min(1)[None]-1e-9)).all(2));sel=u<v;u=u[sel];v=v[sel];sel=~(T[u,:,None]==T[v,None,:]).any((1,2));u=u[sel];v=v[sel];hit=exact(A[u],A[v]);self0=[[int(i),int(j)] for i,j in zip(u[hit],v[hit])]
  area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)*.5
  need(all(np.array_equal(W[i],P[np.searchsorted(ids,int(t[2:]))]) for i,t in enumerate(tok) if t.startswith('v:') and int(t[2:])>=0),'all literal original vertices byte-exact float32')
  rows.append({'frame':f,'fan':fan,'held':bool(ext or self0 or not (area>0).all()),'actualOriginalAndNewLocalFloat32XYZSHA256':F(W,'<f4'),'actualOriginalAndNewLocalFloat32XYZ':W.tolist(),'actualConstrainedTriangles':T.tolist(),'actualConstrainedTrianglesSHA256':F(T,'<i4'),'actualLocalSourceTokens':tok,'actualRetiredOriginalFaceIDs':retired,'actualOriginalExternalFaceCount':len(fi)-len(retired),'actualExternalStrictNonincidentCandidatePairs':len(i),'actualExternalStrictPairs':ext,'actualFloat32StrictSelfCandidatePairs':len(u),'actualFloat32StrictSelfPairs':self0,'actualMinimumFloat32TriangleAreaM2':float(area.min()),'actualMaxFloat32RoundoffM':float(D.max()),'actualOriginalAttachedActorsUnchanged':q['actualAgeRows'][str(f)]['actualAttachedOriginalActors']})
 result={'kind':'Actual mature Redbud primary closed local source float32 and broader original source contact guard, not full crown nor native.','actualPins':PINS,'actualRows':rows,'priorAllEarlyAndDistalAndCopperHoldsUnchanged':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['frame'],r.get('fan'),r['held'],len(r.get('actualExternalStrictPairs',[])),len(r.get('actualFloat32StrictSelfPairs',[]))) for r in rows])
if __name__=='__main__':main()
