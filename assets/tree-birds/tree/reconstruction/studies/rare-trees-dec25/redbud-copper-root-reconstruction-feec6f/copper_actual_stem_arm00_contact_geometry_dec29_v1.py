"""Actual Copper stem primary arm00/02 original welded collar source across f193/282/506 atlas. Existing mature three-daughter replacement remains untouched. Identify real ancestor/own transition physical contact, no fake seam. Source-only, no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','b5fcff8385b0fdd1e9849f97eb9a787d6666b522e7fff832ce7b7a3058c269e3')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','compound','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.compound))==PINS,'exact original source and later qualified descendant compound')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());co=json.loads(a.compound.read_text());r=next(x for x in y['originalBranchesAndMaterialApertureRows'] if x['owner']=='arm/00');h={'originalFirstShaftIDs':list(range(64))}
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual source arrays')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact source SAT');exact=onlyfn(sat,'exact_sat')
 b=r['originalFirstShaftIDs'][0];n=len(r['originalFirstShaftIDs']);base=h['originalFirstShaftIDs'][0];pn=len(h['originalFirstShaftIDs']);tr=set(np.asarray(r['originalTransitionIDs']).ravel());first=set(range(b,b+n));bd=np.asarray(r['originalBoundaryIDs']);j=(bd-base)//pn;sector=(bd-base)%pn
 rows=[]
 for f in (193,282,506):
  if f==506:
   need(all(np.array_equal(d[f'{k}_282'],d[f'{k}_506']) for k in ('raw','face_ids','polygon_offsets','polygon_vertices')),'literal actual mature local source identity')
   rows.extend({**z,'frame':506,'actualExactMatureSourceReusedFrom282':True} for z in rows[-2:]);continue
  P=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:k].tolist() for l,k in zip(off[:-1],off[1:])]
  for fan in (0,1):
   T=[];L=[]
   for v,i in zip(faces,fi):
    w=v[fan:]+v[:fan]
    for k in range(1,len(w)-1):T.append([w[0],w[k],w[k+1]]);L.append([int(i),k-1])
   T=np.asarray(T);X=P[np.searchsorted(ids,T)].astype(float);loc=np.flatnonzero(np.isin(T,list(tr|first)).any(1));i,j,_=sweep(X[loc],X,T[loc],T);i=loc[i];hit=exact(X[i],X[j]);pairs=sorted({tuple(sorted((int(u),int(v)))) for u,v in zip(i[hit],j[hit])});contact=[]
   for i,j in pairs:
    def kind(t):
     s=set(t)
     if s&tr:return 'actual upstream transition'
     if s&first:return 'actual upstream first shaft'
     if s&set(bd):return 'actual parent aperture periphery'
     return 'other actual original local material'
    contact.append({'actualPairLabels':[L[i],L[j]],'actualOriginalVertexIDs':[T[i].tolist(),T[j].tolist()],'actualRoles':[kind(T[i]),kind(T[j])]})
   first0=P[np.searchsorted(ids,np.arange(b,b+n))].astype(float);next0=P[np.searchsorted(ids,np.arange(b+n,b+2*n))].astype(float);ap=P[np.searchsorted(ids,bd)].astype(float)
   c0=first0.mean(0);c1=next0.mean(0);sv=np.linalg.svd(ap-ap.mean(0),full_matrices=False)[2];span=np.ptp((ap-ap.mean(0))@sv[:2].T,axis=0)
   rows.append({'frame':f,'fan':fan,'actualStrictContactPairs':contact,'actualStrictCandidatePairs':len(hit),'actualParentApertureSpanM':span.tolist(),'actualFirstShaftRadiusM':float(np.linalg.norm(first0-c0,axis=1).mean()),'actualFirstShaftToSecondCenterDistanceM':float(np.linalg.norm(c1-c0)),'actualSourceParentRingSpan':[int(j.min()) if isinstance(j,np.ndarray) else int(((bd-base)//pn).min()),int(((bd-base)//pn).max())],'actualSourceParentSectorIDs':sorted(set(sector.tolist())),'held':bool(contact)})
 out={'kind':'Actual Copper original upstream collar contact/shape source. Descendant qualified mature compound and all source unchanged. Root anatomical replacement only with a later true measured geometry; no native.','pins':PINS,'actualRows':rows,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['frame'],x['fan'],len(x['actualStrictContactPairs'])) for x in rows])
if __name__=='__main__':main()
