#!/usr/bin/env python3
"""Lightweight exact stem-only check of the actual new-Copper deck mismatch."""
from pathlib import Path
import hashlib,json,sys,math,ast
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c2-3-living-shoot-tip'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
mp=P/'SOURCE-CHECKPOINT-C2-3.json';need(H(mp)=='34214b3f531b1c4124650666f963fc507a308a09ec929c25582f7d6c18ad6775','sealed C2.3')
need(all(H(P/n)==v['sha256'] for n,v in J(mp)['files'].items()),'all preserved C2.3 source bytes')
pr=P/'proof/APICAL-GROWTH-SOURCE-CHECK.json';need(H(pr)=='13ccfe1b8e1cf4c3214c8b238b80b779ca6b61975120ebc5b777e685a0a60d5d','earlier exact source growth proof')
r=J(pr)
for name in ('cambial_wood.py','fast_exact_author.py','apical_growth.py','species_anatomy.py','plant_model.py','bark_age_fields.py','botanical_primitives.py','offline_blender_child.py'):
 need(H(D/'src'/name)==H(P/'src'/name),'unchanged source biology/wood/old batching '+name)
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from apical_growth import new_leader_tissues,LEADER_LEAF,ACTIVE_TIP
from fast_exact_author import prepare_attachment_data
from leader_sync import stored_point_at,frozen_new_leader_release
dates=r['sameWoodKeyDates'];old=list(C.AGE_FRAMES);missing=sorted(set(dates)-set(old));need(len(old)==16 and len(dates)==23 and missing==[96,111,117,129,138,148,169],'actual old/new key roster')
sp=C.SPECS['copper-beech'];a={'stem':{'id':'stem','path':np.asarray(sp['trunk'],float),'host':None,'seat':0.,'birth':1,'full':281,'R':sp['R'],'endR':.009,'level':0,'root':False,'tiny':sp['shoot']/sp['H'],'c1_species':'copper-beech'}}
# Exact prior source leader leaf fixed old seats, from unchanged B.org.
# No graph-wide new computation; new tissue is wholly on this stem.
g={'nursery leaf':[{'owner':'stem','seat':.012+i*.008} for i in range(4)],'juvenile leaf':[{'owner':'stem','seat':.041+i*.018} for i in range(7)]}
new=new_leader_tissues('copper-beech',a,g,dates,C.reach,C.tangents,C.sample)
for group,rs in new.items():
 for i,x in enumerate(rs):
  y=next(z for z in r['newActualModeledStationRows'] if z['group']==group and z['station']==i)
  need((x['seat'],x['birth'],x['drop'],x['end'],x['scale'])==(y['fixedSeatFraction'],y['birth'],y['drop'],y['end'],y['scale']),'actual minimal stem-only roster matches full earlier source proof')
states={f:C.roots_at(a,f) for f in dates};grade=lambda x,y:C.ground_grade('copper-beech',x,y)
d0,l0=prepare_attachment_data(a,new,old,states,grade);d1,l1=prepare_attachment_data(a,new,dates,states,grade)
need(all(np.array_equal(l0[n],l1[n]) and all(F(d0[n][i])==F(d1[n][dates.index(f)]) for i,f in enumerate(old)) for n in new),'new dates preserve every earlier new tissue stored key and underlying landing algebra')
apex=[]
for f in missing:
 x=stored_point_at(d0[ACTIVE_TIP],old,f)[0];y=stored_point_at(d1[ACTIVE_TIP],dates,f)[0]
 actual=C.absolute_point(a,'stem',1.,f);need(float(np.linalg.norm(y-actual))<.000002,'new cap center mismatches exact stem source')
 apex.append({'frame':f,'oldCoarseActualSourceDeckDistanceToNewCapM':float(np.linalg.norm(x-y)),'newStoredApexDistanceToExactCenterlineM':float(np.linalg.norm(y-actual))})
need(max(q['oldCoarseActualSourceDeckDistanceToNewCapM'] for q in apex)>.19,'material old source gap not reproduced')
rows=new[LEADER_LEAF];first=[];release=[]
anchors,land=frozen_new_leader_release(d1[LEADER_LEAF],dates,rows,grade)
for i,row in enumerate(rows):
 f=math.floor(row['birth'])+1
 x=stored_point_at(d0[LEADER_LEAF],old,f)[i];y=stored_point_at(d1[LEADER_LEAF],dates,f)[i]
 first.append({'station':i,'firstVisibleIntegerFrame':f,'previousCoarseVersusNewStoredDeckM':float(np.linalg.norm(x-y))})
 rr=float(np.float32(row['drop']));stop=rr+row['fall'];p0=stored_point_at(d1[LEADER_LEAF],dates,rr)[i];p1=stored_point_at(d1[LEADER_LEAF],dates,stop)[i];p2=stored_point_at(d1[LEADER_LEAF],dates,row['end']-1)[i]
 a0=anchors[i].astype(float);l=land[i].astype(float);target=a0+np.array((l[0],l[1],0.));target[2]=l[2]
 need(abs(target[2]-grade(target[0],target[1])-.004)<2e-6,'actual frozen new grade lift')
 release.append({'station':i,'nativeFloat32ReleaseFrame':rr,'previousLiveAttachmentDuringFlightXYDriftM':float(np.linalg.norm((p1-p0)[:2])),'previousLiveAttachmentAfterNominalGroundXYDriftM':float(np.linalg.norm((p2-p1)[:2])),'frozenNativeStoredReleaseRoundingM':float(np.linalg.norm(a0-p0)),'newGroundLiftM':float(target[2]-grade(target[0],target[1])),'newSourceSettledTargetWorldM':target.tolist(),'newAnchorIndependentOfSubsequentGrowthByConstruction':True})
need(max(x['previousCoarseVersusNewStoredDeckM'] for x in first)>.78 and max(x['previousLiveAttachmentDuringFlightXYDriftM'] for x in release)>.037,'observed old source motion defects not reproduced')
s=(D/'src/build_species.py').read_text();p=(P/'src/build_species.py').read_text();need('prepare_synced_leader_data(a0,rows,FRAMES,wood_dates,rootposes,grade)' in s and "if key in LEADER_GROUPS:age_keys(ob,pointposes,leader_labels,wood_dates)" in s and "else:age_keys(ob,pointposes,growth_labels)" in s and "key==LEADER_LEAF" in s,'actual authored branch routes exactly new leader only')
# By construction the existing exact 54,471 rows still go through
# unchanged original prepare_attachment_data on the original input
# sequence and original 16 dates. New native inspect will check every
# prior actual coordinate and landing source hash, not claim it ran now.
out={'schema':'Copper distinct C2.3.1 exact lightweight source synchronization and leaf release proof','parentSourceManifestSHA256':H(mp),'priorFullApicalSourceProofSHA256':H(pr),'sourceOnly':True,'nativeExecuted':False,'oldExistingOrganRowsAndSourceDatesUnchangedByConstruction':54471,'priorOldActualWoodDates':dates,'priorOldOrganDatesRetained':old,'newLeaderDates':dates,'previousMissingNewLeaderDates':missing,'newLeaderRows':{k:len(v) for k,v in new.items()},'exactAllPreviouslySampledNewLeaderStoredCoordinatesRetained':True,'newUnderlyingGradeAlgebraBeforeFreezeUnchanged':True,'measuredActualSourceApexCoarseKeyError':apex,'measuredActualSourceNewFirstVisibleLeafCoarseVersusNewDeck':first,'measuredActualSourceReleaseDrift':release,'newActualStoredFrozenReleaseCoordinateSHA256':F(anchors),'newActualStoredFrozenLandingSHA256':F(land),'actualPredictedNewLeaderDeckSHA256':{k:[{'frame':f,'sha256':F(v)} for f,v in zip(dates,rr)] for k,rr in d1.items()},'sameSourceBiologyGeometryAndOriginalMaterialBytes':True,'limits':'Lightweight actual source pre-wind values on exact authored stored float32 pose coordinates. No whole original group recomputation or native launch. Old original point/landing deck preservation is strict unchanged original function call and actual old exact source receipt; independent new stock reopen must verify against all old stored hashes and actual former root proof. Frozen new target ignores subsequent parent growth; no optical ground/occlusion claim.'}
q=D/'proof/SYNCED-LEADER-SOURCE-CHECK.json'
with q.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
print('SYNCED_LEADER_SOURCE_PASS',H(q),'apex max mm',max(x['oldCoarseActualSourceDeckDistanceToNewCapM'] for x in apex)*1000,'leaf max mm',max(x['previousCoarseVersusNewStoredDeckM'] for x in first)*1000,'flight XY max mm',max(x['previousLiveAttachmentDuringFlightXYDriftM'] for x in release)*1000,'post-landing XY max mm',max(x['previousLiveAttachmentAfterNominalGroundXYDriftM'] for x in release)*1000,'max frozen quantization mm',max(x['frozenNativeStoredReleaseRoundingM'] for x in release)*1000)
