"""Continuous whole cap terrain bound for actual root00/04/05 f18/f28 source keys. Any point of original cap polygon/triangulation lies inside convex endpoint sweep; every overlapping original terrain face lies above its minimum original stored vertex. Conservative bound applies to every source time and whole cap, both diagonal choices; not collision proof or native."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
PINS=('2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4','e58e441c500774108a58c5b54a2e4bf8401228641a5f0c504a9f4e4d7e173e4e','1050d236f77d320b64bc0a0dd14c6bc737d11e3979ff746dff31c37b6834799d','83ff3554ccfe1c412cd17aa6fd21d9897a35f738af226b53afaeec9840c7739c')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roots45','root0','strict_halfdate','out'):p.add_argument(k,type=Path)
 a=p.parse_args();D=Path(__file__).resolve().parent;need(not a.out.exists() and tuple(H(x) for x in (a.source,a.roots45,a.root0,a.strict_halfdate))==PINS,'actual exact source and qualified halfdate inputs')
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact original terrain source')
 tree=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='exact_terrain_grid'],type_ignores=[]),str(G),'exec'),ns);V,faces,_=ns['exact_terrain_grid']();V=V.astype(float)
 # conservative original polygon bbox, independent of diagonal
 tri=[];labels=[]
 for j,q in enumerate(faces):
  vv=V[np.asarray(q,int)];tri.append([vv.min(0),vv.max(0)]);labels.append(j)
 B=np.asarray(tri);lo=B[:,0,:2];hi=B[:,1,:2]
 root={}
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_source_ids'];ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids))
 for path in (a.root0,a.roots45):
  q=json.loads(path.read_text())
  for r in q['actualRows']:
   f=r['actualFrame'];need(not r['held'],'qualified endpoint root')
   for x in r['actualRootRecords']:
    I=np.asarray(x['actualRootOriginalIDs'])[-1];P=np.asarray(x['actualCorrectedWorldXYZ'],dtype='<f4')[-1].astype(float);need(np.array_equal(P[:,:2],d[f'original_raw_f{f}'][ix[I],:2]),'exact original moving root cap XY');root.setdefault(x['actualRoot'],{})[f]=(I,P)
 rows=[]
 for k,z in root.items():
  I,P=z[18];J,Q=z[28];need(np.array_equal(I,J),'exact original cap vertex identity')
  # Same linear key source. Bound separately over complete source
  # 10-frame trajectory and 10 one-frame subintervals, no sampling gap.
  res=[]
  for a0,b0 in [(18.,28.)]+[(float(f),float(f+1)) for f in range(18,28)]:
   s=(a0-18.)/10.;t=(b0-18.)/10.;W=np.r_[(1-s)*P+s*Q,(1-t)*P+t*Q];m=W.min(0);M=W.max(0)
   # Conservative padding for float32 shape-key coordinate evaluation.
   eps=float(4*np.finfo(np.float32).eps*max(1.,float(np.abs(W).max())))
   hit=np.flatnonzero(((lo<=M[:2]+eps)&(hi>=m[:2]-eps)).all(1));need(len(hit)>0,'actual terrain footprint covered')
   floor=float(B[hit,0,2].min());upper=float(M[2]+eps);clear=floor-upper
   res.append({'actualSourceInterval':[a0,b0],'actualOriginalTerrainFaceCandidates':hit.tolist(),'actualWholeCapUpperZM':upper,'actualTerrainLowerZM':floor,'actualConservativeMinimumBurialM':clear,'actualFloat32CoordinatePaddingM':eps,'held':clear<=0})
  rows.append({'root':k,'actualOriginalCapIDs':I.tolist(),'actualWholeCapBothDiagonalsCovered':True,'actualIntervals':res,'held':any(x['held'] for x in res)})
 out={'kind':'Actual Copper root whole-cap continuous exact original grade envelope over f18–28 linear source key interval; all cap interior points and both diagonal choices covered by convex bound. No whole-root/soil overlap or native claim.','pins':PINS,'actualRows':rows,'actualContinuousRootPeerContactPending':True,'actualOtherRootAndChronologyHoldsPreserved':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['root'],x['held'],x['actualIntervals'][0]['actualConservativeMinimumBurialM']) for x in rows])
if __name__=='__main__':main()
