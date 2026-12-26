#!/usr/bin/env python3
"""Actual native Copper C2.9 raw same original source root anatomy audit.
Pure source candidate on independently verified actual f282 wood.
No new native, source author, or scene change."""
from pathlib import Path
import sys,hashlib,json,mmap,struct,collections
import numpy as np
Q=Path(__file__).resolve().parent;R=Q.parent;B=R.parent
sys.path.insert(0,str(R/'src'));sys.path.insert(0,str(Q))
import cambial_wood as C
from root_mapped_loft import RootMappedLoft
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
P=R/'sanitized-v1/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.portable.blend';assert H(P)=='204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac'
stock=R/'proof-native-persistent-spray-v7/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.compact.inspect.json';assert H(stock)=='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c'
E=B/'revision-c2-8-1-true-host-wind-agefill-lineage-fix/native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(E)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041'
e=J(E);n=e['expectedWoodVertices'];need={v:int(k) for k,v in e['oldAndNewSourceWoodPoseHashes']['new'].items()};deck={};native_controls={};control_want={v:int(k) for k,v in e['newExactWindReferencePoseHashes'].items()}
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 pos=12
 while pos+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+z
  if c==b'DATA' and z==n*12:
   v=need.get(hashlib.sha256(m[i:j]).hexdigest())
   if v is not None:deck[v]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'DATA' and z==114*12:
   v=control_want.get(hashlib.sha256(m[i:j]).hexdigest())
   if v is not None:native_controls[v]=np.frombuffer(m[i:j],dtype='<f4').reshape(114,3).copy()
  if c==b'ENDB':assert j==len(m);break
  pos=j
assert sorted(deck)==e['expectedWoodDates'] and F(deck[282])=='39e3ba96a1112a4d0a957279e3cc80fed15e91b581876d043ebb804fbb2dbcda'
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);assert len(meta)==n and len(faces)==e['expectedWoodPolygons']
G=RootMappedLoft(a,L,faces);x=deck[282];prior=B/'revision-c2-7-deformed-host-continuity/primary-root-collar-surface-study-v1/ACTUAL-SOURCE-PRIMARY-ROOT-COLLAR-PILOT.json';r0=J(prior);assert r0['exactCurrentF282WoodSourceSHA256']==F(x)

# Ground is the exact old native triangulated soil from independently
# read C2.9, not a synthetic flat substrate. Source camera remains old.
sdir=B/'revision-c2-10-1-exact-c29-native-node-provenance';sys.path.insert(0,str(sdir/'src'))
from detached_petiole_transfer import exact_terrain_grid,ActualPolarGround
from host_wind_routes import HostWindRoutes,deformed
ep=sdir/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json';ex=J(ep)['actualOriginalTrueNativeTerrainMeshSource'];sv,sf,sr=exact_terrain_grid();assert F(sv)==ex['actualNativeOriginalTerrainVerticesSHA256'] and hashlib.sha256(np.asarray([i for f in sf for i in f],dtype='<i4').tobytes()).hexdigest()==ex['actualNativeOriginalTerrainCornerVerticesSHA256'] and hashlib.sha256(np.r_[0,np.cumsum([len(f) for f in sf])].astype('<i4').tobytes()).hexdigest()==ex['actualNativeOriginalTerrainFaceOffsetsSHA256'] and ex['exactOriginalSourceTerrainByteReadback'];grade=ActualPolarGround(sv,sf,sr)
p0=Q/'ACTUAL-C29-NATIVE-PRIMARY-ROOT-APERTURE-MAPPED-MATURE-PILOT-V1.json';assert H(p0)=='1c986e80c3d5203b875d50f741048ad2363e54c9ae3a1514fe5a6601d12d1f1b';m=J(p0);targets={r['actualOriginalRootAxis']:r['actualChosenMatureSourceOnlyPilot']['actualParameters'] for r in m['actualEachRootSourceTrial'] if r['actualChosenMatureSourceOnlyPilot']};assert set(targets)=={'root/01','root/03','root/04'}
motion=J(R/'src/TRUE-HOST-WIND-MOTION-POLICY.json');h=HostWindRoutes(a,L,meta,motion['actualWindRiskAxes']);route=h.wood_route;assert F(route)==motion['exactWoodRouteFieldSHA256']
dates=sorted(deck);controls=native_controls
assert sorted(controls)==dates and all(F(controls[f])==motion['exactControlPoseHashes'][str(f)] for f in dates)
rootids={k:G.roster[k]['moved'] for k in targets};assert len(set(np.concatenate(list(rootids.values()))))==sum(map(len,rootids.values()))
def rad(k,v):
 g=G.roster[k];r=v[g['shaft']].astype(float);return float(np.max(np.linalg.norm(r-r.mean(0),axis=1)))
def grade_profile(k,v):
 b,n,t=L[k];g=G.roster[k];first=g['localProximalShaftCount'];ids=np.r_[g['first'],g['second'],np.arange(b,b+(first+1)*n)];x=v[ids].astype(float);z=x[:,2]-grade(x[:,0],x[:,1]);q=v[b+(len(t)-1)*n:b+len(t)*n].astype(float);d=q[:,2]-grade(q[:,0],q[:,1]);rings=v[b:b+n*(first+1)].astype(float).reshape(first+1,n,3);rh=rings[:,:,2]-grade(rings[:,:,0],rings[:,:,1])
 return {'actualLocalGradeMinimumM':float(z.min()),'actualLocalGradeMaximumM':float(z.max()),'actualLocalAboveGradeVertices':int((z>0).sum()),'actualLocalBelowGradeVertices':int((z<0).sum()),'actualOriginalTerminalMaximumGradeM':float(d.max()),'actualRootRingTopGradeProfileM':rh.max(1).tolist()}
def smooth(t):return t*t*(3.-2.*t)
def gate(x,threshold):return smooth(float(np.clip((x-threshold)/(1-threshold),0.,1.)))

# Conservative source triangle pair envelope: every source key is a
# linear native relative-key segment. Per-vertex analytic wind bounds
# include the exact actual branch route residual, so no source pair can
# be missed even where the canopy is distant. Actual SAT threshold stays
# exactly inherited, no collision exception besides shared vertex ID.
from root_collar_fairing import exact_sat
from host_wind_routes import wind_offsets,route_residual
q0=Q/'ACTUAL-C29-MAPPED-PRIMARY-ROOT-APERTURE-GATED-ALL23-KEYS-V1-1.json';z=J(q0)
assert z['actualAllCombinedOriginalSourceKeyRestAndWindLocalNewContactsClear'] and z['actualC29NativeRawSHA256']==H(P)
chosen=z['actualIndividuallySelectedSourceRootGates'];assert chosen
new={}
for f in dates:
 x=deck[f];v=x.copy();ids0=[]
 for k,threshold in chosen.items():
  u=gate(rad(k,x)/rad(k,deck[282]),threshold)
  if u<=0:continue
  y,info=G.mapped_loft(k,x,f,*targets[k]);assert y is not None;ids=rootids[k];v[ids]=((1-u)*x[ids].astype(float)+u*y[ids].astype(float)).astype('<f4');ids0.extend(ids.tolist())
 row=next(r for r in z['actualCombined23KeyWitnesses'] if r['frame']==f);assert F(v)==row['actualCombinedCandidateSourceSHA256'];new[f]=v
T=G.T;TF=G.TF;changed=np.unique(np.concatenate([rootids[k] for k in chosen]));allloc=np.flatnonzero(np.isin(T,changed).any(1));gids={k:np.r_[G.roster[k]['first'],G.roster[k]['second'],np.arange(L[k][0],L[k][0]+(G.roster[k]['localProximalShaftCount']+1)*L[k][1])] for k in chosen}
carr=np.asarray(dates,float)
def interp(v,f,ids=None):
 i=max(0,min(len(dates)-1,int(np.searchsorted(carr,f,'right')-1)));j=min(i+1,len(dates)-1);u=0. if i==j else (f-dates[i])/(dates[j]-dates[i]);b=v[dates[0]];A=v[dates[i]];B=v[dates[j]]
 if ids is not None:b=b[ids];A=A[ids];B=B[ids]
 return (b+(A-b)*np.float32(1-u)+(B-b)*np.float32(u)).astype('<f4')
def swept(x,y,a,b):
 # All endpoints are actual new/old source arrays; local and global
 # rest geometry convex linear interpolation inside their min/max.
 lo=np.minimum(np.minimum(x[a],x[b]),np.minimum(y[a],y[b])).astype(float);hi=np.maximum(np.maximum(x[a],x[b]),np.maximum(y[a],y[b])).astype(float)
 lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((a-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64
 w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008))
 # Route residual is the difference between means of actual wind
 # source vectors, conservative bound twice max component; no route0
 # added padding beyond native general wind and float32 roundoff.
 w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6
 return lo-w,hi+w
def pairs_for(f0,f1):
 a=max(dates[0],min(dates[-1],f0));b=max(dates[0],min(dates[-1],f1))
 lo,hi=swept(deck,new,a,b);TL=lo[T].min(1);TH=hi[T].max(1)
 # Actual camera irrelevant. Any face possible active during interval
 # stays in conservative roster, including inactive-at-one-end faces.
 active=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allloc[active[allloc]]
 L=TL[loc].min(0);H=TH[loc].max(0);near=np.flatnonzero(active&((TL<=H)&(TH>=L)).all(1));P=[]
 for i in range(0,len(loc),48):
  u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));u=loc[u+i];v=near[v];keep=~np.any(T[u,:,None]==T[v,None,:],axis=(1,2));P.extend(np.sort(np.stack((u[keep],v[keep]),1),axis=1).tolist())
 P=np.unique(np.asarray(P,int).reshape(-1,2),axis=0)
 return P
def actual_eval(f,ids,v):
 x=interp(v,f,ids);c=interp(controls,f);return (x+(wind_offsets(x,f)+route_residual(c,f)[route[ids].astype(int)])).astype('<f4')
def contacts(a,b,active):
 lo=a.min(1);hi=a.max(1);lb=b.min(1);hb=b.max(1);take=np.flatnonzero(active&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(a),bool)
 if len(take):result[take]=exact_sat(a[take].astype(float),b[take].astype(float))
 return result


parent_raw_sha=H(P);why=Q/'ACTUAL-C29-EARLY-ROOT-CONTACT-CAUSE-V1.json';assert H(why)=='82f0658f7a40f5434668ba64243b42c87a21f9fd01e338b0d0baf0631bd6b37f'
# Actual pairs touch only these two adjoining original primary roots.
# Recenter the material activation on real cambial radius: through the
# exact f132 source radius the two remain original; by f148 actual
# source radius they recover the exact prior verified mapped geometry.
# The independent root01 material continuity is unchanged.
affected=('root/03','root/04');delay={}
for k in affected:
 delay[k]=[rad(k,deck[132])/rad(k,deck[282]),rad(k,deck[148])/rad(k,deck[282])]
 assert 0<delay[k][0]<delay[k][1]<1
previous={f:v.copy() for f,v in new.items()};adjusted=[]
for f in dates:
 x=deck[f];v=new[f];w0={}
 for k,(lo,hi) in delay.items():
  r=rad(k,x)/rad(k,deck[282]);u=smooth(float(np.clip((r-lo)/(hi-lo),0.,1.)))
  ids=rootids[k]
  if u<=0:v[ids]=x[ids]
  elif u<1:v[ids]=(x[ids].astype(float)+u*(v[ids].astype(float)-x[ids].astype(float))).astype('<f4')
  w0[k]=u
 assert np.array_equal(v[rootids['root/01']],previous[f][rootids['root/01']])
 outside=np.ones(len(v),bool);outside[changed]=False;assert np.array_equal(v[outside],x[outside])
 # From actual radius recovery date f148 through maturity, preserve
 # the originally proven strong mature source shape exactly.
 if f>=148:assert np.array_equal(v,previous[f])
 changed_key=not np.array_equal(v,previous[f])
 checks=[]
 if changed_key:
  X=deformed(x,route,controls[f],f);Y=deformed(v,route,controls[f],f)
  for k in chosen:
   old0,new0=G.contacts_before_after(k,x,v,f);old1,new1=G.contacts_before_after(k,X,Y,f);gb,ga=grade_profile(k,X),grade_profile(k,Y)
   if old0!=new0 or old1!=new1:assert not new0-old0 and not new1-old1,('actual adjusted key local contact',f,k)
   assert not (gb['actualLocalAboveGradeVertices'] and gb['actualLocalBelowGradeVertices']) or (ga['actualLocalAboveGradeVertices'] and ga['actualLocalBelowGradeVertices'])
   assert ga['actualOriginalTerminalMaximumGradeM']==gb['actualOriginalTerminalMaximumGradeM']<0
   checks.append({'root':k,'actualRestOldNew':[len(old0),len(new0)],'actualWindOldNew':[len(old1),len(new1)],'actualNewRestUnexpected':len(new0-old0),'actualNewWindUnexpected':len(new1-old1),'actualTrueGradeBefore':gb,'actualTrueGradeAfter':ga})
 adjusted.append({'frame':f,'actualPriorCandidateSourceWoodSHA256':F(previous[f]),'actualNewAdjustedSourceWoodSHA256':F(v),'actualContactCorrectionRealRootRadiusWeights':w0,'actualExistingRoot01SourceGeometryUnchanged':True,'actualOtherOriginalSourceGeometryExact':True,'actualEarlierRootShapeChanged':changed_key,'actualChangedSourceKeyPhysicalChecks':checks})
 print('adjusted',f,changed_key,w0,flush=True)
# Check every true half source date in all intervals impacted by adjusted
# source key data; actual unchanged full growth intervals checked again
# later with checkpointed full original source proof.
results=[]
for f0,f1 in zip(dates[:-1],dates[1:]):
 if np.array_equal(new[f0],previous[f0]) and np.array_equal(new[f1],previous[f1]):continue
 pairs=pairs_for(f0,f1);ids=np.unique(np.r_[T[pairs.ravel()].ravel(),*gids.values()]);A=np.searchsorted(ids,T[pairs[:,0]]);B=np.searchsorted(ids,T[pairs[:,1]]);gmap={k:np.searchsorted(ids,v) for k,v in gids.items()};badrows=[]
 for f in np.arange(f0,f1+.001,.5):
  xr=interp(deck,f,ids);yr=interp(new,f,ids);x=actual_eval(f,ids,deck);y=actual_eval(f,ids,new)
  active=(G.start[TF[pairs[:,0]]]<=f)&(G.end[TF[pairs[:,0]]]>f)&(G.start[TF[pairs[:,1]]]<=f)&(G.end[TF[pairs[:,1]]]>f)
  old=contacts(x[A],x[B],active);cur=contacts(y[A],y[B],active);ro=contacts(xr[A],xr[B],active);rn=contacts(yr[A],yr[B],active);bad=np.flatnonzero((cur&~old)|(rn&~ro))
  if len(bad):badrows.append({'frame':float(f),'actualNewSourceTrianglePairCount':len(bad),'actualPairs':pairs[bad[:12]].tolist()})
  for k,v in gmap.items():
   aa=x[v].astype(float);bb=y[v].astype(float);aa=aa[:,2]-grade(aa[:,0],aa[:,1]);bb=bb[:,2]-grade(bb[:,0],bb[:,1])
   assert not ((aa>0).any() and (aa<0).any()) or ((bb>0).any() and (bb<0).any()),('actual unchanged root source real soil',k,f)
 r={'actualNativeSourceInterval':[f0,f1],'actualConservativeCandidatePairCount':len(pairs),'actualHalfFramesChecked':int(round((f1-f0)*2))+1,'actualNewSourceUnintendedPairSamples':badrows};results.append(r)
 p=Q/f'ACTUAL-C29-ROOT-RADIUS-DELAY-INTERVAL-{f0}-{f1}-V1.json'
 with p.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write(chr(10))
 print('adjusted interval',f0,f1,'new bad',len(badrows),flush=True)
out={'kind':'Actual source root03/04 causal material age gate adjustment, two measured original source radius ranges, old root01 and exact originally successful mature geometry retained. All original key source hashes and impacted continuous samples; complete full source interval proof pending','actualOriginalC29NativeRawSHA256':parent_raw_sha,'actualEarlyCausalSourceProofSHA256':H(why),'actualPriorAll23KeySourceProofSHA256':H(q0),'actualPhysicalRootRadiusDelayRanges':delay,'actualNewAll23LocalSourceKeyWitnesses':adjusted,'actualImpactedSourceIntervalWitnesses':results,'actualAllImpactedSourceIntervalsNoNewContact':all(not r['actualNewSourceUnintendedPairSamples'] for r in results),'nativeStarted':False}
p=Q/'ACTUAL-C29-ROOT-RADIUS-DELAY-TARGETED-PASS-V1.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write(chr(10))
print('OUTPUT',H(p),out['actualAllImpactedSourceIntervalsNoNewContact'],flush=True)
