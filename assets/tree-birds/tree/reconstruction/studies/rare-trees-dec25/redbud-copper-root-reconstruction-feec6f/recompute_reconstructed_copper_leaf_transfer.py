#!/usr/bin/env python3
"""Exact original annual leaf physical petiole release/source fixture
recovery from the *actual fresh* independently reopened Copper scene. No
native process. All original source clocks, donors, wind and actual terrain
positions and full original field hashes are compared with prior proof.
"""
import argparse,collections,hashlib,json,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from recompute_reconstructed_redbud_leaf_transfer import unpack
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for name in ('root','master','author','stock','out'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+name,required=True)
 a=p.parse_args();S=a.root/'copper-beech'
 need(all(x.resolve().is_relative_to(S.resolve()) for x in (a.master,a.author,a.stock)) and H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'actual current Copper fresh native custody')
 need(a.out.is_dir() and not any(a.out.iterdir()),'fresh private local output')
 base=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';source=S/'revision-c2-10-2-exact-c29-local-transfer-patch/src';Epath=S/'revision-c2-8-1-true-host-wind-agefill-lineage-fix/native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json'
 paths={Epath:'5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041',base/'PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json':'4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5',source/'ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json':'fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483',source/'ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json':'7d1aa0c9e902d888786f20ef0cd63028955656fb93bee3ebf229899ebd2f7493',source/'detached_petiole_transfer.py':'263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a',HERE/'read_reconstructed_copper_source_fields.py':'c16e4370d0732096c2840b1d82c897f30619afb7313965aa8ffec7fb7276fe48',HERE/'read_reconstructed_copper_single_donors.py':'b9807f75ba1ab6087044273af088df4265c686116bf96b1fb28e6afd4497140c'}
 for q,h in paths.items():need(H(q)==h,'exact surviving source '+str(q))
 # Source path for true original plant and skin graph.
 sys.path.insert(0,str(base));sys.path.insert(0,str(source))
 from read_reconstructed_copper_source_fields import read_native
 from read_reconstructed_copper_single_donors import read_c29
 from persistent_spray_wood import growth_fields,h32
 from detached_petiole_transfer import PAIR,prepare,exact_terrain_grid,ActualPolarGround
 from leaf_fold_clock import leaf_fold_keys
 import cambial_wood as C
 E=J(Epath);S0=J(base/'PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json');previous=J(source/'ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json');oldfixture=J(source/'ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json')['actualAllFieldFixtures']
 groups={g:E['expectedOrgansByGroup'][g] for g in set(PAIR)|set(PAIR.values())};lookup=collections.defaultdict(list)
 for g,n in groups.items():
  for k,h in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
  for date,h in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+date))
  if g in PAIR:lookup[n*12,E['sourceAllDetachedGroupReleaseAndGradeHashes'][g]['correctedFrozenSourceAnchorFloat32SHA256']].append((g,'frozen'))
 for g,v in S0['actualOriginalFourDonors'].items():
  for k,h in (('basis',v['originalActualNativeFullBasisSHA256']),('alternate',v['originalActualNativeFoldedSHA256'])):lookup[795*12,h].append(('donor '+g,k))
 for date,h in E['newExactWindReferencePoseHashes'].items():lookup[114*12,h].append(('control',str(date)))
 keys={g:leaf_fold_keys(True,1 if g=='young spray' else int(g[-1]),'nursery spray' if g=='young spray' else 'spray') for g in PAIR.values()}
 rawpath=a.out/'private-current-reconstructed-native.raw.blend';rawsha,rawsize=unpack(a.master,rawpath)
 raw,custom,curves=read_native(groups,lookup,keys,rawpath,rawsha);real,author,stock=read_c29(rawpath,rawsha,a.author,a.author_sha,a.stock,a.stock_sha,a.master_sha)
 terrain,faces,radii=exact_terrain_grid();actual=custom['terrain','position'];actual_corners=custom['terrain','.corner_vert'];actual_offsets=custom['terrain','face offsets']
 need(np.array_equal(terrain,actual) and np.array_equal(np.array([i for q in faces for i in q],dtype='<i4'),actual_corners) and np.array_equal(np.r_[0,np.cumsum([len(q) for q in faces])].astype('<i4'),actual_offsets),'actual original true native terrain topology');
 soil=ActualPolarGround(actual,faces,radii);need(h32(actual)==previous['actualOriginalTrueNativeTerrainMeshSource']['actualNativeOriginalTerrainVerticesSHA256'],'actual same original terrain hash')
 ids=sorted(map(int,E['newExactWindReferencePoseHashes']));control=[raw['control',str(t)].reshape(114,3) for t in ids]
 sp,axes=C.grow_tree('copper-beech');rows=C.org('copper-beech',sp,axes);need({k:len(v) for k,v in rows.items()}==E['expectedOrgansByGroup'],'same original full owner actor roster')
 ordinal={k:i for i,k in enumerate(axes)}
 for g,n in groups.items():
  rr=rows[g];span=np.asarray([C.phenology_spans(g,q) for q in rr],dtype='<f4')
  fields={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[ordinal[q['owner']] for q in rr]}
  need(all(h32(v)==E['sourceScalarAttributeHashes'][g][k] and np.array_equal(np.asarray(v,dtype='<f4'),raw[g,k]) for k,v in fields.items()),'actual original source owner and clock '+g)
  need(np.array_equal(np.asarray([q['drift'][:2] for q in rr],dtype='<f4'),custom[g,'Drift and true grade'][:,:2]),'actual original drift field')
  if g in E['actualWindAffectedOrganRouteHashes']:need(h32(custom[g,'Physical distal wind host route'])==E['actualWindAffectedOrganRouteHashes'][g],'actual original wind route field')
  else:need((g,'Physical distal wind host route') not in custom,'no unrelated route field')
 out={};count=0;local=a.out/'field-fixtures';local.mkdir()
 for fall,g in sorted(PAIR.items()):
  rr=rows[g];fr=rows[fall];x=previous['actualSourceAndRealExistingBladeReleaseFields'][fall];realdonor={k:real[g][k] for k in ('pivots','basis','alternate')};ang=real[g]['angles']
  need(np.array_equal(ang,custom[g,'Station attitude']) and h32(ang)==x['originalSourceFloat32StationAttitudeSHA256'],'actual exact parent donor attitude')
  need(h32(realdonor['pivots'])==x['actualOriginalNodePivotSourceSHA256'] and all(h32(b)==v['basis'] and h32(a0)==v['alternate'] for b,a0,v in zip(realdonor['basis'],realdonor['alternate'],x['actualOriginalNodeBladeLocalGeometrySHA256s'])),'actual native donor geometry and actual fresh author pivot source')
  gf=growth_fields(rr,axes,C.reach,C.birth_switch,C.phenology_spans,g);q=S0['groupActualFields'][g];need(h32(gf[:,0])==q['twigBirthFloat32SHA256'] and h32(gf[:,1])==q['twigSpanFloat32SHA256'],'actual original persistent twig growth clock')
  date=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g]));poses=[raw[g,'pose:'+str(f)].reshape(len(rr),3) for f in date];route=custom.get((g,'Physical distal wind host route'),np.zeros(len(rr),dtype='<f4'));safe=np.asarray(x['physicalRealGroundSourceVertexEnvelope']['allPerRowMeasuredContactClearanceFloat32'],dtype='<f4')
  fields,pf=prepare(fall,fr,rr,realdonor,poses,date,control,ids,route,ang,gf,C.phenology_spans,soil,audit_dense=False,safety_override=safe)
  need(pf['actualExactNativeSourceClockFieldHashes']==x['actualExactNativeSourceClockFieldHashes'] and pf['actualOriginalLossStageSHA256']==x['actualOriginalLossStageSHA256'] and pf['originalSourceSamePhysicalOwnerSeatMappingSHA256']==x['originalSourceSamePhysicalOwnerSeatMappingSHA256'] and pf['actualOnlyMeasuredShortSourceLifetimeExtendedRows']==x['actualOnlyMeasuredShortSourceLifetimeExtendedRows'],'all previous actual native transfer fields')
  names=sorted(fields);data=np.column_stack([fields[k] for k in names]).astype('<f4');path=local/('-'.join(fall.split())+'.csv')
  with path.open('x') as w:np.savetxt(w,data,delimiter=',',fmt='%.9g')
  tb=np.loadtxt(path,delimiter=',',dtype='<f4',ndmin=2);e=oldfixture[fall]
  need(np.array_equal(tb,data) and h32(tb)==e['actualFullFloat32TableSHA256'] and H(path)==e['actualFixtureSourceSHA256'],'exact previously proven source numeric table byte replay')
  out[fall]={**e,'actualFixtureSourcePath':str(path.relative_to(a.out))};count+=len(fr);print('EXACT_FRESH_COPPER_DETACHED_FIELD',fall,len(fr),H(path),flush=True)
 need(count==11988 and H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'complete actual same original representative source row count custody')
 receipt={'kind':'Fresh actual root-refined native Copper same original leaf petiole detached transfer exact local source rebuild, no historical binary recovered','actualFreshNativeSHA256':a.master_sha,'actualFreshNativeAuthorSHA256':a.author_sha,'actualFreshNativeStockSHA256':a.stock_sha,'actualDecodedLocalNativeRawSHA256':rawsha,'actualDecodedLocalNativeRawBytes':rawsize,'actualAllOriginalDetachedRepresentativeRows':count,'actualOriginalSourceTerrainSHA256':h32(actual),'actualOriginalWindControlPoseHashes':E['newExactWindReferencePoseHashes'],'actualAllFieldFixtures':out,'actualAllSourceFieldHashesMatched':True,'actualOriginalNativeDonorGeometryReadbackAndSourcePivotValuesExact':True,'actualNativePivotGraphLinkIndependentCheckStillPending':True,'nativeStarted':False,'actualNativeDetachedGraphPatchPending':True,'wallSeconds':round(time.monotonic()-start,3)}
 p=a.out/'RECONSTRUCTED-COPPER-DETACHED-FIELD-REPLAY.json';p.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('EXACT_ALL_FRESH_COPPER_DETACHED',H(p),flush=True)
if __name__=='__main__':main()
