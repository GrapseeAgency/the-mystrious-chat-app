#!/usr/bin/env python3
"""Exact independently reopened actual C2.9 native single-donor parent
rebinding. Prior C2.10 source was held on the old inferred pivot hash, not
a geometry defect. Re-dense-check all affected original fall rows; every
unaffected original field/geometry byte retains proven old physical
contact. No native launch, guard weakening, owner or count change."""
from pathlib import Path
import hashlib,json,sys,collections
import numpy as np
Q=Path(__file__).resolve().parent;CURRENT=Q.parent;D=CURRENT.parent/'revision-c2-10-1-exact-c29-native-node-provenance';sys.path.insert(0,str(D/'proof'));P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';OLD=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';sys.path.insert(0,str(D/'src'))
from read_actual_c29_all_source_fields import read_native,H,RAW
import read_actual_c29_single_donors as original_donors
original_donors.parser=D.parent/'revision-c2-10-actual-leaf-release-continuity/proof/actual_native_source_fields.py'
assert H(original_donors.parser)=='7d634757c18dbcd2464e4af60fedb5a7be9f5a5300d5baa5078e69cd66f11c3d'
read_c29=original_donors.read_c29
from persistent_spray_wood import growth_fields,h32
from detached_petiole_transfer import PAIR,prepare,BLADE,GROUND_SAFETY,exact_terrain_grid,ActualPolarGround
from leaf_fold_clock import leaf_fold_keys
import cambial_wood as C
def J(p):return json.loads(p.read_text())
oldexpect=D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json';assert H(oldexpect)=='fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483';previous=J(oldexpect)
diag=D/'proof/ACTUAL-C210-PARENT-DONOR-EXACT-BINDING-FAILURE.json';assert H(diag)=='0d95079605a3592a10406d823f5669d2de051184cc2116dd15deac85e299853f'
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

out={};count=0
for fall,g in sorted(PAIR.items()):
 r=rows[g];fr=rows[fall];x=previous['actualSourceAndRealExistingBladeReleaseFields'][fall];realdonor={k:real[g][k] for k in ('pivots','basis','alternate')};ang=real[g]['angles'];assert np.array_equal(ang,custom[g,'Station attitude']) and h32(ang)==x['originalSourceFloat32StationAttitudeSHA256']
 assert h32(realdonor['pivots'])==x['actualOriginalNodePivotSourceSHA256'] and all(h32(b)==v['basis'] and h32(a0)==v['alternate'] for b,a0,v in zip(realdonor['basis'],realdonor['alternate'],x['actualOriginalNodeBladeLocalGeometrySHA256s']))
 gf=growth_fields(r,axes,C.reach,C.birth_switch,C.phenology_spans,g);q=S['groupActualFields'][g];assert h32(gf[:,0])==q['twigBirthFloat32SHA256'] and h32(gf[:,1])==q['twigSpanFloat32SHA256']
 date=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g]));poses=[raw[g,'pose:'+str(f)].reshape(len(r),3) for f in date];route=custom.get((g,'Physical distal wind host route'),np.zeros(len(r),dtype='<f4'));safe=np.asarray(x['physicalRealGroundSourceVertexEnvelope']['allPerRowMeasuredContactClearanceFloat32'],dtype='<f4')
 fields,pf=prepare(fall,fr,r,realdonor,poses,date,control,ids,route,ang,gf,C.phenology_spans,soil,audit_dense=False,safety_override=safe)
 assert pf['actualExactNativeSourceClockFieldHashes']==x['actualExactNativeSourceClockFieldHashes'] and pf['actualOriginalLossStageSHA256']==x['actualOriginalLossStageSHA256'] and pf['originalSourceSamePhysicalOwnerSeatMappingSHA256']==x['originalSourceSamePhysicalOwnerSeatMappingSHA256'] and pf['actualOnlyMeasuredShortSourceLifetimeExtendedRows']==x['actualOnlyMeasuredShortSourceLifetimeExtendedRows']
 names=sorted(fields);data=np.column_stack([fields[k] for k in names]).astype('<f4');p=CURRENT/'src/field-fixtures'/('-'.join(fall.split())+'.csv')
 with p.open('x') as h:np.savetxt(h,data,delimiter=',',fmt='%.9g')
 check=np.loadtxt(p,delimiter=',',dtype='<f4',ndmin=2);assert np.array_equal(check,data)
 cols=[];start=0
 for name in names:
  v=fields[name];n=v.shape[1] if v.ndim==2 else 1;v0=check[:,start:start+n];assert h32(v0)==x['actualExactNativeSourceClockFieldHashes'][name]
  cols.append({'name':name,'firstColumn':start,'columnCount':n,'nativeFloat32BytesSHA256':h32(v),'type':'FLOAT_VECTOR' if n==3 else 'FLOAT'});start+=n
 assert data.shape==(len(fr),start)
 out[fall]={'actualOriginalParentAnnualGroup':g,'actualOriginalDetachedRepresentativeCount':len(fr),'actualFixtureSourcePath':p.relative_to(CURRENT).as_posix(),'actualFixtureSourceSHA256':H(p),'actualFixtureSourceBytes':p.stat().st_size,'actualFullFloat32TableSHA256':h32(data),'actualColumns':cols,'actualExactCurrentAllNativeTransferFieldHashes':x['actualExactNativeSourceClockFieldHashes'],'actualOriginalNativeScalarFieldHashes':E['sourceScalarAttributeHashes'][fall],'actualOriginalNativeDetachedPoseHashesByDate':E['actualExpectedSourceMeasuredStationPoseHashes'][fall],'actualOriginalNativeDetachedHistoricalFrozenSourceAnchorSHA256':E['sourceAllDetachedGroupReleaseAndGradeHashes'][fall]['correctedFrozenSourceAnchorFloat32SHA256'],'actualOriginalNativeDetachedHistoricalGradeSHA256':E['sourceAllDetachedGroupReleaseAndGradeHashes'][fall]['correctedLandingGradeFloat32SHA256'],'actualExactOriginalPairedAnnualScalarFieldHashes':E['sourceScalarAttributeHashes'][g],'actualExactOriginalPairedAnnualPoseHashesByDate':E['actualExpectedSourceMeasuredStationPoseHashes'][g],'actualExactOriginalPairedAnnualStationAttitudeSHA256':h32(ang),'actualExactActualNativeDonorPivotsSHA256':h32(realdonor['pivots']),'actualExactActualNativeLocalDonorShapeHashes':x['actualOriginalNodeBladeLocalGeometrySHA256s']}
 count+=len(fr);print('EXACT EXISTING FIELD TABLE',fall,len(fr),len(cols),data.shape,H(p),flush=True)
assert count==11988
p=CURRENT/'src/ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json';r={'kind':'Actual independently replayed COMPLETE C2.10.1 detached field fixtures from exact C2.9 parent source arrays. Every new source Float32 field has identical previously proven hash, no dense physics rerun or waiver. Local-native composable author can bind these exact source fields without generating any untouched wood/scene.','actualExactParentC29RawSHA256':H(RAW),'actualExactPriorC2101SourceManifestSHA256':H(D/'SOURCE-CHECKPOINT-C2-10-1.json'),'actualExactPriorC2101TransferExpectationSHA256':H(oldexpect),'actualAllOriginalDetachedRepresentativeRows':count,'actualOriginalSourceTerrainSHA256':h32(actual_vertices),'actualOriginalWindControlPoseHashes':E['newExactWindReferencePoseHashes'],'actualAllFieldFixtures':out,'actualAllSourceFieldHashesMatched':True,'actualSourceBundledNumpyVersion':np.__version__,'nativeStarted':False}
with p.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(p),sum(x['actualFixtureSourceBytes'] for x in out.values()),flush=True)
