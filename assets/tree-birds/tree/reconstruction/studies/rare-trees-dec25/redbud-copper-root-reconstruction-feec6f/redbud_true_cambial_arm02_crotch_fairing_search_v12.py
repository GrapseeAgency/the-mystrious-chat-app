#!/usr/bin/env python3
"""Actual Redbud arm02 mature true cambial saddle/crotch fairing source.
Species-specific measured geometry, proximal child shaft and full owner seats
preserved. The upper/lower saddle use different measured tangent continuity,
not annular puffed collar or whole crown movement. Strict local mature new-pair
gate, full source age/wind/actor/native optics pending.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
from redbud_root03_crest_taper_source_v3_candidate import Root03Taper
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-16)
class RedbudCrotch:
 def __init__(self,x,L,k):
  self.B=B=FagusSurfaceBridge(L,k,x);self.L=L;self.k=k;self.scope=B.scope;self.old=x[self.scope].astype(float).reshape(2,-1,3);self.d=unit(B.child.mean(0));self.hostnormal=B.normal
  z=np.asarray([0.,0.,1.]);up=unit(z-self.d*(z@self.d));r=B.E-B.E.mean(0);r-=self.d[None,:]*(r@self.d)[:,None];self.radial=unit(r);self.upper=np.clip((self.radial@up+1.)*.5,0.,1.)
  self.delta=B.E-B.B;self.travel=np.linalg.norm(self.delta,axis=1);self.tangent=self.delta-B.normal[None,:]*(self.delta@B.normal)[:,None]
 def make(self,param):
  t0,upminus,lowerlift,c1up,c1low,blend=param;B=self.B
  # True aerodynamic/botanical upper crotch concavity and lower cambial
  # compression shoulder: same shared perimeter, branch tangent matched.
  n0=(1-self.upper)*lowerlift-self.upper*upminus;C0=B.B+t0*self.tangent+B.normal[None,:]*(B.R*n0)[:,None]
  c1=c1low+(c1up-c1low)*self.upper;C1=B.E-B.child*(self.travel*c1)[:,None]
  rows=[]
  for j,s in enumerate((1/3.,2/3.)):
   w=1-s;q=w**3*B.B+3*w*w*s*C0+3*w*s*s*C1+s**3*B.E;rows.append(self.old[j]+(q-self.old[j])*blend)
  return np.asarray(rows,dtype='<f4').reshape(-1,3)
 def metrics(self,q):
  y=np.asarray(q,float).reshape(2,-1,3);res=[];fair=[]
  for j,s in enumerate((1/3.,2/3.)):
   chord=(1-s)*self.B.B+s*self.B.E;rr=np.sum((y[j]-chord)*self.radial,axis=1);res.append(rr);arc=y[j]-0.5*(np.roll(y[j],1,axis=0)+np.roll(y[j],-1,axis=0));fair.append(float(np.sqrt(np.mean(np.linalg.norm(arc,axis=1)**2))))
  r=np.concatenate(res);return {'actualPositiveRadialShoulderResidualMaxM':float(np.maximum(r,0.).max()),'actualPositiveRadialShoulderResidualMeanM':float(np.maximum(r,0.).mean()),'actualUpperCrotchPositiveResidualMaxM':float(np.maximum(np.asarray(res)[:,self.upper>.6],0.).max()),'actualCircularTransitionRoughnessRmsM':fair}
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','diag','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--diag-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.diag)==a.diag_sha,'actual exact mature shape diagnosis');diag=J(a.diag)
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv));need(H(parent)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual four-buttress source')
 local=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';need(H(local/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6','exact underlying original attachment material source');sys.path.insert(0,str(local))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)==diag['actualV10SourceProofSHA256']=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd','actual V10 source');q=J(p10);v=PhysicalRelief(tree,L,org,base,cw);old={};exp={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 for fr,x in base.items():
  y,_=v.apply(x,fr);need(F(y)==exp[fr],'actual V10 body source');old[fr]=y
 del base
 pr=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(pr)==diag['actualRoot03TaperProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual root03 taper source');sh=Root03Taper(L,old,grade,T);x,_=sh.apply(old[282],282);need(F(x)==diag['actualMatureGeometrySHA256'],'actual post V10+root03 exact mature');del old
 k='arm/02';source=[r for r in diag['actualPrimaryBirthMatureMeasurements'] if r['branch']==k and r['frame']==282][0];need(source['actualMinimumAxialChordM']>0. and .45<source['actualFirstShaftHostRadiusRatio']<.7,'actual Redbud branch axial seat not buried, keep owner shaft exact')
 B=RedbudCrotch(x,L,k);old=x[B.scope].copy();m0=B.metrics(old);print('REDBUD_ARM02_ACTUAL_OLD_CROTCH',m0,flush=True);active=(G.start[TF]<=282)&(G.end[TF]>282);loc=np.flatnonzero(active&np.isin(T,B.scope).any(1));cap=.40*B.B.R
 tri=x[T].astype(float);lo=tri.min(1);hi=tri.max(1);near=np.unique(np.r_[loc,np.flatnonzero(active&((lo<=hi[loc].max(0)+2*cap)&(hi>=lo[loc].min(0)-2*cap)).all(1))])
 def contact():
  A=x[T[loc]].astype(float);C=x[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 orig=contact();best=None;hist={};valid=0;trials=0
 for p in itertools.product((.22,.34,.46),(.01,.05,.10),(.0,.025,.07),(.36,.48),(.18,.30),(.45,.68,.88)):
  y=B.make(p);dis=float(np.linalg.norm(y.astype(float)-old.astype(float),axis=1).max())
  if dis>cap:continue
  x[B.scope]=y;got=contact();x[B.scope]=old;nn=len(got-orig);hist[nn]=hist.get(nn,0)+1;trials+=1
  if nn:continue
  valid+=1;m=B.metrics(y);oldmax=m0['actualPositiveRadialShoulderResidualMaxM'];newmax=m['actualPositiveRadialShoulderResidualMaxM']
  if dis<.005 or newmax>oldmax*.70 or max(m['actualCircularTransitionRoughnessRmsM'])>max(m0['actualCircularTransitionRoughnessRmsM'])*1.15:continue
  rank=(newmax,m['actualUpperCrotchPositiveResidualMaxM'],sum(m['actualCircularTransitionRoughnessRmsM']),len(got),dis)
  if best is None or rank<best[0]:best=(rank,p,m,y.copy(),sorted(orig-got))
 if best is not None:x[B.scope]=best[3]
 out={'kind':'Actual Redbud arm02 true mature cambial saddle geometric profile search, original stem aperture, child shaft and all existing owner axes fixed; mature local no-new plus visible radial residual refinement required. Full age/wind/native visual acceptance pending','actualPostV10Root03GeometryDiagnosisSHA256':H(a.diag),'actualOriginalMatureLocalCrotchMetrics':m0,'actualOriginalLocalContactCount':len(orig),'actualRestrainedCandidateTrials':trials,'actualNoNewLocalCandidateTrials':valid,'actualNewPairHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelected':None if best is None else {'actualParameters':list(best[1]),'actualNewCrotchMetrics':best[2],'actualMatureMaximumDisplacementM':best[0][-1],'actualTransitionCoordinatesSHA256':F(best[3]),'actualMatureGeometrySHA256':F(x),'actualRemovedLocalContactPairs':best[4],'actualSelectedPointIDs':B.scope.tolist(),'actualSelectedCoordinates':best[3].tolist()},'held':best is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),valid,not out['held'],flush=True)
if __name__=='__main__':main()
