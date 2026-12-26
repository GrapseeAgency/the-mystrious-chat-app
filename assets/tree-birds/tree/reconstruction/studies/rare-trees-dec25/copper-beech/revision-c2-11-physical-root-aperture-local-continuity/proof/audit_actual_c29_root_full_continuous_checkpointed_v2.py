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


native_raw_sha=H(P);delay_proof=Q/'ACTUAL-C29-ROOT-RADIUS-DELAY-TARGETED-PASS-V1.json';assert H(delay_proof)=='7a048731d4e207d7b9c5a2132ecd504439b6a78185ec390e1814accd108eed87';adjust=J(delay_proof);assert adjust['actualAllImpactedSourceIntervalsNoNewContact'];delay=adjust['actualPhysicalRootRadiusDelayRanges']
for f in dates:
 x=deck[f];v=new[f]
 for k,(lo,hi) in delay.items():
  r=rad(k,x)/rad(k,deck[282]);u=smooth(float(np.clip((r-lo)/(hi-lo),0.,1.)));ids=rootids[k]
  if u<=0:v[ids]=x[ids]
  elif u<1:v[ids]=(x[ids].astype(float)+u*(v[ids].astype(float)-x[ids].astype(float))).astype('<f4')
 row=next(r for r in adjust['actualNewAll23LocalSourceKeyWitnesses'] if r['frame']==f);assert F(v)==row['actualNewAdjustedSourceWoodSHA256']
 outside=np.ones(len(x),bool);outside[changed]=False;assert np.array_equal(v[outside],x[outside])
# Exact sparse actual source candidate coordinates are separately readable
# for a future local-native root patch, if and only if all final source
# contacts/grade and actual current native stock proof are accepted.
v=np.asarray([new[f][changed] for f in dates],dtype='<f4');csv=Q/'ACTUAL-C29-THREE-ROOT-LOCAL-SOURCE-COORDINATES-V2.csv'
with csv.open('x') as h:np.savetxt(h,v.reshape(len(dates),-1),delimiter=',',fmt='%.9g')
assert np.array_equal(np.loadtxt(csv,dtype='<f4',delimiter=',',ndmin=2).reshape(v.shape),v)
fp=Q/'ACTUAL-C29-THREE-ROOT-LOCAL-SOURCE-FIXTURE-V2.json'
with fp.open('x') as h:json.dump({'kind':'Held until final full actual source continuous checks, sparse source coordinates for exact same parent native root patch','actualNativeSourceOriginalWoodPointCount':len(deck[1]),'actualSourceLocalOriginalVertexIndices':changed.tolist(),'actualOriginalSourceLocalVertexIndicesByRoot':{k:rootids[k].tolist() for k in chosen},'actualOriginalDates':dates,'actualOriginalNativeWoodSourceSHA256ByDate':{str(f):F(deck[f]) for f in dates},'actualNewFullSourceGeometrySHA256ByDate':{str(f):F(new[f]) for f in dates},'actualAllOtherOriginalWoodSourceVertexRowsExact':len(deck[1])-len(changed),'actualSparseLocalOriginalRootSourceCSV':csv.name,'actualSparseLocalSourceCSVSHA256':H(csv),'actualSparseSourceFloat32CoordinateSHA256':F(v),'actualExactOriginalRootRadiusDelayTargetedProofSHA256':H(delay_proof),'actualExactPreviousRootMatureCandidateSourceProofSHA256':H(p0),'nativeStarted':False},h,sort_keys=True,indent=2);h.write(chr(10))
print('LOCAL SOURCE FIXTURE HELD PENDING COMPLETE',H(fp),H(csv),flush=True)
intervals=[(f,g) for f,g in zip(dates[:-1],dates[1:]) if F(deck[f])!=F(new[f]) or F(deck[g])!=F(new[g])]+[(dates[-1],672)]
out=[];full_old=0;full_new=0;worst_margin=1e9
for f0,f1 in intervals:
 P=pairs_for(f0,f1);ids=np.unique(np.r_[T[P.ravel()].ravel(),*gids.values()]);A=np.searchsorted(ids,T[P[:,0]]);B=np.searchsorted(ids,T[P[:,1]]);gmap={k:np.searchsorted(ids,v) for k,v in gids.items()}
 results=[];new0=old0=rest_old=rest_new=0;minGrade={k:[1e8,-1e8] for k in chosen}
 for f in np.arange(f0,f1+.001,.5):
  x=actual_eval(f,ids,deck);y=actual_eval(f,ids,new);active=(G.start[TF[P[:,0]]]<=f)&(G.end[TF[P[:,0]]]>f)&(G.start[TF[P[:,1]]]<=f)&(G.end[TF[P[:,1]]]>f)
  old=contacts(x[A],x[B],active);cur=contacts(y[A],y[B],active);bad=np.flatnonzero(cur&~old);old0+=int(old.sum());new0+=int(cur.sum())
  xr=interp(deck,f,ids);yr=interp(new,f,ids);ro=contacts(xr[A],xr[B],active);rn=contacts(yr[A],yr[B],active);badrest=np.flatnonzero(rn&~ro);rest_old+=int(ro.sum());rest_new+=int(rn.sum())
  for k,v in gmap.items():
   a=x[v].astype(float);b=y[v].astype(float);p=a[:,2]-grade(a[:,0],a[:,1]);q=b[:,2]-grade(b[:,0],b[:,1]);minGrade[k][0]=min(minGrade[k][0],float(q.min()));minGrade[k][1]=max(minGrade[k][1],float(q.max()))
   assert not ((p>0).any() and (p<0).any()) or ((q>0).any() and (q<0).any()),('actual continuous source grade gate',k,f)
  if len(bad) or len(badrest):results.append({'frame':float(f),'actualNewUnintendedNativeWindSourceTrianglePairCount':len(bad),'actualNewUnintendedRestSourceTrianglePairCount':len(badrest),'actualFirstWindPairs':P[bad[:12]].tolist(),'actualFirstRestPairs':P[badrest[:12]].tolist()})
 full_old+=old0;full_new+=new0;out.append({'interval':[f0,f1],'actualConservativeSourceTrianglePairCount':len(P),'actualNativeSourceHalfFrameSamples':int(round((f1-f0)*2))+1,'actualPriorTriangleContactSamples':old0,'actualCurrentTriangleContactSamples':new0,'actualPriorRestTriangleContactSamples':rest_old,'actualCurrentRestTriangleContactSamples':rest_new,'actualNewUnintendedSourceTriangleContacts':results,'actualSourceRootTrueGradeExtremaM':minGrade})
 interval_file=Q/f'ACTUAL-C29-FINAL-ROOT-SOURCE-INTERVAL-{f0}-{f1}-V2.json'
 with interval_file.open('x') as h:json.dump(out[-1],h,sort_keys=True,indent=2);h.write(chr(10))
 out[-1]['actualCheckpointReceiptSHA256']=H(interval_file)
 print(f0,f1,'pairs',len(P),'old/new',old0,new0,'new unexpected',len(results),flush=True)
p=Q/'ACTUAL-C29-MAPPED-PRIMARY-ROOT-APERTURE-CONTINUOUS-SOURCE-V2.json'
with p.open('x') as h:json.dump({'kind':'Native-derived actual source root aperture deformation, conservative swept old/new native relative-key and actual source wind candidate pairs, true prior soil; no native or optical','actualPriorAll23KeySourceProofSHA256':H(q0),'actualNativeOriginalRawSHA256':native_raw_sha,'actualTargetedEarlyRadiusDelayProofSHA256':H(delay_proof),'actualLocalExactSparseRootSourceFixtureSHA256':H(fp),'actualSameStockNativeWindSourceControlAllKeysExact':True,'actualCandidateIntervalProofs':out,'actualAllNewUnintendedSourceContactSamples':sum(len(x['actualNewUnintendedSourceTriangleContacts']) for x in out),'actualOriginalAllOutsideLocalSourceVertexKeysExact':True,'actualNativeActualTriangleEvalStillRequired':True,'nativeStarted':False},h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(p),flush=True)
