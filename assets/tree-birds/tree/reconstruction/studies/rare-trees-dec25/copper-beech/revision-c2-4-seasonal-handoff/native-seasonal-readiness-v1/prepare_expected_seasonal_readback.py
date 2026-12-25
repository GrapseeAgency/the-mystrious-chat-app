#!/usr/bin/env python3
"""Prepare exact current source/stock pins, no native launch or binary copy."""
import hashlib,json,sys,copy
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent;slug=D.parent.name;bee=slug=='copper-beech'
SP={
 'rising-sun-redbud':('revision-c3-4-spring-handoff','SOURCE-CHECKPOINT-C3-4.json','ec15afee7036672cdb89f5fde03e4a160bb2986f31c2a2675a4a15dc6acb3dd8','Rising-Sun-Redbud-Cambial-Rootplate-C3-4-Spring-Handoff','revision-c3-2-living-shoot-tip','ef2b22e293b2b7d72f3ef16c549a424d203bdb1ef2f8e80dd8dc9760b5c00dad','ae397ae3a0af130f7fa8c8777d0ff84b15b0920b32cba476275c3e2d711b01a9'),
 'copper-beech':('revision-c2-4-seasonal-handoff','SOURCE-CHECKPOINT-C2-4.json','fcf534f7790f9021c8b445ae8ee326f39f06e5712dec1ae34cc21fc6eea7e947','Copper-Beech-Cambial-Rootplate-C2-4-Seasonal-Handoff','revision-c2-3-1-synced-leader','7a808c39e38ccdad77942076a9dc729685dc8b613df7fb496f545ea01c605018','a95c4d76545173512d38f1ebe9c6cb6760d500c489e3b7af2dea1a9dcec09c8d')}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(b,m):
 if not b:raise RuntimeError(m)
edition,mf,ph,stem,base,expectedOld,seasonSHA=SP[slug]
m=D/mf;need(D.name==edition and H(m)==ph,'exact current sealed source')
j=J(m);need(all(H(D/n)==v['sha256'] for n,v in j['files'].items()),'current exact source closure')
prev=D.parent/base/'native-readiness-v1/EXPECTED-STOCK-LEADER-READBACK.json';need(H(prev)==expectedOld,'exact earlier source/native expectation pack');e=J(prev)
proof=D/'proof/SEASONAL-HANDOFF-SOURCE-CHECK.json';need(H(proof)==seasonSHA,'exact current paired seasonal source proof');season=J(proof)
e.update({'edition':edition,'nativeFileStem':stem,'sourceManifestName':mf,'sourceManifestSHA256':ph,'guardSHA256':j['nativeGuardSHA256'],'executionClosureSHA256':j['executionClosureSHA256'],'previousLeaderReadinessSHA256':expectedOld,'currentSeasonalHandoffProofSHA256':seasonSHA,'expectedCurrentSeasonalChangedRows':season['actualSourceChangedRows'],'expectedCurrentSeasonalChangedGroupCounts':season['changedRowCountsByGroup'],'newSeasonSourceProxyWeights':season['actualSourceScaleSquaredProxyWeights'],'actualPriorSeasonOpticalEvidence':season['actualOlderNativeOpticalEvidence']})
# Additional evidence pins only; inherited stable old/new stored wood
# and every point shape deck are the actual previous exact expectations.
need(e['actualExpectedModelCounts']['totalStations']==season['allPreviousStationCountExact'] and season['unchangedOriginalOwnerSeatNormalSizeDropDriftAndDimensions'],'same actual native point deck/shape source identity')
e['stockOldPointAndWoodHashesFromEarlierExactSource']=True
if not bee:
 root=D.parent/'revision-c3-3-grounded-fall-bark/proof/GROUNDED-FALL-BARK-SOURCE-CHECK.json';need(H(root)=='4fa557712fb4eddb768c29ab3b6a9cde752ced01e7bedd7ba04ada63098206b8','exact earlier source root correction');rr=J(root)
 e.update({'exactGroundedFallBarkSourceProofSHA256':H(root),'expectedLocalOldBarkPointField':{'attribute':rr['localBarkAttribute'],'sha256':rr['localBarkCoordinateRawFloat32SHA256'],'nativePointCount':rr['localBarkVertexCount'],'sharedGraftWitnesses':rr['sharedGraftTransitionCount']},'expectedLateFlightRowsChanged':rr['sourceLeafGroupsChanged'],'actualC312RootComparisonPNG_SHA256':rr['actualC312RootPNG_SHA256'],'actualC312RootComparisonReceiptSHA256':rr['actualC312RootReceiptSHA256'],'priorMatchedRootSourceExpectedStageWithLeader':rr['afterWithNewC32LeaderTissue']})
 # Source-only one precise current organ generation and affected-group
 # point deck recompute. No whole wood or all adult point-deck calculation.
 sys.path.insert(0,str(D/'src'));import cambial_wood as C
 from fast_exact_author import prepare_point_decks
 from late_leaf_fall import apply_height_aware_fall,TARGET_GROUPS
 sp,a=C.grow_tree(slug);g=C.org(slug,sp,a);need(sum(map(len,g.values()))==e['actualExpectedModelCounts']['totalStations'],'exact current organ group count')
 dates=C.wood_frames(a);need(dates==tuple(e['actualExpectedWoodDates']),'old actual wood pose dates unchanged')
 rows={k:g[k] for k in TARGET_GROUPS};cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache
 deck=prepare_point_decks(a,rows,dates,states);notes=apply_height_aware_fall(slug,rows,deck,dates);need(len(notes)==rr['sourceLeafGroupsChanged'],'actual source late flight correction row count')
 scalar={'Start frame':'birth','Exit frame':'end','Release frame':'drop','Flight length':'fall','Specimen scale':'scale','Wind and phyllotaxis phase':'flutter'}
 allattrs={}
 for name,group in g.items():
  count0=e['expectedSavedOlderOrganDecks'].get(name,e['expectedSavedNewLeaderDecks'].get(name))['points'];need(len(group)==count0,'exact original current point roster')
  spans=[C.phenology_spans(name,x) for x in group]
  v={k:F([x[field] for x in group]) for k,field in scalar.items()};v.update({'Open span':F([x[0] for x in spans]),'Senescence span':F([x[1] for x in spans])})
  allattrs[name]=v
 # Independent exact current fall attrs + original unchanged fixed-seat
 # release field. Native source computes yaw for actual resting attitude;
 # XY/grade is independent of yaw. Full actual native probe checks grade
 # vector and actual instance centers separately.
 fallattrs={};rootstages={}
 for name,group in rows.items():
  anchors=np.asarray([C.settled_release_anchor([v[i] for v in deck[name]],dates,x['drop']) for i,x in enumerate(group)])
  land=np.asarray([C.settled_leaf_ground(slug,anchor,row,0.)[0] for anchor,row in zip(anchors,group)])
  fdata={'releaseSHA256':F(anchors),'landingSHA256':F(land),'fallDurationSHA256':allattrs[name]['Flight length'],'newLateFlightScope':True}
  fallattrs[name]=fdata
  # All new leader station point coordinates stay unchanged, but exact
  # flight + landing hashes must use the actual new current algorithm.
  if name in e['expectedSavedNewLeaderDecks']:
   n=e['expectedSavedNewLeaderDecks'][name];need(n['actualFrozenReleaseSHA256']==F(anchors),'exact previous live release anchor retained');n['landingSHA256']=F(land);n['pointFloat32Fields'].update(allattrs[name])
  rootstages[name]={stage:sum(1 for x in group if x['birth']<282<x['end'] and (('attached' if 282<x['drop'] else 'landed' if 282>=x['drop']+x['fall'] else 'flight')==stage)) for stage in ('attached','flight','landed')}
 need(sum(x['flight'] for x in rootstages.values())==rr['afterWithNewC32LeaderTissue']['flight']['totalSourceVisibleRowCount'] and sum(x['landed'] for x in rootstages.values())==rr['afterWithNewC32LeaderTissue']['landed']['totalSourceVisibleRowCount'],'actual exact new source f282 stage count')
 e.update({'exactCurrentAllScalarOrganFields':allattrs,'exactCurrentLateFlightGroupFields':fallattrs,'lateRootCurrentSourceStagesByGroup':rootstages})
 # Old native shape donor bases preserved by exact source expression.
 # Current local folded petal key affects only old actual flower group
 # corolla vertices; native stock probe verifies actual counts/shape keys,
 # not inventing a parent-native vertex hash.
 oldauth=D.parent/'revision-c3-1-2-seated-growth/deliver/Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth.author.json';need(H(oldauth)==e['parentActualAuthorSHA256'],'actual earlier donor receipt')
 fgroups={x['group']:x for x in J(oldauth)['organAssets'] if x['group'].startswith('flower cluster ')}
 e['newFlowerDonorRequirements']={k:{'oldActualNativeFaceCount':x['faces'],'nativeShapeKeyCount':2,'foldedChangedPetalVertexCount':(5,7,8)[int(k[-1])]*5*7*7,'expectedBasisShapeFullOpenAt':347} for k,x in fgroups.items()}
 e['currentFruitMaterialPhase']={'group':'flat pods','material':'Cercis young green-to-dry legume skin','phaseKeys':[[1,.82],[400,.82],[450,.72],[478,.52],[522,0.],[672,0.]]}
 e['nativeInspectFrames']=[17,18,51,146,147,282,330,347,391,405,470,560,651]
else:
 # All Copper original Aerial point + old landing decks remain exact,
 # new 34 station freeze proof earlier. Only the measured changed source
 # rows here alter adult flower/fruit clocks, no native point changes.
 e['currentFruitMaterialPhase']={'group':'four-valved nut cupule','material':'Fagus living green-to-brown cupule','phaseKeys':[[1,.80],[400,.80],[454,.68],[491,.46],[536,0.],[672,0.]]}
 e['nativeInspectFrames']=[17,18,51,146,147,282,365,385,470,548,583,651]
 e['earlierCopperRootFullBeautyHold']={'sourceEdition':'revision-c2-2-1-exact-fast-author','actualFullRootFailureReceiptSHA256':'98328e3e4433f570f3f8728150e6a55665a9986cc7a47b256f78ae91397469c4','actualMemoryV2RootFailureReceiptSHA256':H(D.parent/'revision-c2-2-1-exact-fast-author/portable-preparation-v1/C221-ROOT-MEMORY-V2-ACTUAL-HOLD.json'),'separateEarlierDistinctCropProposalSHA256':'f02b9fc59dde9a3d96f7e59e2179e3cefb88471031b3acbf0c00130e1bcae59b','noFullOriginalRetry':True,'noCropLaunchByReadiness':True}
# Whole dates first with actual earlier B2 references, exact root match for
# Redbud, and source-linked flower close only on safe reviewed native lane.
e['nativeTopologyInspectFrames']=[17,18,51,146,147,282]
e['nativeSeasonInstanceInspectFrames']=[f for f in e['nativeInspectFrames'] if f not in e['nativeTopologyInspectFrames']]
e['nativeOpticalScopesAfterActualStockReadback']=([{'frame':17,'shot':'whole','comparison':'Actual older same source date B2 f17 cut-post; evolved main camera not pixel equivalent.'},{'frame':18,'shot':'young-apex','comparison':'Physical original source cap-relative new temporary lens after actual evaluated cap evidence.'},{'frame':51,'shot':'whole','comparison':'Actual older same B2 f51 bare long leader; evolved optics.'},{'frame':365,'shot':'whole','comparison':'Actual future source spring full, no old optical f365 claim.'},{'frame':385,'shot':'anatomy','comparison':'Same saved attached catkin detail camera, true flower after local leaves.'},{'frame':470,'shot':'whole','comparison':'Older actual B2 f470 adult purple native scout, current camera lineage retained.'},{'frame':583,'shot':'whole','comparison':'New actual autumn/mast and senescence only; earlier Copper complete film unavailable.'}] if bee else [{'frame':17,'shot':'whole','comparison':'Actual older f17 cut-post, current original camera (not earlier camera-equivalent).'}, {'frame':18,'shot':'young-apex','comparison':'Physical cap macro only after actual independent readback, camera unsaved.'},{'frame':282,'shot':'late-root','comparison':'Same exact original C312 root camera f282 actual optical PNG; frame and camera fixed.'},{'frame':330,'shot':'anatomy','comparison':'Original attached close flower camera at early bud; new actual local opening geometry not a whole-frame substitute.'},{'frame':347,'shot':'anatomy','comparison':'Same saved flower detail camera at original peak fully open corolla; prior whole is genuine older image not macro comparator.'},{'frame':347,'shot':'whole','comparison':'Earlier real same-source-date B2 pink bloom, evolved main camera.'},{'frame':391,'shot':'whole','comparison':'Actual old near-bare f391 interval versus new fading flowers/young leaves; current original camera retained.'},{'frame':405,'shot':'whole','comparison':'Earlier genuine B2 f405 orange first leaves; gradual transition source-native readback.'},{'frame':470,'shot':'whole','comparison':'Actual older mature same-date leaf canopy; earlier image not substitute.'}])
e['nativeStarted']=False;e['actualNativePixelsClaimed']=False;e['sourceOnly']=True
q=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json'
with q.open('x') as h:json.dump(e,h,sort_keys=True,indent=2);h.write('\n')
print(edition,'CURRENT_EXPECTED_ONLY',H(q),len(e['expectedSavedWoodPoseFloat32SHA256']),len(e['expectedSavedOlderOrganDecks']),len(e['expectedSavedNewLeaderDecks']),flush=True)
