#!/usr/bin/env python3
"""Actual root03 natural plate-root crest sinking after exact V10/root03 taper.
Source-only mature search: lower eligible upper root tissue into true terrain
with smooth axial/angular fade, all original child apertures/fans and distal
buried ends exact. New intentional physical burial, never new emergence.
Strict no-new nonadjacent woody contacts. Full age/wind/grass/native still pending.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
from redbud_root03_crest_taper_source_v3_candidate import Root03Taper
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(q):q=np.clip(q,0.,1.);return q*q*(3.-2.*q)
class CrestBurial:
 def __init__(self,L,G,deck,grade):
  self.grade=grade;self.L=L;b,n,t=L['root/03'];self.ids=np.arange(b,b+n*len(t)).reshape(-1,n);self.n=n;z=deck[282][self.ids].astype(float);c=z.mean(1);self.arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  child=np.unique(np.concatenate([np.asarray(s['boundary'],int) for s in L.sockets.values() if s['host']=='root/03']));self.protected=np.unique(np.r_[child,G.T[np.isin(G.T,child).any(1)].ravel()]);free=~np.isin(self.ids,self.protected);free[:2]=False;free[23:]=False;self.free=free
  field=free.astype(float)
  for j in range(2,23):
   for i in range(n):
    if not free[j,i]:continue
    angular=min((min((i-k)%n,(k-i)%n) for k in range(n) if not free[j,k]),default=n//2)
    axial=min((abs(j-k) for k in range(len(self.ids)) if not free[k,i]),default=len(self.ids))
    field[j,i]*=float(ease(angular/3.))*float(ease(axial/2.))
  self.field=field;self.scope=self.ids[field>0];need(not set(self.scope.tolist())&set(self.protected.tolist()),'actual buried child aperture+fan fixed')
 def make(self,x,param):
  targetring,amount,exponent=param;y=x.copy();v=x[self.ids].astype(float);c=v.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];h=v[:,:,2]-self.grade(v[:,:,0],v[:,:,1]);crest=h.max(1)
  a=arc[3];e=arc[targetring];end=arc[23];planned=np.zeros(len(crest));target=crest.copy()
  for j in range(2,23):
   rise=float(ease((arc[j]-a)/max(e-a,1e-12)))
   fade=1.-float(ease((arc[j]-max(e,arc[19]))/max(end-max(e,arc[19]),1e-12)))
   planned[j]=(max(crest[j],0.)+.002)*rise*fade*amount
   # Exact current fixed child fan/underside angular points impose the
   # anatomical lower bound. Raise earlier target crests where necessary
   # rather than lowering a protected shared child socket or reemerging.
   locked=self.field[j]==0.
   lower=float(h[j,locked].max()) if locked.any() else -np.inf
   target[j]=max(crest[j]-planned[j],lower)
  for j in range(len(target)-2,-1,-1):target[j]=max(target[j],target[j+1])
  need(np.all(np.diff(target)<=1e-12) and np.all(target<=crest+1e-12),'actual feasible monotone crest envelope after genuine child fan constraints')
  for j in range(2,23):
   u=np.clip((v[j,:,2]-c[j,2])/max(float(np.max(v[j,:,2]-c[j,2])),1e-9),0.,1.)**exponent
   smooth=(crest[j]-target[j])*u*self.field[j]
   necessary=np.maximum(0.,h[j]-target[j])*(self.field[j]>0.)
   dz=np.maximum(smooth,necessary);v[j,:,2]-=dz
  y[self.ids]=v.astype('<f4')
  return y
 def metrics(self,x):
  v=x[self.ids].astype(float);h=v[:,:,2]-self.grade(v[:,:,0],v[:,:,1]);crest=h.max(1);above=h>0.;ix=np.flatnonzero(above.any(1));return h,{'actualLastExposedRing':int(ix[-1]),'actualVisibleCrestArcM':float(self.arc[ix[-1]]),'actualAboveGradeVertexCount':int(above.sum()),'actualCrestByRingM':crest.tolist(),'actualPositiveCrestMonotoneNoReemergence':bool(np.all(np.diff(crest[:ix[-1]+1])<=1e-6) and not np.any(above[ix[-1]+1:]))}
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','diag','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--diag-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.diag)==a.diag_sha,'exact measured post V10/root03 source diagnostic')
 prior=HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-SEARCH-V4-1.json';need(H(prior)=='e86d35f9bd49a0638662475e0339c3e5591207757ef019cf0987cc7a314baf94' and J(prior)['actualTrialHistogram']=={'(0, 0)':60} and J(prior)['held'],'actual prior no-contact but nonmonotone natural burial hold retained');
 d=J(a.diag);need(d['actualV10SourceProofSHA256']=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd' and d['actualRoot03TaperProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual source root custody')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv));need(H(parent)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual exact four-buttress source')
 local=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';need(H(local/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6','exact original surviving primary material seat source dependency');sys.path.insert(0,str(local))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)==d['actualV10SourceProofSHA256'],'actual exact V10 source');q=J(p10);v=PhysicalRelief(tree,L,org,base,cw);old={};exp={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 for fr,x in base.items():
  y,_=v.apply(x,fr);need(F(y)==exp[fr],'actual V10 source pose');old[fr]=y
 del base
 pr=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(pr)==d['actualRoot03TaperProofSHA256'],'actual exact root03 taper source');rr=J(pr);shape=Root03Taper(L,old,grade,T);new={};exp={r['frame']:r['new'] for r in rr['newShapeKeyHashes']}
 for f,x in old.items():
  y,_=shape.apply(x,f);need(F(y)==exp[f],'actual taper source pose');new[f]=y
 del old
 x=new[282];need(F(x)==d['actualMatureGeometrySHA256'],'actual mature source matches measured diagnosis');B=CrestBurial(L,G,new,grade);oh,om=B.metrics(x);active=(G.start[TF]<=282)&(G.end[TF]>282);loc=np.flatnonzero(active&np.isin(T,B.scope).any(1));tri=x[T].astype(float);lo=tri.min(1);hi=tri.max(1);lim=.035;near=np.unique(np.r_[loc,np.flatnonzero(active&((lo<=hi[loc].max(0)+2*lim)&(hi>=lo[loc].min(0)-2*lim)).all(1))])
 def contact(y):
  A=y[T[loc]].astype(float);C=y[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 oldpairs=contact(x);best=None;hist={};valid=0;profiles=[]
 for param in itertools.product((15,16,17,18,19),(.72,1.,1.22,1.45),(1.,1.35,1.7)):
  y=B.make(x,param);h,m=B.metrics(y);need(np.array_equal(x[B.protected],y[B.protected]),'actual protected child root aperture/fan exact');emerge=int(np.count_nonzero((oh<=0)&(h>0)));buried=int(np.count_nonzero((oh>0)&(h<=0)));got=contact(y);nn=len(got-oldpairs);hist[(emerge,nn)]=hist.get((emerge,nn),0)+1;profiles.append({'actualParameters':list(param),'actualNewlyBuriedPointCount':buried,'actualNewlyEmergingPointCount':emerge,'actualNewWoodyPairCount':nn,'actualMonotoneCrest':m['actualPositiveCrestMonotoneNoReemergence'],'actualLastExposedRing':m['actualLastExposedRing']})
  if emerge or nn or buried<2 or not m['actualPositiveCrestMonotoneNoReemergence']:continue
  valid+=1;score=(m['actualLastExposedRing'],-buried,float(np.linalg.norm(y[B.scope].astype(float)-x[B.scope],axis=1).max()))
  if best is None or score<best[0]:best=(score,param,m,F(y),buried,sorted(oldpairs-got))
 out={'kind':'Actual mature Redbud root03 V4.2 feasible monotone upper crest burial source candidate; continuously sinking root tissue rather than pointed above-grade support, all original child/root apertures and distal ends exact, zero new local woody contact and no old buried point reemergence gate. Full age/wind/grass/native pending','actualPostV10Root03DiagnosisSHA256':H(a.diag),'actualPriorBurialHoldSHA256':H(prior),'actualTrialProfiles':profiles,'actualParentV10SourceSHA256':H(p10),'actualParentRoot03TaperSHA256':H(pr),'actualOriginalMatureGeometrySHA256':F(x),'actualOriginalRootProfile':om,'actualOriginalLocalWoodyContacts':len(oldpairs),'actualSelectedScopeVertexCount':len(B.scope),'actualProtectedChildFanCount':len(B.protected),'actualTrialCount':sum(hist.values()),'actualValidTrialCount':valid,'actualTrialHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelected':None if best is None else {'actualParameters':list(best[1]),'actualNewRootProfile':best[2],'actualCandidateMatureGeometrySHA256':best[3],'actualIntentionallyNewlyBuriedOriginalRootVertices':best[4],'actualRemovedOriginalWoodyContactPairs':best[5],'actualMaximumPhysicalDisplacementM':best[0][2]},'held':best is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),valid,out['actualSelected'],flush=True)
if __name__=='__main__':main()
