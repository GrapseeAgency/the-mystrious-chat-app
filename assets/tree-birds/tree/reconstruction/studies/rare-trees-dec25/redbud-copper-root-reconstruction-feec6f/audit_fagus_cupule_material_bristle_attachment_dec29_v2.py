#!/usr/bin/env python3
"""Exact analytical original material edge attachment qualification.
Both actual adjacent valve fans, all shape fractions; no rerun of the
capped sampled V1. Polynomial normal dot tests, not reduced thresholds.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import original_valve,original_bristle,attachment
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def cubic_dot(A,B,d0,d1):
 e=A[1]-A[0];g=A[2]-A[0];E=B[1]-B[0]-e;G=B[2]-B[0]-g
 n0=np.cross(e,g);n1=np.cross(E,g)+np.cross(e,G);n2=np.cross(E,G);D=d1-d0
 return np.array((n0@d0,n0@D+n1@d0,n1@D+n2@d0,n2@D),float)
def min_poly(c):
 derivative=np.array((3*c[3],2*c[2],c[1]),float);rr=np.roots(np.trim_zeros(derivative,'f')) if np.any(derivative) else []
 t=[0.,1.]+[float(r.real) for r in rr if abs(r.imag)<=1e-10 and 0<r.real<1]
 return min(float(np.polynomial.polynomial.polyval(w,c)) for w in t)
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 src=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/species_anatomy.py'
 need(not a.out.exists() and H(src)=='94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','exact old donor source')
 prior=HERE/'FAGUS-CUPULE-MATERIAL-BRISTLE-ATTACHMENT-V1-TIMEOUT-DEC29.json';need(json.loads(prior.read_text())['exit']==124,'prior sample timeout preserved')
 rows=[];held=[]
 for q in range(4):
  A,B=original_valve(q);need(A.shape==B.shape==(9,8,3),'exact original valve grid')
  for idx in range(35):
   C,O,r=attachment(q,idx);C=np.array(C);O=np.array(O);j,k,t=r['row'],r['edge'],r['fraction'];length=r['originalLengthM'];w=r['baseInsetAlongAxisM']/length
   d0=C[1]-C[0];d1=O[1]-O[0];anchor0=A[j,k]*(1-t)+A[j,k+1]*t;anchor1=B[j,k]*(1-t)+B[j,k+1]*t
   err=max(np.linalg.norm(C[0]+w*d0-anchor0),np.linalg.norm(O[0]+w*d1-anchor1))
   need(err<1e-14 and abs(np.linalg.norm(d0)-length)<1e-15 and abs(np.linalg.norm(d1)-length)<1e-15,'exact common-edge affine anchor and original endpoint lengths')
   checks=[];fault=[]
   edge={(j,k),(j,k+1)}
   for i in (j-1,j):
    Q=[(i,k),(i,k+1),(i+1,k+1),(i+1,k)]
    for fan in (0,1):
     V=Q[fan:]+Q[:fan]
     for T in ((V[0],V[1],V[2]),(V[0],V[2],V[3])):
      if not edge.issubset(T):continue
      X=np.array([A[v] for v in T]);Y=np.array([B[v] for v in T])
      # Check outward orientation remains fixed AND axis extends outward;
      # both exact cubic expressions across full linear shape interval.
      radial0=np.r_[anchor0[:2],0.];radial1=np.r_[anchor1[:2],0.]
      rad=cubic_dot(X,Y,radial0,radial1);sgn=1. if rad[0]>0 else -1.
      min_rad=min_poly(rad*sgn);min_axis=min_poly(cubic_dot(X,Y,d0,d1)*sgn)
      z={'hostRow':i,'fan':fan,'actualTriangleStations':[list(v) for v in T],'minimumOutwardNormalRadialM3':min_rad,'minimumOutwardNormalAxisM3':min_axis}
      checks.append(z)
      if min_rad<=0 or min_axis<=0:fault.append(z)
   need(len(checks)==4,'both adjacent common edge fans')
   row={'valve':q,'originalBristleIndex':idx,'originalMaterialEdgeRow':j,'originalMaterialEdgeColumn':k,'originalMaterialFraction':t,'maxExactAffineAnchorErrorM':float(err),'oldClosedBaseToNewTrueAnchorM':r['originalClosedBaseToNewAnchorM'],'oldOpenBaseToNewTrueAnchorM':r['originalOpenBaseToNewAnchorM'],'originalLengthM':length,'actualFullMorphChecks':checks,'heldRows':fault}
   rows.append(row)
   if fault:held.append([q,idx])
 report={'kind':'Actual Fagus four-valve original donor material edge bristle attachment, analytically full linear shape interval','originalDonorSourceSHA256':H(src),'priorSampleTimeoutSHA256':H(prior),'originalValveCount':4,'originalValveVertices':288,'originalBristleCount':140,'originalOpeningKeys':[[1,0],[536,0],[561,.2],[581,.96],[626,1]],'actualRows':rows,'actualAnalyticalHostFanChecks':sum(len(r['actualFullMorphChecks']) for r in rows),'maxExactAffineAnchorErrorM':max(r['maxExactAffineAnchorErrorM'] for r in rows),'oldClosedBaseOffsetMedianM':float(np.median([r['oldClosedBaseToNewTrueAnchorM'] for r in rows])),'oldOpenBaseOffsetMedianM':float(np.median([r['oldOpenBaseToNewTrueAnchorM'] for r in rows])),'heldBristles':held,'wholeTubeWallAndPeersPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_CUPULE_BRISTLE_ANALYTIC',H(a.out),len(rows),len(held))
if __name__=='__main__':main()
