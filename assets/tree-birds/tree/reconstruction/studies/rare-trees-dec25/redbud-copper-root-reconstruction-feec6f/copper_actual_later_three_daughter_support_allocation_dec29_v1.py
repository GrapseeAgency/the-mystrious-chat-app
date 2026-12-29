"""Exact local mature Copper daughter support allocation from three
individually qualified capped-overlap receipts. NO new aperture, no
native, no rounding/continuous/whole-tree safety or art acceptance.
Untouched original source wood and actor clocks are retained. All held
interior00 corrections remain excluded, not silently dropped."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
PINS={
 'arm/00/02/03/01':('COPPER-ACTUAL-LATER-DAUGHTER01-MEASURED-PROXIMAL-SUPPORT-V1-DEC29.json','6e37e3d620a9d8603691cc272ca781fb901b4c840f3ff6cf15c063a853b0bc57'),
 'arm/00/02/03/02':('COPPER-ACTUAL-LATER-DAUGHTER02-MEASURED-PROXIMAL-SUPPORT-V1-DEC29.json','6f74f9fc2290b1571d80fe2932ef8c93f609009f8cf5ffcf7276f404774bdeaa'),
 'interior-b2/0155/01':('COPPER-ACTUAL-LATER-INTERIOR-DAUGHTER01-MEASURED-PROXIMAL-SUPPORT-V1-DEC29.json','56a5732de0a9d06916a91b68dc98eebb1db58757951ce41304b9edcce14cd765')}
HELD=('COPPER-ACTUAL-LATER-INTERIOR-DAUGHTER00-MEASURED-PROXIMAL-SUPPORT-V1-DEC29.json','cc9d60c1693be06ac27cef6b0a47f090aa144354704371c5d55f16313b567f8e')
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and H(a.receipt)=='3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4' and H(a.bundle)=='02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','actual original atlas')
 D=Path(__file__).resolve().parent;q=json.loads(a.receipt.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'unchanged exact original atlas arrays')
 rr={}
 for k,(name,h) in PINS.items():
  need(H(D/name)==h,'exact measured support receipt');r=json.loads((D/name).read_text());need(not r['held'] and r['actualFoliageAndGlobalSourceClearancePending'],'scope exact qualified capped overlap and unqualified whole')
  rr[k]={x['actualFrame']:x for x in r['actualRows']}
 name,h=HELD;need(H(D/name)==h and json.loads((D/name).read_text())['held'],'actual explicit held interior00')
 rows=[]
 for f in (193,282,506):
  P=d[f'raw_{f}'];ids=d['original_ids'];fi=d[f'face_ids_{f}'];o=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(o[:-1],o[1:])];lookup={int(v):i for i,v in enumerate(fi)}
  allids=[];outv=[];outfaces=[];drop=[];records=[]
  for k,pairs in rr.items():
   j=q['actualOriginalJunctionSchemaByAxis'][k]
   if f not in pairs:
    need(j['actualOriginalAxisBirth']>f,'missing support not born only');continue
   r=pairs[f];I=r['actualOriginalDaughterRingIDs'];cap=r['actualOriginalBaseCapFaceID'];need(j['actualOriginalBaseCapFaceID']==cap and cap in lookup and faces[lookup[cap]]==list(I[::-1]),'exact existing face retired, original ring retained')
   old=P[np.searchsorted(ids,I)].astype(float);need(np.array_equal(old,r['actualOriginalRingXYZ']),'actual original cap ring exact')
   need(len(r['actualChecks'])==2 and all(x['actualParentSupportIntersection']['closedSingleMeasuredInterface'] and not x['actualExternalLocalStrictPairs'] for x in r['actualChecks']),'all prior measured local source tests clear')
   base=np.asarray(r['actualNewEmbeddedRootXYZ'],float);V=np.r_[base,old];Fnew=r['actualNewLocalFaces'];need(len(base)==6 and len(Fnew)==7,'actual six rooted support vertices plus cap/side faces')
   tokens=[f'{k}:measured-root-{i}' for i in range(6)];tokens2=tokens+I;outv.extend(base.tolist());allids.extend(tokens);outfaces.extend([[tokens2[i] for i in face] for face in Fnew]);drop.append(cap)
   e=np.linalg.norm(base-base.astype('<f4').astype(float),axis=1);records.append({'actualDaughter':k,'originalBirth':j['actualOriginalAxisBirth'],'originalBaseCapRetiredFaceID':cap,'originalRingIDs':I,'supportVertexTokens':tokens,'actualRootFloat32MaxRoundoffM':float(e.max()),'actualNewRootAndRingGeometrySHA256':F(V,'<f8'),'actualLocalBothFansQualifiedPriorSource':True,'actualUnchangedOriginalAttachedActorRecords':r['actualUnchangedAttachedActorRecords']})
  need(len(set(allids))==len(allids) and len(set(drop))==len(drop),'distinct support tokens and retired original cap IDs')
  kept=[x for i,x in enumerate(faces) if int(fi[i]) not in drop]
  keptIDs=fi[np.asarray([int(v) not in drop for v in fi])];need(len(kept)+len(drop)==len(faces),'exact only cap faces omitted')
  nd=np.asarray(outv,dtype='<f8');rows.append({'actualFrame':f,'actualOriginalAtlasXYZSHA256':F(P,P.dtype.str),'actualOriginalActiveFaceIDsSHA256':F(fi,fi.dtype.str),'actualKeptOriginalFaceIDsSHA256':F(keptIDs,keptIDs.dtype.str),'actualKeptOriginalFaces':len(kept),'actualRemovedOriginalCapFaceIDs':drop,'actualNewSupportSourceVertexTokens':allids,'actualNewRootWorldXYZDouble':outv,'actualNewRootWorldXYZSHA256':F(nd,'<f8'),'actualNewSupportMaterialIndexedFaces':outfaces,'actualSupportRecords':records,'originalAllOtherGeometryAndClocksUnchanged':True})
 out={'kind':'Three actual mature Copper later distal support staged allocation, original cap IDs replaced only, explicit paired source geometry. Not welded or new native material/clearance.','actualRows':rows,'exactReceipts':PINS,'actualHeldExcludedInterior00':HELD,'actualOriginalBundleSHA256':H(a.bundle),'actualPairwiseSourceExternalContactsQualifiedBySequentialPriorReceipts':True,'actualDoubleSourceOnly':True,'actualNativeFloat32ClearancePending':True,'actualFullLaterLeafContactAndContinuousAgePending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],len(r['actualNewRootWorldXYZDouble']),len(r['actualNewSupportMaterialIndexedFaces']),len(r['actualRemovedOriginalCapFaceIDs'])) for r in rows])
if __name__=='__main__':main()
