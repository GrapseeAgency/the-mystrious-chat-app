#!/usr/bin/env python3
"""Build exact readable future stock proof bindings from sealed current and previous source.
No bpy import, native process, opaque files, or old-source writes.
"""
from pathlib import Path
import sys,hashlib,json,ast,copy
from collections import Counter,defaultdict
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def fresh(n,s):
 with (Q/n).open('x') as f:f.write(s)
def write(n,obj):fresh(n,json.dumps(obj,indent=2,sort_keys=True)+'\n')
def one(s,a,b):
 need(s.count(a)==1,'exact change site mismatch '+a[:120]);return s.replace(a,b)
m=D/('SOURCE-CHECKPOINT-C2-6.json' if bee else 'SOURCE-CHECKPOINT-C3-7.json');source=J(m)
expected_m='d5a6fbc08dc6efd8d727058c2db1d665b28456c4611ac0aebc420fe16fc32529' if bee else '6a83dc6e4745e79b0917475a640c80222c08df2450f669ca9a77e2b9b3a60994'
need(H(m)==expected_m and all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in source['files'].items()),'exact sealed current source')
P=D.parent/('revision-c2-5-1-open-lamina' if bee else 'revision-c3-5-1-open-lamina');R=P/'native-open-lamina-readiness-v3';ep=R/'EXPECTED-STOCK-SEASONAL-READBACK.json';old_expected='5dcd152dd4d30cc853112437845bdbbbca77a69d91cc59e0c2c600d88ad75dc8' if bee else '38ecebc33e889be005095eb5cbf7780d984b49050ffe13978b1002f5b63d2e66'
need(H(ep)==old_expected,'exact earlier native expectation')
e=J(ep);oldsource=P/e['sourceManifestName'];need(H(oldsource)==e['sourceManifestSHA256'],'exact earlier source')
oldpub=R/'NATIVE-OPEN-LAMINA-READINESS-PUBLICATION.json';old_files=J(oldpub)['files']
for n,v in old_files.items():need(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'],'exact proven earlier readiness source byte '+n)
juvenile=D if bee else D.parent/'revision-c3-6-juvenile-node-coverage'
jm=juvenile/('SOURCE-CHECKPOINT-C2-6.json' if bee else 'SOURCE-CHECKPOINT-C3-6.json')
need(H(jm)==(expected_m if bee else 'aab26b88d31aaaa4aeacdceb6f5ade8d6b2e641793ec7e33e571093b82928368'),'exact new juvenile source')
jp=juvenile/'proof/JUVENILE-NODE-COVERAGE-SOURCE-CHECK.json'
need(H(jp)==('71db944335363d93e55596d01e1a2ecbd49a153a56d53d130720e052b9f9e17c' if bee else 'adb33cdf4c53370c3a759bbd423c76a7b5358400e328157d779c90240c878b48'),'exact sealed direct juvenile source proof')
j=J(jp);st=j['newDirectLeafStats'];rows=j['newSourceNodeRows'];group='juvenile node leaf';N=635 if bee else 439
need(len(rows)==N and st['newIndividualRows']==N and j['oldSourceStationsPreserved']==e['actualExpectedModelCounts']['totalStations'] and j['allPreviousOldAndMatureSourceRowsUnchanged'],'exact old and added true individual leaf station counts')
# Source graph and wood layout reused; a single mature source pose validates
# old saved native geometry and exact local chosen root/fine bough contacts.
sys.path.insert(0,str(D/'src'));import cambial_wood as C
sp,a=C.grow_tree(slug);fces,meta,L=C.wood_geom(a);ordinals={k:i for i,k in enumerate(a)}
counts=e['actualExpectedModelCounts'];need(len(a)==counts['axes'] and len(meta)==counts['woodVertices'] and len(fces)==counts['woodPolygons'] and len(L.sockets)==counts['sharedGrafts'],'actual earlier wood topology source unchanged')
xyz=C.wood_at(a,L,282);need(F(xyz)==e['expectedSavedWoodPoseFloat32SHA256']['282'],'exact prior independently proven mature native stored wood pose SHA')
rmax=max((x for x in e['expectedEarlierActualMatureRootOptics']['rootMetrics'] if x['class']=='primary'),key=lambda x:x['visibleLengthOutsideCollarM']);root=rmax['axis']
fine=[k for k in L.sockets if not a[k]['root'] and a[k]['level']==3];need(fine,'actual real third-order grafts in source')
bough=min(fine,key=lambda k:a[k]['R']);targets=[(root,'primary-root'),(bough,'fine-welded-level3-bough')]
need(all(k in L.sockets for k,t in targets),'actual earlier source welded physical junctions')
def edge(a,b):return (min(a,b),max(a,b))
e2w={};W=[]
for k,t in targets:
 s=L.sockets[k];bound=s['boundary'];es=[edge(a,b) for a,b in zip(bound,bound[1:]+bound[:1])]
 q={'axis':k,'parent':s['host'],'kind':t,'sourceSeat':float(s['seat']),'sourceHostWoodRadiusM':float(a[s['host']]['R']),'sourceChildWoodRadiusM':float(a[k]['R']),'sourceEmergenceSwitch':s['switch'],'sourceActualBoundaryVertexCount':len(bound),'sourceMatureSharedBoundaryEdges':[],'sourceStoredFaceWitnesses':[],'sourceTwoNativeTransitionRingVertexCounts':[len(i) for i in s['transitionRings']]}
 if t=='primary-root':
  b,n,t0=L[k];ii=list(range(b+(len(t0)-1)*n,b+len(t0)*n));v=xyz[ii];top=max(float(x[2])-C.ground_grade(slug,float(x[0]),float(x[1])) for x in v)
  need(top<0.,'actual source root endpoint below grade');q.update(sourceTerminalRingVertexIndices=ii,sourceOldExactRootTerminalTopRelativeToGradeM=float(top),sourceOldVisibleLengthOutsideCollarM=rmax['visibleLengthOutsideCollarM'])
 for ed in es:e2w[ed]=len(W)
 W.append(q)
found=defaultdict(list);mature=defaultdict(list);allfaces=[{} for q in W]
for i,face in enumerate(fces):
 vs=list(face[:-1]);hit=set()
 for p1,p2 in zip(vs,vs[1:]+vs[:1]):
  ed=edge(p1,p2)
  if ed not in e2w:continue
  wi=e2w[ed];hit.add(wi);found[ed].append(i)
  if L.face_start[i]<=282<L.face_end[i]:mature[ed].append(sorted(vs))
 for wi in hit:allfaces[wi][i]={'faceIndex':i,'vertexSet':sorted(vs),'activeStart':L.face_start[i],'activeEnd':L.face_end[i]}
for ed,wi in sorted(e2w.items()):
 need(len(mature[ed])==2 and len(found[ed])>=2,'actual exact source shared edge closes at mature selected graft')
 W[wi]['sourceMatureSharedBoundaryEdges'].append({'edge':list(ed),'matureFaceVertexSets':mature[ed]})
for q,faces in zip(W,allfaces):
 q['sourceStoredFaceWitnesses']=list(faces.values())
 need(len(q['sourceMatureSharedBoundaryEdges'])==q['sourceActualBoundaryVertexCount'],'all selected source shared boundary edges verified')
# Explicit old limitation: distal stems with a seated overlap are not all
# welded. These source counts are not a claim of actual visual smoothness.
nonweld=Counter(a[k]['level'] for k in a if k!='stem' and not a[k]['root'] and k not in L.sockets)
del xyz,fces,meta,L
fields={'Start frame':[q['birth'] for q in rows],'Exit frame':[q['end'] for q in rows],'Release frame':[q['drop'] for q in rows],'Flight length':[q['fall'] for q in rows],'Specimen scale':[q['scale'] for q in rows],'Wind and phyllotaxis phase':[q['flutter'] for q in rows],'Support axis ordinal':[ordinals[q['owner']] for q in rows]}
span=[C.phenology_spans(group,q) for q in rows];fields['Open span']=[x[0] for x in span];fields['Senescence span']=[x[1] for x in span]
dates=[132,161,190,225,267,282,470]
nom={}
for f in dates:
 attached=sum(q['birth']<f<q['drop'] for q in rows);air=sum(q['drop']<=f<min(q['end'],q['drop']+q['fall']) for q in rows);land=sum(q['drop']+q['fall']<=f<q['end'] for q in rows)
 nom[str(f)]={'attachedNominal':attached,'airborneNominal':air,'landedNominal':land}
 need(f<248 or attached+air+land==0,'new true juvenile rows never change mature occupancy')
S={'kind':'Source expectation for additional exact new direct juvenile native instances and selected actual old cambial contact surfaces; no native execution','species':slug,'sourceManifestSHA256':H(m),'sourceDirectJuvenileProofSHA256':H(jp),'previousActualIndependentStockSHA256':'ced6dcd6f53f68165a09772879a8b8f7d0b3384aa3f13e3daf898b9e8f420b9e' if bee else '21bdd8bced66c77b2359187ed6722c9e7ee9640bb4a6395e316c3612f151789d','sourceTreeHeightM':sp['H'],'sourceMatureWoodFloat32SHA256':e['expectedSavedWoodPoseFloat32SHA256']['282'],'actualCambialContactSourceWitnesses':W,'oldSourceNonWeldedAerialAxisCountsByLevel':dict(nonweld),'nativeJuvenileInspectFrames':dates,'newJuvenileGroup':{'pointCount':N,'poseDates':e['actualExpectedWoodDates'],'pointDeckSHA256':st['newExactStoredNativePointDeckHashes'],'frozenReleaseAnchorSHA256':st['actualFrozenSourceReleaseAnchorFloat32SHA256'],'actualReleaseAttribute':'Actual leader release attachment' if bee else 'Actual release attachment','exactScalarSHA256':{k:F(v) for k,v in fields.items()},'sourceOrientationAxes':[q['axis'] for q in rows],'sourceDrift':[q['drift'] for q in rows],'sourceLifeStageGroups':nom,'sameOriginalNurseryDonorAndNoSizeChange':True},'limits':['Exact known earlier source mature wood hash rederived; selected root and small third-order real shared junctions are checked locally against actual saved and evaluated native face connectivity and face normals. Distal seated small tubes are not all welded; this source evidence is not a guarantee of optical smoothness or self-intersection freedom.','Additional fine juvenile tissue has exact original old real donor and physical source owner. Source-only plan, no actual current native outputs.','Actual separately measured instance scales and positions, frozen-release grade and older fold/mature continuity are independent of source labels. New source color curves are artist calibrated, not actual new rendered pixels.']}
if bee:
 yp=D/'proof/YOUNG-SPRAY-SUBSET-SOURCE-CHECK.json';need(H(yp)=='6ba27eaeed0a6c81bdbbac76d7d48b5c4f08018649236dd4d30f76ab0d05b18b','exact actual source juvenile donor-subset proof')
 y=J(yp);q=y['actualSourceF267SelectiveJuvenileWitness'];S['actualYoungSpraySubsets']={'sourceProofSHA256':H(yp),'variants':y['actualNestedLeafSourceVariants'],'oldOriginalPoseDates':sorted(map(int,e['expectedSavedOlderOrganDecks']['young spray']['keys'])),'sourceF267ExpectedVariantPointCounts':q['actualSelectedStageCounts'],'sourceF267ExpectedRealBlades':q['newRealSurvivingBlades']}
else:
 from cultivar_leaf_pigment import keys,gate,fleck,DARKEST
 def oldkeys(g):
  o=g*7
  return [(1,'9c8037'),(393+o,'d48547'),(434+o,('b8a14e','d2aa49','db9b4a','e79650')[g]),(475+o,('77924c','a4a347','b5aa43','d89748')[g]),(525+o,('5f8240','789341','8b9a43','afaa4e')[g]),(566+o,'b49b4a'),(604+o,'bf8949'),(672,'856336')]
 S['actualCultivarPigmentKeys']=[{'oldOriginalKeys':oldkeys(g),'newMatureKeys':keys(g),'gateKeys':gate(g),'fleckKeys':fleck(g),'exactSpotColor':DARKEST[g]} for g in range(4)]
write('JUVENILE-CAMBIUM-SUPPLEMENT.json',S)
supp=Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json';check=Q/'juvenile_native_checks.py';ast.parse(check.read_text())
stem='Copper-Beech-Cambial-Rootplate-C2-6-Juvenile-Node-Coverage' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-7-Cultivar-Lamina-Pigment'
e.update(edition=D.name,sourceManifestName=m.name,sourceManifestSHA256=H(m),executionClosureSHA256=source['executionClosureSHA256'],guardSHA256=source['nativeGuardSHA256'],nativeFileStem=stem,previousExactOpenLaminaExpectationSHA256=old_expected,nativeActualPixelsClaimed=False,nativeStarted=False,nativeExecuted=False,actualNativePixelsClaimed=False,sourceOnly=True,juvenileCambiumSupplementSHA256=H(supp),juvenileNativeChecksSHA256=H(check))
counts['totalStations']+=N;counts['newJuvenileFixedNodes']=N
e['expectedSavedOlderOrganDecks'][group]={'points':N,'keys':S['newJuvenileGroup']['pointDeckSHA256']}
e['expectedActualNativeLeafRelativeFoldByGroup'][group]=copy.deepcopy(e['expectedActualNativeLeafRelativeFoldByGroup']['nursery leaf'])
e.setdefault('exactCurrentAllScalarOrganFields',{})[group]=S['newJuvenileGroup']['exactScalarSHA256']
# Current actual Copper adult whole OIDN failed. Never permit another
# mature full tree via this source wrapper: adult geometry is unchanged.
scopes=[{'frame':f,'shot':'whole','comparison':'Same original lifecycle camera, new real early individually attached leaves; current other old wood/shape unchanged.'} for f in (132,161,190,225)]
if bee:scopes.append({'frame':267,'shot':'whole','comparison':'Actual old young spray now loses individual true-size blades; source prior mature full OIDN failure not retried.'})
else:scopes += [{'frame':282,'shot':'late-root','comparison':'Same existing independently checked root plate camera and prior source cambial anatomy; no cosmetic or new woody shape.'},{'frame':470,'shot':'whole','comparison':'Matched actual previous native f470 portrait; same mature wood, camera and actual 8356 adult leaf seats; only adult cultivar pigment changed.'}]
e['nativeOpticalScopesAfterActualStockReadback']=scopes;e['newJuvenileActualInspectFrames']=dates
write('EXPECTED-STOCK-SEASONAL-READBACK.json',e);ei=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json';expect=H(ei);need(ei.stat().st_size<1024**2,'original readable JSON cap retained')
# Reuse proven exact prior wrappers, surgical changes only: new pin, new
# group and supplemental independent stock actual contacts/relative colors.
def pin(s):
 return one(s,repr({P.name:old_expected}),repr({D.name:expect}))
def newpin(s):
 return one(s,"x=strict_json(e);m=ROOT/x['sourceManifestName'];","x=strict_json(e);need(h(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json')==x['juvenileCambiumSupplementSHA256'] and h(Q/'juvenile_native_checks.py')==x['juvenileNativeChecksSHA256'],'exact new native local proof source');m=ROOT/x['sourceManifestName'];")
s=(R/'prepare_local_seasonal.py').read_text();s=pin(s);s=newpin(s)
s=one(s,"need(model['groups']==groups,'exact old+new leader station groups')","need(model['groups']==groups,'exact old+new leader and direct juvenile station groups')\n sq=strict_json(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json');q=sq['newJuvenileGroup'];u=model['newJuvenileFixedNodeLeaves'];need(u['count']==q['pointCount'] and u['sameOldWoodAndMatureTissue'] and u['actualFreshPhysicalSourceNodes'] and u['lastExit']<248.,'actual new author exact physical juvenile source roster')\n if bee:need(model['newJuvenileFrozenReleaseRows']==q['pointCount'],'actual every new direct juvenile release frozen')")
if bee:
 s=one(s,"need(set(a0)=={'adult spray '+str(x['cohort']) for x in e['expectedActualRetainedSprayDonors']},'actual four native selective donor groups')","need(set(a0)=={'adult spray '+str(x['cohort']) for x in e['expectedActualRetainedSprayDonors']}|{'young spray'},'actual exact four adult plus existing juvenile selective native donor groups');need([(z['count'],z['faces']) for z in a0['young spray']]==[(z['retainedBlades'],z['sourceFaces']) for z in sq['actualYoungSpraySubsets']['variants']],'actual six new retained juvenile original donor source variants')")
fresh('prepare_local_seasonal.py',s)
s=(R/'probe_seasonal_stock.py').read_text();s=pin(s)
s=one(s,"import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib","import argparse,hashlib,json,math,os,resource,struct,sys,time,zlib,importlib.util")
s=one(s,"def verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs):","def verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs,S,checks):")
s=one(s,"'actualNewLeaderInstances':result}","'actualNewLeaderInstances':result,'actualLocalNativeContactWitnesses':checks.evaluated_surface_witness(m,S) if f==282 else None}")
s=one(s,"e=json.loads(ep.read_text());n=e['nativeFileStem'];","e=json.loads(ep.read_text());sp=Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json';hp=Q/'juvenile_native_checks.py';need(sha(sp)==e['juvenileCambiumSupplementSHA256'] and sha(hp)==e['juvenileNativeChecksSHA256'],'exact separate juvenile and contact proof source');S=json.loads(sp.read_text());spec=importlib.util.spec_from_file_location('actual_new_native_checks',hp);checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks);n=e['nativeFileStem'];")
s=one(s,"r['actualNativeApexDonor']=donor","r['actualNativeApexDonor']=donor\n  jstored,jstate=checks.juvenile_stored(scene,S,aj);r['actualNewJuvenileStoredProof']=jstored;r['actualStoredLocalCambialWitnesses']=checks.stored_surface_witness(m,S);r['actualNewJuvenileInstanceFrames']=[]\n  if 'actualYoungSpraySubsets' in S:r['actualJuvenileRetainedDonors']=checks.young_retained_donors(S,aj,globals())")
s=one(s,"verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)","verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs,S,checks));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)\n   if f in S['nativeJuvenileInspectFrames']:r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))")
s=one(s,"season_evaluation(scene,f,e,seasonattrs,seasonproof['actualFlowerFoldNativeDonors']));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)","season_evaluation(scene,f,e,seasonattrs,seasonproof['actualFlowerFoldNativeDonors']));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)\n   if f in S['nativeJuvenileInspectFrames']:r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))\n   if f==470 and 'actualCultivarPigmentKeys' in S:r['actualCultivarMatureNativeMaterial']=checks.cultivar_material(scene,S,aj)")
s=one(s,"  r['actualRendered']=False\n  r['allOriginalAndNewNativeStoredPoseFieldsExact']=True","  for f in S['nativeJuvenileInspectFrames']:\n   if any(x['frame']==f for x in r['actualNewJuvenileInstanceFrames']):continue\n   scene.frame_set(f);bpy.context.view_layer.update();r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))\n   if f==267 and 'actualYoungSpraySubsets' in S:r['actualSelectiveJuvenileNativeInstanceProof']=checks.young_retained_evaluation(scene,f,S,globals())\n  r['actualNewJuvenileInstanceFrames'].sort(key=lambda x:x['frame']);need([x['frame'] for x in r['actualNewJuvenileInstanceFrames']]==S['nativeJuvenileInspectFrames'],'actual exact selected juvenile native lifecycle dates')\n  r['actualRendered']=False\n  r['allOriginalAndNewNativeStoredPoseFieldsExact']=True")
s=one(s,"need(len(matches)==1 and _cycles.with_openimagedenoise","if not matches:matches=[x for x in ij['actualNewJuvenileInstanceFrames'] if x['frame']==a.frame]\n  need(len(matches)==1 and _cycles.with_openimagedenoise")
fresh('probe_seasonal_stock.py',s)
s=(R/'run_seasonal_stock.py').read_text()
s=one(s,repr({P.name:old_expected}),repr({D.name:expect}))
s=one(s,"e=json.loads(EXP.read_text());b=json.loads(BIND.read_text());","e=json.loads(EXP.read_text());need(sha(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json')==e['juvenileCambiumSupplementSHA256'] and sha(Q/'juvenile_native_checks.py')==e['juvenileNativeChecksSHA256'],'exact source-only additional stock checks');b=json.loads(BIND.read_text());")
s=one(s,"+[q['frame'] for q in v['actualSeasonalNativeInstanceFrames']]","+[q['frame'] for q in v['actualSeasonalNativeInstanceFrames']]+[q['frame'] for q in v['actualNewJuvenileInstanceFrames']]")
s=one(s,"  if rc==0 and not img:\n   need({q['frame']","  if rc==0 and not img:\n   sq=json.loads((Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json').read_text());need(z['actualNewJuvenileStoredProof']['actualNewIndividualLeafRows']==sq['newJuvenileGroup']['pointCount'] and z['actualNewJuvenileStoredProof']['actualNativeNewSharedOriginalNurseryMesh'] and [q['frame'] for q in z['actualNewJuvenileInstanceFrames']]==sq['nativeJuvenileInspectFrames'] and len(z['actualStoredLocalCambialWitnesses'])==2 and len(next(q['actualLocalNativeContactWitnesses'] for q in z['actualEvaluatedNativeFrames'] if q['frame']==282))==2,'actual new localized juvenile and old connected root/fine branch evidence')\n   if e['species']=='copper-beech':need(len(z['actualJuvenileRetainedDonors'])==6 and z['actualSelectiveJuvenileNativeInstanceProof']['actualRealSurvivingNativeBlades']==sq['actualYoungSpraySubsets']['sourceF267ExpectedRealBlades'],'actual juvenile selectively retained original leaf geometry')\n   else:need(len(z['actualCultivarMatureNativeMaterial'])==4 and all(q['actualAllNativeSourceKeyValuesAndWiringExact'] for q in z['actualCultivarMatureNativeMaterial']),'actual mature cultivar pigment material curves and graph')\n   need({q['frame']")
fresh('run_seasonal_stock.py',s)
for fn in ('prepare_local_seasonal.py','probe_seasonal_stock.py','run_seasonal_stock.py','juvenile_native_checks.py','prepare_juvenile_stock_readiness.py'):ast.parse((Q/fn).read_text(),filename=fn)
print(json.dumps({'species':slug,'sourceSHA256':H(m),'expectedSHA256':expect,'supplementSHA256':H(supp),'localHelperSHA256':H(Q/'prepare_local_seasonal.py'),'wrapperSHA256':H(Q/'run_seasonal_stock.py'),'probeSHA256':H(Q/'probe_seasonal_stock.py'),'checksSHA256':H(check),'oldExactFullMatureWoodSourceRecomputed':True,'sourceRootContact':W[0]['axis'],'sourceFineWeldedBough':W[1]['axis'],'sourceFineWoodRadiusM':W[1]['sourceChildWoodRadiusM'],'newIndividualLeaves':N,'nativeStarted':False},sort_keys=True))
