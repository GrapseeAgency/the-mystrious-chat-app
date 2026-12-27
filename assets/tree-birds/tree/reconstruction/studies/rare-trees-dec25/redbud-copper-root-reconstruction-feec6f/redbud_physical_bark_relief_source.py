#!/usr/bin/env python3
"""Actual V3 source-derived Redbud coarse shallow outer-bark relief.
No texture-only substitute: alter existing indexed mature bole/primary
branch exterior geometry, small asymmetrical longitudinal plates and
fissures. All old root shafts, attached living organ ring vertices, shared
aperture boundaries, aerial twig shapes and original seasonal clocks fixed.
Candidate accepts only full actual-source rest/wind nonadjacent contact gate.
No native launch; not optical acceptance.
"""
import argparse,hashlib,json,math,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
class PhysicalRelief:
 def __init__(self,tree,L,org,deck):
  self.tree=tree;self.L=L;self.axes=('stem','arm/00','arm/01','arm/02','arm/03');self.locked=set()
  # Existing material seats are on actual neighboring indexed source
  # rings. Lock both brackets and their adjacent rings, not just the seat
  # coordinate. Preserve every socket boundary and whole attached organs.
  for k in self.axes:
   b,n,t=L[k];t=np.asarray(t)
   for rows in org.values():
    for r in rows:
     if r['owner']!=k:continue
     j=int(np.clip(np.searchsorted(t,r['seat'],'right')-1,0,len(t)-1))
     for z in range(max(0,j-1),min(len(t),j+3)):self.locked.update(range(b+n*z,b+n*(z+1)))
  for sock in L.sockets.values():self.locked.update(map(int,sock['boundary']))
  self.rings={};self.transition={}
  for aidx,k in enumerate(self.axes):
   b,n,t=L[k];ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=deck[282][ids].astype(float);center=v.mean(1)
   arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
   rad=np.linalg.norm(v-center[:,None],axis=2).mean(1);maxR=max(rad)
   allowed=np.asarray([[int(j) not in self.locked for j in ii] for ii in ids],bool)
   # Maintain taper, terminal continuity, and existing root/branch host
   # surfaces. Unlocked local neighborhoods get smooth envelope rather
   # than hard bands. Mature basal region root collars stay exact.
   allowed[:(14 if k=='stem' else 2)]=False;allowed[-3:]=False
   # A locked vertex's immediate grid neighbors are protected against
   # a step edge. Across angular seam they wrap.
   w=allowed.astype(float)
   w*=.35+.65*(np.roll(allowed,1,axis=1)&np.roll(allowed,-1,axis=1))
   for j in range(1,len(w)-1):w[j]*=.28+.72*(allowed[j-1]&allowed[j+1])
   theta=np.arange(n)*math.tau/n;phase=.731+2.107*aidx
   ss=arc[:,None]
   # Angular broad ridges with slowly varying longitudinal phase; no
   # repeated annular bands or identical trunk/branch pattern.
   ridge=.57*np.sin(5*theta[None,:]+phase+1.4*np.sin(ss*4.7+phase)+.27*ss)
   ridge+=.30*np.sin(11*theta[None,:]-phase+.8*np.sin(ss*12.3+.7*phase)+.65*ss)
   ridge+=.13*np.sin(17*theta[None,:]+.7*phase+ss*7.2)
   # Small asymmetric weathered scales on actual geometry, amplitude
   # capped at 1.55 mm stem / 1.15 mm primary, <= 1.6% local radius.
   amp=np.minimum(rad*.016,.00155 if k=='stem' else .00115)[:,None]
   pattern=amp*ridge*w;need(np.max(np.abs(pattern))<=.00155,'finite physical bark amplitude')
   self.rings[k]=(ids,pattern,rad,maxR)
  # Existing aerial primary collars have explicit shared host boundary
  # and two transition rings. Add gentle asymmetric skin relief only on
  # interior transition rings (no shared opening movement, no root edits).
  for aidx,k in enumerate(self.axes[1:]):
   sock=L.sockets[k];rr=[np.asarray(r,int) for r in sock['transitionRings']]
   for j,ids in enumerate(rr):
    v=deck[282][ids].astype(float);theta=np.arange(len(ids))*math.tau/len(ids);pat=(.00055 if j==0 else .00042)*(.7*np.sin(5*theta+1.37*aidx)+.3*np.sin(9*theta-1.1*aidx))
    allowed=np.asarray([int(i) not in self.locked for i in ids]);pat*=allowed
    self.transition[(k,j)]=(ids,pat,float(np.linalg.norm(v-v.mean(0),axis=1).mean()))
  self.scope=np.unique(np.r_[*[ids[pat!=0] for ids,pat,_,_ in self.rings.values()],*[ids[pat!=0] for ids,pat,_ in self.transition.values()]])
  self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
  need(len(self.scope)>0 and not set(map(int,self.scope))&self.locked,'actual locked shared host/actor material vertices immutable')
 def apply(self,x,fr):
  y=x.copy()
  # Young skin genuinely smooth: mature geometry relief emerges gradually
  # only after model reaches established juvenile stem, and holds across
  # mature seasonal phases. No snapping key or cyclic reset.
  age=float(ease((fr-154.)/(282.-154.)))
  if age<=0.:return y,0.
  for k,(ids,pat,rad,_) in self.rings.items():
   v=x[ids].astype(float);c=v.mean(1);offset=v-c[:,None];rr=np.linalg.norm(offset,axis=2)
   factor=np.minimum(1.,rr.mean(1)/np.maximum(rad,1e-8));delta=offset/np.maximum(rr[:,:,None],1e-12)*(pat*factor[:,None]*age)[:,:,None]
   y[ids]=(v+delta).astype('<f4')
  for (k,j),(ids,pat,rad) in self.transition.items():
   v=x[ids].astype(float);offset=v-v.mean(0);rr=np.linalg.norm(offset,axis=1);factor=min(1.,rr.mean()/max(rad,1e-8));y[ids]=(v+offset/np.maximum(rr[:,None],1e-12)*(pat*factor*age)[:,None]).astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]),'all protected source wood points exact')
  return y,age
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--wood-csv',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh physical candidate proof only')
 from build_root_clear_near_groundcover_source_v3 import model
 args=types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv)
 old,faces,terrain,grade,source,*_=model(args)
 need(H(source)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual proven V3 body parent')
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 from leaf_mass_contact import redbud_wind_offsets
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);shape=PhysicalRelief(tree,L,org,old);T=G.T;TF=G.TF
 new={};keys=[];changed=set()
 for fr,x in old.items():
  y,g=shape.apply(x,fr);ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));keys.append({'frame':fr,'old':F(x),'new':F(y),'actualChangedRows':len(ii),'ageWeight':g});new[fr]=y
 ch=np.asarray(sorted(changed),int);need(len(ch)>0,'new mature bark physical geometry')
 print('PHYSICAL_BARK_RELIEF_KEYS',len(ch),F(new[282]),flush=True)
 # Actual nonadjacent triangle rest/wind contact check of every touched
 # local triangle including all neighbor polygons, original no exemptions.
 allLoc=np.flatnonzero(np.isin(T,ch).any(1));dates=list(old)
 def ev(v,fr,ids):
  j=int(np.clip(np.searchsorted(dates,fr,'right')-1,0,len(dates)-1));k=min(j+1,len(dates)-1);w=0. if j==k else (fr-dates[j])/(dates[k]-dates[j]);z=v[1][ids];x=v[dates[j]][ids];y=v[dates[k]][ids];return (z+(x-z)*np.float32(1-w)+(y-z)*np.float32(w)).astype('<f4')
 def pairs(f0,f1):
  d0=min(dates[-1],f0);d1=min(dates[-1],f1);lo=np.minimum(np.minimum(old[d0],old[d1]),np.minimum(new[d0],new[d1])).astype(float);hi=np.maximum(np.maximum(old[d0],old[d1]),np.maximum(new[d0],new[d1])).astype(float)
  lift=np.clip(hi[:,2]/sp['H'],0,1)**1.52;young=(1.-np.clip((d0-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.093+young*.0068,lift*.043+young*.0032,lift*.008));w+=2e-6;lo-=w;hi+=w
  TL=lo[T].min(1);TH=hi[T].max(1);act=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allLoc[act[allLoc]]
  lower=TL[loc].min(0);upper=TH[loc].max(0);near=np.flatnonzero(act&((TL<=upper)&(TH>=lower)).all(1));out=[]
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));uu,vv=loc[u+i],near[v];keep=~np.any(T[uu,:,None]==T[vv,None,:],axis=(1,2));out.extend(np.sort(np.stack((uu[keep],vv[keep]),1),axis=1).tolist())
  return np.unique(np.asarray(out,int).reshape(-1,2),axis=0)
 def touching(x,y,act):
  lo=x.min(1);hi=x.max(1);lb=y.min(1);hb=y.max(1);take=np.flatnonzero(act&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(x),bool)
  if len(take):result[take]=exact_sat(x[take].astype(float),y[take].astype(float))
  return result
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if F(old[x])!=F(new[x]) or F(old[y])!=F(new[y])]+[(282,672)]
 rec=[];geom=np.asarray(new[282]-old[282],float);disp=np.linalg.norm(geom[ch],axis=1)
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),ch]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);changedloc=np.searchsorted(ids,ch);st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);en=(G.end[TF[pp[:,0]]],G.end[TF[pp[:,1]]]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   xs=ev(old,f0,ids);ys=ev(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(xs[A],xs[B],allact),touching(ys[A],ys[B],allact))
  for f in np.arange(f0,f1+.001,.5):
   act=(st[0]<=f)&(st[1]<=f)&(en[0]>f)&(en[1]>f);xr=xs if static else ev(old,f,ids);yr=ys if static else ev(new,f,ids)
   ro,rn=(pre[0]&act,pre[1]&act) if static else (touching(xr[A],xr[B],act),touching(yr[A],yr[B],act))
   x=xr+redbud_wind_offsets(xr,f,sp['H']);y=yr+redbud_wind_offsets(yr,f,sp['H']);ow=touching(x[A],x[B],act);nw=touching(y[A],y[B],act)
   oldgrade=x[changedloc,2]-grade(x[changedloc,0],x[changedloc,1]);newgrade=y[changedloc,2]-grade(y[changedloc,0],y[changedloc,1])
   # No new physical terrain crossing on touched body exterior vertices.
   gradebad=np.count_nonzero((oldgrade>=0)!=(newgrade>=0))
   br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow);counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))]
   if len(br) or len(bw) or gradebad:bad.append({'frame':float(f),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'grade_sign_changes':int(gradebad)})
  rec.append({'interval':[f0,f1],'swept_nonadjacent_pairs':len(pp),'half_frames':int(round((f1-f0)*2))+1,'old_new_rest_wind_counts':counts,'new_contacts_or_grade_changes':bad});print('PHYSICAL_BARK_INTERVAL',f0,f1,len(pp),len(bad),flush=True)
  if bad:break
 complete=len(rec)==len(intervals) and all(not x['new_contacts_or_grade_changes'] for x in rec)
 q={'kind':'Actual V3 source-derived new Redbud mature exterior physical bark plate microgeometry, not native/optical acceptance','actualSourceParentProofSHA256':H(source),'newShapeKeyHashes':keys,'actualUniqueChangedVertices':len(ch),'actualLockedActorAndHostVertices':len(shape.locked),'actualOutsideGeometryExact':int(shape.outside.sum()),'actualChangedStemAndPrimaryAxisPointCounts':{k:int(np.count_nonzero(pat)) for k,(ids,pat,rad,rmax) in shape.rings.items()},'actualChangedAerialCollarTransitionPointCounts':{str(k):int(np.count_nonzero(pat)) for k,(ids,pat,rad) in shape.transition.items()},'actualMatureDisplacementMm':[float(disp.min()*1000),float(np.median(disp)*1000),float(disp.max()*1000)],'actualGeometryAllAffectedRestWindAndGradeClear':complete,'actualHalfFrameSamples':sum(r['half_frames'] for r in rec),'sourceContactWitnesses':rec,'nativeStarted':False,'held':not complete,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print('PHYSICAL_BARK_RELIEF',H(a.out),complete,flush=True)
if __name__=='__main__':main()
