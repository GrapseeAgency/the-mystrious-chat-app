#!/usr/bin/env python3
"""Paired exact prior/new source birth timing and synchronized growth decks.
No bpy, native render, new anatomy or synthetic pixel proof."""
import hashlib,importlib.util,collections,json,math,sys,time
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];P=R.parent/'revision-c3-1-1-exact-fast-author'
sys.path.insert(0,str(R/'src'))
import cambial_wood as C
from fast_exact_author import prepare_point_decks
from bark_age_fields import bark_age_fields,FIELDS
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hb(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
O=load('exact_parent_c311',P/'src/cambial_wood.py')
parent=P/'SOURCE-CHECKPOINT-C3-1-1.json';m=json.loads(parent.read_text());need(H(parent)=='f2a7b944edd5f32c1b1165df738d0b36679987a4474eb2b38454d2fe699f76f1' and all(H(P/n)==v['sha256'] for n,v in m['files'].items()),'sealed parent exact')
oldproof=P/'proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json';need(H(oldproof)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa','exact old stored pose proof')
oldproof=json.loads(oldproof.read_text());s,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a)
need((len(a),len(meta),len(faces),len(L.sockets))==(2112,99506,93591,191),'unchanged actual structural roster')
old=O.org('rising-sun-redbud',s,a);new=C.org('rising-sun-redbud',s,a);need(list(old)==list(new) and sum(map(len,new.values()))==23266,'original source station roster/order')
beforeClock=collections.Counter();afterClock=collections.Counter();beforeSeat=collections.Counter();afterSeat=collections.Counter();changed=[]
for name,rows in old.items():
 need(len(rows)==len(new[name]),'station count altered')
 for ix,(x,y) in enumerate(zip(rows,new[name])):
  need({k:v for k,v in x.items() if k!='birth'}=={k:v for k,v in y.items() if k!='birth'},'non-birth tissue field changed')
  owner=a[x['owner']];sw=L.axis_birth[x['owner']];f0=max(1,math.floor(x['birth'])+1);f1=max(1,math.floor(y['birth'])+1)
  if f0<sw:beforeClock[name]+=1
  if f1<sw:afterClock[name]+=1
  if name in ('nursery leaf','juvenile leaf','age-fill leaf'):
   if x['seat']>C.reach(owner,f0)+1e-7:beforeSeat[name]+=1
   if y['seat']>C.reach(owner,f1)+1e-7:afterSeat[name]+=1
   need(C.reach(owner,y['birth'])+1e-7>=y['seat'],'new fixed organ activation before real seat')
  if name=='dormant bud':need(y['birth']>=sw,'new terminal bud before actual wood face activation')
  if x['birth']!=y['birth']:
   need(name in ('dormant bud','nursery leaf','juvenile leaf','age-fill leaf') and x['birth']<y['birth']<x['end'] and y['birth']<=x['drop'],'invalid narrow tissue timing change')
   changed.append({'group':name,'stationIndex':ix,'owner':x['owner'],'seat':x['seat'],'oldBirthFrame':x['birth'],'newBirthFrame':y['birth'],'ownerFaceActivation':sw})
need(sum(beforeClock.values())==51 and sum(beforeSeat.values())==49 and not afterClock and not afterSeat,'observed premature tissue sources not corrected')
for k,x in a.items():
 h=x['host'];f=L.axis_birth[k]
 if h is not None:need(f>=L.axis_birth[h] and C.reach(a[h],f)+1e-9>=x['seat'],'actual woody axis before own host seat; do not claim geometry change')
print('TISSUE_OK '+json.dumps({'changed':len(changed),'oldOwner':dict(beforeClock),'oldSeat':dict(beforeSeat),'newOwner':dict(afterClock),'newSeat':dict(afterSeat)},sort_keys=True),flush=True)
dates0=O.wood_frames(a);dates=C.wood_frames(a);extras=sorted(set(dates)-set(dates0));need(len(dates0)==23 and len(dates)==35 and extras==list(C.SEATED_GROWTH_EXTRA_FRAMES),'exact additional keyed event roster')
cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache;kin={};poses={f:C.wood_at(a,L,f,states[f],kin) for f in dates};del kin
oldHashes={x['frame']:x['storedFloat32SHA256'] for x in oldproof['woodPoseStoredFloat32Witnesses']}
need(all(hb(poses[f])==oldHashes[f] for f in dates0),'any earlier exact original wood pose changed')
print('EXACT_ALL_23_PREVIOUS_WOOD_HASHES_OK',flush=True)
start=np.asarray(L.face_start);end=np.asarray(L.face_end)
vec={n:np.asarray([x[:-1] for x in faces if len(x)-1==n],np.int64) for n in sorted({len(x)-1 for x in faces})}
ids={n:np.asarray([i for i,x in enumerate(faces) if len(x)-1==n],np.int64) for n in vec};addedProof=[]
for f in extras:
 xyz=poses[f];active=(start<=f)&(f<end);mins=[]
 need(np.isfinite(xyz).all(),'new additional pose nonfinite')
 for n,tr in vec.items():
  q=xyz[tr[active[ids[n]]]].astype(float)
  if len(q):
   area=.5*np.linalg.norm(np.cross(q[:,1:-1]-q[:,0:1],q[:,2:]-q[:,0:1]),axis=2).sum(axis=1)
   need(np.isfinite(area).all() and np.all(area>1e-17),'new actual source active face degeneracy f'+str(f));mins.append(float(area.min()))
 addedProof.append({'frame':f,'activeFaces':int(active.sum()),'finiteAllVertices':True,'activePositiveAreaMinimumM2':min(mins),'storedFloat32SHA256':hb(xyz)})
# Reproduce the selected 12 dates from actual earlier reach overshoot
# proxy, not arbitrary key adding. Mature tube arc weights from exact
# stored parent mature pose, actual event roster.
axs=[(k,x) for k,x in a.items() if k!='stem' and not x['root']]
f=np.asarray([L.axis_birth[k] for k,x in axs],int);spans=[];profiles=[]
for k,x in axs:
 i,n,t=L[k];q=poses[282][i:i+n*len(t)].reshape(len(t),n,3).astype(float).mean(axis=1)
 spans.append(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()));profiles.append([C.reach(x,d) for d in range(1,283)])
spans=np.asarray(spans);profiles=np.asarray(profiles);ix=np.arange(len(axs));ideal=profiles[ix,f-1]
def error(keys):
 keys=np.asarray(sorted(keys));j=np.searchsorted(keys,f,side='right')-1;j=np.maximum(0,np.minimum(j,len(keys)-1));u=np.minimum(j+1,len(keys)-1);lo=keys[j];hi=keys[u]
 alpha=np.divide(f-lo,hi-lo,out=np.zeros(len(f)),where=hi>lo)
 est=profiles[ix,lo-1]*(1-alpha)+profiles[ix,hi-1]*alpha;err=np.maximum(0.,est-ideal)*spans
 return float(np.sum(err**2)),err
score0,e0=error(dates0);mandatory=[L.axis_birth[k] for k,x in axs if x['level']==1 and L.axis_birth[k] not in dates0]
chosen=sorted(set(dates0)|set(mandatory));prior=error(chosen)[0]
for _ in range(10):
 picks=[d for d in sorted(set(map(int,f))) if d not in chosen]
 score,now=min((error(chosen+[d])[0],d) for d in picks)
 if prior-score<=.0001:break
 chosen.append(now);chosen.sort();prior=score
need(tuple(chosen)==dates,'paired exact greedy event selection did not reproduce');score1,e1=error(dates);need(score1<score0*.2,'insufficient measured growth reach excess reduction')
# Actual stored pose interpolation math for each branch start, including
# the two real primary switches and all extra-event branch nodes.
def interp(keys,pose,f,sl):
 j=int(np.searchsorted(keys,f,side='right')-1);j=max(0,min(j,len(keys)-1));x=pose[keys[j]][sl].astype(float)
 if j==len(keys)-1:return x
 alpha=(f-keys[j])/(keys[j+1]-keys[j])
 return x*(1.-alpha)+pose[keys[j+1]][sl].astype(float)*alpha
arc=lambda z,n:float(np.linalg.norm(np.diff(z.reshape(-1,n,3).mean(axis=1),axis=0),axis=1).sum())
samples=[];targets=[];primary=[]
for (k,x),birth,full in zip(axs,f,spans):
 i,n,t0=L[k];sl=slice(i,i+n*len(t0));f0=int(birth)
 a0=arc(interp(dates0,poses,f0,sl),n);a1=arc(interp(dates,poses,f0,sl),n)
 row={'axis':k,'level':x['level'],'firstVisibleFrame':f0,'oldStoredDeckFirstArcM':a0,'newStoredDeckFirstArcM':a1,'matureTubeArcM':float(full),'oldFractionOfMatureArc':a0/max(float(full),1e-10),'newFractionOfMatureArc':a1/max(float(full),1e-10),'exactGrowthReachFractionAtBirth':C.reach(x,f0),'newExactKeyAtBirth':f0 in dates}
 if f0 in extras:
  true=arc(poses[f0][sl].astype(float),n);need(abs(true-a1)<1e-12,'added key did not render underlying source pose')
  targets.append({'axis':k,'frame':f0,'oldSourceDeckArcM':a0,'newExactSourceArcM':true,'oldApproximationAbsErrorM':abs(a0-true)})
 samples.append(row)
 if x['level']==1:primary.append(row)
p8=next(q for q in primary if q['axis']=='arm/08');need(p8['newExactKeyAtBirth'] and p8['newStoredDeckFirstArcM']<p8['oldStoredDeckFirstArcM']*.2,'prominent observed arm08 onset did not improve')
print('WOOD_ADDED_AND_PRIMARY_OK',[(q['axis'],round(q['oldStoredDeckFirstArcM'],4),round(q['newStoredDeckFirstArcM'],4)) for q in primary[-2:]],flush=True)
# All 16 original attachment sampled pose arrays identical to parent
# recorded values. Live point-key deck now matches all 35 wood dates.
deck=prepare_point_decks(a,new,dates,states);origF=O.AGE_FRAMES;oldPoint={q['group']:{x['frame']:x['sha256'] for x in q['nativeFloat32PointDeck']} for q in oldproof['pointDeckSourceWitnesses']}
di={f:i for i,f in enumerate(dates)};pointProof=[];sharedPoseCount=0
for k,rr in new.items():
 seq=deck[k];need(len(seq)==len(dates),'organ pose deck count')
 for f0 in origF:need(hb(seq[di[f0]])==oldPoint[k][f0],'original actual stored organ pose hash changed '+k+' f'+str(f0))
 pointProof.append({'group':k,'stations':len(rr),'nativeFloat32PointPoseHashes':[{'frame':f0,'sha256':hb(seq[di[f0]])} for f0 in dates]});sharedPoseCount+=len(rr)*len(origF)
# Compare exact source live station location at newly sampled dates
# against previous attachment interpolation (same float32 deck).
liveOffsets=[]
for f0 in set(dates)-set(origF):
 j=int(np.searchsorted(origF,f0,side='right')-1);l,h=origF[j],origF[j+1];alpha=(f0-l)/(h-l)
 for k,rr in new.items():
  ids=[ix for ix,(x,y) in enumerate(zip(old[k],rr)) if x['birth']<f0<x['end'] and y['birth']<f0<y['end'] and x['drop']>f0]
  if not ids:continue
  seq=deck[k];aa=np.asarray(seq[di[l]][ids],np.float32).astype(float);bb=np.asarray(seq[di[h]][ids],np.float32).astype(float)
  oldinterp=aa*(1-alpha)+bb*alpha;true=np.asarray(seq[di[f0]][ids],np.float32).astype(float)
  liveOffsets.extend(np.linalg.norm(oldinterp-true,axis=1).tolist())
need(len(liveOffsets)>0,'no actual common live station witness')
# Keep original grounded C3 release math and dates, but guarantee release
# interpolates the exact currently synced live point deck. Adult drops
# use identical mature view. Juvenile anchor differences are disclosed.
relrows=0;adult=0;youngOffsets=[];lift=[]
for k,rr in new.items():
 if not any(q['drop']<C.MAX_FRAME for q in rr):continue
 seq=deck[k]
 for ix,q in enumerate(rr):
  oldp=O.settled_release_anchor([seq[di[f0]][ix] for f0 in origF],origF,q['drop'])
  newp=C.settled_release_anchor([pose[ix] for pose in seq],dates,q['drop'])
  change=float(np.linalg.norm(newp-oldp))
  if q['drop']>=282:need(np.array_equal(oldp,newp),'adult/final frozen release anchor changed');adult+=1
  else:youngOffsets.append(change)
  out,rot=C.settled_leaf_ground('rising-sun-redbud',newp,q,2*q['flutter'])
  x,y=float(newp[0]+out[0]),float(newp[1]+out[1]);z=float(out[2]-C.ground_grade('rising-sun-redbud',x,y))
  need(.003-1e-9<=z<=.005+1e-9 and all(math.isfinite(v) for v in rot),'corrected source ground contact changed')
  lift.append(z);relrows+=1
# Mature chronological tissue state must remain exactly as the original
# at adult spring through dormant return. Measure transition f282 too.
def timeline(rows,f0):
 out={}
 for k,rr in rows.items():
  c=collections.Counter()
  for q in rr:
   opening,closing=C.phenology_spans(k,q);u=max(0.,min(1.,(f0-q['birth'])/opening));v=max(0.,min(1.,(q['end']-f0)/closing))
   factor=u*u*(3.-2*u)*v*v*(3.-2*v)
   if factor>0:c['landed' if f0>=q['drop']+q['fall'] else 'flight' if f0>=q['drop'] else 'attached']+=1
  out[k]=dict(c)
 return out
clock=[{'frame':f0,'old':timeline(old,f0),'new':timeline(new,f0)} for f0 in (1,18,58,132,226,270,282,290,295,347,470,560,651,672)]
need(all(q['old']==q['new'] for q in clock if q['frame']>=295),'actual adult seasonal tissue state roster changed')
bark={k:hb(v) for k,v in zip(FIELDS,bark_age_fields('rising-sun-redbud',a,L,meta))}
need(bark==oldproof['exactParentBarkAttributes'],'exact parent juvenile bark source values changed')
def count(samples,field,v):return sum(q[field]>v for q in samples)
out={'schema':'Redbud C3.1.2 paired seated emergence source proof','sourceOnly':True,'nativeExecuted':False,'parentSourceManifestSHA256':H(parent),'actualPriorStoredPoseProofSHA256':H(P/'proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json'),'allOriginalTreeGeometryFunctionsAndDonorBarkCodeUnchanged':True,'actualModel':{'axes':len(a),'vertices':len(meta),'faces':len(faces),'sharedGrafts':len(L.sockets),'originalWoodPoses':len(dates0),'newSyncWoodOrganPoses':len(dates),'oldOrganKeys':len(origF),'newOrganKeys':len(dates),'stationCount':sum(map(len,new.values()))},'all2112AxisHostsAndNominalSeatsLiveAtBirth':True,'oldAll23WoodPoseHashesExact':True,'addedBirthKeySourceGeometryProof':addedProof,'oldAll16OrganPointPoseHashesExactRowCountIncludingRepeatedMature':sharedPoseCount,'newSyncPointDeckHashes':pointProof,'allOtherOrganRowsFieldsExact':True,'changedBirthCount':len(changed),'changedBirthsByGroup':dict(collections.Counter(q['group'] for q in changed)),'actualOldPrematureOwnerActiveVisibility':dict(beforeClock),'actualNewPrematureOwnerActiveVisibility':dict(afterClock),'actualOldFixedSeatAhead':dict(beforeSeat),'actualNewFixedSeatAhead':dict(afterSeat),'changedRows':changed,'allOldRootTrunkForkAndMatureCanopyPoseBytesRetained':True,'actualSourceGreedyProxy':{'oldSquaredPhysicalExcess':score0,'newSquaredPhysicalExcess':score1,'oldMaxM':float(e0.max()),'newMaxM':float(e1.max()),'oldOver20mm':int((e0>.02).sum()),'newOver20mm':int((e1>.02).sum()),'oldOver50mm':int((e0>.05).sum()),'newOver50mm':int((e1>.05).sum()),'mandatoryPrimaryDates':mandatory,'addedDates':extras,'notActualNativeLength':True},'actualModeledStoredDeckFirstArcComparison':{'oldOver10PercentMature':count(samples,'oldFractionOfMatureArc',.1),'newOver10PercentMature':count(samples,'newFractionOfMatureArc',.1),'oldOver20PercentMature':count(samples,'oldFractionOfMatureArc',.2),'newOver20PercentMature':count(samples,'newFractionOfMatureArc',.2),'targetRealBirthDateAxisCount':len(targets),'targetOldTotalAbsFirstArcErrorVsTrueSourceM':sum(q['oldApproximationAbsErrorM'] for q in targets),'newTargetErrorM':0.,'primaryBranchWitnesses':primary,'targetMostVisibleOldErrors':sorted(targets,key=lambda q:q['oldApproximationAbsErrorM'],reverse=True)[:30],'sourceInterpolationOnlyNotActualNativePixels':True},'newSyncedLiveStationSourceOffsets':{'commonVisibleAttachedWitnessRowDates':len(liveOffsets),'oldInterpolationErrorVsTrueSourceMaxM':max(liveOffsets),'oldInterpolationErrorP95M':float(np.quantile(liveOffsets,.95)),'newExactAtAddedPoseKeys':True,'notNativeAttachmentPixels':True},'frozenReleaseSource':{'releaseEligibleRows':relrows,'allAdultFinalReleaseAnchorExactRows':adult,'juvenileReleaseChangedComparedOldCoarseDeckCount':sum(x>0 for x in youngOffsets),'juvenileReleaseComparedOldCoarseDeckRows':len(youngOffsets),'juvenileReleaseDeltaMaxM':max(youngOffsets,default=0.),'juvenileReleaseDeltaP95M':float(np.quantile(youngOffsets,.95)) if youngOffsets else 0.,'actualCorrectedSourceGroundLiftRangeM':[min(lift),max(lift)],'releaseAndDryNativeSourceAlgorithmUnchanged':True,'sameActualSyncedLivePointDeckAtRelease':True,'sourceGradeNotActualNativeOcclusion':True},'matureAdultSeasonSnapshotsEqualFrom295':True,'seasonSourceWitnesses':clock,'barkFieldHashesExact':bark,'extraWoodRawCoordinateDeckBytes':len(extras)*len(meta)*12,'extraOrganRawCoordinateUpperBoundBytes':(len(dates)-len(origF))*sum(map(len,new.values()))*12,'limits':'Pure-source actual modeled float32 geometry and growth key interpolation, not actual stock Blender evaluation or optical quality. Added 12 source event keys improve selected birth timing, not all tiny twigs exact at every fractional date. Some source short late axes have intrinsically fast growth; no new calendar timing invented. Juvenile release anchors deliberately follow the real more finely keyed live attachment positions and can differ from previous coarse deck. All adult release anchors and original donor/source season clocks aside corrected juvenile birth are preserved.'}
p=R/'proof/SEATED-GROWTH-SOURCE-CHECK.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print('FINAL '+json.dumps({'proofSHA256':H(p),'changedBirthCount':len(changed),'oldOver10Percent':out['actualModeledStoredDeckFirstArcComparison']['oldOver10PercentMature'],'newOver10Percent':out['actualModeledStoredDeckFirstArcComparison']['newOver10PercentMature'],'oldOver20Percent':out['actualModeledStoredDeckFirstArcComparison']['oldOver20PercentMature'],'newOver20Percent':out['actualModeledStoredDeckFirstArcComparison']['newOver20PercentMature'],'primaryLast':primary[-2:],'targetEvents':len(targets),'liveStationOldErrorMaxM':max(liveOffsets),'releaseJuvenileMaxDeltaM':max(youngOffsets,default=0.),'adultReleaseAnchorsExact':adult},sort_keys=True),flush=True)
