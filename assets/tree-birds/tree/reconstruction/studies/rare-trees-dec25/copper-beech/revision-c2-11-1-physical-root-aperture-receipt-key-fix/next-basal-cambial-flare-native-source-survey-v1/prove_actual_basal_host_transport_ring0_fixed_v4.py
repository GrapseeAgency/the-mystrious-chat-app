#!/usr/bin/env python3
"""Exact stock-passed current body root source with physically preserved ring0/central buried sinker, new mature actual basal
aperture transport selected from collision-clear V3; gate by true original
cambial radius after last actual low stem leaf release. No native launch."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
pilot=Q/'ACTUAL-COPPER-INTEGRATED-BASAL-HOST-MATERIAL-TRANSPORT-MATURE-SOURCE-PILOT-V3.json';assert H(pilot)=='50063963f437d3840d6b14191201734acb2127c4599143fb4f0af6be0ed8c88e';p=J(pilot)
selected=next(v for v in p['actualStrictMatureCandidates'] if v['actualMatureTopStemRingTargetHeightM']==.21 and v['actualPeakRadialRibDisplacementM']==.025 and v['actualRootLoftMode']==.5 and v['actualRootAngularCorrespondence']==.15)
stock=next((D/'proof-native-physical-root-v11-1').glob('*.json'));assert H(stock)=='805c01e25c8a17da93d575481586f6f4d3cc2dc6953e486217d7dd52579f1338';s=J(stock)
P=B/'revision-c2-9-persistent-spray-wood-node-leaves/actual-native-primary-root-aperture-study-v1/audit_actual_c29_root_full_continuous_checkpointed_v2.py';old=B/'revision-c2-11-physical-root-aperture-local-continuity';assert H(P)==H(old/'proof'/P.name)
ns={'__file__':str(P),'__name__':'pure_exact_current_basal_age_crest_setup'};exec(compile(P.read_text().split('def smooth(t):')[0],str(P),'exec'),ns)
a=ns['a'];L=ns['L'];G=ns['G'];C=ns['C'];grade=ns['grade'];dates=ns['dates'];route=ns['route'];controls=ns['controls'];F=ns['F'];from host_wind_routes import deformed
from root_collar_fairing import exact_sat
policy=J(D/'src/PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json');rid=np.asarray(policy['actualSourceLocalOriginalVertexIndices'],int);rootrows=np.loadtxt(D/'src/ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv',dtype='<f4',delimiter=',',ndmin=2).reshape(len(dates),len(rid),3)
base={}
for j,f in enumerate(dates):
 x=ns['deck'][f].copy();x[rid]=rootrows[j];assert F(x)==s['actualNewStoredShapeHashesByDate'][str(f)];base[f]=x
b,n,t=L['stem'];fixed=18;top=4;stemids=np.arange(b,b+fixed*n)
keys=sorted(k for k in G.roster if L.sockets[k]['host']=='stem' and a[k]['root']);assert len(keys)==6
scope=np.unique(np.r_[stemids,*[np.r_[G.roster[k]['first'],G.roster[k]['second']] for k in keys]])
outside=np.ones(len(base[282]),bool);outside[scope]=False
survey=J(Q/'ACTUAL-COPPER-CURRENT-BASAL-STEM-ROOT-GRADE-SOURCE-SURVEY.json');owned=[v for v in survey['actualOriginalStemOwnedOrganSourceRows'] if v['exactOriginalSourceBranchSeat']<=float(t[fixed])];assert max(v['originalDrop'] for v in owned)==122.39709538432926
for f in dates:
 st=C.roots_at(a,f);q=ns['h'].source_targets(st);target={i for v in q for i in [*range(v['parentBase'],v['parentBase']+12),*range(v['childBase'],v['childBase']+6)]};assert not target.intersection(scope);assert np.array_equal(ns['h'].control(base[f],st),controls[f])
def stem_data(v):
 tube=v[b:b+n*len(t)].astype(float).reshape(-1,n,3);cen=tube.mean(1);h=cen[:,2]-cen[0,2];rad=float(np.linalg.norm(tube[0,:,:2]-cen[0,:2],axis=1).mean());return tube,cen,h,rad
_,_,matureH,matureRad=stem_data(base[282]);_,_,_,startRad=stem_data(base[138]);assert matureRad>startRad>0
def smooth(z):z=float(np.clip(z,0.,1.));return z*z*(3-2*z)
def hermite(x,x0,x1,y0,y1,m0,m1):
 t=(x-x0)/(x1-x0);return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*m0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*m1
def apply(x,f,amount0=None):
 tube,cen,h,rad=stem_data(x);amount=smooth((rad-startRad)/(matureRad-startRad)) if f>138 else 0.
 if amount0 is not None:amount=min(amount,amount0)
 if amount==0:return x.copy(),{'actualPhysicalBasalRadiusRelativeToMature':rad/matureRad,'actualBodyRootFlareWeight':amount,'actualCurrentOldBasalStemGeometryExact':True}
 Hmax=h[fixed];h0=h[top];assert (np.diff(h[:fixed+1])>0).all()
 # Physical aperture height increase proportional to actual growing stem
 # radius, no correction until after all relevant original nursery leaves.
 target=h0+(.21-matureH[top])*rad/matureRad*amount;radial=.025*rad/matureRad*amount
 if not (h0<target<Hmax*.85):return None,{'actualPhysicalCandidateHeld':'actual root aperture insufficient real stem height','target':target,'availableH':Hmax}
 d0=target/h0;d1=(Hmax-target)/(Hmax-h0);m1=2*d0*d1/(d0+d1);z=np.asarray([hermite(float(x0),0.,h0,0.,target,d0,m1) if x0<=h0 else hermite(float(x0),h0,Hmax,target,Hmax,m1,1.) for x0 in h[:fixed]]);assert (np.diff(np.r_[z,Hmax])>0).all()
 angle=np.arctan2(tube[:,:,1]-cen[:,None,1],tube[:,:,0]-cen[:,None,0]);radius={}
 for k in keys:
  b0,n0,t0=L[k];q=x[b0:b0+n0].astype(float);radius[k]=float(np.linalg.norm(q-q.mean(0),axis=1).max())
 rib=np.zeros_like(angle);plateau=np.zeros_like(angle)
 for k in keys:
  br=x[G.roster[k]['boundary']].astype(float);r0=br.mean(0)-cen[0];theta=float(np.arctan2(r0[1],r0[0]));diff=np.abs(np.arctan2(np.sin(angle-theta),np.cos(angle-theta)));span=L.sockets[k]['angularCells']*2*np.pi/n*.5;rib=np.maximum(rib,np.exp(-.5*(diff/max(span*.70,.10))**2)*radius[k]/max(radius.values()));c=np.clip((diff-span)/(4*np.pi/n),0,1);plateau=np.maximum(plateau,1-c*c*(3-2*c))
 y=x.copy();v=tube.copy()
 for j in range(fixed):
  v[j,:,2]+=plateau[j]*(z[j]-h[j]);vec=tube[j,:,:2]-cen[j,:2];uv=vec/np.maximum(np.linalg.norm(vec,axis=1)[:,None],1e-12);v[j,:,:2]+=uv*(rib[j]*radial*(1-h[j]/Hmax)**2*smooth(float(h[j]/h[2])))[:,None]
 y[stemids]=v[:fixed].reshape(-1,3).astype('<f4');assert np.array_equal(y[b:b+n],x[b:b+n]),'actual original buried central stem base/end cap exact to original sinker'
 for k in keys:
  g=G.roster[k];delta=y[g['boundary']].astype(float)-x[g['boundary']].astype(float);y[g['first']]=(x[g['first']].astype(float)+.5*delta).astype('<f4');y[g['second']]=(x[g['second']].astype(float)+.15*delta).astype('<f4')
 assert np.array_equal(y[outside],x[outside])
 return y,{'actualPhysicalBasalRadiusRelativeToMature':rad/matureRad,'actualBodyRootFlareWeight':amount,'actualUpperApertureSourceHeightM':target,'actualRadialRibM':radial}
T=G.T;TF=G.TF;allloc=np.flatnonzero(np.isin(T,scope).any(1))
def contacts(a,b,active):
 lo=a.min(1);hi=a.max(1);lb=b.min(1);hb=b.max(1);take=np.flatnonzero(active&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));r=np.zeros(len(a),bool)
 if len(take):r[take]=exact_sat(a[take].astype(float),b[take].astype(float))
 return r
def compare(x,y,f):
 active=G.active(f);loc=allloc[active[TF[allloc]]];lo=np.minimum(x[T].min(1),y[T].min(1));hi=np.maximum(x[T].max(1),y[T].max(1));l=lo[loc].min(0);h=hi[loc].max(0);near=np.flatnonzero(active[TF]&((lo<=h+1e-9)&(hi>=l-1e-9)).all(1));P=[]
 for i in range(0,len(loc),48):
  a,b=np.nonzero(((lo[loc[i:i+48],None]<=hi[near][None]+1e-9)&(hi[loc[i:i+48],None]>=lo[near][None]-1e-9)).all(2));a=loc[a+i];b=near[b];keep=~np.any(T[a,:,None]==T[b,None,:],axis=(1,2));P.extend(np.sort(np.stack((a[keep],b[keep]),1),axis=1).tolist())
 p=np.unique(np.asarray(P,int).reshape(-1,2),axis=0);r=np.ones(len(p),bool);a=contacts(x[T[p[:,0]]],x[T[p[:,1]]],r);b=contacts(y[T[p[:,0]]],y[T[p[:,1]]],r)
 return len(a),int(a.sum()),int(b.sum()),int((b&~a).sum())
new={};proof=[]
assert H(Q/'ACTUAL-BASAL-TWO-EARLY-KEY-EXACT-CONTACT-OWNERS-V2.json')=='6defc6fdb8a0b51eb86d3eb7568a1fc95cc07318322d16fd5b0d0356f2358211'
for f in dates:
 x=base[f];y,w=apply(x,f)
 if y is None:new[f]=x.copy();proof.append({'frame':f,'actualSourceKeyHeld':True,'detail':w});continue
 if not np.array_equal(x,y):
  a0=compare(x,y,f);a1=compare(deformed(x,route,controls[f],f),deformed(y,route,controls[f],f),f)
 else:a0=a1=(0,0,0,0)
 # Source true root shaft and original terminals remain exactly unchanged,
 # root crest transition must remain mixed exposed/embedded where prior.
 gr={}
 for k in keys:
  g0=G.roster[k];b0,n0,t0=L[k];assert np.array_equal(x[b0:b0+n0*len(t0)],y[b0:b0+n0*len(t0)]);i=np.r_[g0['boundary'],g0['first'],g0['second'],np.arange(b0,b0+n0)];old=x[i].astype(float);v=y[i].astype(float);p0=old[:,2]-grade(old[:,0],old[:,1]);p1=v[:,2]-grade(v[:,0],v[:,1]);ok=not ((p0>0).any() and (p0<0).any()) or ((p1>0).any() and (p1<0).any());gr[k]=bool(ok)
 assert np.array_equal(x[b:b+n],y[b:b+n]),'all ages original central stem end cap exact';sinker=L['c1-buried-sinker'];bs,nn,tt=sinker;assert np.array_equal(x[bs:bs+nn*len(tt)],y[bs:bs+nn*len(tt)]),'all original buried sinker rings exact'
 new[f]=y;proof.append({'frame':f,'actualSourceBodyFlareWeights':w,'actualRestSourceContacts':a0,'actualWindSourceContacts':a1,'actualTrueSameRootMaterialGradeContinuity':gr,'actualOldWholeWoodSHA256':F(x),'actualNewWholeWoodSHA256':F(y),'actualOtherOriginalWoodVerticesExact':int(outside.sum())});print(f,w['actualBodyRootFlareWeight'],a0[-1],a1[-1],flush=True)
bad=[v['frame'] for v in proof if v.get('actualSourceKeyHeld') or v['actualRestSourceContacts'][-1] or v['actualWindSourceContacts'][-1] or not all(v['actualTrueSameRootMaterialGradeContinuity'].values())]
out={'kind':'Actual exact stock-passed source age-coupled integrated basal root transport all original source keys; if no new contacts need full between-key native-derived source gate. No native or source author.','actualPriorCurrentStockSHA256':H(stock),'actualSelectedMaturePilotSHA256':H(pilot),'actualOriginalScopeRows':scope.tolist(),'actualPriorExactEarlyRing0SinkerContactOwnerDiagnosisSHA256':H(Q/'ACTUAL-BASAL-TWO-EARLY-KEY-EXACT-CONTACT-OWNERS-V2.json'),'actualAllOriginal23StemEndCapAndAllOriginalBuriedSinkerSourceRowsExact':True,'actualOtherOriginalWoodVerticesExact':int(outside.sum()),'actualOriginalAllAffectedLowStemOrganLastRelease':max(v['originalDrop'] for v in owned),'actualAllOriginal23WindControlReferenceRowsUnaffected':True,'actualKeyGeometryHoldFrames':bad,'actualOriginalSourceKeyProofs':proof,'nativeStarted':False}
if not bad:
 v=np.asarray([new[f][scope] for f in dates],dtype='<f4');p=Q/'ACTUAL-COPPER-EXACT-BASAL-FLARE-23-DATE-RING0-FIXED-LOCAL-COORDINATES-HELD-V4.csv'
 with p.open('x') as h:np.savetxt(h,v.reshape(len(dates),-1),delimiter=',',fmt='%.9g')
 assert np.array_equal(np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2),v.reshape(len(dates),-1));out.update({'actualSparseCoordinateSHA256':F(v),'actualSparseCSVFilename':p.name,'actualSparseCSVSHA256':H(p)})
p=Q/'ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-RING0-FIXED-V4.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),'bad',bad,flush=True)
