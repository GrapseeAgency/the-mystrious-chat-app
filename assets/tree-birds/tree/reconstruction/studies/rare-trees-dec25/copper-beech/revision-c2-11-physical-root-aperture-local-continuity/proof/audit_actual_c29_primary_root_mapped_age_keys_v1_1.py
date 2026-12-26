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
motion=J(R/'src/TRUE-HOST-WIND-MOTION-POLICY.json');h=HostWindRoutes(a,L,meta,motion['actualWindRiskAxes']);route=h.wood_route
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
# Test multiple real radius fractions, not arbitrary stage timing.
# Both the actual native rest geometry and its source-prescribed wind
# must clear local unintended triangle contacts.
out={};chosen={}
for k,opt in targets.items():
 r0=rad(k,deck[282]);rho={f:rad(k,deck[f])/r0 for f in dates};trial=[]
 for threshold in (.45,.55,.65,.75,.85,.92):
  rows=[];ok=True
  for f in dates:
   x=deck[f];g=gate(rho[f],threshold)
   if g<=0:continue
   try:c,info=G.mapped_loft(k,x,f,*opt)
   except (AssertionError,RuntimeError):c=None;info={'heldActualPhysicalRootSource':True}
   if c is None:rows.append({'frame':f,'actualRootRadiusFraction':rho[f],'actualHeldSourceRoot':info});ok=False;break
   y=x.copy();ids=rootids[k];y[ids]=((1-g)*x[ids].astype(float)+g*c[ids].astype(float)).astype('<f4')
   old0,new0=G.contacts_before_after(k,x,y,f);X=deformed(x,route,controls[f],f);Y=deformed(y,route,controls[f],f);old1,new1=G.contacts_before_after(k,X,Y,f)
   grade0,grade1=grade_profile(k,X),grade_profile(k,Y);a0=grade0['actualLocalGradeMaximumM'];a1=grade1['actualLocalGradeMaximumM']
   # Keep real root both embedded and exposed when original was; ensure
   # its protected terminal remains the exact old buried root.
   needgrade=(not (grade0['actualLocalAboveGradeVertices'] and grade0['actualLocalBelowGradeVertices']) or (grade1['actualLocalAboveGradeVertices'] and grade1['actualLocalBelowGradeVertices'])) and grade1['actualOriginalTerminalMaximumGradeM']==grade0['actualOriginalTerminalMaximumGradeM']<0
   s=G.metrics(k,y,f);rows.append({'frame':f,'actualRootRadiusFraction':rho[f],'actualMaterialTransitionWeight':g,'actualRestOldContacts':len(old0),'actualRestNewContacts':len(new0),'actualNewRestUnexpectedContacts':len(new0-old0),'actualWindOldContacts':len(old1),'actualWindNewContacts':len(new1),'actualNewWindUnexpectedContacts':len(new1-old1),'actualTrueOriginalSoilBefore':grade0,'actualTrueOriginalSoilAfter':grade1,'actualLocalSurfaceMetrics':s,'actualGradeContinuityPreserved':bool(needgrade),'actualNewSourceWoodHashIfThisIndividualRootAlone':F(y)})
   if new0-old0 or new1-old1 or not needgrade or s['zeroLocalFaces']:ok=False;break
  trial.append({'actualRootRadiusThreshold':threshold,'actualAllSelectedSourceKeyChecksPassed':ok,'actualSourceKeyRows':rows})
  if ok:chosen[k]=threshold;break
 out[k]={'actualExistingOriginalRootSourceRadiusFractions':{str(f):v for f,v in rho.items()},'actualMaterialMappedLoftParameters':opt,'actualTriedRootRadiusThresholds':trial,'actualChosenSourceOnlyRadiusThreshold':chosen.get(k)}
 print(k,'threshold',chosen.get(k),'tested',[(t['actualRootRadiusThreshold'],t['actualAllSelectedSourceKeyChecksPassed'],t['actualSourceKeyRows'][-1]['frame'] if t['actualSourceKeyRows'] else None) for t in trial],flush=True)
# Same root candidate independently tested above; check the actual
# combined scene across all original source keys to detect neighboring
# root interactions, not assume individually clear = combined clear.
combined=[]
for f in dates:
 x=deck[f];y=x.copy();moved=[];w0={}
 for k,threshold in chosen.items():
  g=gate(rad(k,x)/rad(k,deck[282]),threshold);w0[k]=g
  if g<=0:continue
  z,info=G.mapped_loft(k,x,f,*targets[k]);assert z is not None
  ids=rootids[k];y[ids]=((1-g)*x[ids].astype(float)+g*z[ids].astype(float)).astype('<f4');moved.extend(ids.tolist())
 outside=np.ones(len(x),bool);outside[moved]=False;assert np.array_equal(x[outside],y[outside]);X=deformed(x,route,controls[f],f);Y=deformed(y,route,controls[f],f);local=[]
 for k,g in w0.items():
  if not g:continue
  a0,a1=G.contacts_before_after(k,x,y,f);b0,b1=G.contacts_before_after(k,X,Y,f);g0,g1=grade_profile(k,X),grade_profile(k,Y)
  local.append({'actualRootAxis':k,'actualNewRestUnintendedContacts':len(a1-a0),'actualNewWindUnintendedContacts':len(b1-b0),'actualPriorGrade':g0,'actualNewGrade':g1})
 combined.append({'frame':f,'actualOriginalWoodSourceSHA256':F(x),'actualCombinedCandidateSourceSHA256':F(y),'actualChangedLocalVertexCount':len(moved),'actualOriginalOutsideAerialAndOtherRootVerticesByteExact':int(outside.sum()),'actualIndividualRootChecks':local})
 print('combined',f,len(moved),sum(q['actualNewRestUnintendedContacts']+q['actualNewWindUnintendedContacts'] for q in local),flush=True)
out={'kind':'Actual native Copper source 23 original key locations, physical root radius-gated true original aperture mapped loft, real original terrain and original native wind source geometry; between-key and full season still pending','actualC29NativeRawSHA256':H(P),'actualC29IndependentNativeStockSHA256':H(stock),'actualMaturePilotSHA256':H(p0),'actualOriginalExactTerrainSourceSHA256':ex['actualNativeOriginalTerrainVerticesSHA256'],'actualOriginalExactWindControlSourceAllKeysMatched':True,'actualIndividuallySelectedSourceRootGates':chosen,'actualOriginalRootSourceTrueKeyWitnesses':out,'actualCombined23KeyWitnesses':combined,'actualAllCombinedOriginalSourceKeyRestAndWindLocalNewContactsClear':all(q['actualNewRestUnintendedContacts']==q['actualNewWindUnintendedContacts']==0 for r in combined for q in r['actualIndividualRootChecks']),'actualBetweenKeyAndMatureContinuousNativeSourceGateStillPending':True,'nativeStarted':False}
p=Q/'ACTUAL-C29-MAPPED-PRIMARY-ROOT-APERTURE-GATED-ALL23-KEYS-V1-1.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(p),chosen,flush=True)
