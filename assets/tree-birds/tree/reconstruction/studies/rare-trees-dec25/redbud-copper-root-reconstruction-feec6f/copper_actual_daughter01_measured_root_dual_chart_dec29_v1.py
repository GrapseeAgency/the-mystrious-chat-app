"""Actual Copper daughter01 buried root physical dual material chart, exact existing source seats and root. Only genuine existing parent facets, both fans."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris,intersect,bary,weld_graph
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','6e37e3d620a9d8603691cc272ca781fb901b4c840f3ff6cf15c063a853b0bc57','0f900875e505a874a201fd54be6c7d6c8a1e75d4efcae25e6b944db599a1eb7d')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','support','compound','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.support,a.compound))==PINS,'exact actual source and actual compound')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());support=json.loads(a.support.read_text());compound=json.loads(a.compound.read_text());r=next(z for z in y['originalBranchesAndMaterialApertureRows'] if z['owner']==q['target']);base=r['originalFirstShaftIDs'][0];host=set(range(base+6,base+42));rows=[]
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual source arrays unchanged')
 for rr in support['actualRows']:
  f=rr['actualFrame'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])]
  old=rr['actualOriginalDaughterRingIDs'];V=np.r_[rr['actualNewEmbeddedRootXYZ'],rr['actualOriginalRingXYZ']];need(np.array_equal(V[6:],P[np.searchsorted(ids,old)]),'actual old daughter shaft unchanged');newf=rr['actualNewLocalFaces']
  for s in rr['actualChecks']:
   fan=s['fan'];need(not s['actualExternalLocalStrictPairs'] and s['actualParentSupportIntersection']['closedSingleMeasuredInterface'],'previous actual source support')
   A,AL=tris(P,ids,faces,fi,host,fan);T=[];BL=[]
   for i,v in enumerate(newf):
    v=v[fan:]+v[:fan]
    for j in range(1,len(v)-1):
     t=[v[0],v[j],v[j+1]];T.append(t);BL.append(['new buried root extension',i,j-1,[-1-k if k<6 else old[k-6] for k in t]])
   B=V[T];ii,jj=np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-10)&(A.max(1)[:,None]>=B.min(1)[None]-1e-10)).all(2));segments=[];segs=[]
   for i,j in zip(ii,jj):
    z=intersect(A[i],B[j])
    if z is None:continue
    segs.append(z);ends=[]
    for pt in z:
     ab=bary(pt,A[i]);bb=bary(pt,B[j]);need(ab is not None and bb is not None and np.linalg.norm(ab@A[i]-pt)<1e-8 and np.linalg.norm(bb@B[j]-pt)<1e-8,'actual chart point exact')
     ends.append({'actualXYZ':pt.tolist(),'actualParentMaterialBarycentric':ab.tolist(),'actualChildMaterialBarycentric':bb.tolist()})
    segments.append({'actualParentFacet':AL[i],'actualChildFacet':BL[j],'actualEndpoints':ends})
   graph=weld_graph(segs);oldgraph=s['actualParentSupportIntersection'];a0=np.asarray(graph['actualInterfaceVertices']);b0=np.asarray(oldgraph['actualInterfaceVertices']);need(graph['closedSingleMeasuredInterface'] and len(a0)==len(b0) and all(np.min(np.linalg.norm(b0-z,axis=1))<1e-8 for z in a0),'actual prior physical interface lies entirely on retained original shaft')
   first=next(x for x in compound['actualRows'] if x['frame']==f and x['fan']==fan);need(not first['held'],'previous daughter00 compound remains qualified')
   rows.append({'actualFrame':f,'fan':fan,'held':False,'actualMeasuredMaterialGraph':graph,'actualMeasuredMaterialSegments':segments,'actualOriginalFirstRingIDs':old,'actualOriginalFirstRingXYZ':rr['actualOriginalRingXYZ'],'actualNewBuriedCapXYZ':rr['actualNewEmbeddedRootXYZ'],'actualProposedNewFaces':newf,'actualOriginalActorRecords':rr['actualUnchangedAttachedActorRecords']})
 result={'kind':'Actual Copper daughter01 previously qualified proximal support material charts on retained original shaft; local exterior pending','pins':PINS,'actualRows':rows,'priorOtherHoldsUnchanged':True};a.out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['actualFrame'],x['fan'],len(x['actualMeasuredMaterialSegments'])) for x in rows])
if __name__=='__main__':main()
