#!/usr/bin/env python3
"""Actual Redbud root03 taper smoothing after proven four-buttress and V10
body shape. Earlier crest widened the starting shaft, but actual measured
physical width falls 131→67mm in 111mm path. Redistribute only intermediate
same root-shaft cross section widths to a monotonic shoulder-to-distal taper,
preserve exact first collar, root end, adjacent roots, all organs, soil,
clock. No new root, cap, terrain, native launch, or optical acceptance.
"""
import argparse,hashlib,json,math,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def ease(q):
 x=np.clip(q,0.,1.);return x*x*(3.-2.*x)
def unit(x):return x/max(float(np.linalg.norm(x)),1e-15)
class Root03Taper:
 def __init__(self,L,deck,grade,T):
  self.L=L;self.grade=grade;b,n,t=L['root/03'];self.b=b;self.n=n;self.t=t;self.ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=deck[282][self.ids].astype(float);c=v.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];width=np.array([self.width(v,c,j) for j in range(len(c))]);self.end=14
  diag=HERE/'REDBUD-ROOT-CREST-WIDTH-SOURCE-DIAGNOSTIC-V1.json';need(H(diag)=='0faa428ed510375fa5bc4e1c9393e2a6e73c36b3f59a57dfa495c0914866fb8b','actual exact measured physical crest width source');d=J(diag);r=d['actualRootShaftRings']['root/03'];need(len(r)==len(c) and np.max(abs(width-np.asarray([x['actualFullLateralWidthM'] for x in r])))<1e-10,'actual measured original root width same geometry')
  # Match the actual root start and distal ring and its measured tangent,
  # reduce overly rapid middle contraction without enlarging either end.
  j=self.end;L0=float(arc[j]);m0=float((width[1]-width[0])/(arc[1]-arc[0]));m1=float((width[j]-width[j-1])/(arc[j]-arc[j-1]));u=arc[:j+1]/L0
  target=(2*u**3-3*u**2+1)*width[0]+(u**3-2*u**2+u)*L0*m0+(-2*u**3+3*u**2)*width[j]+(u**3-u**2)*L0*m1
  need(np.all(np.diff(target)<0.) and abs(target[0]-width[0])<1e-12 and abs(target[-1]-width[j])<1e-12,'actual monotonic taper connecting untouched end widths')
  ratio=np.maximum(1.,target/width[:j+1]);ratio=np.minimum(ratio,1.22);ratio[0]=ratio[-1]=1.;self.gains=ratio-1.;self.original=width;self.target=width[:j+1]*ratio;self.arc=arc
  need(np.all(np.diff(self.target)<0.) and np.max(self.gains)>.04,'actual meaningful but continuous root taper improvement')
  # Actual buried child root apertures at rings9–11 and19–21 are
  # true shared host geometry. V2 was held before any source acceptance
  # on real topology evidence. Preserve them and the full 1-hop fan;
  # smooth neighboring free lanes around each actual locked sector.
  prior=HERE/'REDBUD-ROOT03-CREST-TAPER-V2-HELD-CHILD-APERTURE-PROOF.json';need(H(prior)=='9e41e7d508c54718b0945862bd14d9ffb0caef9ce102d1f9a827fdcfd9685fff','actual deliberately held V2 child aperture proof')
  r0=J(prior);child={k:np.asarray(s['boundary'],int) for k,s in L.sockets.items() if s['host']=='root/03'};bad=np.unique(np.concatenate(list(child.values())));onehop=np.unique(T[np.isin(T,bad).any(1)].ravel());proposed=self.ids[1:j].ravel();need(np.intersect1d(proposed,bad).tolist()==r0['actualV2ProposedScopeOverlapsChildApertureIDs'] and np.intersect1d(proposed,onehop).tolist()==r0['actualV2ProposedScopeOneHopContactProtectedIDs'],'actual same child root source topology')
  self.protected=np.unique(np.r_[bad,onehop]);self.scope=np.setdiff1d(proposed,self.protected);self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
  free=np.isin(self.ids,self.scope);self.field=free.astype(float)
  for u in range(1,j):
   for z in range(n):
    if not free[u,z]:continue
    angular=min((min((z-a)%n,(a-z)%n) for a in range(n) if not free[u,a]),default=n//2)
    axial=min((abs(u-a) for a in range(j+1) if not free[a,z]),default=j)
    self.field[u,z]*=float(ease(angular/3.))*float(ease(axial/2.))
  need(len(self.scope)>0 and not set(self.scope.tolist())&set(self.protected.tolist()),'actual source child socket and full contact fan excluded')
  self.r0=self.width(deck[135][self.ids].astype(float),deck[135][self.ids].astype(float).mean(1),0);self.rm=width[0];need(self.rm>self.r0,'actual biological root width increases')
 def side(self,c,j):
  d=c[min(j+1,len(c)-1)]-c[max(0,j-1)];return unit(np.asarray([-d[1],d[0],0.]))
 def width(self,v,c,j):return float(np.ptp((v[j]-c[j])@self.side(c,j)))
 def apply(self,x,f):
  y=x.copy();v=x[self.ids].astype(float);c=v.mean(1);w=self.width(v,c,0);g=float(ease((w-self.r0)/(self.rm-self.r0))) if f>135 else 0.
  if g==0.:return y,0.
  for j in range(1,self.end):
   side=self.side(c,j);q=v[j];delta=((q-c[j])@side)*self.gains[j]*g*self.field[j];z0=self.grade(q[:,0],q[:,1]);oldrel=q[:,2]-z0;new=q+delta[:,None]*side;new[:,2]=self.grade(new[:,0],new[:,1])+oldrel;y[self.ids[j]]=new.astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]),'original first shaft/actual root collar, entire distal ends and all other original source exact')
  return y,g

class NaturalCrestBurialAge:
 def __init__(self,L,G,deck,grade,selected):
  from redbud_root03_cambial_crest_natural_burial_search_v4_2 import CrestBurial
  self.B=CrestBurial(L,G,deck,grade);self.scope=self.B.scope;self.protected=self.B.protected;self.ids=self.B.ids;self.grade=grade
  self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
  old=deck[282];new=self.B.make(old,selected['actualParameters']);need(F(new)==selected['actualCandidateMatureGeometrySHA256'],'actual exact selected measured mature crest burial')
  self.delta=(old[self.scope,2].astype(float)-new[self.scope,2].astype(float));need(np.all(self.delta>=0.) and np.max(self.delta)>.005,'actual downward-only root tissue displacement')
  self.mature=new;self.start=161
  def width(x):
   v=x[self.ids[0]].astype(float);c=v.mean(0);return float(np.linalg.norm(v[:,:2]-c[:2],axis=1).mean())
  self.width=width;self.r0=width(deck[self.start]);self.rm=width(old);need(self.rm>self.r0,'actual original root physical cambium radius growth')
 def apply(self,x,f):
  y=x.copy();w=float(ease((self.width(x)-self.r0)/max(self.rm-self.r0,1e-12))) if f>self.start else 0.
  if f==282:y[self.scope]=self.mature[self.scope]
  elif w>0: y[self.scope,2]=(x[self.scope,2].astype(float)-self.delta*w).astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]) and np.all(y[self.scope,2]<=x[self.scope,2]),'actual original all outside root crest tissue and no upward displacement')
  return y,w
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh root taper source candidate only')
 from build_root_clear_near_groundcover_source_v3 import model
 from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
 base,faces,terrain,grade,source,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv))
 need(H(source)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual prior integrated four-buttress roots exact')
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 from leaf_mass_contact import redbud_wind_offsets
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 need(not any(r['owner']=='root/03' for rows in org.values() for r in rows),'actual root03 has no living actor station ownership')
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd','actual previous full V10 body source proof');prev=J(p10);need(prev['actualGeometryAllAffectedRestWindAndGradeClear'] and prev['actualAllOriginalActorSeatCheckClear'] and not prev['held'],'actual previously fully proven physical body source')
 rel=PhysicalRelief(tree,L,org,base,cw);old={};expected={r['frame']:r['new'] for r in prev['newShapeKeyHashes']}
 for f,x in base.items():
  y,_=rel.apply(x,f);need(F(y)==expected[f],'actual exact latest V10 shape '+str(f));old[f]=y
 del base
 taper=Root03Taper(L,old,grade,T);base2={};p3=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(p3)=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual original taper source');p3j=J(p3);ee={r['frame']:r['new'] for r in p3j['newShapeKeyHashes']}
 for f,x in old.items():
  y,_=taper.apply(x,f);need(F(y)==ee[f],'actual exact previous root taper source shape');base2[f]=y
 old=base2;selp=HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-SEARCH-V4-2.json';need(H(selp)=='7d76d06f384c32c6f5ef8166201e127d7c49355a79c1f610970ac373ed7a1db5','actual selected true mature crest burial source');selected=J(selp);need(not selected['held'] and selected['actualValidTrialCount']==60 and selected['actualSelected']['actualIntentionallyNewlyBuriedOriginalRootVertices']==24,'actual mature complete root burial source search')
 shape=NaturalCrestBurialAge(L,G,old,grade,selected['actualSelected']);new={};keys=[];changed=set();burial=[]
 for f,x in old.items():
  y,w=shape.apply(x,f);ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));h0=x[shape.scope,2]-grade(x[shape.scope,0],x[shape.scope,1]);h1=y[shape.scope,2]-grade(y[shape.scope,0],y[shape.scope,1]);need(not np.any((h0<=0)&(h1>0)),'actual source root tissue only sinks, never emerges');keys.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ii),'actualRootMaturityWeight':w,'actualIntentionallyBuriedPointCount':int(np.count_nonzero((h0>0)&(h1<=0)))});new[f]=y
 ch=np.asarray(sorted(changed),int);need(len(ch)>0 and set(ch.tolist()).issubset(set(shape.scope.tolist())) and F(new[282])==selected['actualSelected']['actualCandidateMatureGeometrySHA256'],'actual exact chosen mature root crest source pose')
 # All existing first root collar, actual child aperture fans and distal
 # terminal root geometry remain exact; no old buried upper point emerges.
 need(np.array_equal(old[282][shape.protected],new[282][shape.protected]),'actual root child aperture and full fan exact')
 h0,m0=shape.B.metrics(old[282]);h1,m1=shape.B.metrics(new[282]);need(m1['actualPositiveCrestMonotoneNoReemergence'] and np.count_nonzero((h0>0)&(h1<=0))==24,'actual exact measured mature root bury target')
 print('ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_SOURCE',len(ch),m0['actualVisibleCrestArcM'],m1['actualVisibleCrestArcM'],flush=True)
 allLoc=np.flatnonzero(np.isin(T,ch).any(1));dates=list(old)
 def ev(v,fr,ids):
  j=int(np.clip(np.searchsorted(dates,fr,'right')-1,0,len(dates)-1));k=min(j+1,len(dates)-1);w=0. if j==k else (fr-dates[j])/(dates[k]-dates[j]);z=v[1][ids];x=v[dates[j]][ids];y=v[dates[k]][ids];return (z+(x-z)*np.float32(1-w)+(y-z)*np.float32(w)).astype('<f4')
 def pairs(f0,f1):
  d0=min(dates[-1],f0);d1=min(dates[-1],f1);lo=np.minimum(np.minimum(old[d0],old[d1]),np.minimum(new[d0],new[d1])).astype(float);hi=np.maximum(np.maximum(old[d0],old[d1]),np.maximum(new[d0],new[d1])).astype(float)
  lift=np.clip(hi[:,2]/sp['H'],0,1)**1.52;young=(1.-np.clip((d0-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.093+young*.0068,lift*.043+young*.0032,lift*.008));w+=2e-6;lo-=w;hi+=w
  TL=lo[T].min(1);TH=hi[T].max(1);act=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allLoc[act[allLoc]];lower=TL[loc].min(0);upper=TH[loc].max(0);near=np.flatnonzero(act&((TL<=upper)&(TH>=lower)).all(1));out=[]
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));uu,vv=loc[u+i],near[v];keep=~np.any(T[uu,:,None]==T[vv,None,:],axis=(1,2));out.extend(np.sort(np.stack((uu[keep],vv[keep]),1),axis=1).tolist())
  return np.unique(np.asarray(out,int).reshape(-1,2),axis=0)
 def touching(x,y,act):
  lo=x.min(1);hi=x.max(1);lb=y.min(1);hb=y.max(1);take=np.flatnonzero(act&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(x),bool)
  if len(take):result[take]=exact_sat(x[take].astype(float),y[take].astype(float))
  return result
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if F(old[x])!=F(new[x]) or F(old[y])!=F(new[y])]+[(282,672)]
 rec=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),ch]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);changedloc=np.searchsorted(ids,ch);st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);en=(G.end[TF[pp[:,0]]],G.end[TF[pp[:,1]]]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   xs=ev(old,f0,ids);ys=ev(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(xs[A],xs[B],allact),touching(ys[A],ys[B],allact))
  for f in np.arange(f0,f1+.001,.5):
   act=(st[0]<=f)&(st[1]<=f)&(en[0]>f)&(en[1]>f);xr=xs if static else ev(old,f,ids);yr=ys if static else ev(new,f,ids)
   ro,rn=(pre[0]&act,pre[1]&act) if static else (touching(xr[A],xr[B],act),touching(yr[A],yr[B],act))
   x=xr+redbud_wind_offsets(xr,f,sp['H']);y=yr+redbud_wind_offsets(yr,f,sp['H']);ow=touching(x[A],x[B],act);nw=touching(y[A],y[B],act)
   def g(v):return v[changedloc,2]-grade(v[changedloc,0],v[changedloc,1])
   gradebad0=int(np.count_nonzero((g(xr)<=0)&(g(yr)>0)));gradebad1=int(np.count_nonzero((g(x)<=0)&(g(y)>0)));br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow);counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))]
   if len(br) or len(bw) or gradebad0 or gradebad1:bad.append({'frame':float(f),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'rest_newly_emerging_points':gradebad0,'wind_newly_emerging_points':gradebad1})
  rec.append({'interval':[f0,f1],'swept_nonadjacent_pairs':len(pp),'half_frames':int(round((f1-f0)*2))+1,'old_new_rest_wind_counts':counts,'new_contacts_or_grade_changes':bad});print('ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_INTERVAL',f0,f1,len(pp),len(bad),flush=True)
  if bad:break
 complete=len(rec)==len(intervals) and all(not x['new_contacts_or_grade_changes'] for x in rec)
 out={'kind':'Actual Redbud root03 natural plate-root crest burial V4.3 full affected chronology source. Intentional upper root tissue sinking only; original child apertures, distal shafts and all other geometry exact. No new woody contacts or buried point emergence rest/wind, native/grass optics pending','actualParentV10SourceProofSHA256':H(p10),'actualParentRoot03TaperSourceProofSHA256':H(p3),'actualMatureCrestBurialSearchSHA256':H(selp),'actualMatureOriginalRootProfile':m0,'actualMatureNewRootProfile':m1,'actualRoot03NoLivingOrganOwnership':True,'actualRootFirstCollarAndAllDistalEndsExact':True,'actualAllAttachedBuriedRootChildAperturesAndOneHopFanExact':True,'actualProtectedChildRootSourcePointCount':len(shape.protected),'actualOnlySelectedUpperCrestVerticesChanged':len(ch),'actualOutsideGeometryExact':int(shape.outside.sum()),'newShapeKeyHashes':keys,'actualAllAffectedRestWindContactsAndNoNewEmergenceClear':complete,'actualHalfFrameSamples':sum(r['half_frames'] for r in rec),'actualContactWitnesses':rec,'held':not complete,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_SOURCE',H(a.out),complete,flush=True)
if __name__=='__main__':main()
