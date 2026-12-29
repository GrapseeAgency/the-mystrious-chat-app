"""Distinct physical repair of actual original unburied petiole cap
on real fixed juvenile nodes, preserving original seat/neck/distal lamina,
source identity and growth. Actual two original wood triangulation nearest
planes determine minimal inward extension; no contact predicate relaxation.
Previous original cap-on-surface and whole/wind holds retained. Current
fixed f166 local candidate first; full changed-bound host/peer body separate."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_root_and_body_strict_dec29_v3 import closest_all
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import intersect,weld_graph,bary
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser()
 for k in ('compact','roster','seam0','seam1','out'):p.add_argument(k,type=Path)
 a=p.parse_args();pins=('078285c9c0e4447eb8fea488460712474686098d46bdc5d23038397f752b8f96','3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2','5814c9b1293d18003cad4295bc94aa3c80c0040b2fb5618d2888462d16f2e0da','27e2c4d11e93770b8d124deaa433646da3688fddf78f7a1502ee9743bd54ac00')
 need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('compact','roster','seam0','seam1'))==pins,'actual old compact source and both original held seam proofs')
 q=json.loads(a.compact.read_text());R=json.loads(a.roster.read_text());old=[{r['index']:r for r in json.loads(p.read_text())['actualRows']} for p in (a.seam0,a.seam1)];rmap={x['actualSourceRow']['newAppendGroupIndex']:x for x in R['actualAppendCandidates']}
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict source predicate');exact=onlyfn(sat,'exact_sat');rows=[];skip=[]
 for r in q['actualRows']:
  i=r['index'];original=[v[i] for v in old]
  if not any(x['held'] for x in original):continue
  rr=rmap[i]
  if rr['actualPotentialExistingActorRows'] or rr['actualPotentialEarlierNewActorGroupIndices']:skip.append({'index':i,'reason':'existing original body peer envelope; leave for distinct contact'});continue
  S=np.asarray(r['actualOriginalPhysicalSeatXYZ']);V=np.asarray(r['actualWorldRootFirstAndNeckRingXYZ']);normals=[];Q0=[]
  for z,co in zip(r['actualFans'],original):
   W=np.asarray(z['actualOriginalWoodTrianglesXYZ']);near,dist=closest_all(S,W);k=int(np.argmin(dist));u=np.asarray(co['actualOutwardSourceMaterialNormalXYZ']);Q0.append(near[k]);normals.append(u);need(z['actualOriginalWoodTriangleLabels'][k]==co['actualNearestOriginalWoodFaceFan'],'literal original two-fan root host relation')
  d=np.sum(normals,axis=0);d/=np.linalg.norm(d);need(np.min(np.array(normals)@d)>.70,'actual coherent two-fan outward material direction')
  # Real material burial 0.12 mm from the stricter actual nearest surface
  # plane; no change to old body root neck, station or source clocks.
  shift=max(float(np.max((V[:5]-Q)@u)+.00012)/(d@u) for Q,u in zip(Q0,normals))
  need(0<shift<=.0014,'bounded material petiole burial extension only')
  X=V.copy();X[:5]-=d*shift;need(np.array_equal(X[5:],V[5:]),'actual original petiole next ring exact')
  ff=[]
  for f,(z,u,Q) in enumerate(zip(r['actualFans'],normals,Q0)):
   W=np.asarray(z['actualOriginalWoodTrianglesXYZ']);T=np.asarray(z['actualOriginalRootDonorTriangles']);A=X[T-662];cap=(X[:5]-Q)@u;neck=(X[5:]-Q)@u;captri=np.all((T>=662)&(T<667),axis=1);ii,jj=np.nonzero(((A.min(1)[:,None]<=W.max(1)[None]+1e-9)&(A.max(1)[:,None]>=W.min(1)[None]-1e-9)).all(2));hit=exact(A[ii],W[jj]);capcontact=[[int(k),int(l)] for k,l in zip(ii[hit],jj[hit]) if captri[k]]
   segments=[];material=[]
   for k,l in zip(ii,jj):
    if captri[k]:continue
    e=intersect(W[l],A[k])
    if e is None:continue
    seg=[]
    for v in e:
     a0=bary(v,W[l]);b0=bary(v,A[k]);need(a0 is not None and b0 is not None and np.linalg.norm(a0@W[l]-v)<1e-8 and np.linalg.norm(b0@A[k]-v)<1e-8,'actual two-material source seam geometry point')
     seg.append({'actualXYZ':v.tolist(),'actualWoodBarycentric':a0.tolist(),'actualPetioleBarycentric':b0.tolist()})
    segments.append(e);material.append({'actualWoodTriangleLabel':z['actualOriginalWoodTriangleLabels'][l],'actualPetioleTriangleIDs':T[k].tolist(),'actualEndpoints':seg})
   G=weld_graph(segments);held=bool(cap.max()>=-1e-9 or neck.min()<=1e-9 or capcontact or not hit.any() or not G['closedSingleMeasuredInterface'])
   ff.append({'fan':f,'actualNewCapSignedRangeM':[float(cap.min()),float(cap.max())],'actualOriginalNeckSignedRangeM':[float(neck.min()),float(neck.max())],'actualCapStrictContactPairs':capcontact,'actualRootStrictHits':int(hit.sum()),'actualRootNarrowPairs':len(ii),'actualDualMaterialInterfaceGraph':G,'actualMeasuredDualMaterialSeam':material,'held':held})
  rows.append({'index':i,'actualOriginalSourceRow':r['actualOriginalSourceRow'],'actualOriginalWorldPoseSHA256':r['actualWorldPoseSHA256'],'actualOriginalRootFirstFiveWorldXYZ':V[:5].tolist(),'actualNewRootFirstFiveWorldXYZ':X[:5].tolist(),'actualNewRootFiveWorldSHA256':F(X[:5],'<f8'),'actualOriginalNeckWorldSHA256':F(V[5:],'<f8'),'actualInwardMeasuredExtensionM':shift,'actualMeasuredOutwardSourceDirection':d.tolist(),'actualFanResults':ff,'held':any(v['held'] for v in ff)})
 out={'kind':'Distinct actual source root cap-only physical inward extension on old measured fixed juvenile nodes; old source actor/clock, host seat, neck and body unchanged. Both fans sampled compact host root-seam proof. Complete changed bounds actual wood/old/new body/continuous age/wind/native held.','actualSourcePins':pins,'actualRows':rows,'actualSkippedPreviousBodyPeerHolds':skip,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(not r['held'] for r in rows),[(r['index'],round(r['actualInwardMeasuredExtensionM']*1000,3)) for r in rows if not r['held']])
if __name__=='__main__':main()
