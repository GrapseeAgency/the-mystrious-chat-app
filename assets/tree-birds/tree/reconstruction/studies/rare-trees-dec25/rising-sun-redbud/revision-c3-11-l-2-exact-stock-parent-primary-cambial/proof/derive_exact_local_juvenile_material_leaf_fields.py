#!/usr/bin/env python3
"""Exact current L2-root native original juvenile 439 actors, 21 fixed
actual material rows. Reproduce precisely previously proven source shape
and all 30 direct leaf transfer fields. No new physics, no native."""
from pathlib import Path
import sys,json,hashlib,collections,importlib.util
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
R=B/'revision-c3-11-primary-cambial-material-continuity';P=B/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest';O=B/'revision-c3-10-l-exact-c39-local-leaf-transfer';C39=B/'revision-c3-9-true-root-collar-continuity'
sys.path.insert(0,str(R/'src'));import cambial_wood as C
from leaf_mass_contact import prepare,exact_terrain_grid,ActualPolarGround,h32,interp_selected
from leaf_fold_clock import leaf_fold_keys
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
parent=next((P/'proof-native-exact-l2-root03-crest-v9').glob('*.json'));assert H(parent)=='a6f3244bf70019987bb6789673b5ad154cba1e7a0d3707f1cfeb1aee2440b8bc';s=J(parent);assert s['actualNativeMeasuredRootCrestVerified'] and s['actualSourceNativeLeafContinuityVerified']
E=J(C39/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json');pol=J(R/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json');g='juvenile node leaf';n=E['expectedOrgansByGroup'][g];idx=np.asarray(pol['actualCorrectedOriginalJuvenileNodeRows'],int);assert n==439 and len(idx)==21
oldX=J(O/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualAllOriginalDirectLeafSourceActorTransfers'][g];X=J(R/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualAllOriginalDirectLeafSourceActorTransfers'][g]
p=B/'revision-c3-10-actual-leaf-flight-and-soil/proof/read_actual_redbud_native_leaf_soil_geometry.py';spec=importlib.util.spec_from_file_location('old_exact_parent_native',p);raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw)
lookup=collections.defaultdict(list)
for k,h in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
for f,h in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+f))
raw0,custom,curves,donors=raw.read_native({g:n},lookup,{'nursery':leaf_fold_keys(False,1,'nursery')})
v,faces,radii=exact_terrain_grid();assert np.array_equal(v,custom['terrain','position']) and np.array_equal(np.asarray([i for f in faces for i in f],dtype='<i4'),custom['terrain','.corner_vert']) and np.array_equal(np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i4'),custom['terrain','face offsets']);soil=ActualPolarGround(v,faces,radii)
sp,axes=C.grow_tree('rising-sun-redbud');rows=C.org('rising-sun-redbud',sp,axes);rr=[dict(q) for q in rows[g]];assert len(rr)==n
actual_drift=custom[g,'Drift and true grade'];rest=custom[g,'Natural ground resting attitude'];angles=custom[g,'Station attitude'];assert h32(rest)==oldX['actualOldNativeGroundRestEulerSHA256'] and h32(angles)==oldX['actualOldNativeStationAttitudeSHA256']
for i,q in enumerate(rr):
 q['fall']=float(raw0[g,'Flight length'][i]);q['drift']=(float(actual_drift[i,0]),float(actual_drift[i,1]),q['drift'][2])
span=np.asarray([C.phenology_spans(g,q) for q in rr],dtype='<f4');owners={k:i for i,k in enumerate(axes)};fields={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[owners[q['owner']] for q in rr]}
assert all(np.array_equal(np.asarray(q,dtype='<f4'),raw0[g,k]) for k,q in fields.items())
ds=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g]));poses=[raw0[g,'pose:'+str(f)].reshape(n,3) for f in ds];donor=donors['Nursery true leaf | anatomical veins and real petiole'];curve=curves['nursery'];assert h32(donor[0])==oldX['actualOldExactOriginalDonorBasisSHA256'] and h32(donor[1])==oldX['actualOldExactOriginalDonorFoldedSHA256'] and h32(curve)==oldX['actualOldNativeDonorFoldBezierCoordinatesSHA256']
newangles=angles.copy();release=interp_selected(poses,ds,np.arange(n),np.asarray([q['drop'] for q in rr],dtype='<f4'))
for i in idx:newangles[i]=pol['actualJuvenileNodeMaterialAttitudesByRow'][str(i)];release[i]=pol['actualJuvenileNodeReleaseRestByRow'][str(i)]
assert h32(newangles)==X['actualCurrentPreciseMaterialStationAttitudeSHA256'] and h32(release)==X['actualCurrentExactPrimaryMaterialReleaseRestBaseSHA256']
v=J(R/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json')['actualGroupProfileSources'][g];p=R/v['sourcePath'];assert H(p)==v['sourceSHA256'];profile=np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2);assert h32(profile)==v['exactWholeFloat32NumericTableSHA256']
attrs,proof=prepare(g,rr,poses,ds,newangles,rest,donor,curve,C.phenology_spans,sp['H'],soil,audit_dense=False,safety_override=X['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32'],profile_override=profile,release_rest_override=release)
assert proof['actualSourceFieldsSHA256']==X['actualSourceFieldsSHA256']
# Compare actual previous valid local numeric source fields. Current stock
# explicitly independently verified every field hash and real leaf proof.
oldfi=J(O/'src/ACTUAL-C39-LOCAL-LEAF-TRANSFER-FIXTURES.json')['actualAllCompleteSourceFieldFixtureGroups'][g];p=O/oldfi['actualFixtureSourcePath'];assert H(p)==oldfi['actualFixtureSourceSHA256'];old=np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2);assert h32(old)==oldfi['actualFullFloat32TableSHA256']
outside=np.ones(n,bool);outside[idx]=False;changed=[];parts=[idx[:,None],newangles[idx]]
start=4
for f in oldfi['actualColumns']:
 name=f['name'];i=f['firstColumn'];c=f['columnCount'];before=old[:,i:i+c];after=np.asarray(attrs[name],dtype='<f4').reshape(n,c)
 assert h32(before)==oldX['actualSourceFieldsSHA256'][name] and h32(after)==X['actualSourceFieldsSHA256'][name] and np.array_equal(before[outside],after[outside])
 if not np.array_equal(before,after):
  changed.append({'actualField':name,'actualOldFieldSHA256':h32(before),'actualNewFieldSHA256':h32(after),'firstColumn':start,'columnCount':c,'actualChangedSparseFieldSHA256':h32(after[idx]),'nativeType':f['type']});parts.append(after[idx]);start+=c
assert len(changed)==11
arr=np.column_stack(parts);dest=D/'src/PRIMARY-EXACT-JUVENILE-LEAF-MATERIAL-TRANSFER-ROWS.csv'
with dest.open('x') as h:np.savetxt(h,arr,delimiter=',',fmt=['%d']+['%.9g']*(arr.shape[1]-1))
v=np.loadtxt(dest,dtype='f8',delimiter=',',ndmin=2);assert np.array_equal(v[:,0].astype(int),idx) and np.array_equal(v[:,1:].astype('<f4'),arr[:,1:].astype('<f4'))
# Verify 73 existing source relative correction vectors against exact
# original native point basis and all full relative source key hashes.
cf=R/'src'/pol['actualCorrectionSourceCSVName'];assert H(cf)==pol['actualCorrectionFileSHA256'];cor=np.loadtxt(cf,dtype='<f4',delimiter=',',ndmin=2);assert h32(cor)==pol['actualCorrectionNumericFloat32SHA256'];b=poses[0];assert h32(b)==pol['actualOriginalJuvenilePointBasisSHA256'];vv=cor.reshape(len(pol['actualCorrectionSourceFrameTimes']),len(idx),3)
for j,u in enumerate(vv):
 x=b.copy();x[idx]=u;assert h32(x)==pol['actualFullRelativeCorrectionKeyCoordinateSHA256'][j] and np.array_equal(x[outside],b[outside])
r={'kind':'Exact actual previous native original 439 juvenile leaf point source, historical C3.11 21 selected same material rows and real contact field parity; source only','actualCurrentL2RootNativeStockSHA256':H(parent),'actualOriginalDirectLeafCurrentParentFixtureSHA256':oldfi['actualFixtureSourceSHA256'],'actualPriorNativeOldStationAttitudeSHA256':h32(angles),'actualNewNativeStationAttitudeSHA256':h32(newangles),'actualNewSparseStationAttitudeSHA256':h32(newangles[idx]),'actualOldAndNewExactSourceFieldsMatchHistoricalManifest':True,'actualOriginalActorRows':n,'actualChangedOriginalRows':idx.tolist(),'actualOther418OriginalRowsExact':int(outside.sum()),'actualOriginalStoredPointBasisSHA256':h32(b),'actualOldPointPoseSourceHashesByDate':{str(f):h32(x) for f,x in zip(ds,poses)},'actualSparseSourceFieldCSV':dest.name,'actualSparseSourceFieldCSVSHA256':H(dest),'actualChangedFields':changed,'actualCurrentCompleteNewDirectLeafFieldsSHA256':proof['actualSourceFieldsSHA256'],'actualOriginalRelativeKeyCSVSourceSHA256':H(cf),'actualRelativeCorrectionKeyFrameTimes':pol['actualCorrectionSourceFrameTimes'],'actualFullRelativeCorrectionKeyCoordinateSHA256':pol['actualFullRelativeCorrectionKeyCoordinateSHA256'],'nativeStarted':False}
p=D/'src/ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json'
with p.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),len(changed),flush=True)
