#!/usr/bin/env python3
"""No bpy; lightweight exact existing stem and saved-source point/key pins."""
from pathlib import Path
import hashlib,json,math,sys
import numpy as np
D=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent;slug=D.parent.name;bee=slug=='copper-beech'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
SPECS={
 'rising-sun-redbud':{'edition':'revision-c3-2-living-shoot-tip','sourceName':'SOURCE-CHECKPOINT-C3-2.json','sourceSHA':'c67b693807a9391416b7cde166dc43f6bc4b7d6c2eb67b8dc08fc984b01a6482','nativeName':'Rising-Sun-Redbud-Cambial-Rootplate-C3-2-Living-Shoot-Tip','apicalEdition':'revision-c3-2-living-shoot-tip','apicalSHA':'730070174418735734d562df3b378d02b3cd0ca1cf1c142d4e5b0825587ab040','parentEdition':'revision-c3-1-2-seated-growth','parentNativeName':'Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth','parentAuthorSHA':'688c58eac89d6958be11d6120c4382e54a48b461f68dcbb6a3942ea41c8a12e2','parentNativeSHA':'bb51228ee9d4ec6f7e5e588b37cce7c3bcdded5dfe2cc8a34e6782111d59cdad','oldSourceProof':'proof/SEATED-GROWTH-SOURCE-CHECK.json','oldSourceProofSHA':'369a0c946faac16c8ca1d1a6169bcc9d32ea9a8cea9ed4ec9327715edf62ea72','actualOldInspectSHA':'5efb70d1cbc801c973b9d76f962aee5108d77d33fa856891e41ec30ce76cfb5b','oldInspectDirectory':'proof-native-c312'},
 'copper-beech':{'edition':'revision-c2-3-1-synced-leader','sourceName':'SOURCE-CHECKPOINT-C2-3-1.json','sourceSHA':'a15184fe8cefb52402b65e2fb22c49552bda8efb418922e0fc75b949205098de','nativeName':'Copper-Beech-Cambial-Rootplate-C2-3-1-Synced-Leader','apicalEdition':'revision-c2-3-living-shoot-tip','apicalSHA':'13ccfe1b8e1cf4c3214c8b238b80b779ca6b61975120ebc5b777e685a0a60d5d','parentEdition':'revision-c2-2-1-exact-fast-author','parentNativeName':'Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author','parentAuthorSHA':'2349ca18e032178119f288de26fa26b1ca1ef5beb3cb33e61eabc4eba73b573d','parentNativeSHA':'84beb6d01624487f5237752bbe6db1a79995f80aa659fd38dce532f9169b2b10','oldSourceProof':'proof/C2-2-1-EXACT-FAST-SOURCE-CHECK.json','oldSourceProofSHA':'d2ef7b7e9529a8cc73a6cbb5d97264772719bdb5243df882432c4d9065fbcc24','actualOldInspectSHA':'085101bfa262a6df6325749a86ce92c6c89392e36d38683317705c56e52fdbe1','oldInspectDirectory':'proof-native-c221'}}
def need(x,m):
 if not x:raise RuntimeError(m)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
s=SPECS[slug];need(D.name==s['edition'],'exact additive candidate path')
sm=D/s['sourceName'];need(H(sm)==s['sourceSHA'],'exact sealed author source')
manifest=J(sm);need(all(H(D/n)==v['sha256'] for n,v in manifest['files'].items()),'new immutable source closure')
ap=D.parent/s['apicalEdition']/'proof/APICAL-GROWTH-SOURCE-CHECK.json';need(H(ap)==s['apicalSHA'],'exact paired apical proof');a0=J(ap)
P=D.parent/s['parentEdition'];oldproof=P/s['oldSourceProof'];need(H(oldproof)==s['oldSourceProofSHA'],'exact old native coordinate source proof')
auth=P/'deliver'/(s['parentNativeName']+'.author.json');need(H(auth)==s['parentAuthorSHA'],'actual original author evidence');oldauth=J(auth);need(oldauth['nativeSceneSHA256']==s['parentNativeSHA'],'exact old authored native identity')
inspect=P/s['oldInspectDirectory']/(s['parentNativeName']+'.compact.inspect.json');need(H(inspect)==s['actualOldInspectSHA'],'previous actual independent stock readback')
oldins=J(inspect);old=J(oldproof);dates=a0['sameWoodKeyDates'];need(oldauth['model']['woodKeyFrames']==dates,'actual author wood key dates retained')
if bee:
 oldwood={str(x['frame']):x['storedFloat32SHA256'] for x in old['woodPoseStoredFloat32Witnesses']}
 oldorg={x['group']:{'points':x['stations'],'keys':{str(y['frame']):y['sha256'] for y in x['nativeFloat32PointDeck']},'landingSHA256':x['nativeFloat32LandingFieldSHA256']} for x in old['organSourceWitnesses']};bark=old['exactParentBarkAttributes']
else:
 older=P.parent/'revision-c3-1-1-exact-fast-author/proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json';need(H(older)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa','earlier preserved 23 wood pose hashes')
 oldwood={str(x['frame']):x['storedFloat32SHA256'] for x in J(older)['woodPoseStoredFloat32Witnesses']};oldwood.update({str(x['frame']):x['storedFloat32SHA256'] for x in old['addedBirthKeySourceGeometryProof']})
 oldorg={x['group']:{'points':oldauth['model']['groups'][x['group']],'keys':{str(y['frame']):y['sha256'] for y in x['nativeFloat32PointPoseHashes']}} for x in old['newSyncPointDeckHashes']};bark=old['barkFieldHashesExact']
need(sorted(map(int,oldwood))==dates and sum(x['points'] for x in oldorg.values())==oldauth['model']['organStationCount'],'exact earlier source roster')
# Reconstruct only the exact existing stem and 11 fixed prior stem leaf
# seat parameters. Paired full source verification has established all
# previous rows byte identity; there is no expensive whole-graph recalc.
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from apical_growth import new_leader_tissues,apex_mesh,LEADER_LEAF,ACTIVE_TIP,REST_TIP,LATERAL
sp=C.SPECS[slug].copy()
if not bee:
 sp['H']*=.89;sp['trunk']=[tuple(.89*v for v in q) for q in sp['trunk']]
stem={'id':'stem','path':np.asarray(sp['trunk'],float),'host':None,'seat':0.,'birth':1,'full':281,'R':sp['R'],'endR':.009 if bee else .0039,'level':0,'root':False,'tiny':sp['shoot']/sp['H'],'c1_species':slug}
a={'stem':stem};g={'nursery leaf':[{'owner':'stem','seat':.012+i*.008} for i in range(4)],'juvenile leaf':[{'owner':'stem','seat':.041+i*.018} for i in range(7)]}
new=new_leader_tissues(slug,a,g,dates,C.reach,C.tangents,C.sample)
need({k:len(v) for k,v in new.items()}==a0['newNativeSourceStationCount'],'new leader exact map')
for name,rows in new.items():
 for i,row in enumerate(rows):
  b=next(x for x in a0['newActualModeledStationRows'] if x['group']==name and x['station']==i)
  need((row['seat'],row['birth'],row['end'],row['drop'],row['scale'])==(b['fixedSeatFraction'],b['birth'],b['end'],b['drop'],b['scale']),'new exact prior full source row')
states={f:C.roots_at(a,f) for f in dates};grade=lambda x,y:C.ground_grade(slug,x,y)
if bee:
 from fast_exact_author import prepare_attachment_data
 from leader_sync import frozen_new_leader_release
 deck,land=prepare_attachment_data(a,new,dates,states,grade);anchors,land[LEADER_LEAF]=frozen_new_leader_release(deck[LEADER_LEAF],dates,new[LEADER_LEAF],grade)
 sy=D/'proof/SYNCED-LEADER-SOURCE-CHECK.json';need(H(sy)=='5431c33da89f73b3a22c1d4d376cc03f209a99f77f0e7db3c69a37221b6c6030','exact source correction proof');syn=J(sy)
 need(F(anchors)==syn['newActualStoredFrozenReleaseCoordinateSHA256'] and F(land[LEADER_LEAF])==syn['newActualStoredFrozenLandingSHA256'],'actual source frozen new leaves exact')
else:
 from fast_exact_author import prepare_point_decks
 deck=prepare_point_decks(a,new,dates,states);land={}
 anchors=np.asarray([C.settled_release_anchor([v[i] for v in deck[LEADER_LEAF]],dates,row['drop']) for i,row in enumerate(new[LEADER_LEAF])])
 # Redbud old stored actual living deck and exact source graded release
 # algorithm; yaw only affects separate resting attitude, not grade.
 land[LEADER_LEAF]=np.asarray([C.settled_leaf_ground(slug,pos,row,0.)[0] for row,pos in zip(new[LEADER_LEAF],anchors)])
 for name,rr in new.items():
  if name==LEADER_LEAF:continue
  land[name]=np.asarray([(row['drift'][0],row['drift'][1],grade(float(x)+row['drift'][0],float(y)+row['drift'][1])+row['drift'][2]) for row,(x,y,_) in zip(rr,[C.organ_point(a,q,max(1.,min(q['drop'],282.))) for q in rr])])
newchecks={}
attrnames={'Start frame':'birth','Exit frame':'end','Release frame':'drop','Flight length':'fall','Specimen scale':'scale','Wind and phyllotaxis phase':'flutter'}
for name,rows in new.items():
 fields={k:F([r[v] for r in rows]) for k,v in attrnames.items()};span=[C.phenology_spans(name,r) for r in rows]
 fields.update({'Open span':F([x[0] for x in span]),'Senescence span':F([x[1] for x in span]),'Support axis ordinal':F([0]*len(rows))})
 newchecks[name]={'points':len(rows),'keys':{str(f):F(v) for f,v in zip(dates,deck[name])},'pointFloat32Fields':fields,'sourceAxesForNativeEuler':[row['axis'] for row in rows],'nodeOrientationLocalTrack':'Y' if name==LEADER_LEAF else 'Z','landingSHA256':F(land[name]),'birthRows':[{'birth':row['birth'],'end':row['end'],'drop':row['drop']} for row in rows]}
newchecks[LEADER_LEAF]['actualFrozenReleaseSHA256']=F(anchors)
newchecks[LEADER_LEAF]['actualFrozenReleaseAttribute']='Actual leader release attachment' if bee else 'Actual release attachment'
if bee:
 need(all([{'frame':int(f),'sha256':h} for f,h in newchecks[k]['keys'].items()]==syn['actualPredictedNewLeaderDeckSHA256'][k] for k in new),'exact corrected stored leader decks')
p0,p1,faces,colors=apex_mesh(bee);need(F(p0)==a0['apexYoungCoordinateSHA256'] and F(p1)==a0['apexEstablishedCoordinateSHA256'],'actual donor source geometry exact')
# Actual source cap ring ordinal, independently used later on evaluated
# native wood; exact stem is the first actual source axis.
nr=len(C.rings_for('stem',stem));ns=C.sides_for('stem',stem);cap=list(range((nr-1)*ns,nr*ns))
# "Matched" means same source time f17 as the actual old B2 movie image,
# not same old camera pixels. Existing C2/C3 optics are retained; the
# temporary macro is explicitly a separate narrower purpose.
oldimg=D.parent/'revision-b2/film-21s-b2/frames/native-0008.json'
im=J(oldimg);need(im['sourceFrame']==17 and im['actualNativeRender'] and H(oldimg.with_suffix('.png'))==im['sanitizedPNG_SHA256'],'exact actual B2 cut-post photo')
refs=[{'sourceFrame':17,'previousActualNativePNG_SHA256':im['sanitizedPNG_SHA256'],'previousActualNativeReceiptSHA256':H(oldimg),'observation':'Visible flat-cut post apex, sparse upper foliage and angular ground grass. Actual older native image, not current candidate.'}]
if bee:
 oldimg=D.parent/'revision-b2/film-21s-b2/frames/native-0025.json';im=J(oldimg);need(im['sourceFrame']==51 and im['actualNativeRender'] and H(oldimg.with_suffix('.png'))==im['sanitizedPNG_SHA256'],'actual prior Fagus f51')
 refs.append({'sourceFrame':51,'previousActualNativePNG_SHA256':im['sanitizedPNG_SHA256'],'previousActualNativeReceiptSHA256':H(oldimg),'observation':'Long gray bare cut leader and sparse leaves low down.'})
def unit(x):return np.asarray(x,float)/max(1e-12,float(np.linalg.norm(x)))
def view(eye,aim,pts,lens=60.):
 fw=unit(aim-eye);rt=unit(np.cross(fw,(0,0,1)));up=np.cross(rt,fw);q=pts-eye;dep=q@fw;need(dep.min()>0,'physical young macro projection')
 x=.5+(q@rt)*lens/(13.5*dep);y=.5+(q@up)*lens/(24.*dep);return [float(x.min()),float(x.max()),float(y.min()),float(y.max())]
f=18;tip=C.absolute_point(a,'stem',1.,f);t=C.tangents(stem['path'],C.reach(stem,f));aim=-np.asarray(t)*(.022 if bee else .012)
offset=unit(np.array((.48,-.86,.22)))*(.17 if bee else .11)
# Conservative stem context and donor envelope in cap-relative scene
# space; no actual pixels or occlusion asserted. Macro at full 360x640.
rad=max(abs(p0).max(),abs(p1).max()*.22);bounds=np.vstack((np.array([[x,y,z] for x in (-rad,rad) for y in (-rad,rad) for z in (-rad,rad)]),np.array([[-rad,-rad,aim[2]*2],[rad,rad,aim[2]*2]])))
bb=view(aim+offset,aim,bounds);need(min(bb[0],bb[2])>.03 and max(bb[1],bb[3])<.97,'physical source macro witness fit')
macro={'frame':18,'sourceCapCentreM':np.asarray(tip).tolist(),'sourcePreferredAimOffsetFromActualCapCentreM':aim.tolist(),'sourcePreferredEyeOffsetFromAimM':offset.tolist(),'physicalLensMM':60.,'physicalSensorHeightMM':24.,'apertureFstop':11.,'clipStartM':.002,'sourceEnvelopeNDCNotActualRenderedPixels':bb,'sourceStemRadiusM':float(C.radius_from(C.roots_at(a,18),a,'stem',C.reach(stem,18))),'capRingNativeVertexIndices':cap,'temporaryOnly':'After actual independent stock inspect, anchor to its evaluated native cap centre and use same physical offsets; never save or change original main portrait. Distinct macro, not B2 equivalent or full-frame replacement.'}
out={'schema':'Source-linked future exact author/stock proof pins for additive living leader; no native launch','edition':D.name,'species':slug,'sourceManifestName':s['sourceName'],'sourceManifestSHA256':s['sourceSHA'],'guardSHA256':manifest['nativeGuardSHA256'],'executionClosureSHA256':manifest['executionClosureSHA256'],'stockBlenderSHA256':STOCK,'nativeFileStem':s['nativeName'],'parentActualNativeSHA256':s['parentNativeSHA'],'parentActualAuthorSHA256':s['parentAuthorSHA'],'parentActualIndependentInspectSHA256':s['actualOldInspectSHA'],'apicalSourceProofSHA256':s['apicalSHA'],'actualExpectedModelCounts':{'axes':oldauth['model']['axisCount'],'woodVertices':oldauth['model']['woodVertices'],'woodPolygons':oldauth['model']['woodPolygons'],'sharedGrafts':oldauth['model']['cambialSharedVertexGraftCount'],'newLeaderStations':sum(map(len,new.values())),'oldStations':oldauth['model']['organStationCount'],'totalStations':oldauth['model']['organStationCount']+sum(map(len,new.values())),'rootAxisCount':oldauth['model']['rootAxisCount'],'graftedPrimaryRoots':oldauth['model']['graftedPrimaryRoots'],'majorBoughs':oldauth['model']['majorBoughs']},'actualExpectedWoodDates':dates,'expectedSavedWoodPoseFloat32SHA256':oldwood,'expectedSavedOlderOrganDecks':oldorg,'expectedSavedNewLeaderDecks':newchecks,'expectedNativeBarkFieldsSHA256':bark,'expectedEarlierActualCameraWitness':oldauth['cameraWitness'],'expectedEarlierActualMatureRootOptics':oldauth['model']['rootPlateCameraSourceWitness'],'expectedNewActiveApexDonor':{'verts':len(p0),'faces':len(faces),'basisFloat32SHA256':F(p0),'establishedShapeFloat32SHA256':F(p1)},'nativeCapRingVertexIndices':cap,'priorActualCutPostEvidence':refs,'proposedYoungPhysicalMacro':macro,'actualNativeInspectFrames':[1,17,18,38,51,132,282,291,651],'actualOpticalScopeAfterIndependentStock':[{'frame':17,'shot':'whole','meaning':'Same source frame as actual old B2 f17 cut-post image, retained current main camera (not claiming B2 camera-equivalent pixels). Full 360x640, original clock, no crop.'},{'frame':18,'shot':'young-apex','meaning':'Distinct physical temporary macro of native anchored cap and folded active shoot, not full portrait; actual current young apex and immediately adjacent stem, actual evaluated attachment and camera root retained.'},{'frame':51,'shot':'whole','meaning':'Especially Fagus optional separately authorized actual same time as B2 f51 long bare post. Existing current original main optics.'}], 'sourceOnly':True,'nativeExecuted':False,'nativeActualPixelsClaimed':False}
q=Q/'EXPECTED-STOCK-LEADER-READBACK.json'
with q.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print(D.name,'EXPECTED_ONLY',H(q),'wood',len(oldwood),'old groups',len(oldorg),'new station groups',len(new),'cap ring',cap[0],cap[-1],'macro',bb)
