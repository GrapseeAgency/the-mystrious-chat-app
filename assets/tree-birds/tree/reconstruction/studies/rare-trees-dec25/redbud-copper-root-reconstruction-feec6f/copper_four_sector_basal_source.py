#!/usr/bin/env python3
"""Fresh Copper Beech basal-cambium source continuation after the cloud reset.
Reconstruct exact complete C2.9 + C2.11.1 root material deck. The older
six-sector V4 formed new interkey contacts; this new candidate confines
physical flare transport to four root sectors and leaves the vulnerable
00/05 actual apertures, all shaft/terminal vertices and central sinker
unchanged. Same growth, wind, source owners and true original ground.
This is source engineering only, never a native launch.
"""
import argparse,hashlib,json,sys,time,math
from pathlib import Path
import numpy as np
from replay_surviving_root_source_v2 import BASES,verify_base,rebuild,apply_copper,f
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def ease(q):
 x=np.clip(q,0.,1.);return x*x*(3.-2.*x)
def hermite(x,x0,x1,y0,y1,m0,m1):
 t=(x-x0)/(x1-x0)
 return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*m0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*m1
def angular_dist(a,b):return np.abs(np.arctan2(np.sin(a-b),np.cos(a-b)))
def ground_source(cw,ActualPolarGround):
 radii=np.r_[np.linspace(.035,3.,55),np.geomspace(3.12,26.,26),np.geomspace(26.6,632.,36)];N=126
 v=[(0.,0.,cw.ground_grade('copper-beech',0,0))];faces=[]
 for r in radii:
  for k in range(N):
   t=math.tau*k/N;x,y=float(r*math.cos(t)),float(r*math.sin(t));v.append((x,y,cw.ground_grade('copper-beech',x,y)))
 for k in range(N):faces.append((0,k+1,(k+1)%N+1))
 for i in range(len(radii)-1):
  b=1+i*N;e=b+N
  for j in range(N):
   k=(j+1)%N;faces.append((b+j,e+j,e+k,b+k))
 v=np.asarray(v,dtype='<f4');need(f(v)=='3845335b016dd01e0aeef48670ff278ca9a95146629a506d7fc66cee6abadfc2','actual original Copper triangulated terrain coordinates')
 return ActualPolarGround(v,faces,radii)
class FourSector:
 def __init__(self,tree,L,G,base):
  self.tree=tree;self.L=L;self.G=G;self.base=base
  self.keys=tuple(sorted(G.roster));need(self.keys==tuple('root/%02d'%i for i in range(6)),'six true root apertures')
  self.selected=tuple(k for k in self.keys if k not in ('root/00','root/05'))
  self.protected=tuple(k for k in self.keys if k not in self.selected)
  self.b,self.n,self.rings=L['stem'];self.fixed=18;self.top=4
  self.ids=np.arange(self.b,self.b+self.fixed*self.n)
  self.protect_ids=np.unique(np.r_[self.ids[:self.n],*[G.roster[k]['boundary'] for k in self.protected]])
  self.scope=np.unique(np.r_[self.ids,*[G.roster[k]['moved'] for k in self.selected]])
  self.outside=np.ones(len(base[282]),bool);self.outside[self.scope]=False
  self.exact_stem_mask=np.isin(self.ids,self.protect_ids).reshape(self.fixed,self.n)
  self.r0=self.stem(base[138])[3];self.rm=self.stem(base[282])[3];self.matureH=self.stem(base[282])[2]
 def stem(self,x):
  b,n,t=self.L['stem'];tube=x[b:b+n*len(t)].astype(float).reshape(-1,n,3);c=tube.mean(1);h=c[:,2]-c[0,2];r=float(np.linalg.norm(tube[0,:,:2]-c[0,:2],axis=1).mean());return tube,c,h,r
 def apply(self,x,frame):
  tube,cen,h,rad=self.stem(x);weight=float(ease((rad-self.r0)/(self.rm-self.r0))) if frame>138 else 0.
  if weight==0.:return x.copy(),{'weight':0.,'root_sector_metrics':{}}
  # Measured real cambial age, not sudden chronological activation.
  h0=h[self.top];Hmax=h[self.fixed];target=h0+(.21-self.matureH[self.top])*rad/self.rm*weight;radial=.025*rad/self.rm*weight
  need(h0<target<Hmax*.85 and (np.diff(h[:self.fixed+1])>0).all(),'physical aperture height bound')
  d0=target/h0;d1=(Hmax-target)/(Hmax-h0);m1=2*d0*d1/(d0+d1)
  z=np.asarray([hermite(float(s),0.,h0,0.,target,d0,m1) if s<=h0 else hermite(float(s),h0,Hmax,target,Hmax,m1,1.) for s in h[:self.fixed]])
  need((np.diff(np.r_[z,Hmax])>0).all(),'actual stem height monotonicity')
  angle=np.arctan2(tube[:,:,1]-cen[:,None,1],tube[:,:,0]-cen[:,None,0]);radius={};theta={};span={}
  for k in self.keys:
   g=self.G.roster[k];b0,n0,t0=self.L[k];s=x[b0:b0+n0].astype(float);radius[k]=float(np.linalg.norm(s-s.mean(0),axis=1).max())
   r=x[g['boundary']].astype(float).mean(0)-cen[0];theta[k]=float(np.arctan2(r[1],r[0]));span[k]=self.L.sockets[k]['angularCells']*math.tau/self.n*.5
  rib=np.zeros_like(angle);plateau=np.zeros_like(angle);protect=np.ones_like(angle);step=math.tau/self.n
  for k in self.selected:
   diff=angular_dist(angle,theta[k]);rib=np.maximum(rib,np.exp(-.5*(diff/max(span[k]*.70,.10))**2)*radius[k]/max(radius.values()))
   plateau=np.maximum(plateau,1-ease((diff-span[k])/(2*step)))
  for k in self.protected:
   # Taper the physical field all the way down across every vulnerable old
   # aperture and one additional real angular cell, across the same rings.
   diff=angular_dist(angle,theta[k]);protect=np.minimum(protect,ease((diff-span[k]-step)/(2*step)))
  rib*=protect;plateau*=protect
  y=x.copy();v=tube.copy()
  for j in range(self.fixed):
   v[j,:,2]+=plateau[j]*(z[j]-h[j]);vec=tube[j,:,:2]-cen[j,:2];uv=vec/np.maximum(np.linalg.norm(vec,axis=1)[:,None],1e-12)
   v[j,:,:2]+=uv*(rib[j]*radial*(1-h[j]/Hmax)**2*float(ease(h[j]/h[2])))[:,None]
  v[:self.fixed][self.exact_stem_mask]=tube[:self.fixed][self.exact_stem_mask]
  y[self.ids]=v[:self.fixed].reshape(-1,3).astype('<f4')
  result={}
  for k in self.selected:
   g=self.G.roster[k];delta=y[g['boundary']].astype(float)-x[g['boundary']].astype(float)
   # Feed true host surface motion into both original shared transition
   # rings, tapering to the untouched first physical root shaft.
   y[g['first']]=(x[g['first']].astype(float)+.5*delta).astype('<f4');y[g['second']]=(x[g['second']].astype(float)+.15*delta).astype('<f4')
   result[k]={'old_host_aperture_height_m':float(np.ptp(x[g['boundary'],2])),'new_host_aperture_height_m':float(np.ptp(y[g['boundary'],2])),'old_root_first_shaft_height_m':float(np.ptp(x[g['shaft'],2]))}
  for k in self.protected:
   g=self.G.roster[k];ii=np.r_[g['boundary'],g['moved']];need(np.array_equal(x[ii],y[ii]),'protected root sector moved '+k)
  need(np.array_equal(y[self.outside],x[self.outside]),'outside four-sector source changed')
  for k in self.keys+('c1-buried-sinker',):
   b,n,tr=self.L[k];need(np.array_equal(x[b:b+n*len(tr)],y[b:b+n*len(tr)]),'original whole shaft/sinker source changed '+k)
  need(np.array_equal(x[self.protect_ids],y[self.protect_ids]),'original buried ring and protected source aperture')
  return y,{'weight':weight,'radial_rib_m':radial,'desired_top_stem_ring_height_m':target,'root_sector_metrics':result}
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--key-receipt',type=Path,required=True);a=p.parse_args();need(not a.out.exists() and not a.key_receipt.exists(),'fresh source receipts only')
 sp='copper-beech';d,m=BASES[sp];base=a.root/sp/d;verify_base(base,m)
 cw,tree,faces,meta,L,states,deck=rebuild(sp,base);old,root_receipt=apply_copper(a.root,cw,tree,faces,meta,L,states,deck);del deck
 need(H(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py')=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','source triangle SAT module')
 need(H(a.root/'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src/leaf_mass_contact.py')=='ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a','original polar grade')
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-10-1-aperture-root-crest/src'));from leaf_mass_contact import ActualPolarGround
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 gp=ground_source(cw,ActualPolarGround)
 G=RootCollarGeometry(tree,L,faces);shape=FourSector(tree,L,G,old);dates=list(old);T=G.T;TF=G.TF
 # Existing true measured juvenile leaves must finish release before any
 # low stem change; no movement of living original root-owned organs.
 _,bs=cw.grow_tree(sp);groups=cw.org(sp,cw.SPECS[sp],tree);affected=[r for rows in groups.values() for r in rows if r['owner']=='stem' and r['seat']<=shape.rings[shape.fixed]]
 need(affected and max(float(r['drop']) for r in affected)<138,'living low-stem material must stay fixed before actual release')
 wpol=J(base/'src/TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,wpol['actualWindRiskAxes']);route=routes.wood_route
 need(f(route)==wpol['exactWoodRouteFieldSHA256'],'original wind route hash')
 controls={frame:routes.control(old[frame],states[frame]) for frame in dates}
 need(all(f(v)==wpol['exactControlPoseHashes'][str(frame)] for frame,v in controls.items()),'actual original physical wind controls')
 new={};record=[];allchanged=set()
 for frame,x in old.items():
  y,info=shape.apply(x,frame);need(np.array_equal(routes.control(y,states[frame]),controls[frame]),'original wind references moved')
  c=np.flatnonzero(np.any(x!=y,axis=1));allchanged.update(map(int,c));record.append({'frame':frame,'old':f(x),'new':f(y),'changed':len(c),'physical':info});new[frame]=y
 changed=np.array(sorted(allchanged),int);need(len(changed)>0,'real physical shape must change')
 header={'kind':'Fresh independent four-sector physical basal source candidate reconstructed after reset; exact root baseline retained; source-only until full contact gate','dates':dates,'selected':shape.selected,'protected':shape.protected,'scope_vertices':len(shape.scope),'actualChangedUniqueVertices':len(changed),'allOutsideScopeVerticesExact':int(shape.outside.sum()),'lastActualLowStemOrganRelease':max(float(r['drop']) for r in affected),'newRootFlareDateRecords':record,'allOriginalWindControlsExact':True,'centralStemRingAndWholeRootShaftsAndTerminalsExact':True,'nativeStarted':False}
 a.key_receipt.write_text(json.dumps(header,sort_keys=True,indent=2)+'\n');print('KEY_SOURCE',H(a.key_receipt),len(changed),flush=True)
 # Conservative swept pair enumeration across full exact native-key
 # interpolation and analytic original wind, no direct-parent exemptions.
 allLoc=np.flatnonzero(np.isin(T,changed).any(1));gids={k:np.r_[G.roster[k]['boundary'],G.roster[k]['first'],G.roster[k]['second'],G.roster[k]['shaft']] for k in shape.keys}
 def interp(v,frame,ids=None):
  i=max(0,min(len(dates)-1,int(np.searchsorted(dates,frame,'right')-1)));j=min(i+1,len(dates)-1);u=0. if i==j else (frame-dates[i])/(dates[j]-dates[i]);z=v[dates[0]];x=v[dates[i]];y=v[dates[j]]
  if ids is not None:z=z[ids];x=x[ids];y=y[ids]
  return (z+(x-z)*np.float32(1-u)+(y-z)*np.float32(u)).astype('<f4')
 def pairs(f0,f1):
  d0=min(dates[-1],f0);d1=min(dates[-1],f1);lo=np.minimum(np.minimum(old[d0],old[d1]),np.minimum(new[d0],new[d1])).astype(float);hi=np.maximum(np.maximum(old[d0],old[d1]),np.maximum(new[d0],new[d1])).astype(float)
  lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((d0-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008));w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6;lo-=w;hi+=w
  TL=lo[T].min(1);TH=hi[T].max(1);active=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allLoc[active[allLoc]]
  lower=TL[loc].min(0);upper=TH[loc].max(0);near=np.flatnonzero(active&((TL<=upper)&(TH>=lower)).all(1));answer=[]
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));u=loc[u+i];v=near[v];keep=~np.any(T[u,:,None]==T[v,None,:],axis=(1,2));answer.extend(np.sort(np.stack((u[keep],v[keep]),1),axis=1).tolist())
  return np.unique(np.asarray(answer,int).reshape(-1,2),axis=0)
 def touching(x,y,active):
  lo=x.min(1);hi=x.max(1);lb=y.min(1);hb=y.max(1);take=np.flatnonzero(active&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(x),bool)
  if len(take):result[take]=exact_sat(x[take].astype(float),y[take].astype(float))
  return result
 def wind(x,frame,ids):
  return (x+(wind_offsets(x,frame)+route_residual(interp(controls,frame),frame)[route[ids].astype(int)])).astype('<f4')
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if f(old[x])!=f(new[x]) or f(old[y])!=f(new[y])]+[(282,672)]
 result=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),*gids.values()]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);gmap={k:np.searchsorted(ids,v) for k,v in gids.items()};st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);end=(G.end[TF[pp[:,0]]],G.end[TF[pp[:,1]]]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   oldstatic=interp(old,f0,ids);newstatic=interp(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(oldstatic[A],oldstatic[B],allact),touching(newstatic[A],newstatic[B],allact))
  for frame in np.arange(f0,f1+.001,.5):
   active=(st[0]<=frame)&(st[1]<=frame)&(end[0]>frame)&(end[1]>frame)
   xr=oldstatic if static else interp(old,frame,ids);yr=newstatic if static else interp(new,frame,ids)
   ro,rn=(pre[0]&active,pre[1]&active) if static else (touching(xr[A],xr[B],active),touching(yr[A],yr[B],active))
   x=wind(xr,frame,ids);y=wind(yr,frame,ids);ow=touching(x[A],x[B],active);nw=touching(y[A],y[B],active)
   counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))];br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow);lost=[]
   for k,v in gmap.items():
    x0=x[v].astype(float);y0=y[v].astype(float);dx=x0[:,2]-gp(x0[:,0],x0[:,1]);dy=y0[:,2]-gp(y0[:,0],y0[:,1])
    if (dx>0).any() and (dx<0).any() and not ((dy>0).any() and (dy<0).any()):lost.append(k)
   if len(br) or len(bw) or lost:bad.append({'frame':float(frame),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'grade_loss':lost})
  result.append({'interval':[f0,f1],'swept_nonadjacent_triangle_pairs':len(pp),'half_frames':int(round((f1-f0)*2))+1,'old_new_rest_and_wind_pair_counts':counts,'new_unintended_pairs_or_grade_loss':bad})
  print('INTERVAL',f0,f1,'pair',len(pp),'bad_frames',len(bad),flush=True)
  if bad:break # Preserve genuine failure as HOLD before further candidate work.
 passall=len(result)==len(intervals) and all(not r['new_unintended_pairs_or_grade_loss'] for r in result)
 receipt={**header,'fullSourceKeyReceiptSHA256':H(a.key_receipt),'allSourceHalfFrameContactsClear':passall,'sourceHalfFrameWitnessIntervals':result,'allScheduledIntervals':intervals,'allHalfFrameSamples':sum(r['half_frames'] for r in result),'held':not passall,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('FOUR_SECTOR_SOURCE',H(a.out),passall,flush=True)
if __name__=='__main__':main()
