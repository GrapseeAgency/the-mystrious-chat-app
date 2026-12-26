#!/usr/bin/env python3
"""Independently actual saved native direct leaf row, old donor, real soil
mesh, source historical flight/ground data; additive exact no-native proof.
"""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
Q=Path(__file__).resolve().parent;CURRENT=Q.parent;D=CURRENT.parent/'revision-c3-10-actual-leaf-flight-and-soil';sys.path.insert(0,str(D/'proof'));P=D.parent/'revision-c3-9-true-root-collar-continuity';sys.path.insert(0,str(D/'src'))
from read_actual_redbud_native_leaf_soil_geometry import read_native,H,RAW
from leaf_mass_contact import prepare,exact_terrain_grid,ActualPolarGround,h32
from leaf_fold_clock import leaf_fold_keys
import cambial_wood as C

def J(p):return json.loads(p.read_text())
assert H(P/'SOURCE-CHECKPOINT-C3-9.json')=='3a22dcce626c0221b24fc1363b8af7b19b244a16fa43c291f0a5d0947f15c8e4';ep=P/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(ep)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';E=J(ep);stock=P/'proof-native-true-root'/str(E['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7'
old_a=P/'actual-native-leaf-fall-mass-continuity-audit-v1/ACTUAL-C39-NATIVE-LEAF-FALL-MASS-CONTINUITY-AUDIT.json';old_g=P/'actual-native-leaf-fall-mass-continuity-audit-v1/ACTUAL-C39-OLD-NATIVE-SOIL-LEAF-SOURCE-CONTACT-AUDIT.json';assert H(old_a)=='3efa16dc555c6eb0684853627d9ace1d44b7901e016df4470d0a37b3c2b331fb' and H(old_g)=='5a3cbf0ad8d2972c9b6811c57513870903b4f81a3d9f6bef9fef7329f5fdb918'
G={g:E['expectedOrgansByGroup'][g] for g in E['sourceAllDetachedGroupReleaseAndGradeHashes'] if 'leaf' in g or g=='young heart'};db={**{'adult '+str(i):leaf_fold_keys(False,i,'single') for i in range(4)},'nursery':leaf_fold_keys(False,1,'nursery')};lookup=collections.defaultdict(list)
for g,n in G.items():
 for k,h in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
 for f,h in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+f))
raw,custom,curves,donors=read_native(G,lookup,db)
v,faces,radii=exact_terrain_grid();assert np.array_equal(v,custom['terrain','position']) and np.array_equal(np.asarray([i for f in faces for i in f],dtype='<i4'),custom['terrain','.corner_vert']) and np.array_equal(np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i4'),custom['terrain','face offsets']);soil=ActualPolarGround(v,faces,radii)
terrain_proof={'actualOriginalNativeSoilPositionsSHA256':h32(v),'actualOriginalNativeSoilCornerVertexSHA256':hashlib.sha256(custom['terrain','.corner_vert'].astype('<i4').tobytes()).hexdigest(),'actualOriginalNativeSoilFaceOffsetSHA256':hashlib.sha256(custom['terrain','face offsets'].astype('<i4').tobytes()).hexdigest(),'actualNativeOriginalSoilVertices':len(v),'actualNativeOriginalSoilFaces':len(faces),'actualConvexDefaultQuadTriangleNormalsDotMinimum':soil.minQuadDefaultTriangleNormalsDot,'nativeActualRayReadbackStillPending':True}
sp,axes=C.grow_tree('rising-sun-redbud');rows=C.org('rising-sun-redbud',sp,axes);ids={k:i for i,k in enumerate(axes)};assert {k:len(v) for k,v in rows.items()}==E['expectedOrgansByGroup'];print('actual original source height',sp['H'],flush=True)

expected=D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';profile_manifest=D/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json'
assert H(expected)=='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3' and H(profile_manifest)=='a3a6777e81814cc7186e795ec7134f5c2b0931b3436bc325f809926a3eb10057'
X=J(expected);V=J(profile_manifest);assert V['actualFullIndependentSourceExpectationSHA256']==H(expected)
out={};count=0
for group,n in sorted(G.items()):
 rr=[dict(q) for q in rows[group]];F=E['sourceScalarAttributeHashes'][group];raw_drift=custom[group,'Drift and true grade'];rest=custom[group,'Natural ground resting attitude'];angles=custom[group,'Station attitude'];assert h32(raw_drift)==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedLandingGradeFloat32SHA256'] and h32(custom[group,'Actual release attachment'])==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedFrozenSourceAnchorFloat32SHA256']
 for i,q in enumerate(rr):q['fall']=float(raw[group,'Flight length'][i]);q['drift']=(float(raw_drift[i,0]),float(raw_drift[i,1]),q['drift'][2])
 span=np.asarray([C.phenology_spans(group,q) for q in rr],dtype='<f4');orig={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[ids[q['owner']] for q in rr]};assert all(h32(x)==F[k] and np.array_equal(np.asarray(x,dtype='<f4'),raw[group,k]) for k,x in orig.items()),group
 if group.startswith('adult leaf'):
  j=int(group[-1]);donor='Mature lamina donor '+str(j+1)+' | distinct anatomy';curve=curves['adult '+str(j)]
 elif group=='leader juvenile leaf':donor='Upper leader true young lamina | same measured leaf anatomy';curve=curves['nursery']
 else:donor='Nursery true leaf | anatomical veins and real petiole';curve=curves['nursery']
 ds=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][group]));poses=[raw[group,'pose:'+str(t)].reshape(n,3) for t in ds];x=X['actualAllOriginalDirectLeafSourceActorTransfers'][group];pr=V['actualGroupProfileSources'][group];path=D/pr['sourcePath'];assert H(path)==pr['sourceSHA256'];profile=np.loadtxt(path,dtype='<f4',delimiter=',',ndmin=2);assert h32(profile)==pr['exactWholeFloat32NumericTableSHA256']
 assert h32(angles)==x['actualOldNativeStationAttitudeSHA256'] and h32(rest)==x['actualOldNativeGroundRestEulerSHA256'] and h32(donors[donor][0])==x['actualOldExactOriginalDonorBasisSHA256'] and h32(donors[donor][1])==x['actualOldExactOriginalDonorFoldedSHA256'] and h32(curve)==x['actualOldNativeDonorFoldBezierCoordinatesSHA256']
 attrs,pf=prepare(group,rr,poses,ds,angles,rest,donors[donor],curve,C.phenology_spans,sp['H'],soil,audit_dense=False,safety_override=x['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32'],profile_override=profile)
 assert pf['actualSourceFieldsSHA256']==x['actualSourceFieldsSHA256'] and pf['actualOnlyMeasuredShortGroundLifetimeRowsExtended']==x['actualOnlyMeasuredShortGroundLifetimeRowsExtended']
 names=sorted(attrs);arr=np.column_stack([attrs[k] for k in names]).astype('<f4');path=CURRENT/'src/field-fixtures'/('-'.join(group.split())+'.csv')
 with path.open('x') as h:np.savetxt(h,arr,delimiter=',',fmt='%.9g')
 tab=np.loadtxt(path,dtype='<f4',delimiter=',',ndmin=2);assert np.array_equal(arr,tab);metadata=[];start=0
 for k in names:
  v=attrs[k];c=v.shape[1] if v.ndim==2 else 1;assert h32(tab[:,start:start+c])==x['actualSourceFieldsSHA256'][k];metadata.append({'name':k,'firstColumn':start,'columnCount':c,'nativeFloat32BytesSHA256':h32(v),'type':'FLOAT_VECTOR' if c==3 else 'FLOAT'});start+=c
 assert len(metadata)==30 and arr.shape==(n,start)
 out[group]={'actualOriginalDirectLeafRows':n,'actualFixtureSourcePath':path.relative_to(CURRENT).as_posix(),'actualFixtureSourceSHA256':H(path),'actualFixtureSourceBytes':path.stat().st_size,'actualFullFloat32TableSHA256':h32(arr),'actualColumns':metadata,'actualExactNewSourceFieldsSHA256':x['actualSourceFieldsSHA256'],'actualOriginalNativeScalarFieldHashes':F,'actualOriginalNativePointPoseHashesByDate':E['actualExpectedSourceMeasuredStationPoseHashes'][group],'actualOriginalNativeHistoricalFrozenAnchorSHA256':E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedFrozenSourceAnchorFloat32SHA256'],'actualOriginalNativeHistoricalGradeSHA256':E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedLandingGradeFloat32SHA256'],'actualOriginalNativeRestEulerSHA256':h32(rest),'actualOriginalNativeStationEulerSHA256':h32(angles),'actualExactOriginalNativeDonorBasisSHA256':h32(donors[donor][0]),'actualExactOriginalNativeDonorFoldedSHA256':h32(donors[donor][1])}
 count+=n;print('EXACT REDBUD FIXTURE',group,n,arr.shape,H(path),flush=True)
assert count==14870
r={'kind':'Actual original native C3.9 complete C3.10 direct same-leaf field source replay, exact source ground profile prior independent proof, no native','actualCurrentOriginalParentNativeRawSHA256':H(RAW),'actualCurrentOriginalParentIndependentNativeStockSHA256':H(stock),'actualPriorFullC310SourceManifestSHA256':H(D/'SOURCE-CHECKPOINT-C3-10.json'),'actualPriorFullC310SourceExpectationSHA256':H(expected),'actualPriorFullC310OriginalGroundProfileManifestSHA256':H(profile_manifest),'actualOriginalTrueNativeTerrainVerticesSHA256':terrain_proof['actualOriginalNativeSoilPositionsSHA256'],'actualCompleteCurrentDirectLeafSameOriginalActorRows':count,'actualAllCompleteSourceFieldFixtureGroups':out,'actualEveryExactNewOriginalLeafFieldHashVerified':True,'actualPureBundledNumPyVersion':np.__version__,'nativeStarted':False}
p=CURRENT/'src/ACTUAL-C39-LOCAL-LEAF-TRANSFER-FIXTURES.json'
with p.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write(chr(10))
print('OUTPUT',H(p),sum(x['actualFixtureSourceBytes'] for x in out.values()),flush=True)
