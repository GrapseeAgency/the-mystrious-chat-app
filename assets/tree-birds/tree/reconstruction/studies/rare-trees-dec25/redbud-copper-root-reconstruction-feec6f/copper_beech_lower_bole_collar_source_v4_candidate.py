#!/usr/bin/env python3
"""Fagus sylvatica 'Purpurea': quiet, smooth lower-bole cambial asymmetry
and measured aerial collar shoulder fairness on the actual independently
stock-reopened source-derived four-sector root master. Not Cercis scales.
All six primary root collars/shaft/terminal geometry, sinker and actual
first18 basal stem rings fixed. No new actors, geometry topology or clock.
Full actual owner material ring, true route-controlled wind, near-grade
and nonadjacent triangle contact checks before any native approval."""
import argparse,hashlib,json,math,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def unit(x):return x/max(np.linalg.norm(x),1e-15)
def interp(deck,fr,ids=None):
 dates=list(deck);j=int(np.clip(np.searchsorted(dates,fr,'right')-1,0,len(dates)-1));k=min(j+1,len(dates)-1);w=0. if j==k else (fr-dates[j])/(dates[k]-dates[j]);z=deck[dates[0]];x=deck[dates[j]];y=deck[dates[k]]
 if ids is not None:z=z[ids];x=x[ids];y=y[ids]
 return (z+(x-z)*np.float32(1-w)+(y-z)*np.float32(w)).astype('<f4')
def owner_ring(deck,tree,L,row,fr,cw):
 b,n,t=L[row['owner']];a=tree[row['owner']];r=max(cw.reach(a,fr),.00018);u=min(float(row['seat']),cw.reach(a,fr));v=cw.mapped(t,r);j=int(np.clip(np.searchsorted(v,u,'right')-1,0,len(v)-2));tau=float(np.clip((u-v[j])/max(v[j+1]-v[j],1e-15),0,1))
 return (1-tau)*deck[b+j*n:b+(j+1)*n].astype(float)+tau*deck[b+(j+1)*n:b+(j+2)*n].astype(float),j
def ray_edge(r,N):
 c=r.mean(0);d=r-c;n=len(r)
 if np.linalg.norm(N)<1e-9:return None,None,None
 A=unit(np.cross(d[0],d[n//4]));normal=unit(N-A*(N@A));V=np.cross(A,normal);X=d@normal;Y=d@V;Y1=np.roll(Y,-1);X1=np.roll(X,-1);den=Y1-Y;tt=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+tt*(X1-X);valid=(tt>=-1e-7)&(tt<=1+1e-7)&(hit>1e-12)
 need(valid.any(),'actual Fagus owner material edge inside cross-section');j=int(np.argmin(np.where(valid,hit,np.inf)));return j,float(np.clip(tt[j],0,1)),A
def seat_compare(old,new,tree,L,row,fr,cw):
 a,j=owner_ring(old,tree,L,row,fr,cw);b,k=owner_ring(new,tree,L,row,fr,cw);need(j==k,'same original Fagus ring bracket');N=np.asarray(row['normal'],float);ca=a.mean(0);cb=b.mean(0)
 edge,f,A=ray_edge(a,N)
 if edge is None:return float(np.linalg.norm(cb-ca)),0.,None
 n=len(a);j=(edge+1)%n;rad0=(a[edge]-ca)*(1-f)+(a[j]-ca)*f;rad1=(b[edge]-cb)*(1-f)+(b[j]-cb)*f
 pos0=ca+.97*rad0;pos1=cb+.97*rad1
 A1=unit(np.cross(b[0]-cb,b[n//4]-cb));N0=unit(rad0-A*(rad0@A));N1=unit(rad1-A1*(rad1@A1));B0=np.stack((N0,unit(np.cross(A,N0)),A),1);B1=np.stack((N1,unit(np.cross(A1,N1)),A1),1)
 # Re-evaluate actual material edge on updated polygon; radial inset
 # remains inside, not a surface proxy or moved leaf anchor.
 qedge,qfrac,_=ray_edge(b,rad1);hit=(b[qedge]-cb)*(1-qfrac)+(b[(qedge+1)%n]-cb)*qfrac;margin=float(hit@N1-(pos1-cb)@N1)
 return float(np.linalg.norm(pos1-pos0)),float(np.max(np.abs(B1@B0.T-np.eye(3)))),margin
def opposite_exact(a,b,delta):
 av=a.astype(float);bv=b.astype(float);d=delta.astype(float)
 s=np.maximum.reduce([np.abs(np.spacing(np.abs(a).astype('<f4'))),np.abs(np.spacing(np.abs(b).astype('<f4'))),np.abs(np.spacing(np.abs((av+d).astype('<f4')))),np.abs(np.spacing(np.abs((bv-d).astype('<f4'))))]).astype(float)
 step=np.maximum(s,2.**-30)
 for _ in range(5):
  q=np.rint(d/step)*step;y=(av+q).astype('<f4');z=(bv-q).astype('<f4')
  if (((y.astype(float)-av)+(z.astype(float)-bv))==0.).all():return y,z
  step*=2.
 return a.copy(),b.copy()
class FagusLowerBoleCollar:
 def __init__(self,tree,L,org,deck,cw,contact_protect):
  self.tree=tree;self.L=L;self.cw=cw;self.actors=[(g,i,r) for g,rows in org.items() for i,r in enumerate(rows) if r['owner']=='stem' and min(r['drop'],r['end'])>=226.]
  self.selected=tuple(k for k in ('arm/00','arm/01','arm/02','arm/03') if k in L.sockets);need(len(self.selected)==4,'original actual four lower primary aerial sockets')
  self.rootlocked=set();self.protected=set(map(int,contact_protect));self.contact_protected=set(map(int,contact_protect))
  for k,x in tree.items():
   if x.get('root'):
    b,n,t=L[k];self.rootlocked.update(range(b,b+n*len(t)))
    if k in L.sockets:
     q=L.sockets[k];self.rootlocked.update(map(int,q['boundary']))
     for r in q['transitionRings']:self.rootlocked.update(map(int,r))
  b,n,t=L['stem'];self.rootlocked.update(range(b,b+n*18));self.protected.update(self.rootlocked)
  for s in L.sockets.values():self.protected.update(map(int,s['boundary']))
  self.protected.update(b+n*j+i for j in range(len(t)) for i in (0,n//4))
  self.witness_roster=[]
  for f in np.arange(226.,282.001,.5):
   x=interp(deck,f)
   for g,i,r in self.actors:
    active=min(r['drop'],r['end'])>=282. if f==282. else r['birth']<=f<=min(r['drop'],r['end'])
    if not active:continue
    ring,j=owner_ring(x,tree,L,r,f,cw);e,_,_=ray_edge(ring,np.asarray(r['normal'],float))
    if e is not None:
     for z in (j,j+1):
      for q in (e-1,e,e+1,e+2):self.protected.add(b+n*z+q%n)
    self.witness_roster.append((g,i,float(f)))
  # Also exact original fractional actor material endpoints, protective
  # actual bracket sectors before constructing paired physical bole.
  for g,i,r in self.actors:
   for f in sorted(set((float(r['birth']),float(min(r['drop'],r['end']))))):
    if not 226.<=f<=282.:continue
    x=interp(deck,f);ring,j=owner_ring(x,tree,L,r,f,cw);e,_,_=ray_edge(ring,np.asarray(r['normal'],float))
    if e is not None:
     for z in (j,j+1):
      for q in (e-1,e,e+1,e+2):self.protected.add(b+n*z+q%n)
    self.witness_roster.append((g,i,f))
  self.witness_roster=sorted(set(self.witness_roster),key=lambda x:(x[2],x[0],x[1]))
  self.actor_by={(g,i):r for g,i,r in self.actors}
  ids=np.arange(b,b+n*len(t)).reshape(-1,n);v=deck[282][ids].astype(float);c=v.mean(1);rad=np.linalg.norm(v-c[:,None],axis=2).mean(1)
  # True four-sector root boundary fixed. Lower bole only, below
  # first aerial opening with two complete source-ring margins.
  first=min(tree[k]['seat'] for k in self.selected);upper=np.searchsorted(np.asarray(t),first-.028)-1
  allowed=np.asarray([[int(q) not in self.protected for q in ix] for ix in ids],bool);allowed[:18]=False;allowed[upper+1:]=False
  # Fagus smooth silver-grey cambium: asymmetric low-amplitude broad
  # oval sweep derived from the actual mature ring principal direction;
  # no narrow longitudinal scale ridges or repeated artificial bands.
  theta=np.arange(n)*math.tau/n;pat=np.zeros_like(rad[:,None]+theta[None,:]);pairs=[]
  for j in range(18,upper+1):
   off=v[j]-c[j];cov=off[:,:2].T@off[:,:2];w,U=np.linalg.eigh(cov);major=U[:,-1]
   r0=unit(off[0,:2]);r1=unit(off[n//4,:2]);orientation=math.atan2(float(major@r1),float(major@r0))
   smooth_bole=float(ease((j-17)/3.))*float(ease((upper+1-j)/3.))
   # Two broad gentle cambial lobes, phase drifts with the measured
   # principal direction and slowly along bole age, retaining broad form.
   ang=theta-orientation-.12*math.sin(j*.19)
   shape=.79*np.cos(2*ang)+.21*np.cos(4*ang+.4*math.sin(j*.14))
   amp=min(.0120,rad[j]*.0180)*smooth_bole
   available=[i for i in range(n//2) if allowed[j,i] and allowed[j,i+n//2]]
   # Broad but sparse coherent arcs around measured major/minor lobes.
   # Avoid a blanket microscopic displacement across all trunk surfaces.
   for i in available:
    if abs(shape[i])<.28:continue
    # Gradual local support instead of sharp patch edges around material
    # seats: use actual angular distance to the nearest protected vertex.
    def distance(q):
     return min((min((q-z)%n,(z-q)%n) for z in range(n) if not allowed[j,z]),default=n//2)
    taper=float(ease(min(distance(i),distance(i+n//2))/3.))
    if taper<=0.:continue
    pat[j,i]=amp*shape[i]*taper;pat[j,i+n//2]=amp*shape[i]*taper
    pairs.append((j,i,i+n//2))
  self.ids=ids;self.pattern=pat;self.pairs=np.asarray(pairs,int).reshape(-1,3);self.rad=rad
  self.transitions={};self.collar_measured={}
  for k in self.selected:
   sock=L.sockets[k];boundary=deck[282][np.asarray(sock['boundary'],int)].astype(float);ch,nc,_=L[k];shaft=deck[282][ch:ch+nc].astype(float)
   u=np.arange(len(boundary))*nc/len(boundary);i=np.floor(u).astype(int);q=(u-i)[:,None];end=shaft[i]*(1-q)+shaft[(i+1)%nc]*q
   R=float(np.linalg.norm(shaft-shaft.mean(0),axis=1).mean())
   self.collar_measured[k]={'actualChildShaftMeanRadiusM':R,'actualHostApertureHeightM':float(np.ptp(boundary[:,2])),'actualTransitionCount':len(boundary)}
   for ii,indices in enumerate(sock['transitionRings']):
    ix=np.asarray(indices,int);v0=deck[282][ix].astype(float);cen=v0.mean(0);d=v0-cen;rr=np.linalg.norm(d,axis=1);normal=d/np.maximum(rr[:,None],1e-15);f=(ii+1)/3.;chord=(1-f)*boundary+f*end
    residual=np.sum((v0-chord)*normal,axis=1)
    # Correct *measured* outward outliers against each real neighboring
    # shoulder sector, not flattening the whole biological saddle.
    local=(np.roll(residual,1)+np.roll(residual,-1))*.5;excess=residual-local
    corr=np.clip(-.140*excess,-min(.0045,R*.014),min(.00225,R*.007))
    corr*=np.asarray([int(i) not in self.protected for i in ix])
    self.transitions[(k,ii)]=(ix,corr,rr.mean(),residual)
  self.scope=np.unique(np.r_[ids[pat!=0],*[ix[corr!=0] for ix,corr,_,_ in self.transitions.values()]])
  self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
  need(len(self.scope)>0 and not set(map(int,self.scope))&self.protected,'complete exact original root, material and host-lock scope')
 def apply(self,x,fr):
  y=x.copy();age=float(ease((fr-226.)/56.))
  if age<=0.:return y,age
  v=x[self.ids];c=v.astype(float).mean(1)
  for j,i,k in self.pairs:
   a,b=v[j,i],v[j,k];axis=unit(a.astype(float)-b.astype(float));r=np.linalg.norm(v[j].astype(float)-c[j],axis=1).mean();factor=min(1.,r/max(self.rad[j],1e-8));d=(self.pattern[j,i]+self.pattern[j,k])*.5*factor*age
   p,q=opposite_exact(a,b,axis*d);y[self.ids[j,i]]=p;y[self.ids[j,k]]=q
  need(np.array_equal(y[self.ids].astype(float).sum(1),v.astype(float).sum(1)),'all actual bole ring center sums exact')
  for (k,j),(ix,corr,rad,_) in self.transitions.items():
   a=x[ix].astype(float);d=a-a.mean(0);rr=np.linalg.norm(d,axis=1);factor=min(1.,float(rr.mean())/max(rad,1e-8));y[ix]=(a+d/np.maximum(rr[:,None],1e-15)*(corr*factor*age)[:,None]).astype('<f4')
  need(np.array_equal(y[self.outside],x[self.outside]),'actual exact original complete outside geometry, including entire roots')
  return y,age
def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh source proof')
 from build_root_clear_near_groundcover_source_v3 import model,read_keys
 old,faces,terrain,grade,proof,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None))
 need(H(proof)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual complete four-sector root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 base=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 failed=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V1.json'
 need(H(failed)=='dd9872eb3acd2c04d2c1578e5f9006c0d7d236315d5e197e887cf0f4a94b0c44','actual preserved prior V1 failed contact proof')
 fb=J(failed);need(fb['held'] and not fb['actualAllAffectedRestWindGradeAndContactClear'],'actual prior rejected source')
 f2=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V2.json'
 need(H(f2)=='376725a44129c0c41be29cd232a5f24429cc10bc2c92f5745b0475e4663ba90f','actual preserved prior V2 late contact proof')
 fb2=J(f2);need(fb2['held'] and not fb2['actualAllAffectedRestWindGradeAndContactClear'],'actual second rejected source')
 badtri=sorted({i for g in (fb,fb2) for r in g['actualContactIntervalWitnesses'] for z in r['newContactOrGradeIssues'] for name in ('new_rest_pairs','new_wind_pairs') for pair in z[name] for i in pair})
 badverts=np.unique(T[np.asarray(badtri,int)].ravel());contact_protect=np.unique(T[np.isin(T,badverts).any(1)].ravel())
 shape=FagusLowerBoleCollar(tree,L,org,old,cw,contact_protect)
 wpol=J(base/'TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,wpol['actualWindRiskAxes']);route=routes.wood_route;need(F(route)==wpol['exactWoodRouteFieldSHA256'],'actual original Copper full routing field')
 controls=read_keys(a.raw,wpol['exactControlPoseHashes'],114);need(all(F(q)==wpol['exactControlPoseHashes'][str(f)] for f,q in controls.items()),'all original actual stored wind control source keys')
 # Neither selected low stem nor lower trunk collar can alter any
 # distal control axis or its parent material source.
 ctrl=set()
 for k in routes.targets:
  for j in (k,tree[k]['host']):
   b,n,t=L[j];ctrl.update(range(b,b+n*len(t)))
 need(not set(map(int,shape.scope))&ctrl and np.all(route[shape.scope]==0.),'all actual control-owner source rings and routing exact')
 new={};keys=[];changed=set()
 for fr,x in old.items():
  y,w=shape.apply(x,fr);ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));keys.append({'frame':fr,'old':F(x),'new':F(y),'actualChangedRows':len(ii),'actualSmoothMaturityWeight':w});new[fr]=y
 ch=np.asarray(sorted(changed),int);need(len(ch)>0 and not set(map(int,ch))&shape.rootlocked,'actual entire four-sector roots unchanged')
 print('FAGUS_PHYSICAL_SOURCE_KEYS',len(ch),len(shape.pairs),F(new[282]),flush=True)
 # All actual original stem owner material seats over affected half-frame
 # and exact fractional source clock, plus mature seasonal owner seats.
 maxseat=maxrot=0.;minmargin=float('inf');bad=[];current=None
 for g,i,f in shape.witness_roster:
  if current!=f:x=interp(old,f);y=interp(new,f);current=f
  d,r,m=seat_compare(x,y,tree,L,shape.actor_by[g,i],f,cw);maxseat=max(maxseat,d);maxrot=max(maxrot,r)
  if m is not None:minmargin=min(minmargin,m)
  if d>2e-7 or r>1e-5 or (m is not None and m<=0.):bad.append((g,i,f,d,r,m))
 print('FAGUS_ACTUAL_STEM_MATERIAL_SEATS',len(shape.witness_roster),maxseat,maxrot,len(bad),flush=True)
 if bad:
  a.out.write_text(json.dumps({'kind':'Held actual Copper Fagus lower bole actor physical seats','actorWitnessCount':len(shape.witness_roster),'actualMaximumMaterialSeatErrorM':maxseat,'actualMaximumOrientationComponentError':maxrot,'failedCases':bad,'held':True,'nativeStarted':False},sort_keys=True,indent=2)+'\n');return
 # Every non-stem owner axis ring vertex is exact at every pose (collar
 # transition rings are distinct from owner axis source); detached leaf
 # paired owner/host station fields and persistent annual tissue unchanged.
 axis_ids=np.concatenate([np.arange(b,b+n*len(t)) for k,(b,n,t) in L.items() if k!='stem'])
 need(not set(map(int,axis_ids))&set(ch.tolist()),'all aerial and root owner source axes exact')
 allLoc=np.flatnonzero(np.isin(T,ch).any(1));dates=list(old)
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
 def wind(x,frame,ids):return (x+(wind_offsets(x,frame)+route_residual(interp(controls,frame),frame)[route[ids].astype(int)])).astype('<f4')
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if F(old[x])!=F(new[x]) or F(old[y])!=F(new[y])]+[(282,672)]
 result=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),ch]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);ci=np.searchsorted(ids,ch);st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);end=(G.end[TF[pp[:,0]],],G.end[TF[pp[:,1]],]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   ox=interp(old,f0,ids);ny=interp(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(ox[A],ox[B],allact),touching(ny[A],ny[B],allact))
  for fr in np.arange(f0,f1+.001,.5):
   active=(st[0]<=fr)&(st[1]<=fr)&(end[0]>fr)&(end[1]>fr)
   xr=ox if static else interp(old,fr,ids);yr=ny if static else interp(new,fr,ids);ro,rn=(pre[0]&active,pre[1]&active) if static else (touching(xr[A],xr[B],active),touching(yr[A],yr[B],active))
   x=wind(xr,fr,ids);y=wind(yr,fr,ids);ow=touching(x[A],x[B],active);nw=touching(y[A],y[B],active)
   counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))];br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow)
   oldgrade=x[ci,2]-grade(x[ci,0],x[ci,1]);newgrade=y[ci,2]-grade(y[ci,0],y[ci,1]);gb=int(np.count_nonzero((oldgrade>=0)!=(newgrade>=0)))
   if len(br) or len(bw) or gb:bad.append({'frame':float(fr),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'grade_sign_changes':gb})
  result.append({'interval':[f0,f1],'actualSweptNonadjacentPairs':len(pp),'half_frames':int(round((f1-f0)*2))+1,'oldNewRestWindCounts':counts,'newContactOrGradeIssues':bad});print('FAGUS_COLLAR_CONTACT_INTERVAL',f0,f1,len(pp),len(bad),flush=True)
  if bad:break
 complete=len(result)==len(intervals) and all(not x['newContactOrGradeIssues'] for x in result);delta=np.linalg.norm((new[282]-old[282])[ch].astype(float),axis=1)
 out={'kind':'Actual source-derived V4 stronger coherent Fagus mature cambial asymmetry, gradual angular falloff around locked material seats and measured primary collar angular shoulder correction; existing four-sector root exact; no native optical acceptance','actualParentFourSectorSourceProofSHA256':H(proof),'actualPreservedRejectedV1SourceProofSHA256':H(failed),'actualPreservedRejectedV2SourceProofSHA256':H(f2),'actualV1V2ConflictTriangleIDs':badtri,'actualConflictAndOneHopProtectedPoints':len(contact_protect),'newShapeKeyHashes':keys,'actualChangedUniqueWoodPoints':len(ch),'actualChangedBolePoints':len(set(ch.tolist())&set(shape.ids.ravel().tolist())),'actualOriginalCompleteRootLockedPoints':len(shape.rootlocked),'actualAllOtherAerialRootOwnerAxisRingGeometryExact':True,'actualAllOriginalWindRouteControlCoordinatesExact':True,'actualProtectedPointCount':len(shape.protected),'actualOutsideGeometryExact':int(shape.outside.sum()),'actualMeasuredCollarGeometry':shape.collar_measured,'actualMatureDisplacementMm':[float(delta.min() *1000),float(np.median(delta)*1000),float(delta.max()*1000)],'actualOriginalStemMaterialActorWitnessCount':len(shape.witness_roster),'actualMaximumMaterialSeatErrorM':maxseat,'actualMaximumMaterialOrientationComponentError':maxrot,'actualMinimumPhysicalRingInsideMarginM':minmargin if np.isfinite(minmargin) else None,'actualAllAffectedRestWindGradeAndContactClear':complete,'actualHalfFrameSamples':sum(r['half_frames'] for r in result),'actualContactIntervalWitnesses':result,'earlyJuvenileSmoothSkinExact':True,'matureReliefSourceStartFrame':226,'held':not complete,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('FAGUS_PHYSICAL_LOWER_BOLE_COLLAR_SOURCE',H(a.out),complete,flush=True)
if __name__=='__main__':main()
