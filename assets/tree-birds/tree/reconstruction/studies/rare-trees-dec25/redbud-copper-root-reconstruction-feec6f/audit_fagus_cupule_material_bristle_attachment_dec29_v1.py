#!/usr/bin/env python3
"""Exact existing cupule valve and bristle formulas; prove both fan edge
anchor and positive root-to-tip crossing throughout source linear shape keys.
No whole bristle wall intersection or native claim.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import original_valve,original_bristle,attachment
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 src=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/species_anatomy.py'
 need(not a.out.exists() and H(src)=='94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','exact old donor source')
 rows=[];hold=[]
 for q in range(4):
  A,B=original_valve(q);need(A.shape==B.shape==(9,8,3),'exact old valve grid')
  for idx in range(35):
   C,O,r=attachment(q,idx);C=np.asarray(C);O=np.asarray(O);j,k,t=r['row'],r['edge'],r['fraction'];length=r['originalLengthM']
   old=original_bristle(q,idx);need(abs(np.linalg.norm(C[1]-C[0])-length)<1e-15 and abs(np.linalg.norm(O[1]-O[0])-length)<1e-15,'original bristle length endpoint parity')
   # Common material edge anchor is exact under both triangulations.
   # Test at the original 5 opening keys and dense intermediate weights.
   dots=[];err=[];fault=[]
   for w in np.linspace(0,1,101):
    G=(1-w)*A+w*B;X=(1-w)*C+w*O;anchor=G[j,k]*(1-t)+G[j,k+1]*t;d=X[1]-X[0]
    expect=X[0]+r['baseInsetAlongAxisM']/length*d;err.append(float(np.linalg.norm(expect-anchor)))
    for i in (j-1,j):
     Q=np.array([G[i,k],G[i,k+1],G[i+1,k+1],G[i+1,k]])
     for fan in (0,1):
      V=np.roll(Q,-fan,axis=0)
      # The one triangle incident to actual common edge in each fan.
      for tri in (V[[0,1,2]],V[[0,2,3]]):
       e0=G[j,k];e1=G[j,k+1]
       if not(any(np.array_equal(x,e0) for x in tri) and any(np.array_equal(x,e1) for x in tri)):continue
       normal=np.cross(tri[1]-tri[0],tri[2]-tri[0]);normal/=np.linalg.norm(normal)
       if normal@np.r_[anchor[:2],0.]<0:normal=-normal
       dot=float(normal@d/np.linalg.norm(d));dots.append(dot)
       if dot<=0:fault.append([float(w),i,fan,dot])
   need(max(err)<1e-14,'exact common edge source throughout linear morph')
   row={'valve':q,'originalBristleIndex':idx,'originalMaterialEdgeRow':j,'originalMaterialEdgeColumn':k,'originalMaterialFraction':t,'maxAnchorErrorM':max(err),'minimumOutwardDotOverBothFans':min(dots),'oldClosedBaseToNewTrueAnchorM':r['originalClosedBaseToNewAnchorM'],'oldOpenBaseToNewTrueAnchorM':r['originalOpenBaseToNewAnchorM'],'originalLengthM':length,'heldRows':fault}
   rows.append(row)
   if fault:hold.append(row)
 report={'kind':'Actual old Fagus four-valve donor bristle material attachment source only; old valve/nut geometry untouched','originalDonorSourceSHA256':H(src),'originalValveCount':4,'originalValveVertices':288,'originalBristleCount':140,'originalOpeningKeys':[[1,0],[536,0],[561,.2],[581,.96],[626,1]],'actualRows':rows,'maxExactCommonEdgeAnchorErrorM':max(r['maxAnchorErrorM'] for r in rows),'oldClosedBaseOffsetMedianM':float(np.median([r['oldClosedBaseToNewTrueAnchorM'] for r in rows])),'oldOpenBaseOffsetMedianM':float(np.median([r['oldOpenBaseToNewTrueAnchorM'] for r in rows])),'heldBristles':len(hold),'wholeTubeWallAndPeersPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_CUPULE_ACTUAL_BRISTLES',H(a.out),len(rows),len(hold))
if __name__=='__main__':main()
