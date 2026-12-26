#!/usr/bin/env python3
"""Actual exact parent native source point deck, CustomData attitudes,
old donor geometry, source FCurve handles and real corrected host wind.
Independent full detached-transfer source proof (no bpy/native launch).
"""
from pathlib import Path
import hashlib,json,sys,collections,time
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';OLD=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';sys.path.insert(0,str(D/'src'))
from actual_native_source_fields import read_native,H
from persistent_spray_wood import growth_fields,h32,ease
from detached_petiole_transfer import PAIR,prepare,GROUND_N,ROW,BLADE,DROP,LOSS,ATTACHED_EXIT,ATTACHED_CLOSE,ANCHOR,EULER,SIZE,GROUND,EXIT,DECAY,GROUND_SAMPLES,source_loss_events,detached_gate,terrain,exact_terrain_grid,ActualPolarGround
from leaf_fold_clock import leaf_fold_keys
import cambial_wood as C
from true_host_seats import TrueHostSeats

def J(p):return json.loads(p.read_text())
assert H(P/'SOURCE-CHECKPOINT-C2-9.json')=='e6e221005245475c80f412bbbad3fa7606c79415bb70cbf219c4ce5693aa490f'
Epath=OLD/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(Epath)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041';E=J(Epath)
Spath=P/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json';assert H(Spath)=='4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5';S=J(Spath)
oldfall=P/'actual-detached-petiole-transfer-source-audit-v1/ACTUAL-DETACHED-PETIOLE-TRANSFER-SOURCE-AUDIT.json';assert H(oldfall)=='650bb79b2296b2bce1c28a5ab414a2ebe74bc522bd62615f419f24328d6f67bb';AF=J(oldfall);oldreports={x['originalDetachedGroup']:x for x in AF['groupActualNativeSourceEvidence']}
groups={g:E['expectedOrgansByGroup'][g] for g in set(PAIR)|set(PAIR.values())};lookup=collections.defaultdict(list)
for g,n in groups.items():
 for k,h in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
 for f,h in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+f))
 if g in PAIR:lookup[n*12,E['sourceAllDetachedGroupReleaseAndGradeHashes'][g]['correctedFrozenSourceAnchorFloat32SHA256']].append((g,'frozen'))
for g,v in S['actualOriginalFourDonors'].items():
 for k,h in (('basis',v['originalActualNativeFullBasisSHA256']),('alternate',v['originalActualNativeFoldedSHA256'])):lookup[795*12,h].append(('donor '+g,k))
for f,h in E['newExactWindReferencePoseHashes'].items():lookup[114*12,h].append(('control',str(f)))
keys={g:leaf_fold_keys(True,1 if g=='young spray' else int(g[-1]),'nursery spray' if g=='young spray' else 'spray') for g in PAIR.values()}
raw,custom,curves=read_native(groups,lookup,keys)
vertices,faces,radii=exact_terrain_grid();actual_vertices=custom['terrain','position'];actual_corners=custom['terrain','.corner_vert'];actual_offsets=custom['terrain','face offsets'];assert np.array_equal(vertices,actual_vertices) and np.array_equal(np.array([i for f in faces for i in f],dtype='<i4'),actual_corners) and np.array_equal(np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i4'),actual_offsets)
soil=ActualPolarGround(actual_vertices,faces,radii);terrain_proof={'actualNativeOriginalTerrainVerticesSHA256':h32(actual_vertices),'actualNativeOriginalTerrainCornerVerticesSHA256':hashlib.sha256(actual_corners.astype('<i4').tobytes()).hexdigest(),'actualNativeOriginalTerrainFaceOffsetsSHA256':hashlib.sha256(actual_offsets.astype('<i4').tobytes()).hexdigest(),'actualOriginalNativeSourceVertexCount':len(actual_vertices),'actualOriginalNativeSourceFaceCount':len(faces),'allOriginalNativeTerrainConvexDefaultQuadTriangleNormalPairDotMinimum':soil.minQuadDefaultTriangleNormalsDot,'exactOriginalSourceTerrainByteReadback':True,'sourceMeshesUnmodified':True,'nativeActualLoopTriangleAndRayReadbackStillPending':True}
ids=sorted(map(int,E['newExactWindReferencePoseHashes']));control=[raw['control',str(f)].reshape(114,3) for f in ids]
# Exact original source roster/phase/attitudes, same geometry unchanged from
# actual C2.8.1 native and sealed C2.9 source. All current data derived.
sp,axes=C.grow_tree('copper-beech');rows=C.org('copper-beech',sp,axes);assert {k:len(v) for k,v in rows.items()}==E['expectedOrgansByGroup'];ord={k:i for i,k in enumerate(axes)}
results={};tot=collections.Counter();worstmin=1.;worstmax=0.
for g,n in groups.items():
 r=rows[g];span=np.asarray([C.phenology_spans(g,q) for q in r],dtype='<f4');fields={'Start frame':[q['birth'] for q in r],'Exit frame':[q['end'] for q in r],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in r],'Flight length':[q['fall'] for q in r],'Specimen scale':[q['scale'] for q in r],'Wind and phyllotaxis phase':[q['flutter'] for q in r],'Support axis ordinal':[ord[q['owner']] for q in r]}
 assert all(h32(v)==E['sourceScalarAttributeHashes'][g][k] and np.array_equal(np.asarray(v,dtype='<f4'),raw[g,k]) for k,v in fields.items())
 assert np.array_equal(np.asarray([q['drift'][:2] for q in r],dtype='<f4'),custom[g,'Drift and true grade'][:,:2]),g
 if g in E['actualWindAffectedOrganRouteHashes']:assert h32(custom[g,'Physical distal wind host route'])==E['actualWindAffectedOrganRouteHashes'][g]
 else:assert (g,'Physical distal wind host route') not in custom
for fall,g in PAIR.items():
 r=rows[g];fr=rows[fall];gi='1' if g=='young spray' else g[-1];dp=S['actualOriginalFourDonors'][gi];pv=np.asarray(dp['pureSourceExpectedOriginalLerpPivots'],dtype='<f4');base=raw['donor '+gi,'basis'].reshape(795,3);alt=raw['donor '+gi,'alternate'].reshape(795,3)
 donor={'pivots':pv,'basis':np.asarray([base[15+78*j:15+78*(j+1)]-pv[j] for j in range(10)],dtype='<f4'),'alternate':np.asarray([alt[15+78*j:15+78*(j+1)]-pv[j] for j in range(10)],dtype='<f4')}
 # Actual native original lamina coordinates (same original donor in C2.9).
 for j,x in enumerate(dp['originalFullNativeBladeBasisAndFoldedSubsetsPreserveExactSHA256']):assert h32(base[15+78*j:15+78*(j+1)])==x['basis'] and h32(alt[15+78*j:15+78*(j+1)])==x['alternate'] and np.max(np.abs(donor['basis'][j]+pv[j]-base[15+78*j:15+78*(j+1)]))<1e-7
 gf=growth_fields(r,axes,C.reach,C.birth_switch,C.phenology_spans,g);q=S['groupActualFields'][g];assert h32(gf[:,0])==q['twigBirthFloat32SHA256'] and h32(gf[:,1])==q['twigSpanFloat32SHA256']
 date=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g]));poses=[raw[g,'pose:'+str(f)].reshape(len(r),3) for f in date];route=custom.get((g,'Physical distal wind host route'),np.zeros(len(r),dtype='<f4'));ang=custom[g,'Station attitude']
 attrs,proof=prepare(fall,fr,r,donor,poses,date,control,ids,route,ang,gf,C.phenology_spans,soil)
 assert proof['actualUniqueCorrespondingOriginalSprayRows']==len(fr) and proof['originalSourceSamePhysicalOwnerSeatMappingSHA256']==oldreports[fall]['actualDistinctRepresentativeRowToSameSprayRowIndexSHA256']
 proof['oldActualNativeStoredFoldCurveHandleCoordsSHA256']=h32(curves[g]);proof['oldActualNativeStoredFoldCurveKeysAndHandles']=curves[g].astype('f8').tolist();proof['actualOriginalNodeBladeLocalGeometrySHA256s']=[{'basis':h32(x),'alternate':h32(y)} for x,y in zip(donor['basis'],donor['alternate'])]
 # Exact complementary source native predicate around each real event.
 e=attrs[ATTACHED_EXIT];c=attrs[ATTACHED_CLOSE];event=attrs[DROP];loss=attrs[LOSS];stage=np.array([list(np.asarray([.9,.7,.5,.3,.15,0.],dtype='<f4')).index(v) for v in loss]);assert np.all(detached_gate(event,e,c,stage)&~detached_gate(np.nextafter(event,np.float32(-np.inf)),e,c,stage))
 # All held prior author fields (including old q chronology) are unchanged.
 # New actual representative count and flight/drift exactly same; no new
 # blade created during attached→detached gate at any date.
 tot['sameOriginalRepresentativeRows']+=len(fr);tot['oldAlreadyVanishedBeforeLandingRows']+=proof['originalAlreadyVanishedBeforeLandingRows'];tot['onlyMeasuredShortLifetimeExtensionRows']+=proof['actualOnlyMeasuredShortSourceLifetimeExtendedRows'];worstmin=min(worstmin,proof['physicalRealGroundSourceVertexEnvelope']['sourceMinActualVertexGradeClearanceM']);worstmax=max(worstmax,proof['physicalRealGroundSourceVertexEnvelope']['sourceMaxActualMinVertexHoverM']);results[fall]=proof
 print(fall,'rows',len(fr),'min/max source ground clearance',{k:v for k,v in proof['physicalRealGroundSourceVertexEnvelope'].items() if k!='allPerRowMeasuredContactClearanceFloat32'},'max release correction',proof['actualMaximumOriginalReleaseEventCorrectionFrames'],flush=True)
assert tot['sameOriginalRepresentativeRows']==11988 and tot['oldAlreadyVanishedBeforeLandingRows']==81 and tot['onlyMeasuredShortLifetimeExtensionRows']==131
out={'kind':'Exact actual existing native detached-row source geometry and mask handoff; new source no native yet','actualOldNeutralNativeRawSHA256':'0162c2225f0207a3bea4a7bac96f62f80fb9b6666e3dc3e1ab5beca190c2b3d2','actualOldNativeSourceExpectationSHA256':H(Epath),'exactC29ParentSourceManifestSHA256':H(P/'SOURCE-CHECKPOINT-C2-9.json'),'exactC29ParentAnnualSourceExpectationSHA256':H(Spath),'actualProvenOldDetachedRepresentativeSourceGapSHA256':H(oldfall),'actualExistingNativeOldSourceClockAndPhysicalFieldsAllMatched':True,'actualOriginalSourceDetachedRepresentativesTotals':dict(tot),'actualOriginalTrueNativeTerrainMeshSource':terrain_proof,'actualSourceGlobalGroundVertexEnvelopeMinClearanceM':worstmin,'actualSourceGlobalGroundVertexEnvelopeMaxHoverM':worstmax,'actualSourceAndRealExistingBladeReleaseFields':results,'pureNumericStockBundledNumpyVersion':np.__version__,'nativeStarted':False,'limit':'New source exact real node position with original routed wind and original native donor lamina. Actual old native terrain vertices and face corner indices read exactly, native default convex triangular source surface used for original leaf ground contact envelope. Actual native author, evaluated near release, ground/film optics and real native loop triangle/ray check pending. No new representatives of the other old disappearing laminae. Actual old original source data fields kept intact. Only 131 evidenced previously vanished or subframe-grounded juveniles get original fade span plus one real grounded frame; all prior flight/drift fixed.'}
p=D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('RESULT',H(p),dict(tot),worstmin,worstmax,flush=True)
