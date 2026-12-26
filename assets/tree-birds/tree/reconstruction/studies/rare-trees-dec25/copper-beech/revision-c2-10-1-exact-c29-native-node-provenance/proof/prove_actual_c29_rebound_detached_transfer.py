#!/usr/bin/env python3
"""Exact independently reopened actual C2.9 native single-donor parent
rebinding. Prior C2.10 source was held on the old inferred pivot hash, not
a geometry defect. Re-dense-check all affected original fall rows; every
unaffected original field/geometry byte retains proven old physical
contact. No native launch, guard weakening, owner or count change."""
from pathlib import Path
import hashlib,json,sys,collections
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';OLD=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';sys.path.insert(0,str(D/'src'))
from read_actual_c29_all_source_fields import read_native,H,RAW
from read_actual_c29_single_donors import read_c29
from persistent_spray_wood import growth_fields,h32
from detached_petiole_transfer import PAIR,prepare,BLADE,GROUND_SAFETY,exact_terrain_grid,ActualPolarGround
from leaf_fold_clock import leaf_fold_keys
import cambial_wood as C
def J(p):return json.loads(p.read_text())
oldexpect=D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json';assert H(oldexpect)=='c850d48a7fab0cb9fb4cf425af3abe9344c5b7b8a630581cae1f93693d1b3053';previous=J(oldexpect)
diag=Q/'ACTUAL-C210-PARENT-DONOR-EXACT-BINDING-FAILURE.json';assert H(diag)=='0d95079605a3592a10406d823f5669d2de051184cc2116dd15deac85e299853f'
Epath=OLD/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(Epath)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041';E=J(Epath);Spath=P/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json';assert H(Spath)=='4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5';S=J(Spath)
groups={g:E['expectedOrgansByGroup'][g] for g in set(PAIR)|set(PAIR.values())};lookup=collections.defaultdict(list)
for g,n in groups.items():
 for k,h in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
 for f,h in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+f))
 if g in PAIR:lookup[n*12,E['sourceAllDetachedGroupReleaseAndGradeHashes'][g]['correctedFrozenSourceAnchorFloat32SHA256']].append((g,'frozen'))
for g,v in S['actualOriginalFourDonors'].items():
 for k,h in (('basis',v['originalActualNativeFullBasisSHA256']),('alternate',v['originalActualNativeFoldedSHA256'])):lookup[795*12,h].append(('donor '+g,k))
for f,h in E['newExactWindReferencePoseHashes'].items():lookup[114*12,h].append(('control',str(f)))
keys={g:leaf_fold_keys(True,1 if g=='young spray' else int(g[-1]),'nursery spray' if g=='young spray' else 'spray') for g in PAIR.values()}
raw,custom,curves=read_native(groups,lookup,keys);real,author,stock=read_c29()
vertices,faces,radii=exact_terrain_grid();actual_vertices=custom['terrain','position'];actual_corners=custom['terrain','.corner_vert'];actual_offsets=custom['terrain','face offsets'];assert np.array_equal(vertices,actual_vertices) and np.array_equal(np.array([i for f in faces for i in f],dtype='<i4'),actual_corners) and np.array_equal(np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i4'),actual_offsets);soil=ActualPolarGround(actual_vertices,faces,radii)
assert h32(actual_vertices)==previous['actualOriginalTrueNativeTerrainMeshSource']['actualNativeOriginalTerrainVerticesSHA256'];ids=sorted(map(int,E['newExactWindReferencePoseHashes']));control=[raw['control',str(f)].reshape(114,3) for f in ids]
sp,axes=C.grow_tree('copper-beech');rows=C.org('copper-beech',sp,axes);assert {k:len(v) for k,v in rows.items()}==E['expectedOrgansByGroup'];ord={k:i for i,k in enumerate(axes)}
for g,n in groups.items():
 r=rows[g];span=np.asarray([C.phenology_spans(g,q) for q in r],dtype='<f4');fields={'Start frame':[q['birth'] for q in r],'Exit frame':[q['end'] for q in r],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in r],'Flight length':[q['fall'] for q in r],'Specimen scale':[q['scale'] for q in r],'Wind and phyllotaxis phase':[q['flutter'] for q in r],'Support axis ordinal':[ord[q['owner']] for q in r]}
 assert all(h32(v)==E['sourceScalarAttributeHashes'][g][k] and np.array_equal(np.asarray(v,dtype='<f4'),raw[g,k]) for k,v in fields.items())
 assert np.array_equal(np.asarray([q['drift'][:2] for q in r],dtype='<f4'),custom[g,'Drift and true grade'][:,:2])
 if g in E['actualWindAffectedOrganRouteHashes']:assert h32(custom[g,'Physical distal wind host route'])==E['actualWindAffectedOrganRouteHashes'][g]
 else:assert (g,'Physical distal wind host route') not in custom
results={};summary=[];all_tot=collections.Counter();worstmin=1.;worstmax=0.
for fall,g in PAIR.items():
 r=rows[g];fr=rows[fall];gi='1' if g=='young spray' else g[-1];dp=S['actualOriginalFourDonors'][gi];pv=np.asarray(dp['pureSourceExpectedOriginalLerpPivots'],dtype='<f4');bas=raw['donor '+gi,'basis'].reshape(795,3);alt=raw['donor '+gi,'alternate'].reshape(795,3)
 olddonor={'pivots':pv,'basis':np.asarray([bas[15+78*j:15+78*(j+1)]-pv[j] for j in range(10)],dtype='<f4'),'alternate':np.asarray([alt[15+78*j:15+78*(j+1)]-pv[j] for j in range(10)],dtype='<f4')}
 realdonor={k:real[g][k] for k in ('pivots','basis','alternate')};ang=real[g]['angles'];assert np.array_equal(ang,custom[g,'Station attitude'])
 x=previous['actualSourceAndRealExistingBladeReleaseFields'][fall];assert h32(ang)==x['originalSourceFloat32StationAttitudeSHA256']
 assert all(h32(b)==v['basis'] and h32(a0)==v['alternate'] for b,a0,v in zip(olddonor['basis'],olddonor['alternate'],x['actualOriginalNodeBladeLocalGeometrySHA256s']))
 diff_nodes=[i for i in range(10) if not (np.array_equal(olddonor['pivots'][i],realdonor['pivots'][i]) and np.array_equal(olddonor['basis'][i],realdonor['basis'][i]) and np.array_equal(olddonor['alternate'][i],realdonor['alternate'][i]))];assert diff_nodes==[0,2]
 gf=growth_fields(r,axes,C.reach,C.birth_switch,C.phenology_spans,g);q=S['groupActualFields'][g];assert h32(gf[:,0])==q['twigBirthFloat32SHA256'] and h32(gf[:,1])==q['twigSpanFloat32SHA256']
 date=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g]));poses=[raw[g,'pose:'+str(f)].reshape(len(r),3) for f in date];route=custom.get((g,'Physical distal wind host route'),np.zeros(len(r),dtype='<f4'))
 safe0=np.asarray(x['physicalRealGroundSourceVertexEnvelope']['allPerRowMeasuredContactClearanceFloat32'],dtype='<f4')
 def prep(falling,donor,dense,safe=None):return prepare(fall,falling,r,donor,poses,date,control,ids,route,ang,gf,C.phenology_spans,soil,audit_dense=dense,safety_override=safe)
 oldfields,p0=prep(fr,olddonor,False,safe0);need=p0['actualExactNativeSourceClockFieldHashes']==x['actualExactNativeSourceClockFieldHashes'];assert need,('actual previous original source field baseline',fall)
 new0,p1=prep(fr,realdonor,False,safe0);assert np.array_equal(oldfields[BLADE],new0[BLADE]) and p0['actualOriginalLossStageSHA256']==p1['actualOriginalLossStageSHA256'] and p0['originalSourceSamePhysicalOwnerSeatMappingSHA256']==p1['originalSourceSamePhysicalOwnerSeatMappingSHA256']
 mask=np.isin(oldfields[BLADE].astype(int),diff_nodes);idx=np.flatnonzero(mask);safe=safe0.copy()
 for label,v in oldfields.items():assert np.array_equal(v[~mask],new0[label][~mask]),('unaffected actual original source fields',fall,label)
 inherited=x['physicalRealGroundSourceVertexEnvelope'];mn=float(inherited['sourceMinActualVertexGradeClearanceM']);mx=float(inherited['sourceMaxActualMinVertexHoverM'])
 if len(idx):
  sub=[fr[i] for i in idx];dfields,dp0=prep(sub,realdonor,True);sd=dp0['physicalRealGroundSourceVertexEnvelope'];safe[mask]=dfields[GROUND_SAFETY];mn=min(mn,sd['sourceMinActualVertexGradeClearanceM']);mx=max(mx,sd['sourceMaxActualMinVertexHoverM'])
 else:dfields=None;sd={}
 fields,proof=prep(fr,realdonor,False,safe)
 for label,v in oldfields.items():
  assert np.array_equal(v[~mask],fields[label][~mask]),('final unaffected original actor data bytes',fall,label)
  if dfields is not None:assert np.array_equal(fields[label][mask],dfields[label]),('all affected physical dense field bytes',fall,label)
 assert mn>=.000099 and mx<.0015
 proof['physicalRealGroundSourceVertexEnvelope']={'sourceMinActualVertexGradeClearanceM':mn,'sourceMaxActualMinVertexHoverM':mx,'allActualSourceSettledShapeFoldDecaySamples':153,'actualPerRowMeasuredClearanceMinM':float(safe.min()),'actualPerRowMeasuredClearanceMaxM':float(safe.max()),'actualOnlyMeasuredRowsBeyondMinimumClearanceCount':int(np.count_nonzero(safe>.00010+1e-8)),'actualPerRowMeasuredGroundClearanceSHA256':h32(safe),'allPerRowMeasuredContactClearanceFloat32':[float(v) for v in safe],'actualPreviousExactPhysicalUnchangedRowsSourceProofInherited':len(fr)-len(idx),'actualPreciselyChangedNativeDonorParentRowsDenseRechecked':len(idx),'actualRecheckedSubsetPhysicalEnvelope':{k:v for k,v in sd.items() if k!='allPerRowMeasuredContactClearanceFloat32'}}
 proof['actualOriginalNodeBladeLocalGeometrySHA256s']=[{'basis':h32(b),'alternate':h32(a0)} for b,a0 in zip(realdonor['basis'],realdonor['alternate'])];proof['actualOriginalNodePivotSourceSHA256']=h32(realdonor['pivots']);proof['oldActualNativeStoredFoldCurveHandleCoordsSHA256']=h32(curves[g]);proof['oldActualNativeStoredFoldCurveKeysAndHandles']=curves[g].astype('f8').tolist()
 proof['actualOriginalPriorInferredParentPivotFailureOnly']=True;proof['actualExactNativeParentDonorSourceVerifiedBetweenAuthorAndStock']=True
 prior_k={k:v for k,v in x['actualExactNativeSourceClockFieldHashes'].items() if proof['actualExactNativeSourceClockFieldHashes'][k]!=v}
 summary.append({'group':fall,'actualOriginalRows':len(fr),'actualChangedSelectedNodeRows':len(idx),'actualUnchangedRows':len(fr)-len(idx),'actualChangedSelectedBladeOrdinal':sorted(set(map(int,fields[BLADE][mask]))),'actualOldApproximatePivotToVerifiedNativeParentChangedFieldLabels':sorted(prior_k),'actualAllNativeSourceHistoricalClocksOwnerAndSelectionExact':True,'actualUnchangedPhysicalFieldRowsByteExact':True,'actualSourceGroundMinM':mn,'actualSourceGroundMaxM':mx})
 results[fall]=proof;all_tot['sameOriginalRepresentativeRows']+=len(fr);all_tot['oldAlreadyVanishedBeforeLandingRows']+=proof['originalAlreadyVanishedBeforeLandingRows'];all_tot['onlyMeasuredShortLifetimeExtensionRows']+=proof['actualOnlyMeasuredShortSourceLifetimeExtendedRows'];all_tot['actualPreciseParentDonorAffectedRowsRechecked']+=len(idx);worstmin=min(worstmin,mn);worstmax=max(worstmax,mx)
 print(fall,'affected nodes',len(idx),'old unaffected',len(fr)-len(idx),'changed fields',len(prior_k),'minmax',mn,mx,flush=True)
assert all_tot['sameOriginalRepresentativeRows']==11988 and all_tot['oldAlreadyVanishedBeforeLandingRows']==81 and all_tot['onlyMeasuredShortLifetimeExtensionRows']==131
out={**previous,'kind':'Exact actual C2.9 independently native-read donor/source binding replacing only inaccurate old inferred donor-local pivot bytes, all original representative identity, source clock, donor anatomy and actual original terrain fixed','actualPreviousC210ExactSourceProofSHA256':H(oldexpect),'actualFailedC210SourceBindingDiagnosisSHA256':H(diag),'actualOldNeutralNativeRawSHA256':H(RAW),'actualActualParentIndependentStockSHA256':'560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c','actualParentNativeAuthorReceiptSHA256':'343f235ac1c8b068b7be8fa839c99ca57cb109f38fef43ba2128ef3d7b30cd50','actualOriginalSourceDetachedRepresentativesTotals':dict(all_tot),'actualSourceGlobalGroundVertexEnvelopeMinClearanceM':worstmin,'actualSourceGlobalGroundVertexEnvelopeMaxHoverM':worstmax,'actualSourceAndRealExistingBladeReleaseFields':results,'actualExactNativeParentReboundSubsetAudits':summary,'pureNumericStockBundledNumpyVersion':np.__version__,'nativeStarted':False}
p=Q/'ACTUAL-DETACHED-TRANSFER-EXACT-C29-EXPECTATIONS.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(p),dict(all_tot),worstmin,worstmax,flush=True)
