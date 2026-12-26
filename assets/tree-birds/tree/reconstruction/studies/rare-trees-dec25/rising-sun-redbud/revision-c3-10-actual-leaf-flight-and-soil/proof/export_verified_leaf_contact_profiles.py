#!/usr/bin/env python3
"""Independently actual saved native direct leaf row, old donor, real soil
mesh, source historical flight/ground data; additive exact no-native proof.
"""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity';sys.path.insert(0,str(D/'src'))
from read_actual_redbud_native_leaf_soil_geometry import read_native,H,RAW
from leaf_mass_contact import prepare,exact_terrain_grid,ActualPolarGround,h32,SAMPLES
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
ex_path=D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';expect=J(ex_path);result={};tot=collections.Counter();profiles=D/'src/ground-profiles';profiles.mkdir(exist_ok=False)
for group,n in sorted(G.items()):
 rr=[dict(q) for q in rows[group]];f=E['sourceScalarAttributeHashes'][group];raw_drift=custom[group,'Drift and true grade'];rest=custom[group,'Natural ground resting attitude'];angles=custom[group,'Station attitude'];assert h32(raw_drift)==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedLandingGradeFloat32SHA256'] and h32(custom[group,'Actual release attachment'])==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedFrozenSourceAnchorFloat32SHA256']
 # Old actual native authority for already corrected height-aware late
 # flight/XY drift. No new q values estimated or original source file edit.
 for i,q in enumerate(rr):q['fall']=float(raw[group,'Flight length'][i]);q['drift']=(float(raw_drift[i,0]),float(raw_drift[i,1]),q['drift'][2])
 span=np.asarray([C.phenology_spans(group,q) for q in rr],dtype='<f4');orig={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[ids[q['owner']] for q in rr]};assert all(h32(x)==f[k] and np.array_equal(np.asarray(x,dtype='<f4'),raw[group,k]) for k,x in orig.items()),group
 if group.startswith('adult leaf'):
  i=int(group[-1]);donor='Mature lamina donor '+str(i+1)+' | distinct anatomy';curve=curves['adult '+str(i)]
 elif group=='leader juvenile leaf':donor='Upper leader true young lamina | same measured leaf anatomy';curve=curves['nursery']
 else:donor='Nursery true leaf | anatomical veins and real petiole';curve=curves['nursery']
 ds=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][group]));poses=[raw[group,'pose:'+str(t)].reshape(n,3) for t in ds]
 x=expect['actualAllOriginalDirectLeafSourceActorTransfers'][group];attrs,proof=prepare(group,rr,poses,ds,angles,rest,donors[donor],curve,C.phenology_spans,sp['H'],soil,audit_dense=False,safety_override=x['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32']);assert proof['actualSourceFieldsSHA256']==x['actualSourceFieldsSHA256'],group
 profile=np.column_stack([attrs[k] for k in SAMPLES]).astype('<f4');path=profiles/(group.replace(' ','-')+'.csv')
 with path.open('x') as h:np.savetxt(h,profile,delimiter=',',fmt='%.9g')
 recovered=np.loadtxt(path,delimiter=',',dtype='<f4',ndmin=2);assert np.array_equal(profile,recovered) and all(h32(recovered[:,i])==x['actualSourceFieldsSHA256'][k] for i,k in enumerate(SAMPLES)),group
 result[group]={'actualSourceRows':len(profile),'actualColumns':len(SAMPLES),'sourcePath':path.relative_to(D).as_posix(),'sourceBytes':path.stat().st_size,'sourceSHA256':H(path),'exactWholeFloat32NumericTableSHA256':h32(recovered),'actualIndependentOriginalExactFieldHashes':{k:x['actualSourceFieldsSHA256'][k] for k in SAMPLES},'fullFloat32RoundtripBleedsNoValues':True};tot['actualActors']+=len(profile)
 print(group,len(profile),'exact source CSV bytes',path.stat().st_size,H(path),flush=True)
assert tot['actualActors']==14870
r={'kind':'Exact readable source contact field fixtures derived independently from actual old native donor/soil source, same exact original source dense physical proof. Future native author consumes these pinned fields after exact source input matching, no native cap change.','actualFullIndependentSourceExpectationSHA256':H(ex_path),'actualOldNativeNeutralRawSHA256':H(RAW),'actualAllPhysicalSourceOriginalDirectLeafActorRows':tot['actualActors'],'actualOriginalRealTerrainSourceMeshSHA256':h32(v),'actualGroupProfileSources':result,'nativeStarted':False,'pureStockBundledNumpyVersion':np.__version__}
p=D/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json'
with p.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
print('RESULT',H(p),dict(tot),flush=True)
