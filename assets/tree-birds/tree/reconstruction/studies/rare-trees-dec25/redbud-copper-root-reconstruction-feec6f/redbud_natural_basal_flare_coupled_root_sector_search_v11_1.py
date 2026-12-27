#!/usr/bin/env python3
"""Measured Redbud larger rooted lower bole flare source search after exact V10 and root03 taper.
Four unequal true radial root direction/shaft-size cambial buttresses, smooth
vertical and angular taper. All root shafts/child apertures, aerial sockets,
first buried ring and terrain preserved. Mature local no-new woody/grade
screen; full life/actors/native/optics separate required gates.
"""
import argparse,hashlib,json,math,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
from redbud_root03_crest_taper_source_v3_candidate import Root03Taper
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(q):q=np.clip(q,0.,1.);return q*q*(3.-2.*q)
def unit(x):return x/max(float(np.linalg.norm(x)),1e-16)
def adist(q,p):return abs(np.arctan2(np.sin(q-p),np.cos(q-p)))
class Flare:
 def __init__(self,L,G,tree,org,x,grade):
  self.L=L;self.G=G;self.tree=tree;self.grade=grade;b,n,t=L['stem'];self.b=b;self.n=n;self.t=np.asarray(t);self.keys=sorted(G.roster);need(self.keys==['root/00','root/01','root/02','root/03'],'actual original four structural roots')
  self.ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=x[self.ids].astype(float);c=v.mean(1);h=c[:,2]-c[0,2];self.h=h;self.R=float(np.linalg.norm(v[0,:,:2]-c[0,:2],axis=1).mean())
  aerial=[int((i-b)//n) for k,s in L.sockets.items() if s['host']=='stem' and not tree[k]['root'] for i in s['boundary']];limit=min(aerial)-1;need(limit>=13,'actual lower stem free before first aerial aperture')
  rootPeak=max(float(np.ptp(x[G.roster[k]['boundary'],2])) for k in self.keys);self.J=min(limit,max(13,int(np.searchsorted(h,rootPeak+3.2*self.R))+1));need(self.J<len(t) and self.J>=13,'actual bounded root-proximal stem source ring support')
  self.rootinfo={}
  for k in self.keys:
   g=G.roster[k];shaft=x[g['shaft']].astype(float);q=shaft.mean(0)-c[0];side=unit(np.asarray([-q[1],q[0],0.]));width=float(np.ptp((shaft-shaft.mean(0))@side));theta=math.atan2(float(q[1]),float(q[0]));peak=max(.01,float(np.mean(x[g['boundary'],2])-c[0,2])+rootPeak*.35);span=L.sockets[k]['angularCells']*math.tau/n*.5
   self.rootinfo[k]=(width,theta,peak,span)
  self.scope=np.unique(np.r_[self.ids[1:self.J].ravel(),*[G.roster[k]['first'] for k in self.keys],*[G.roster[k]['second'] for k in self.keys]]);self.outside=np.ones(len(x),bool);self.outside[self.scope]=False
  for k,s in L.sockets.items():
   if s['host']=='stem' and not tree[k]['root']:need(not set(s['boundary'])&set(self.scope),'actual original aerial host aperture all exact')
  actor=[r for rows in org.values() for r in rows if r['owner']=='stem' and r['seat']<=self.t[self.J]]
  self.lastrelease=max((min(float(r['drop']),float(r['end'])) for r in actor),default=0.);need(self.lastrelease<282.,'actual mature lower stem source actor owner seats no longer living')
 def make(self,x,param):
  factor,heightmul,angmul=param;y=x.copy();v=x[self.ids].astype(float);c=v.mean(1);h=c[:,2]-c[0,2];old=v.copy();angles=np.arctan2(v[:,:,1]-c[:,None,1],v[:,:,0]-c[:,None,0]);field=[]
  for k in self.keys:
   width,theta,peak,span=self.rootinfo[k];end=min(float(h[self.J]),peak+heightmul*self.R);amp=min(factor*width,.30*self.R)
   vertical=np.where(h<peak,ease(h/max(peak,1e-12)),1-ease((h-peak)/max(end-peak,1e-12)));vertical=np.clip(vertical,0.,1.)
   angular=np.exp(-.5*(adist(angles,theta)/max(.12,span*angmul))**2);field.append(amp*vertical[:,None]*angular)
  delta=np.max(field,axis=0);delta[0]=0.;delta[self.J:]=0.
  for j in range(1,self.J):
   radial=v[j,:,:2]-c[j,:2];radial/=np.maximum(np.linalg.norm(radial,axis=1,keepdims=True),1e-12);q=v[j].copy();rel=q[:,2]-self.grade(q[:,0],q[:,1]);q[:,:2]+=radial*delta[j,:,None];q[:,2]=self.grade(q[:,0],q[:,1])+rel;y[self.ids[j]]=q.astype('<f4')
  for k in self.keys:
   g=self.G.roster[k];d=y[g['boundary']].astype(float)-x[g['boundary']].astype(float);gain={'root/00':(.64,.26),'root/03':(.72,.31),'root/01':(.55,.18),'root/02':(.55,.18)}[k]
   for j,r in enumerate((g['first'],g['second'])):
    q=x[r].astype(float);rel=q[:,2]-self.grade(q[:,0],q[:,1]);q+=d*gain[j];q[:,2]=self.grade(q[:,0],q[:,1])+rel;y[r]=q.astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]),'actual all original roots shafts and other source exact')
  return y
 def metrics(self,x,y):
  old=x[self.ids].astype(float);new=y[self.ids].astype(float);d=np.stack((np.cos(np.arange(16)*np.pi/16.),np.sin(np.arange(16)*np.pi/16.),np.zeros(16)),1);w0=np.ptp(old@d.T,axis=1);w1=np.ptp(new@d.T,axis=1);z=np.max(w1-w0,axis=1)
  return {'actualMaximumLowerBoleWidthGainM':float(z.max()),'actualPeakRing':int(np.argmax(z)),'actualWidthGainPerRingM':z[:self.J+1].tolist(),'actualMaximumCenterlineShiftM':float(np.linalg.norm(new.mean(1)-old.mean(1),axis=1).max()),'actualOriginalLowerStemPhysicalRadiusM':self.R,'actualLowerStemFlareRingSupport':self.J,'actualLastOriginalAffectedLivingStemRelease':self.lastrelease}
class CoupledFlare(Flare):
 def __init__(self,L,G,tree,org,x,grade):
  super().__init__(L,G,tree,org,x,grade);self.body_scope=self.scope.copy();self.rootdata={};self.fan=[]
  for k in self.keys:
   b,n,t=L[k];ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=x[ids].astype(float);c=v.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
   child=np.unique(np.concatenate([np.asarray(z['boundary'],int) for z in L.sockets.values() if z['host']==k]));prot=np.unique(np.r_[child,G.T[np.isin(G.T,child).any(1)].ravel()]);scopeProt=np.intersect1d(prot,ids.ravel());need(len(scopeProt)>0,'actual original buried root child aperture fan')
   first=int(np.min((scopeProt-b)//n));need(first>=3,'actual free proximal root shaft before original child aperture');end=min(first,len(t)-1);self.fan.extend(prot.tolist())
   q=c[min(2,len(c)-1)]-c[0];direction=unit(np.asarray([q[0],q[1],0.]));w=1.-ease(arc[:end]/max(arc[end],1e-12));self.rootdata[k]=(ids,direction,w,end,arc,prot)
  self.scope=np.unique(np.r_[self.body_scope,*[r[0][:r[3]].ravel() for r in self.rootdata.values()]]);self.outside=np.ones(len(x),bool);self.outside[self.scope]=False;self.fan=np.unique(np.asarray(self.fan,int));need(not set(self.scope.tolist())&set(self.fan.tolist()),'actual all protected child root aperture and one-hop fans excluded')
 def make(self,x,param):
  factor,heightmul,angmul,rootfactor=param
  # Original Flare.make's outside-mask is now the larger proven coupled
  # scope, so stem-only step must remain inside it.
  y=super().make(x,(factor,heightmul,angmul))
  for k,data in self.rootdata.items():
   ids,d,w,end,arc,prot=data;g=self.G.roster[k];bd=y[g['boundary']].astype(float)-x[g['boundary']].astype(float)
   radial=max(0.,float((np.mean(bd,axis=0)@d+np.max(bd@d))*.5));shift=min(radial*rootfactor,.38*float(arc[end]));v=x[ids[:end]].astype(float);rel=v[:,:,2]-self.grade(v[:,:,0],v[:,:,1]);v+=shift*w[:,None,None]*d[None,None,:];v[:,:,2]=self.grade(v[:,:,0],v[:,:,1])+rel;y[ids[:end]]=v.astype('<f4')
   c0=x[ids[:end+1]].astype(float).mean(1);c1=y[ids[:end+1]].astype(float).mean(1);need(np.all(np.sum(np.diff(c0,axis=0)*np.diff(c1,axis=0),axis=1)>0.),'actual proximal root centerline stays forward, no axial fold')
   # Actual continuous socket zipper: exact moved stem boundary and exact
   # moved first root shaft radial correspondence, no overlap of fixed pipe.
   shaftdelta=y[ids[0]].astype(float)-x[ids[0]].astype(float);m=len(g['boundary']);n=ids.shape[1];u=np.arange(m)*n/m;j=np.floor(u).astype(int);a=(u-j)[:,None];sd=(1-a)*shaftdelta[j]+a*shaftdelta[(j+1)%n]
   for t,r in zip((1/3.,2/3.),(g['first'],g['second'])):
    q=x[r].astype(float);h=q[:,2]-self.grade(q[:,0],q[:,1]);q+=(1-t)*bd+t*sd;q[:,2]=self.grade(q[:,0],q[:,1])+h;y[r]=q.astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]) and np.array_equal(x[self.fan],y[self.fan]),'actual original distal shafts/child root aperture/fans and all other source exact');return y
 def metrics(self,x,y):
  m=super().metrics(x,y);rows=[]
  for k,(ids,d,w,end,arc,prot) in self.rootdata.items():
   a=x[ids].astype(float).mean(1);b=y[ids].astype(float).mean(1);rows.append({'root':k,'actualOriginalFirstChildFanRing':end,'actualFreeProximalArcM':float(arc[end]),'actualFirstRootShaftCenterDisplacementM':float(np.linalg.norm(b[0]-a[0])),'actualDistalCenterlineExact':bool(np.array_equal(x[ids[end:]],y[ids[end:]]))})
  m['actualCoupledRootProximalMeasurements']=rows;return m
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','diag','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--diag-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.diag)==a.diag_sha,'exact actual measured Redbud post-V10 root03 diagnosis')
 diag=J(a.diag)
 held=HERE/'REDBUD-NATURAL-BASAL-FLARE-SECTOR-SEARCH-V11.json';need(H(held)=='9315e9cdd563394290c3db6b00a679112f8fbfdcd6422e9f40bc4d4de1c22fe2' and J(held)['held'] and J(held)['actualValidNoNewMatureTrialCount']==0,'actual stem-only wider flare contact hold retained')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv));need(H(parent)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual original four-buttress source')
 local=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';need(H(local/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6','actual original material source dependency');sys.path.insert(0,str(local))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)==diag['actualV10SourceProofSHA256']=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd','actual exact V10');q=J(p10);v=PhysicalRelief(tree,L,org,base,cw);old={};exp={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 for fr,x in base.items():
  y,_=v.apply(x,fr);need(F(y)==exp[fr],'actual exact V10 pose');old[fr]=y
 del base
 pr=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(pr)==diag['actualRoot03TaperProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual exact root03 taper');rr=J(pr);sh=Root03Taper(L,old,grade,T);x,_=sh.apply(old[282],282);need(F(x)==diag['actualMatureGeometrySHA256'],'actual mature source parity');del old
 B=CoupledFlare(L,G,tree,org,x,grade);active=(G.start[TF]<=282)&(G.end[TF]>282);loc=np.flatnonzero(active&np.isin(T,B.scope).any(1));tri=x[T].astype(float);lo=tri.min(1);hi=tri.max(1);lim=B.R*.34+.015;near=np.unique(np.r_[loc,np.flatnonzero(active&((lo<=hi[loc].max(0)+2*lim)&(hi>=lo[loc].min(0)-2*lim)).all(1))])
 def contacts(y):
  A=y[T[loc]].astype(float);C=y[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 baseline=contacts(x);best=None;hist={};valid=0;g0=x[B.scope,2]-grade(x[B.scope,0],x[B.scope,1])
 for par in itertools.product((.12,.18,.24,.30),(1.4,2.2),(.7,1.),(.8,1.,1.2)):
  y=B.make(x,par);g1=y[B.scope,2]-grade(y[B.scope,0],y[B.scope,1]);gb=int(np.count_nonzero((g0>=0)!=(g1>=0)));got=contacts(y);nn=len(got-baseline);hist[(gb,nn)]=hist.get((gb,nn),0)+1;m=B.metrics(x,y)
  if gb or nn or m['actualMaximumLowerBoleWidthGainM']<.01 or m['actualMaximumCenterlineShiftM']>.018:continue
  valid+=1;rank=(-m['actualMaximumLowerBoleWidthGainM'],len(got),m['actualMaximumCenterlineShiftM'])
  if best is None or rank<best[0]:best=(rank,par,m,F(y),sorted(baseline-got))
 out={'kind':'Actual Redbud mature source rooted coupled low stem flare and coherent proximal radial root shaft transition with four real root sectors, continuous taper before actual buried child aperture. Local mature contact/grade strict, distal shafts/child fans and aerial host exact; full age/actor/native/optics pending','actualPostV10Root03DiagnosisSHA256':H(a.diag),'actualPriorStemOnlyFlareHoldSHA256':H(held),'actualAllOriginalRootChildFansExact':True,'actualOriginalMatureGeometrySHA256':F(x),'actualOriginalLocalContacts':len(baseline),'actualSelectedOriginalRootSectors':B.keys,'actualMatureTrialCount':sum(hist.values()),'actualValidNoNewMatureTrialCount':valid,'actualTrialHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelected':None if best is None else {'actualParameters':list(best[1]),'actualMetrics':best[2],'actualCandidateMatureGeometrySHA256':best[3],'actualRemovedOldLocalPairs':best[4]},'held':best is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),valid,out['actualSelected'],flush=True)
if __name__=='__main__':main()
