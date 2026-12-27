#!/usr/bin/env python3
"""Restore the complete exact prior primary cambial material source tables
from the newly reconstructed source model and actual fresh native source
point payload. Missing historical wood/bark/relative-key CSVs are recreated
deterministically in private local storage, never claimed as binary recovery.
"""
from pathlib import Path
import argparse,collections,hashlib,json,sys,time
import numpy as np
HERE=Path(__file__).resolve().parent
from replay_surviving_root_source_v2 import BASES,verify_base,rebuild,apply_redbud,f
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,m):
 if not q:raise RuntimeError(m)
def ih(x):return hashlib.sha256(np.asarray(x,dtype='<i4').tobytes()).hexdigest()
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--replay',type=Path,required=True);p.add_argument('--private-raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(a.out.is_dir() and not any(a.out.iterdir()),'fresh private source fixture output')
 need(H(HERE/'cold_receipt_validation.py')=='7f90d2784ea0c5f463ab97a1c9571ed9a6882d9627727704e4fa202967d53715','exact cold receipt validator');from cold_receipt_validation import leaf
 prev=leaf('redbud-leaf',a.replay,raw=a.private_raw);need(H(a.private_raw)==prev['actualDecodedLocalNativeRawSHA256'] and prev['all14870OriginalDirectLeafActorFieldsRecreated'],'actual fresh decoded original source')
 sp='rising-sun-redbud';d,m=BASES[sp];base=a.root/sp/d;verify_base(base,m)
 q=base/'actual-f282-native-primary-junction-audit-v1';src=a.root/sp/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src';root_src=a.root/sp/'revision-c3-10-1-aperture-root-crest/src'
 W=J(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');L0=J(src/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json')
 need(H(src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json')=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(src/'ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json')=='4d8e96b29825ba2075d38d7c7750c22b7b5840f036328a5216626b275893ba80','exact surviving compact primary source manifests')
 hist=q/'ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json';need(H(hist)=='67574e34b340f27cc08f1144a6b10da204700210346c760d1b90ac15335606fa','exact physical graph source')
 sys.path.insert(0,str(base/'src'));sys.path.insert(0,str(q));sys.path.insert(0,str(root_src))
 from primary_coupled_candidate_v1 import PrimaryCoupledCandidate
 from primary_attachment_material import material_seat,matrix_xyz
 from bark_axis_texture import bark_axis_coordinates
 from leaf_mass_contact import rotations
 from read_reconstructed_redbud_native_leaf_geometry import read_native
 from leaf_fold_clock import leaf_fold_keys
 cw,tree,faces,meta,L,states,deck=rebuild(sp,base);old,_=apply_redbud(a.root,cw,tree,faces,meta,L,states,deck);del deck
 candidate=PrimaryCoupledCandidate(tree,L,faces,meta,old[282],J(hist)['actualPrimarySourcePolicy'])
 new={};rows=[];union=set();records=[]
 for frame,x in old.items():
  y,detail,ii,rosters=candidate.apply(x,frame);candidate.reset(rosters);idx=np.flatnonzero(np.any(x!=y,axis=1));w=W['actualPerDateOriginalSourceRowChanges'][str(frame)]
  need(f(x)==w['actualFullOldSourceSHA256'] and f(y)==w['actualFullNewSourceSHA256'] and len(idx)==w['actualChangedOriginalSourceVertexCount'] and ih(idx)==w['actualExactSparseOriginalIndicesSHA256'] and f(y[idx])==w['actualExactSparseCurrentCoordinatesSHA256'],'actual original exact compact wood source f'+str(frame))
  union.update(map(int,idx));rows.append(np.column_stack((np.full(len(idx),frame),idx,y[idx])));new[frame]=y;records.append({'frame':frame,'changed':len(idx),'sha256':f(y)})
 need(len(union)==W['actualUniqueChangedWoodSourceRows'],'exact unique scope')
 v=np.concatenate(rows);p0=a.out/W['actualPerDateSparseSourceCSV']
 with p0.open('x') as h:np.savetxt(h,v,delimiter=',',fmt=['%d','%d','%.9g','%.9g','%.9g'])
 need(H(p0)==W['actualPerDateSparseSourceCSVSHA256'] and p0.stat().st_size==W['actualPerDateSparseSourceCSVBytes'],'exact historical sparse wood CSV byte recreation')
 oldb,_=bark_axis_coordinates(tree,L,old[282]);newb,_=bark_axis_coordinates(tree,L,new[282]);ii=np.flatnonzero(np.any(oldb!=newb,axis=1))
 need(f(oldb)==W['actualOldBarkSHA256'] and f(newb)==W['actualNewBarkSHA256'] and len(ii)==W['actualChangedBarkNativeRowsCount'] and ih(ii)==W['actualChangedBarkNativeIndicesSHA256'] and f(newb[ii])==W['actualSparseBarkCoordinatesSHA256'],'actual exact new physical axial bark field')
 p1=a.out/W['actualSparseBarkCSV'];v=np.column_stack((ii,newb[ii]))
 with p1.open('x') as h:np.savetxt(h,v,delimiter=',',fmt=['%d','%.9g','%.9g','%.9g'])
 need(H(p1)==W['actualSparseBarkCSVSHA256'],'exact historical sparse bark CSV byte recreation')
 print('EXACT_PRIMARY_WOOD_BARK',H(p0),H(p1),flush=True)
 # Source fixture actor input uses actual freshly reconstructed independent
 # native point arrays rather than historical missing raw scene bytes.
 E=J(base/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json');gs=['flower cluster 0','flower cluster 1','flower cluster 2','juvenile node leaf'];groups={g:E['expectedOrgansByGroup'][g] for g in gs};db={**{'adult '+str(i):leaf_fold_keys(False,i,'single') for i in range(4)},'nursery':leaf_fold_keys(False,1,'nursery')};look=collections.defaultdict(list)
 for g,n in groups.items():
  for k,v in E['sourceScalarAttributeHashes'][g].items():look[n*4,v].append((g,k))
  for date,v in E['actualExpectedSourceMeasuredStationPoseHashes'][g].items():look[n*12,v].append((g,'pose:'+date))
 raw,custom,curves,donors=read_native(groups,look,db,a.private_raw,prev['actualDecodedLocalNativeRawSHA256'])
 # Exact adult 26 original fascicles both physical positions and local
 # Euler transport match previously pinned material fixture bytes.
 spinfo,_=cw.grow_tree(sp);org=cw.org(sp,spinfo,tree);floral={}
 for g,w in W['actualMatureFascicleGroups'].items():
  path=src/w['actualExactFixtureFile'];need(H(path)==w['actualExactFixtureSHA256'],'same mature physical source fixture')
  tab=np.loadtxt(path,dtype='f8',delimiter=',',ndmin=2);idx=tab[:,0].astype(int);pos=tab[:,1:4].astype('<f4');e=tab[:,4:].astype('<f4')
  native=raw[g,'pose:282'].reshape(groups[g],3);angle=custom[g,'Station attitude']
  need(f(angle)==w['actualOldNativeStationAttitudeSHA256'],'actual original floral station euler')
  for j,i in enumerate(idx):
   o,n,R,inf=material_seat(old[282],new[282],tree,L,org[g][i],282);e0=matrix_xyz(R@rotations(angle[i:i+1])[0])
   need(np.array_equal(o.astype('<f4'),native[i]) and np.array_equal(n.astype('<f4'),pos[j]) and np.array_equal(e0,e[j]),'exact material floral source seat or angle')
  floral[g]=len(idx)
 need(sum(floral.values())==26,'same original mature flower actor count')
 # Exact juvenile sparse relative material keys. Source uses original
 # relative key interpolation order and original active leaf birth/release.
 g='juvenile node leaf';n=groups[g];dates=sorted(old);pointold={fr:raw[g,'pose:'+str(fr)].reshape(n,3) for fr in dates};basis=pointold[1]
 need(f(basis)==L0['actualOriginalStoredPointBasisSHA256'],'actual original juvenile basis');idx=np.asarray(L0['actualChangedOriginalRows'],int);times=L0['actualRelativeCorrectionKeyFrameTimes']
 birth=np.asarray([np.float32(org[g][i]['birth']) for i in idx],dtype='<f4');drop=np.asarray([np.float32(org[g][i]['drop']) for i in idx],dtype='<f4')
 def deckeval(v,frame):
  j=int(np.clip(np.searchsorted(dates,frame,'right')-1,0,len(dates)-1));d0=dates[j];d1=dates[min(j+1,len(dates)-1)];w=0. if d0==d1 else float((frame-d0)/(d1-d0));z=v[1];return (z+(v[d0]-z)*np.float32(1-w)+(v[d1]-z)*np.float32(w)).astype('<f4')
 corrected=[];relative_mismatches=[]
 for i,frame in enumerate(times):
  x=deckeval(old,frame);y=deckeval(new,frame);st=deckeval(pointold,frame)
  b=basis.copy()
  for j,k in enumerate(idx):
   if not (float(birth[j])<=frame<=float(drop[j])):continue
   o,v,R,info=material_seat(x,y,tree,L,org[g][k],frame);need(info['actualPhysicalNewRingInsideRadialMarginM']>0.,'juvenile physical node inside original material')
   desired=np.asarray(v,dtype='<f4');b[k]=(basis[k].astype(float)+desired.astype(float)-st[k].astype(float)).astype('<f4')
  if f(b)!=L0['actualFullRelativeCorrectionKeyCoordinateSHA256'][i]:relative_mismatches.append({'index':i,'frame':frame,'actual':f(b),'wanted':L0['actualFullRelativeCorrectionKeyCoordinateSHA256'][i]})
  corrected.append(b[idx])
 # Do not silently accept a different relative source key. A hold receipt
 # retains the exact reconstructed wood/bark/fascicle positives.
 if relative_mismatches:
  held={'kind':'Actual pure exact primary wood/bark/fascicle pass, retained relative-key source mismatch','woodCSV_SHA256':H(p0),'barkCSV_SHA256':H(p1),'actualExactMatureFascicleMaterialActors':floral,'actualRelativeMismatches':relative_mismatches,'nativeStarted':False}
  (a.out/'PRIMARY-SOURCE-RELATIVE-HELD.json').write_text(json.dumps(held,sort_keys=True,indent=2)+'\n')
  ref=HERE/'REDBUD-HISTORICAL-PRIMARY-RELATIVE-HELD.json';need(H(ref)=='dbb9d89c91669d82972cfc5241bf85a90f09d5e789eecb7d366715520c96f70a' and J(ref)==held,'exact historical held relative mismatch reproduced; no historical 73-key acceptance')
  print('EXACT_PRIMARY_GEOMETRY_BARK_FASCICLES_ONLY',H(p0),H(p1),flush=True);return
 rel=a.out/'PRIMARY-EXACT-JUVENILE-RELATIVE-CORRECTION-ROWS.csv';v=np.asarray(corrected,dtype='<f4').reshape(len(times),-1)
 with rel.open('x') as h:np.savetxt(h,v,delimiter=',',fmt='%.9g')
 need(H(rel)==L0['actualOriginalRelativeKeyCSVSourceSHA256'],'exact historical relative source CSV byte recreation')
 # Verify the actual supplied leaf transfer tables against exact new
 # seasonal field fixture and 21 physical release/grade correction rows.
 oldfixture=prev['actualLocalNumericTables'][g];table=np.loadtxt(a.replay.parent/oldfixture['actualFixtureSourcePath'],dtype='<f4',delimiter=',',ndmin=2)
 need(f(table)==oldfixture['actualFullFloat32TableSHA256'],'actual fresh direct leaf transfer numeric fixture')
 patch=src/L0['actualSparseSourceFieldCSV'];need(H(patch)==L0['actualSparseSourceFieldCSVSHA256'],'actual exact source new physical leaf field patch')
 v=np.loadtxt(patch,dtype='f8',delimiter=',',ndmin=2);need(np.array_equal(v[:,0].astype(int),idx),'same 21 actual source actor indices')
 att=custom[g,'Station attitude'].copy();need(f(att)==L0['actualPriorNativeOldStationAttitudeSHA256'],'same original native juvenile attitude');att[idx]=v[:,1:4].astype('<f4');need(f(att)==L0['actualNewNativeStationAttitudeSHA256'],'new exact native material euler')
 for change in L0['actualChangedFields']:
  col=next(x for x in oldfixture['actualColumns'] if x['name']==change['actualField']);i,c=col['firstColumn'],col['columnCount'];j,d=change['firstColumn'],change['columnCount'];need(c==d and f(table[:,i:i+c])==change['actualOldFieldSHA256'],'previous direct leaf complete native field source')
  vv=v[:,j:j+d].astype('<f4');need(f(vv)==change['actualChangedSparseFieldSHA256'],'exact new sparse physical leaf release/soil field');table[idx,i:i+c]=vv;need(f(table[:,i:i+c])==change['actualNewFieldSHA256'],'exact new whole physical field source')
 need(all(f(table[:,c['firstColumn']:c['firstColumn']+c['columnCount']])==L0['actualCurrentCompleteNewDirectLeafFieldsSHA256'][c['name']] for c in oldfixture['actualColumns']),'complete 30 primary juvenile direct-leaf physics fields exact')
 result={'kind':'Actual fresh reconstructed source exact previously proven primary geometry, barycentric living material nodes and exact original release/soil correction tables; no native launch or old binary recovery','woodCSV_SHA256':H(p0),'woodCSVBytes':p0.stat().st_size,'barkCSV_SHA256':H(p1),'barkCSVBytes':p1.stat().st_size,'relativeCSV_SHA256':H(rel),'relativeCSVBytes':rel.stat().st_size,'actualAllOriginal35NewWoodSourceHashesExact':True,'actualExactNewBarkSourceHash':f(newb),'actualMatureFascicleMaterialActors':floral,'actualExistingJuvenileRows':idx.tolist(),'actual73RelativeKeysExact':True,'actualCompleteThirtyLeafTransferFieldsExact':True,'actualFreshNativeLeafSourceReplaySHA256':H(a.replay),'actualOldNativeRawSHA256':prev['actualDecodedLocalNativeRawSHA256'],'allSourceDates':records,'nativeStarted':False,'actualCurrentNativePrimaryMaterialPatchStillPending':True,'wallSeconds':round(time.monotonic()-t,3)}
 out=a.out/'PRIMARY-EXACT-FIXTURE-REPLAY.json';out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print('PRIMARY_FULL_EXACT',H(out),flush=True)
if __name__=='__main__':main()
