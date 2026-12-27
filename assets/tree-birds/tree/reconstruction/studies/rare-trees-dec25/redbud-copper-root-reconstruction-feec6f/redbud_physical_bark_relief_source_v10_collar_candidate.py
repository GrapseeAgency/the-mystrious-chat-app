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
from redbud_physical_bark_relief_source import PhysicalRelief as V1Relief

def interp(deck,fr):
 dates=list(deck);j=int(np.clip(np.searchsorted(dates,fr,'right')-1,0,len(dates)-1));k=min(j+1,len(dates)-1);w=0. if j==k else (fr-dates[j])/(dates[k]-dates[j]);z=deck[1];return (z+(deck[dates[j]]-z)*np.float32(1-w)+(deck[dates[k]]-z)*np.float32(w)).astype('<f4')
def actor_edge(x,tree,L,row,f):
 from primary_attachment_material import ring
 from root_collar_fairing import unit
 r,(j,tau)=ring(x,tree,L,row['owner'],row['seat'],f);c=r.mean(0);r=r-c;n=len(r);N=np.asarray(row['normal'],float)
 if np.linalg.norm(N)<1e-9:return j,None
 A=unit(np.cross(r[0],r[n//4]));N=unit(N-A*(N@A));V=np.cross(A,N);X=r@N;Y=r@V;Y1=np.roll(Y,-1);X1=np.roll(X,-1);den=Y1-Y;t=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+t*(X1-X);valid=(t>=-1e-7)&(t<=1+1e-7)&(hit>1e-12)
 need(valid.any(),'actual existing material edge');return j,int(np.argmin(np.where(valid,hit,np.inf)))
def paired_exact(a,b,delta):
 # Opposite radial vertex moves; quantize each coordinate increment to
 # a float32 ULP common to both actual endpoints. Exact opposite signed
 # change preserves sum, thus actual original ring center and axis.
 av=a.astype(float);bv=b.astype(float);d=delta.astype(float)
 spacing=np.maximum.reduce([np.abs(np.spacing(np.abs(a).astype('<f4'))),np.abs(np.spacing(np.abs(b).astype('<f4'))),np.abs(np.spacing(np.abs((av+d).astype('<f4')))),np.abs(np.spacing(np.abs((bv-d).astype('<f4'))))]).astype(float)
 step=np.maximum(spacing,2.**-32)
 for _ in range(5):
  q=np.rint(d/step)*step;y=(av+q).astype('<f4');z=(bv-q).astype('<f4')
  okay=((y.astype(float)-av)+(z.astype(float)-bv))==0.
  if okay.all():return y,z
  step*=2.
 return a.copy(),b.copy()

class PhysicalRelief(V1Relief):
 def __init__(self,tree,L,org,deck,cw_for_model):
  from primary_attachment_material import material_seat
  super().__init__(tree,L,org,deck)
  self.actor_rows=[(g,i,r) for g,rows in org.items() for i,r in enumerate(rows) if r['owner'] in self.axes and min(r['drop'],r['end'])>=154.]
  self.locked=set()
  for sock in L.sockets.values():self.locked.update(map(int,sock['boundary']))
  for k in self.axes:
   b,n,t=L[k]
   self.locked.update(b+n*j+i for j in range(len(t)) for i in (0,n//4))
  # All live source material edge ownership evaluated across affected
  # half-frames; actual mature seasonal actors mapped to held frame282.
  self.material_checks=0
  for f in np.arange(154.,282.001,.5):
   x=interp(deck,f)
   for g,i,r in self.actor_rows:
    if f==282.:
     active=min(r['drop'],r['end'])>=282.
    else:active=r['birth']<=f<=min(r['drop'],r['end'])
    if not active:continue
    j,edge=actor_edge(x,tree,L,r,f);b,n,t=L[r['owner']]
    if edge is not None:
     for z in (j,j+1):
      for e in (edge-1,edge,edge+1,edge+2):self.locked.add(b+n*z+e%n)
    self.material_checks+=1
  self.rings={};self.pairs={}
  for aidx,k in enumerate(self.axes):
   b,n,t=L[k];ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=deck[282][ids].astype(float);c=v.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];rad=np.linalg.norm(v-c[:,None],axis=2).mean(1)
   allowed=np.asarray([[int(j) not in self.locked for j in ii] for ii in ids],bool);allowed[:(14 if k=='stem' else 2)]=False;allowed[-3:]=False
   theta=np.arange(n)*math.tau/n;ss=arc[:,None];phase=.731+2.107*aidx
   ridge=.57*np.sin(4*theta[None,:]+phase+1.4*np.sin(ss*4.7+phase)+.27*ss)+.30*np.sin(10*theta[None,:]-phase+.8*np.sin(ss*12.3+.7*phase)+.65*ss)+.13*np.sin(14*theta[None,:]+.7*phase+ss*7.2)
   amp=np.minimum(rad*.016,.00155 if k=='stem' else .00115)[:,None];pat=amp*ridge
   pairs=[]
   # Choose one pair from each diametrically opposite free angular
   # vertex pair. Exact center remains unmodified even with actor sector.
   for j in range(len(ids)):
    for i in range(n//2):
     i2=i+n//2
     if allowed[j,i] and allowed[j,i2]:pairs.append((j,i,i2))
   pair=np.asarray(pairs,int).reshape(-1,3)
   if k=='stem':
    selected=[]
    for j in range(len(ids)):
     available={int(r[1]):r for r in pair[pair[:,0]==j]}
     for q0,phase0 in ((3,.2),(10,2.1),(18,3.7),(25,1.4)):
      target=(q0+int(round(1.7*math.sin(j*.19+phase0)+.8*math.sin(j*.51+phase0))))%(n//2)
      if not available:continue
      dist=lambda x:min((x-target)%(n//2),(target-x)%(n//2))
      i=min(available,key=dist)
      if dist(i)<=1:selected.append(available.pop(i))
    pair=np.asarray(selected,dtype=int).reshape(-1,3)
    # Actual V8 contact failure involved upper stem rings70/71 and
    # 83/84 intersecting adjacent branch tissue, plus arm00 rings9/10
    # touching a secondary near fork. Restrict relief to lower bole
    # internodes and exclude entire aerial socket neighborhoods.
    guard=set()
    for sock in L.sockets.values():
     if sock['host']!='stem':continue
     for idx in sock['boundary']:
      j=int(idx-b)//n
      if j>=13:
       guard.update(range(j-2,j+3))
    pair=np.asarray([r for r in pair if 14<=r[0]<=58 and int(r[0]) not in guard],dtype=int).reshape(-1,3)
   else:
    # Physical primary branch collar transitions are independently
    # V1-proven; keep all branch axial rings unchanged in this candidate.
    pair=np.empty((0,3),int)
   mask=np.zeros_like(pat,bool)
   if len(pair):
    mask[pair[:,0],pair[:,1]]=True;mask[pair[:,0],pair[:,2]]=True
   pat*=mask;self.pairs[k]=pair;self.rings[k]=(ids,pat,rad,max(rad))
  # Genuine swelling correction, separate from the mature outer bark
  # relief. Measure each original welded host aperture/child shaft chord,
  # preserve the biologically required branch collar, and reduce only
  # broad excessive outward tissue between the exact shared boundary
  # and first branch ring. No pipe replacement or branch axis motion.
  from root_collar_fairing import RootCollarGeometry
  faces=cw_for_model.wood_geom(tree)[0];T=RootCollarGeometry(tree,L,faces).T
  failed=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V8-SPARSE-LANES.json';need(H(failed)=='d40a7eaee2641b640c4c6f46152447dff5885137216723419e6f9be7c6ca1b69','actual earlier failed geometry retained')
  neg=json.loads(failed.read_text());need(neg['held'] and not neg['actualGeometryAllAffectedRestWindAndGradeClear'],'actual held negative scope')
  bt=sorted({i for r in neg['sourceContactWitnesses'] for z in r['new_contacts_or_grade_changes'] for name in ('new_rest_pairs','new_wind_pairs') for pair in z[name] for i in pair})
  bv=np.unique(T[np.asarray(bt,int)].ravel());lock=np.unique(T[np.isin(T,bv).any(1)].ravel());self.transition_contact_protected=set(map(int,lock))
  self.collar_measurements={}
  for (k,j),(ids,pat,rad) in list(self.transition.items()):
   sock=L.sockets[k];boundary=deck[282][np.asarray(sock['boundary'],int)].astype(float)
   ch,nc,_=L[k];shaft=deck[282][ch:ch+nc].astype(float)
   u=np.arange(len(boundary))*nc/len(boundary);ii=np.floor(u).astype(int);w=(u-ii)[:,None];end=shaft[ii]*(1-w)+shaft[(ii+1)%nc]*w
   v=deck[282][ids].astype(float);d=v-v.mean(0);rr=np.linalg.norm(d,axis=1);normal=d/np.maximum(rr[:,None],1e-15)
   R=float(np.linalg.norm(shaft-shaft.mean(0),axis=1).mean());f=(j+1)/3.;chord=(1-f)*boundary+f*end
   residual=np.sum((v-chord)*normal,axis=1);smooth=(2*residual+np.roll(residual,1)+np.roll(residual,-1))*.25
   # Preserve all modest native collar fullness and its underside ridge.
   # Larger broad positive excess alone is reduced, capped at 4mm or
   # 8% measured local child radius; no added branch bulge.
   excess=np.maximum(0.,smooth-max(.0015,.065*R));corr=-np.minimum(.004,.08*R)*ease(excess/max(.002,.15*R))
   eligible=np.asarray([int(q) not in self.locked and int(q) not in self.transition_contact_protected for q in ids])
   for i in range(len(ids)):
    if not eligible[i]:corr[i]=0.;continue
    if not (eligible[(i-1)%len(ids)] and eligible[(i+1)%len(ids)]):corr[i]*=.35
   # Existing V9 weathering is retained only on eligible safe points.
   final=(pat+corr)*eligible
   self.transition[(k,j)]=(ids,final,rad)
   self.collar_measurements[str((k,j))]={'childRadiusM':R,'outwardResidualMeanM':float(np.mean(np.maximum(residual,0.))),'outwardResidualMaxM':float(np.max(residual)),'predictedCorrectionMinM':float(corr.min()),'actualEligibleTransitionPoints':int(eligible.sum())}
  print('ACTUAL_MEASURED_REDBUD_COLLAR_CORRECTION',self.collar_measurements,flush=True)
  print('ACTUAL_FREE_ANGULAR_PAIRS',{k:len(v) for k,v in self.pairs.items()},flush=True)
  self.scope=np.unique(np.r_[*[ids[pat!=0] for ids,pat,_,_ in self.rings.values()],*[ids[pat!=0] for ids,pat,_ in self.transition.values()]])
  self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
  # V1 transitions remain same geometrical aperture surface, not ring
  # actor seats or shared opening boundary.
  need(len(self.scope)>0 and not set(map(int,self.scope))&self.locked,'all actor ray edge and shared socket locked vertices immutable')
 def apply(self,x,fr):
  y=x.copy();age=float(ease((fr-250.)/(282.-250.)));collar_age=float(ease((fr-210.)/(282.-210.)))
  if age<=0 and collar_age<=0:return y,0.
  for k,(ids,pat,rad,_) in self.rings.items():
   if age<=0:continue
   v=x[ids];c=v.astype(float).mean(1)
   for j,i,i2 in self.pairs[k]:
    a,b=v[j,i],v[j,i2];axis=a.astype(float)-b.astype(float);axis/=max(np.linalg.norm(axis),1e-12)
    r=np.linalg.norm(v[j].astype(float)-c[j],axis=1).mean();factor=min(1.,r/max(rad[j],1e-8));amp=(pat[j,i]+pat[j,i2])*.5*factor*age
    p,q=paired_exact(a,b,axis*amp);y[ids[j,i]]=p;y[ids[j,i2]]=q
   need(np.array_equal(y[ids].astype(float).sum(1),v.astype(float).sum(1)),'entire indexed ring center exact')
  for (k,j),(ids,pat,rad) in self.transition.items():
   v=x[ids].astype(float);off=v-v.mean(0);rr=np.linalg.norm(off,axis=1);factor=min(1.,rr.mean()/max(rad,1e-8));y[ids]=(v+off/np.maximum(rr[:,None],1e-12)*(pat*factor*collar_age)[:,None]).astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]),'all protected actual material/host geometry exact')
  return y,age

def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--wood-csv',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh physical candidate proof only')
 from build_root_clear_near_groundcover_source_v3 import model
 args=types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv)
 old,faces,terrain,grade,source,*_=model(args)
 need(H(source)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual proven V3 body parent')
 import cambial_wood as cw
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 from root_collar_fairing import RootCollarGeometry,exact_sat
 from leaf_mass_contact import redbud_wind_offsets
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);shape=PhysicalRelief(tree,L,org,old,cw);T=G.T;TF=G.TF
 new={};keys=[];changed=set()
 for fr,x in old.items():
  y,g=shape.apply(x,fr);ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));keys.append({'frame':fr,'old':F(x),'new':F(y),'actualChangedRows':len(ii),'ageWeight':g});new[fr]=y
 ch=np.asarray(sorted(changed),int);need(len(ch)>0,'new mature bark physical geometry')
 print('PHYSICAL_BARK_RELIEF_KEYS',len(ch),F(new[282]),flush=True)
 # Independently evaluate existing material edge seats on all affected
 # actual half dates, including every mature-season actor.
 from primary_attachment_material import material_seat
 maxseat=0.;maxrot=0.;minmargin=float('inf');seatchecks=0;badseats=[]
 for f in np.arange(154.,282.001,.5):
  x=interp(old,f);y=interp(new,f)
  for group,i,r in shape.actor_rows:
   active=min(r['drop'],r['end'])>=282. if f==282. else r['birth']<=f<=min(r['drop'],r['end'])
   if not active:continue
   o,q,R,info=material_seat(x,y,tree,L,r,f);d=float(np.linalg.norm(q-o));angle=float(np.max(np.abs(R-np.eye(3))))
   if not info.get('actualCenterSourceSeat'):minmargin=min(minmargin,info['actualPhysicalNewRingInsideRadialMarginM'])
   maxseat=max(maxseat,d);maxrot=max(maxrot,angle);seatchecks+=1
   if d>2e-7 or angle>1e-5 or (not info.get('actualCenterSourceSeat') and info['actualPhysicalNewRingInsideRadialMarginM']<=0.):badseats.append((group,i,float(f),d,angle))
 need(seatchecks==shape.material_checks,'all same actor edge witnesses sampled')
 print('ACTUAL_PHYSICAL_RELIEF_ACTOR_SEATS',seatchecks,maxseat,maxrot,len(badseats),flush=True)
 if badseats:
  a.out.write_text(json.dumps({'kind':'Held V3 physical relief actor material seat comparison','actualActorSeatWitnesses':seatchecks,'maxSeatErrorM':maxseat,'maxRotationComponentError':maxrot,'badSeats':badseats,'held':True,'nativeStarted':False},sort_keys=True,indent=2)+'\n');return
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
 q={'kind':'Actual V3 source-derived V10 candidate actual excessive Redbud branch collar swelling correction, retained mature lower-bole relief, not native/optical acceptance','actualSourceParentProofSHA256':H(source),'maturePhysicalReliefStartsAtSourceFrame':250,'actualCollarFairnessStartsAtSourceFrame':210,'actualMeasuredOriginalCollarResiduals':shape.collar_measurements,'actualEarlierContactProtectedTransitionVertices':len(shape.transition_contact_protected),'earlyJuvenileSkinPreserved':True,'newShapeKeyHashes':keys,'actualUniqueChangedVertices':len(ch),'actualLockedActorAndHostVertices':len(shape.locked),'actualOutsideGeometryExact':int(shape.outside.sum()),'actualChangedStemAndPrimaryAxisPointCounts':{k:int(np.count_nonzero(pat)) for k,(ids,pat,rad,rmax) in shape.rings.items()},'actualChangedAerialCollarTransitionPointCounts':{str(k):int(np.count_nonzero(pat)) for k,(ids,pat,rad) in shape.transition.items()},'actualMatureDisplacementMm':[float(disp.min()*1000),float(np.median(disp)*1000),float(disp.max()*1000)],'actualOriginalMaterialActorSeatWitnessCount':seatchecks,'actualMaximumOriginalMaterialSeatErrorM':maxseat,'actualMaximumOriginalMaterialRotationComponentError':maxrot,'actualMinimumPositiveMaterialRingMarginM':minmargin,'actualAllOriginalActorSeatCheckClear':not badseats,'actualGeometryAllAffectedRestWindAndGradeClear':complete,'actualHalfFrameSamples':sum(r['half_frames'] for r in rec),'sourceContactWitnesses':rec,'nativeStarted':False,'held':not complete,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print('PHYSICAL_BARK_RELIEF',H(a.out),complete,flush=True)
if __name__=='__main__':main()
