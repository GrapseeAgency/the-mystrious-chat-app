#!/usr/bin/env python3
"""Actual original exact native Redbud actor ground contact rebind after
true primary material seat/attitude. Only existing 21 changed rows are
densely measured anew; original other 418 juvenile node rows and all
other old C3.10 direct leaf fields stay exact. No native."""
from pathlib import Path
import sys,json,hashlib,collections,importlib.util
import numpy as np
Q=Path(__file__).resolve().parent;R=Q.parent;D=R.parent/'revision-c3-10-actual-leaf-flight-and-soil';sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from leaf_mass_contact import prepare as old_prepare,exact_terrain_grid,ActualPolarGround,h32,SAMPLES,SAFETY,interp_selected
from leaf_fold_clock import leaf_fold_keys
from leaf_mass_contact_exact_primary_override import prepare as new_prepare
p=D/'proof/read_actual_redbud_native_leaf_soil_geometry.py';spec=importlib.util.spec_from_file_location('read_old_native',p);raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
ep=R/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(ep)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';E=J(ep)
oldexpect=D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';assert H(oldexpect)=='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3';P=J(oldexpect);group='juvenile node leaf';x=P['actualAllOriginalDirectLeafSourceActorTransfers'][group]
dense=Q/'ACTUAL-PRIMARY-MATERIAL-ORGAN-DENSE-AGE-RELEASE-V1.json';assert H(dense)=='b8738320bd569dbe1769d5f7b7d247a27dd591a0b45214f0d1c2935ac354ff5a';Z=J(dense);idx=np.asarray(Z['actualChangedOriginalRows'],int);n=E['expectedOrgansByGroup'][group];assert len(idx)==21 and n==439 and len(set(idx))==21
lookup=collections.defaultdict(list)
for k,h in E['sourceScalarAttributeHashes'][group].items():lookup[n*4,h].append((group,k))
for f,h in E['actualExpectedSourceMeasuredStationPoseHashes'][group].items():lookup[n*12,h].append((group,'pose:'+f))
raw0,custom,curves,donors=raw.read_native({group:n},lookup,{'nursery':leaf_fold_keys(False,1,'nursery')})
v,faces,radii=exact_terrain_grid();assert np.array_equal(v,custom['terrain','position']) and np.array_equal(np.asarray([i for f in faces for i in f],dtype='<i4'),custom['terrain','.corner_vert']) and np.array_equal(np.r_[0,np.cumsum([len(f) for f in faces])].astype('<i4'),custom['terrain','face offsets']);soil=ActualPolarGround(v,faces,radii);assert h32(v)==P['actualOriginalTrueNativeTerrainSource']['actualOriginalNativeSoilPositionsSHA256']
sp,axes=C.grow_tree('rising-sun-redbud');rows=C.org('rising-sun-redbud',sp,axes);rr=[dict(q) for q in rows[group]];assert len(rr)==n
actual_drift=custom[group,'Drift and true grade'];rest=custom[group,'Natural ground resting attitude'];angles=custom[group,'Station attitude'];assert h32(rest)==x['actualOldNativeGroundRestEulerSHA256'] and h32(angles)==x['actualOldNativeStationAttitudeSHA256']
for i,q in enumerate(rr):
 q['fall']=float(raw0[group,'Flight length'][i]);q['drift']=(float(actual_drift[i,0]),float(actual_drift[i,1]),q['drift'][2])
span=np.asarray([C.phenology_spans(group,q) for q in rr],dtype='<f4');owners={k:i for i,k in enumerate(axes)};fields={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[owners[q['owner']] for q in rr]}
assert all(np.array_equal(np.asarray(q,dtype='<f4'),raw0[group,k]) for k,q in fields.items())
ds=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][group]));poses=[raw0[group,'pose:'+str(f)].reshape(n,3) for f in ds];donor=donors['Nursery true leaf | anatomical veins and real petiole'];curve=curves['nursery'];assert h32(donor[0])==x['actualOldExactOriginalDonorBasisSHA256'] and h32(donor[1])==x['actualOldExactOriginalDonorFoldedSHA256'] and h32(curve)==x['actualOldNativeDonorFoldBezierCoordinatesSHA256']
path=D/'src/ground-profiles/juvenile-node-leaf.csv';oldprofile=np.loadtxt(path,dtype='<f4',delimiter=',',ndmin=2);safe0=np.asarray(x['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32'],dtype='<f4')
oldattrs,oldp=old_prepare(group,rr,poses,ds,angles,rest,donor,curve,C.phenology_spans,sp['H'],soil,audit_dense=False,safety_override=safe0,profile_override=oldprofile);assert oldp['actualSourceFieldsSHA256']==x['actualSourceFieldsSHA256']
newangles=angles.copy();newbase=interp_selected(poses,ds,np.arange(n),np.asarray([q['drop'] for q in rr],dtype='<f4'));oldbase=newbase.copy()
for i in idx:
 newangles[i]=np.asarray(Z['actualEveryRealAffectedJuvenileMaterialEuler'][str(i)]['actualNewFixedMaterialEuler'],dtype='<f4')
 newbase[i]=np.asarray(Z['actualNewSourceRestPositionAtExactReleaseByRow'][str(i)],dtype='<f4')
sub=[rr[i] for i in idx];subposes=[q[idx] for q in poses]
fields1,q1=new_prepare(group,sub,subposes,ds,newangles[idx],rest[idx],donor,curve,C.phenology_spans,sp['H'],soil,audit_dense=True,release_rest_override=newbase[idx]);newprofile=oldprofile.copy();newprofile[idx]=np.column_stack([fields1[k] for k in SAMPLES]).astype('<f4');safe=safe0.copy();safe[idx]=fields1[SAFETY]
attrs,proof=new_prepare(group,rr,poses,ds,newangles,rest,donor,curve,C.phenology_spans,sp['H'],soil,audit_dense=False,safety_override=safe,profile_override=newprofile,release_rest_override=newbase)
outside=np.ones(n,bool);outside[idx]=False;assert all(np.array_equal(v[outside],attrs[k][outside]) and np.array_equal(attrs[k][idx],fields1[k]) for k,v in oldattrs.items())
assert all(np.array_equal(newprofile[outside],oldprofile[outside]) for _ in (0,)) and np.array_equal(safe[outside],safe0[outside])
oldsoil=x['actualSoilSourceFoldAndSettleContact'];m=q1['actualSoilSourceFoldAndSettleContact'];lo=min(oldsoil['actualSourceMinimumVertexRealTriangleClearanceM'],m['actualSourceMinimumVertexRealTriangleClearanceM']);hi=max(oldsoil['actualSourceMaximumMinimumVertexHoverM'],m['actualSourceMaximumMinimumVertexHoverM']);assert lo>=.000099 and hi<.002
proof['actualSoilSourceFoldAndSettleContact']={'actualPerOriginalSettledActorSourceQuarterPhaseSamples':81,'actualSourceMinimumVertexRealTriangleClearanceM':lo,'actualSourceMaximumMinimumVertexHoverM':hi,'actualPerRowClearanceMaxM':float(safe.max()),'actualPerRowClearanceSHA256':h32(safe),'actualPerRowContactClearanceFloat32':safe.tolist(),'actualPhysicalSameNativeBladeGroundRecheckedRows':len(idx),'actualOriginalParentDenseFieldProofInheritedUnchangedRows':int(outside.sum()),'actualCurrentChangedSubsetSoilProof':{k:v for k,v in m.items() if k!='actualPerRowContactClearanceFloat32'}}
proof['actualParentC310OriginalStationAttitudeSHA256']=x['actualOldNativeStationAttitudeSHA256'];proof['actualCurrentPreciseMaterialStationAttitudeSHA256']=h32(newangles);proof['actualParentC310PreviousRestReleaseBaseSHA256']=h32(oldbase);proof['actualCurrentExactPrimaryMaterialReleaseRestBaseSHA256']=h32(newbase);proof['actualParentC310OriginalGroundRestEulerRetained']=True;proof['actualNativeOriginalDonorBasisFoldClockRetained']=True
p=Q/'ACTUAL-PRIMARY-EXISTING-JUVENILE-NODE-GROUND-PROFILES-V1.csv'
with p.open('x') as h:np.savetxt(h,newprofile,delimiter=',',fmt='%.9g')
assert np.array_equal(np.loadtxt(p,dtype='<f4',delimiter=',',ndmin=2),newprofile)
out={'kind':'Actual exact original C3.10 existing same juvenile-node leaf source, 21 physical new root-seat release+Euler updates, all original geometry/source owners/count and old ground attitudes', 'actualOldNativeC39SourceSHA256':H(raw.RAW),'actualPrimaryMaterialDenseProofSHA256':H(dense),'actualOldC310SourceExpectationSHA256':H(oldexpect),'actualOldUntouchedFullProfileSHA256':H(path),'actualChangedRealOriginalLeafRows':idx.tolist(),'actualUnchangedOtherOriginalSourceRowsByteExact':int(outside.sum()),'actualCurrentExactSameRealSourceGroup':group,'actualOriginalDonorGeometryAndFoldClockExact':True,'actualOriginalReleaseFrameFlightAndHorizontalDriftExact':True,'actualSameOriginalNativeGroundRestRoles':True,'actualNewRealMaterialReleaseRestBaseOverrideRows':{str(i):newbase[i].tolist() for i in idx},'actualNewRealMaterialStationEulerOverrideRows':{str(i):newangles[i].tolist() for i in idx},'actualNewExistingGroundProfileCSVName':p.name,'actualNewExistingGroundProfileCSVSHA256':H(p),'actualNewExistingGroundProfileNumericSHA256':h32(newprofile),'actualNewExactSameLeafGroundSourceTransferFields':proof,'nativeStarted':False}
q=Q/'ACTUAL-PRIMARY-EXISTING-JUVENILE-NODE-GROUND-REBIND-V1.json'
with q.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(q),H(p),'actual source bound',lo,hi,flush=True)
