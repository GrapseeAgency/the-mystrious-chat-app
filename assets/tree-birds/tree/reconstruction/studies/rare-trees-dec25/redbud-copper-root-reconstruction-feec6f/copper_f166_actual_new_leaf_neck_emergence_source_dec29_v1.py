"""Distinct actual Copper leaf petiole emergence: some original small
f166 juvenile leaves have a fully buried basal cap AND second ring, but
the actual distal third ring already emerges. Move only original middle
ring outward by measured two-fan plane clearance, never move the leaf
or cap, retain same actual fixed node, clock and original shape. Restrict
to actual feasible ordered arc and source third ring visibly clear;
earlier deep neck, other original and one-fan holds remain. Full changed
body/peer/continuous/native checks separate."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_root_and_body_strict_dec29_v3 import closest_all
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import intersect,weld_graph,bary
D=Path(__file__).resolve().parent
P=('2e40a368b8ceba57198beba6c6fef05059ff20a9708a846a6b0ec5139608f6b2','91212d6d37b7735a94ee01ab8a3659b485cc74ef452dc7cb6550aa212d142468','fabe3d0a487dc2097ad1e49fe3d360728ab628fba25bfd1b01513d2909fd4933','bb62e8dbdf56c915744c47e64ea51235f8e31c07b3353e9cb7e33c21603464e5','26e8ca5d2da32d8453ee14c8dd2554a9138cf2f61c6f3e06abe06efd34954cb9')
def main():
 p=argparse.ArgumentParser()
 for k in ('compact','roster','world','seam0','seam1','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('compact','roster','world','seam0','seam1'))==P,'literal original compact body and both old material holds')
 q=json.loads(a.compact.read_text());R=json.loads(a.roster.read_text());old=[{r['index']:r for r in json.loads(p.read_text())['actualRows']} for p in (a.seam0,a.seam1)]
 with np.load(a.world,allow_pickle=False) as z:WALL=z['new_source_world_xyz']
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact SAT');exact=onlyfn(sat,'exact_sat')
 rows=[];excluded=[]
 for r,rr,Y in zip(q['actualRows'],R['actualAppendCandidates'],WALL):
  i=r['index'];orig=[z[i] for z in old]
  if not any(x['held'] for x in orig):continue
  need(F(Y,'<f8')==r['actualWorldPoseSHA256']==rr['actualWorldXYZSHA256'],'literal original actor all-donor world')
  S=np.asarray(r['actualOriginalPhysicalSeatXYZ']);V=Y[746:761];need(np.array_equal(V[:10],r['actualWorldRootFirstAndNeckRingXYZ']),'literal previous actual root first two rings')
  norms=[];Q=[]
  for f,x in enumerate(orig):
   z=r['actualFans'][f];W=np.asarray(z['actualOriginalWoodTrianglesXYZ']);near,dist=closest_all(S,W);k=int(np.argmin(dist));Q.append(near[k]);norms.append(np.asarray(x['actualOutwardSourceMaterialNormalXYZ']));need(z['actualOriginalWoodTriangleLabels'][k]==x['actualNearestOriginalWoodFaceFan'],'literal old physical measured surface labels')
  d=np.sum(norms,0);d/=np.linalg.norm(d);cap=max(((V[:5]-n)@u).max() for n,u in zip(Q,norms));neck=min(((V[5:10]-n)@u).min() for n,u in zip(Q,norms));third=min(((V[10:]-n)@u).min() for n,u in zip(Q,norms))
  if not(cap<-1e-9 and neck<0 and third>.00012 and min(np.array(norms)@d)>.7):excluded.append({'index':i,'oldCapMaxM':float(cap),'oldMiddleMinM':float(neck),'oldThirdMinM':float(third),'reason':'unqualified original cap, neck, third ring or source planes; not modified'});continue
  shift=max((.00008-((V[5:10]-n)@u).min())/(d@u) for n,u in zip(Q,norms));c=V.reshape(3,5,3).mean(1);axis=c[2]-c[0];arc=((c[1]+d*shift-c[0])@axis)/(axis@axis)
  if not(.22<=arc<=.82 and 0<shift<=.00035):excluded.append({'index':i,'actualCandidateArcFraction':float(arc),'actualCandidateShiftM':float(shift),'reason':'material middle station would approach distal end or exceed bound; no modification'});continue
  X=V.copy();X[5:10]+=d*shift;need(np.array_equal(X[:5],V[:5]) and np.array_equal(X[10:],V[10:]),'actual basal and distal ring source exact')
  ff=[]
  for f,(z,u,Q0) in enumerate(zip(r['actualFans'],norms,Q)):
   W=np.asarray(z['actualOriginalWoodTrianglesXYZ']);T=np.asarray(z['actualOriginalRootDonorTriangles']);A=X[T-746];captri=np.all((T>=746)&(T<751),axis=1);ii,jj=np.nonzero(((A.min(1)[:,None]<=W.max(1)[None]+1e-9)&(A.max(1)[:,None]>=W.min(1)[None]-1e-9)).all(2));h=exact(A[ii],W[jj]);capcontacts=[[int(x),int(y)] for x,y in zip(ii[h],jj[h]) if captri[x]]
   m=[];segments=[]
   for x,y in zip(ii,jj):
    if captri[x]:continue
    e=intersect(W[y],A[x])
    if e is None:continue
    seg=[]
    for v in e:
     a0=bary(v,W[y]);b0=bary(v,A[x]);need(a0 is not None and b0 is not None and np.linalg.norm(a0@W[y]-v)<1e-8 and np.linalg.norm(b0@A[x]-v)<1e-8,'actual measured new neck original material seam')
     seg.append({'actualXYZ':v.tolist(),'actualWoodBarycentric':a0.tolist(),'actualPetioleBarycentric':b0.tolist()})
    segments.append(e);m.append({'actualWoodTriangleLabel':z['actualOriginalWoodTriangleLabels'][y],'actualPetioleTriangleIDs':T[x].tolist(),'actualEndpoints':seg})
   G=weld_graph(segments);capmax=float(np.max((X[:5]-Q0)@u));neckmin=float(np.min((X[5:10]-Q0)@u));thirdmin=float(np.min((X[10:]-Q0)@u));held=bool(capmax>=-1e-9 or neckmin<=1e-9 or thirdmin<=1e-9 or capcontacts or not h.any() or not G['closedSingleMeasuredInterface'])
   ff.append({'fan':f,'actualNewCapMaxM':capmax,'actualNewNeckMinM':neckmin,'actualOriginalDistalMinM':thirdmin,'actualStrictCapPairs':capcontacts,'actualRootStrictHits':int(h.sum()),'actualRootNarrowPairs':len(ii),'actualMeasuredGraph':G,'actualMeasuredDualMaterialSeam':m,'held':held})
  rows.append({'index':i,'actualOriginalSourceRow':r['actualOriginalSourceRow'],'actualOriginalWorldPoseSHA256':r['actualWorldPoseSHA256'],'actualOriginalNeckFiveXYZ':V[5:10].tolist(),'actualNewNeckFiveXYZ':X[5:10].tolist(),'actualNewNeckFiveSHA256':F(X[5:10],'<f8'),'actualOriginalRootAndDistalSHA256':F(V[np.r_[0:5,10:15]],'<f8'),'actualMeasuredOutwardExtensionM':float(shift),'actualCandidateMaterialArcFraction':float(arc),'actualFanResults':ff,'held':any(x['held'] for x in ff)})
 out={'kind':'Distinct actual original small Copper juvenile petiole middle-ring source emergence with exact buried cap/distal original material, physical two-fan local root-seam scope. Complete changed donor body, self, source peer, continuous growth and native pending. Original deeper and one-fan holds preserved.','actualSourcePins':P,'actualRows':rows,'actualOtherHeldSourceRows':excluded,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(not r['held'] for r in rows),[(r['index'],r['held']) for r in rows])
if __name__=='__main__':main()
