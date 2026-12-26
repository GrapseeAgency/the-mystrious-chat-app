#!/usr/bin/env python3
"""Recompute complete exact direct-leaf transfer fields from the *actual*
fresh native Redbud root-refined scene via read-only SDNA and official
bundled Python. No Blender launch and no previous native file recovery.
Prior 21-sample leaf/grade source profiles are regenerated from the real
original donor/terrain/time inputs, not recovered unavailable large CSVs.
"""
from pathlib import Path
import argparse,collections,hashlib,json,subprocess,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent
SOURCE_READER='eece5e8268d1ca1cb1c8137f2f41330ee71553a2d4b3e32843b4f215d21cfe78'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def unpack(master,raw):
 need(not raw.exists() and not raw.is_symlink(),'fresh raw stand-alone local output')
 data=hashlib.sha256();n=0
 # Same local actual source only. The result stays inside private local
 # working directory, never sent to GitHub or represented as old bytes.
 with raw.open('xb') as out:
  q=subprocess.Popen(['/usr/bin/zstd','-d','-c','--',str(master)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  try:
   while True:
    chunk=q.stdout.read(1024*1024)
    if not chunk:break
    n+=len(chunk);need(n<=512*1024*1024,'local decoded native source size cap')
    out.write(chunk);data.update(chunk)
   need(q.wait(timeout=40)==0,'actual native decoder failed: '+q.stderr.read().decode(errors='replace'))
  finally:
   if q.poll() is None:q.kill();q.wait()
 need(H(raw)==data.hexdigest() and raw.open('rb').read(12)==b'BLENDER-v403','decoded actual native header/bytes')
 return data.hexdigest(),n
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--master',type=Path,required=True);p.add_argument('--master-sha',required=True);p.add_argument('--stock',type=Path,required=True);p.add_argument('--stock-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(a.master.resolve().is_relative_to(a.root/'rising-sun-redbud') and a.stock.resolve().is_relative_to(a.root/'rising-sun-redbud') and H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'actual fresh native stock custody')
 s=J(a.stock);need(s['actualSceneSHA256']==a.master_sha and s['actualNativeLoaded'] and s['sourceUnchanged'] and not s['nativeRendered'],'actual independent stock necessary')
 need(a.out.is_dir() and not any(a.out.iterdir()),'fresh private local output')
 spbase=a.root/'rising-sun-redbud';base=spbase/'revision-c3-9-true-root-collar-continuity';expect=base/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';ex=spbase/'revision-c3-10-actual-leaf-flight-and-soil/src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';fixtures=spbase/'revision-c3-10-l-exact-c39-local-leaf-transfer/src/ACTUAL-C39-LOCAL-LEAF-TRANSFER-FIXTURES.json'
 need(H(expect)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48' and H(ex)=='4c166646a1bf778df4f02f2f69bb4391949a5f2d9f597ea842302f893b3814b3' and H(fixtures)=='5d2428cc70828c651c0ecdc995b563dfd4cc4eb69536c3cf52de81f025f9eac3','exact surviving historical full leaf source expectations')
 rootcrest=spbase/'revision-c3-10-1-aperture-root-crest/src'
 need(H(rootcrest/'leaf_mass_contact.py')=='ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a','surviving exact source geometry')
 need(H(HERE/'read_reconstructed_redbud_native_leaf_geometry.py')==SOURCE_READER,'actual source parser pin')
 sys.path.insert(0,str(base/'src'));sys.path.insert(0,str(rootcrest))
 from read_reconstructed_redbud_native_leaf_geometry import read_native
 from leaf_mass_contact import prepare,exact_terrain_grid,ActualPolarGround,h32
 from leaf_fold_clock import leaf_fold_keys
 import cambial_wood as C
 E=J(expect);X=J(ex);F0=J(fixtures)['actualAllCompleteSourceFieldFixtureGroups']
 groups={g:E['expectedOrgansByGroup'][g] for g in E['sourceAllDetachedGroupReleaseAndGradeHashes'] if 'leaf' in g or g=='young heart'}
 lookup=collections.defaultdict(list);db={**{'adult '+str(i):leaf_fold_keys(False,i,'single') for i in range(4)},'nursery':leaf_fold_keys(False,1,'nursery')}
 for g,n in groups.items():
  for k,v in E['sourceScalarAttributeHashes'][g].items():lookup[n*4,v].append((g,k))
  for date,v in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,v].append((g,'pose:'+date))
 rawpath=a.out/'private-current-reconstructed-native.raw.blend';rawsha,rawsize=unpack(a.master,rawpath)
 raw,custom,curves,donors=read_native(groups,lookup,db,rawpath,rawsha)
 v,faces,radii=exact_terrain_grid();need(np.array_equal(v,custom['terrain','position']) and np.array_equal(np.asarray([i for q in faces for i in q],dtype='<i4'),custom['terrain','.corner_vert']) and np.array_equal(np.r_[0,np.cumsum([len(q) for q in faces])].astype('<i4'),custom['terrain','face offsets']),'actual current native original terrain topology and positions')
 terrain=ActualPolarGround(v,faces,radii);sp,axes=C.grow_tree('rising-sun-redbud');rows=C.org('rising-sun-redbud',sp,axes);ids={k:i for i,k in enumerate(axes)}
 need({k:len(w) for k,w in rows.items()}==E['expectedOrgansByGroup'],'same source owner roster')
 results={};count=0;target=a.out/'field-fixtures';target.mkdir()
 for group,n in sorted(groups.items()):
  rr=[dict(q) for q in rows[group]];F=E['sourceScalarAttributeHashes'][group];raw_drift=custom[group,'Drift and true grade'];rest=custom[group,'Natural ground resting attitude'];angles=custom[group,'Station attitude']
  need(h32(raw_drift)==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedLandingGradeFloat32SHA256'] and h32(custom[group,'Actual release attachment'])==E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]['correctedFrozenSourceAnchorFloat32SHA256'],'actual prior source ground/anchor '+group)
  for i,q in enumerate(rr):q['fall']=float(raw[group,'Flight length'][i]);q['drift']=(float(raw_drift[i,0]),float(raw_drift[i,1]),q['drift'][2])
  span=np.asarray([C.phenology_spans(group,q) for q in rr],dtype='<f4');orig={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Open span':span[:,0],'Senescence span':span[:,1],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[ids[q['owner']] for q in rr]}
  need(all(h32(x)==F[k] and np.array_equal(np.asarray(x,dtype='<f4'),raw[group,k]) for k,x in orig.items()),'actual source original scalar clocks '+group)
  if group.startswith('adult leaf'):
   j=int(group[-1]);donor='Mature lamina donor '+str(j+1)+' | distinct anatomy';curve=curves['adult '+str(j)]
  elif group=='leader juvenile leaf':donor='Upper leader true young lamina | same measured leaf anatomy';curve=curves['nursery']
  else:donor='Nursery true leaf | anatomical veins and real petiole';curve=curves['nursery']
  ds=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][group]));poses=[raw[group,'pose:'+str(date)].reshape(n,3) for date in ds];x=X['actualAllOriginalDirectLeafSourceActorTransfers'][group]
  need(h32(angles)==x['actualOldNativeStationAttitudeSHA256'] and h32(rest)==x['actualOldNativeGroundRestEulerSHA256'] and h32(donors[donor][0])==x['actualOldExactOriginalDonorBasisSHA256'] and h32(donors[donor][1])==x['actualOldExactOriginalDonorFoldedSHA256'] and h32(curve)==x['actualOldNativeDonorFoldBezierCoordinatesSHA256'],'actual original donor and pose fields '+group)
  # Recreate the exact original source triangle-ground profile tables; no
  # old CSV needed, no synthetic profile or unseen target value fallback.
  attrs,pf=prepare(group,rr,poses,ds,angles,rest,donors[donor],curve,C.phenology_spans,sp['H'],terrain,audit_dense=False,safety_override=x['actualSoilSourceFoldAndSettleContact']['actualPerRowContactClearanceFloat32'])
  need(pf['actualSourceFieldsSHA256']==x['actualSourceFieldsSHA256'] and pf['actualOnlyMeasuredShortGroundLifetimeRowsExtended']==x['actualOnlyMeasuredShortGroundLifetimeRowsExtended'],'new actual same source ground/flight field hash mismatch '+group)
  names=sorted(attrs);arr=np.column_stack([attrs[k] for k in names]).astype('<f4');path=target/('-'.join(group.split())+'.csv')
  with path.open('x') as w:np.savetxt(w,arr,delimiter=',',fmt='%.9g')
  tab=np.loadtxt(path,dtype='<f4',delimiter=',',ndmin=2);need(np.array_equal(arr,tab) and h32(arr)==F0[group]['actualFullFloat32TableSHA256'] and H(path)==F0[group]['actualFixtureSourceSHA256'],'exact historical numeric fixture reproduction '+group)
  result={**F0[group],'actualFixtureSourcePath':str(path.relative_to(a.out))}
  results[group]=result;count+=n;print('EXACT_FRESH_RECONSTRUCTED_LEAF_FIELDS',group,n,arr.shape,H(path),flush=True)
 need(count==14870 and H(a.master)==a.master_sha and H(a.stock)==a.stock_sha,'actual original direct leaf row count/source unchanged')
 receipt={'kind':'Fresh root-refined native actual original source graph leaf release/true terrain field replay; no historical native binary restored','actualFreshNativeSHA256':a.master_sha,'actualCurrentNativeStockSHA256':a.stock_sha,'actualDecodedLocalNativeRawSHA256':rawsha,'actualDecodedLocalNativeRawBytes':rawsize,'actualOriginalSourceDonorAndClockFieldsAllExact':True,'all14870OriginalDirectLeafActorFieldsRecreated':True,'actualLocalNumericTables':results,'actualOriginalDenseContactProofSourceSHA256':H(ex),'historicalDensePhysicalProofReusedOnlyOnExactFieldHashes':True,'nativeStarted':False,'actualFreshNativeLeafGraphPatchAndReopenStillPending':True,'historicalNativeBytesRecovered':False,'wallSeconds':round(time.monotonic()-t,3),'numpy':np.__version__}
 out=a.out/'RECONSTRUCTED-REDBUD-LEAF-FIELD-REPLAY.json';out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('RECONSTRUCTED_LEAF_FIELDS',H(out),flush=True)
if __name__=='__main__':main()
