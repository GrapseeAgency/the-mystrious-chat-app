#!/usr/bin/env python3
"""Actual arm05 f148 source aperture hold neighbor-aware investigation.
Compose only previously measured five locally admissible age aperture candidates,
then require candidate arm05 local pairs no-new vs both original source and current
corrected-neighbor source. No native or full chronology claim.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
from copper_fagus_juvenile_aperture_age_source_v12 import FagusJuvenileAge
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh neighbor-aware source diagnostic')
 p5=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';need(H(p5)=='13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325','actual selected five prior local birth source');q5=J(p5)
 held=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-SEARCH-V11-1-FIRST-ADDITIONAL.json';need(H(held)=='8e70e5e162ca274c24297f592a0c4b027f2b0ed2b5107920d254843bf72184fa','actual prior arm05 hold');hh=J(held);r5=[r for r in hh['actualBirthPoseSearchRows'] if r['branch']=='arm/05'][0];need(r5['actualNoNewLocalTrialCount']==0 and min(map(int,r5['actualNewPairCountHistogram']))==39,'actual strict previous arm05 local contact hold')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual root source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==q5['actualV4SourceProofSHA256'],'actual exact V4 source');q=J(p4);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 fr=L.sockets['arm/05']['switch'];need(fr==148,'actual arm05 physical birth');old,_=v4.apply(base[fr],fr);need(F(old)==expected[fr],'actual original source birth key');shape=FagusJuvenileAge(L,tree,list(base),q5);cur,neighbors,_=shape.apply(old,fr);del base
 B=JuvenileSocket(cur,L,tree,'arm/05');act=(G.start[TF]<=fr)&(G.end[TF]>fr);local=np.unique(np.r_[B.local,*[JuvenileSocket(cur,L,tree,k).local for k in ('arm/04','arm/03')]]);loc=np.flatnonzero(np.isin(T,local).any(1)&act)
 xa=old[T].astype(float);xb=cur[T].astype(float);lo=np.minimum(xa.min(1),xb.min(1));hi=np.maximum(xa.max(1),xb.max(1));lim=max(float(np.max(B.semiaxes)),float(np.linalg.norm(B.B.Q-B.childcenter))+B.BR*3)+1e-6;near=np.unique(np.r_[loc,np.flatnonzero(act&((lo<=hi[loc].max(0)+2*lim)&(hi>=lo[loc].min(0)-2*lim)).all(1))])
 def contact(y):
  A=y[T[loc]].astype(float);C=y[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 orig=contact(old);present=contact(cur);best=None;bestnegative=None;hist={}
 for par in itertools.product((1.35,1.65,2.05,2.6,3.2),(-.15,.20,.55),(.5,1.0,1.6),(.20,.36)):
  y,m=B.make(cur,par);got=contact(y);xnew=got-orig;yn=got-present;hist[(len(xnew),len(yn))]=hist.get((len(xnew),len(yn)),0)+1;score=(len(xnew),len(yn),len(got),m['actualTransitionRadiusToShaftRatio'])
  record=(score,par,m,F(y),sorted(xnew),sorted(yn),sorted(orig-got))
  if bestnegative is None or score<bestnegative[0]:bestnegative=record
  if not(xnew or yn) and (best is None or score<best[0]):best=record
  print('FAGUS_ARM05_NEIGHBOR_TRIAL',par,len(xnew),len(yn),flush=True)
 def row(z):
  if z is None:return None
  score,par,m,gh,xn,yn,rm=z
  labels=[]
  for i,j in xn[:200]:labels.append({'triangles':[i,j],'actualOwners':[[meta[int(v)][0] for v in T[i]],[meta[int(v)][0] for v in T[j]]]})
  return {'score':list(score),'actualParameters':list(par),'actualMetrics':m,'actualCandidateGeometrySHA256':gh,'actualNewPairsVsOriginal':xn,'actualNewPairsVsCorrectedNeighborBaseline':yn,'actualRemovedOriginalPairs':rm,'actualNewPairOwnerLabels':labels}
 out={'kind':'Actual Fagus arm05 candidate local contact investigation with previously measured adjacent juvenile source corrections. Strict no-new against both original and corrected neighbor baseline; full global/chronology/actor/native still required','actualPriorOriginalArm05HoldSHA256':H(held),'actualFiveSelectedNeighborBirthProofSHA256':H(p5),'actualFrame':fr,'actualOriginalGeometrySHA256':F(old),'actualCorrectedNeighborGeometrySHA256':F(cur),'actualNeighborMeasurements':neighbors,'actualOriginalLocalContacts':len(orig),'actualCorrectedNeighborLocalContacts':len(present),'actualNeighborNewPairsVsOriginal':sorted(present-orig),'actualCandidateTrialHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelected':row(best),'actualBestNegative':row(bestnegative),'held':best is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
