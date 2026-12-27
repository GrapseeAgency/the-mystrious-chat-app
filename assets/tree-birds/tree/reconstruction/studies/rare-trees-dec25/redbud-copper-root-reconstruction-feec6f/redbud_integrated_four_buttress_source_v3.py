#!/usr/bin/env python3
"""Fresh integrated Redbud basal body after exact primary source recovery.
Actual visible stock f282 showed cylindrical trunk with narrow pointed
root crest. Use four unequal physical aperture-coupled cambial buttresses
on the SAME indexed trunk and root transition rings. Preserve all root
shafts, root03 exposed crest geometry, sinker, aerial primary sockets and
all living low stem source organ seats/clocks. Same original true terrain.
Complete conservative rest/wind half-frame local collision gate or HOLD.
"""
import argparse,hashlib,json,math,mmap,struct,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def ease(x):
 q=np.clip(x,0.,1.);return q*q*(3.-2.*q)
def hermite(x,x0,x1,y0,y1,d0,d1):
 t=(x-x0)/(x1-x0);return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*d0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*d1
def adist(x,y):return np.abs(np.arctan2(np.sin(x-y),np.cos(x-y)))
class Buttress:
 def __init__(self,tree,L,G,old):
  self.a=tree;self.L=L;self.G=G;self.keys=tuple(sorted(G.roster));need(self.keys==('root/00','root/01','root/02','root/03'),'actual four original primary roots')
  self.b,self.n,self.t=L['stem'];self.fixed=13;self.top=4;self.started=90
  self.ids=np.arange(self.b,self.b+self.fixed*self.n);self.scope=np.unique(np.r_[self.ids,*[G.roster[k]['moved'] for k in self.keys]]);self.outside=np.ones(len(old[282]),bool);self.outside[self.scope]=False
  self._mature=old[282];self.rm=self.stem(self._mature)[3];self.r0=self.stem(old[self.started])[3]
  self.matureH=self.stem(self._mature)[2];self.target={};self.rib_peak={}
  for k in self.keys:
   q=self._mature[G.roster[k]['shaft']].astype(float);shaft_height=float(np.ptp(q[:,2]));r=float(np.linalg.norm(q-q.mean(0),axis=1).max())
   # The host opening responds to its own real root material dimensions,
   # not a uniform spherical trunk loft.
   # Root03 already has a raised crest and its transition surfaces
   # have less clearance. Preserve much of the original rise rather
   # than overtaking the second transition ring. Root00 also has a
   # sharp pre-existing collar; retain a lower crest amplitude there.
   scale={'root/00':.28,'root/01':1.,'root/02':1.,'root/03':.42}[k]
   raw=min(.62*shaft_height,.72*self.matureH[self.fixed],.052)
   self.target[k]=self.matureH[self.top]+scale*(raw-self.matureH[self.top]);self.rib_peak[k]=min(.35*r,.016)*scale
   need(self.target[k]>self.matureH[self.top]*1.15,'target must represent real aperture expansion')
  for k,s in L.sockets.items():
   if s['host']=='stem' and not tree[k]['root']:
    need(not set(map(int,s['boundary'])) & set(map(int,self.scope)),'existing aerial stem socket touched')
  self.protected=np.arange(self.b,self.b+self.n)
 def stem(self,x):
  b,n,t=self.L['stem'];v=x[b:b+n*len(t)].astype(float).reshape(-1,n,3);c=v.mean(1);h=c[:,2]-c[0,2];r=float(np.linalg.norm(v[0,:,:2]-c[0,:2],axis=1).mean());return v,c,h,r
 def apply(self,x,fr):
  tube,cen,h,r=self.stem(x);amount=float(ease((r-self.r0)/(self.rm-self.r0))) if fr>self.started else 0.
  if amount==0:return x.copy(),{'weight':0.,'old_shape_exact':True}
  need((np.diff(h[:self.fixed+1])>0).all(),'actual trunk station heights monotonic')
  oldtop=h[self.top];Hmax=h[self.fixed];angle=np.arctan2(tube[:,:,1]-cen[:,None,1],tube[:,:,0]-cen[:,None,0]);step=math.tau/self.n
  weights=[];deltas=[];ribs=[]
  for k in self.keys:
   g=self.G.roster[k];q=x[g['boundary']].astype(float).mean(0)-cen[0];theta=float(np.arctan2(q[1],q[0]));span=self.L.sockets[k]['angularCells']*step*.5
   diff=adist(angle,theta);plateau=1-ease((diff-span)/(2.25*step));rib=np.exp(-.5*(diff/max(span*.68,.10))**2)
   target=oldtop+(self.target[k]-self.matureH[self.top])*r/self.rm*amount
   need(oldtop<target<.86*Hmax,'physical aperture within actual existing stem height')
   d0=target/oldtop;d1=(Hmax-target)/(Hmax-oldtop);m1=2*d0*d1/(d0+d1)
   zz=np.array([hermite(float(z),0.,oldtop,0.,target,d0,m1) if z<=oldtop else hermite(float(z),oldtop,Hmax,target,Hmax,m1,1.) for z in h[:self.fixed]])
   need((np.diff(np.r_[zz,Hmax])>0).all(),'physical monotonic root zone')
   weights.append(plateau[:self.fixed]);deltas.append(zz-h[:self.fixed]);ribs.append(rib[:self.fixed]*self.rib_peak[k]*r/self.rm*amount)
  w=np.array(weights);zz=np.asarray(deltas);den=np.maximum(w.sum(0),1.);disp=np.sum(w*zz[:,:,None],axis=0)/den;rib=np.max(ribs,axis=0)
  v=tube.copy()
  for j in range(1,self.fixed):
   v[j,:,2]+=disp[j]
   vec=tube[j,:,:2]-cen[j,:2];u=vec/np.maximum(np.linalg.norm(vec,axis=1)[:,None],1e-12)
   v[j,:,:2]+=u*(rib[j]*(1-h[j]/Hmax)**2*float(ease(h[j]/h[2])))[:,None]
  # Original shared buried host/sinker ring exactly intact.
  v[0]=tube[0];need(np.min(np.diff(v[:self.fixed+1,:,2],axis=0))>0.,'actual monotonic visible stem columns, no horizontal annular folds')
  y=x.copy();y[self.ids]=v[:self.fixed].reshape(-1,3).astype('<f4');record={}
  for k in self.keys:
   g=self.G.roster[k];delta=y[g['boundary']].astype(float)-x[g['boundary']].astype(float)
   gain1,gain2={'root/00':(.64,.26),'root/03':(.72,.31),'root/01':(.55,.18),'root/02':(.55,.18)}[k]
   y[g['first']]=(x[g['first']].astype(float)+gain1*delta).astype('<f4');y[g['second']]=(x[g['second']].astype(float)+gain2*delta).astype('<f4')
   info={'old_host_aperture_height_m':float(np.ptp(x[g['boundary'],2])),'new_host_aperture_height_m':float(np.ptp(y[g['boundary'],2])),'physical_root_first_shaft_height_m':float(np.ptp(x[g['shaft'],2])),'true_radial_rib_peak_m':self.rib_peak[k]*r/self.rm*amount}
   record[k]=info
  for k in self.keys+('c1-buried-sinker',):
   b,n,t=self.L[k];need(np.array_equal(x[b:b+n*len(t)],y[b:b+n*len(t)]),'actual existing shaft/sinker changed '+k)
  need(np.array_equal(x[self.protected],y[self.protected]) and np.array_equal(x[self.outside],y[self.outside]),'buried ring/outer geometry exact')
  return y,{'weight':amount,'root_physical_apertures':record}
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--private-raw',type=Path,required=True);p.add_argument('--leaf-replay',type=Path,required=True);p.add_argument('--wood-csv',type=Path,required=True);p.add_argument('--key-receipt',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.key_receipt.exists() and not a.out.exists(),'fresh physical source outcomes')
 S=a.root/'rising-sun-redbud';base=S/'revision-c3-9-true-root-collar-continuity';root_src=S/'revision-c3-10-1-aperture-root-crest/src';src=S/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src'
 W=J(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');need(H(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json')=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(a.wood_csv)==W['actualPerDateSparseSourceCSVSHA256'],'exact previous physically proven primary source')
 prior=J(a.leaf_replay);need(H(a.leaf_replay)=='48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa' and H(a.private_raw)==prior['actualDecodedLocalNativeRawSHA256'],'actual reconstructed raw source custody')
 old0={};wanted={v:int(k) for k,v in W['actualOldWoodSourceHashes'].items()};N=W['actualOriginalWoodSourceRows']
 with a.private_raw.open('rb') as fh,mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ) as m:
  i=12;need(m[:12]==b'BLENDER-v403','actual native raw format')
  while i+24<=len(m):
   c,z,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+z;need(p1<=len(m),'complete native block')
   if c==b'DATA' and z==N*12:
    fr=wanted.get(hashlib.sha256(m[p0:p1]).hexdigest())
    if fr is not None:old0[fr]=np.frombuffer(m[p0:p1],dtype='<f4').reshape(N,3).copy()
   if c==b'ENDB':need(p1==len(m),'native raw closure');break
   i=p1
 dates=W['actualOriginalSourceDates'];need(sorted(old0)==dates,'actual source all original 35 pose blocks')
 table=np.loadtxt(a.wood_csv,dtype='f8',delimiter=',',ndmin=2);old={}
 for fr in dates:
  x=old0[fr];v=table[table[:,0]==fr];idx=v[:,1].astype(int);y=x.copy();y[idx]=v[:,2:].astype('<f4');need(F(y)==W['actualNewWoodSourceHashes'][str(fr)],'exact earlier primary source shape');old[fr]=y
 del old0
 sys.path.insert(0,str(base/'src'));sys.path.insert(0,str(root_src))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry,exact_sat
 from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,redbud_wind_offsets
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);shape=Buttress(tree,L,G,old);T=G.T;TF=G.TF
 affected=[r for rows in org.values() for r in rows if r['owner']=='stem' and r['seat']<=shape.t[shape.fixed]];need(affected and max(min(float(r['drop']),float(r['end'])) for r in affected)<shape.started,'all original low stem living tissue releases before any new physical source deformation')
 v,tf,tr=exact_terrain_grid();need(F(v)=='543f0799fe2ef141b49f39a1a0871ebe2848c7b387d5f40b8c224189a7d9849b','original actual triangulated grade source')
 grade=ActualPolarGround(v,tf,tr)
 new={};records=[];allchanged=set()
 for fr,x in old.items():
  y,info=shape.apply(x,fr);changed=np.flatnonzero(np.any(x!=y,axis=1));allchanged.update(map(int,changed));records.append({'frame':fr,'old':F(x),'new':F(y),'changed':len(changed),'physical_source':info});new[fr]=y
 ch=np.asarray(sorted(allchanged),int);need(len(ch)>0,'physical rooted buttress body source must actually change')
 # True physical local metrics, not merely radial vertex displacements.
 before={};after={}
 for k in shape.keys:before[k]=G.metrics(k,old[282],282);after[k]=G.metrics(k,new[282],282)
 header={'kind':'V3 root00-root03 transition-specific root-sector-adaptive asymmetric four-buttress body/physical aperture source after exact earlier primary geometry, no historical native bytes restored','sameOriginalPrimaryWoodSourceCSV_sha256':H(a.wood_csv),'bodyShapeDates':records,'maturityStartSourceFrame':shape.started,'actualLowStemLivingReleaseLastFrame':max(min(float(r['drop']),float(r['end'])) for r in affected),'originalBuriedRingWholeShaftsSinkerAndAerialHostSocketsExact':True,'actualUniqueChangedVertices':len(ch),'eligibleScopeVertices':len(shape.scope),'outsideScopeVerticesExact':int(shape.outside.sum()),'actualMatureSharedRootCollarOriginalMetrics':before,'actualMatureSharedRootCollarCandidateMetrics':after,'nativeStarted':False}
 a.key_receipt.write_text(json.dumps(header,sort_keys=True,indent=2)+'\n');print('REDBUD_BUTTRESS_KEYS',H(a.key_receipt),len(ch),shape.target,flush=True)
 # Full actual native-derived old/new indexed triangle pair sweep with
 # conservative original wind bounds, no root-parent exception.
 allLoc=np.flatnonzero(np.isin(T,ch).any(1));gids={k:np.r_[G.roster[k]['boundary'],G.roster[k]['first'],G.roster[k]['second'],G.roster[k]['shaft']] for k in shape.keys}
 def ev(v,fr,ids=None):
  j=int(np.clip(np.searchsorted(dates,fr,'right')-1,0,len(dates)-1));k=min(j+1,len(dates)-1);w=0. if j==k else (fr-dates[j])/(dates[k]-dates[j]);z=v[1];x=v[dates[j]];y=v[dates[k]]
  if ids is not None:z=z[ids];x=x[ids];y=y[ids]
  return (z+(x-z)*np.float32(1-w)+(y-z)*np.float32(w)).astype('<f4')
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
 def wind(x,frame):return (x+redbud_wind_offsets(x,frame,sp['H'])).astype('<f4')
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if F(old[x])!=F(new[x]) or F(old[y])!=F(new[y])]+[(282,672)]
 result=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),*gids.values()]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);gmap={k:np.searchsorted(ids,v) for k,v in gids.items()};st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);end=(G.end[TF[pp[:,0]]],G.end[TF[pp[:,1]]]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   oldstatic=ev(old,f0,ids);newstatic=ev(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(oldstatic[A],oldstatic[B],allact),touching(newstatic[A],newstatic[B],allact))
  for fr in np.arange(f0,f1+.001,.5):
   act=(st[0]<=fr)&(st[1]<=fr)&(end[0]>fr)&(end[1]>fr)
   xr=oldstatic if static else ev(old,fr,ids);yr=newstatic if static else ev(new,fr,ids)
   ro,rn=(pre[0]&act,pre[1]&act) if static else (touching(xr[A],xr[B],act),touching(yr[A],yr[B],act))
   x=wind(xr,fr);y=wind(yr,fr);ow=touching(x[A],x[B],act);nw=touching(y[A],y[B],act)
   counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))];br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow);lost=[]
   for k,v in gmap.items():
    x0=x[v].astype(float);y0=y[v].astype(float);dx=x0[:,2]-grade(x0[:,0],x0[:,1]);dy=y0[:,2]-grade(y0[:,0],y0[:,1])
    if (dx>0).any() and (dx<0).any() and not ((dy>0).any() and (dy<0).any()):lost.append(k)
   if len(br) or len(bw) or lost:bad.append({'frame':float(fr),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'grade_loss':lost})
  result.append({'interval':[f0,f1],'original_actual_swept_triangle_pair_count':len(pp),'half_frame_samples':int(round((f1-f0)*2))+1,'old_new_rest_and_wind_pair_counts':counts,'actualNewUnintendedPairsOrGradeLoss':bad})
  print('INTERVAL',f0,f1,len(pp),len(bad),flush=True)
  if bad:break
 complete=len(result)==len(intervals) and all(not r['actualNewUnintendedPairsOrGradeLoss'] for r in result)
 receipt={**header,'physicalSourceKeysReceiptSHA256':H(a.key_receipt),'actualAllAffectedHalfFrameNoNewContactsOrGradeLoss':complete,'sourceIntervalWitnesses':result,'actualAllScheduledIntervals':intervals,'actualHalfFrameSamples':sum(r['half_frame_samples'] for r in result),'held':not complete,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('REDBUD_FOUR_BUTTRESS_SOURCE',H(a.out),complete,flush=True)
if __name__=='__main__':main()
