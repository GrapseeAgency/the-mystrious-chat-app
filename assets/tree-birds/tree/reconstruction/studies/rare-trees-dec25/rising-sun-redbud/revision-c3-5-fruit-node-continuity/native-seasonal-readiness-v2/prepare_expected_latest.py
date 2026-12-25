#!/usr/bin/env python3
"""Rebind earlier exact stock expectation to the genuinely new source delta."""
import hashlib,json,pathlib,sys
import numpy as np
Q=pathlib.Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
D0=D.parent/('revision-c2-4-seasonal-handoff' if bee else 'revision-c3-4-spring-handoff');OLD=D0/'native-seasonal-readiness-v1/EXPECTED-STOCK-SEASONAL-READBACK.json'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
ph='324670852261fea7687ab870dfd5b1c3f9b4564cc53478bf8f2017b1572d83b4' if bee else '7757690e77d890649248cc94eb6e820e8d60a85f909ff60c21f95a6106df2107'
need(H(OLD)==ph,'exact prior independent source expectation')
e=J(OLD);m=D/('SOURCE-CHECKPOINT-C2-5.json' if bee else 'SOURCE-CHECKPOINT-C3-5.json')
v=J(m);need(all(H(D/k)==z['sha256'] for k,z in v['files'].items()),'exact new source members')
p=D/('proof/STAGED-BLADE-SHEDDING-SOURCE-CHECK.json' if bee else 'proof/FRUIT-NODE-CONTINUITY-SOURCE-CHECK.json');need(H(p)==v['sourceProofSHA256'],'exact evidence-led later source proof');s=J(p)
e.update(edition=D.name,sourceManifestName=m.name,sourceManifestSHA256=H(m),executionClosureSHA256=v['executionClosureSHA256'],guardSHA256=v['nativeGuardSHA256'],earlierSeasonalReadinessExpectationSHA256=ph,newEvidenceDrivenContinuitySourceProofSHA256=H(p),nativeFileStem=('Copper-Beech-Cambial-Rootplate-C2-5-Staged-Blade-Shedding' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-5-Fruit-Node-Continuity'))
need(H(D0/e['sourceManifestName'])==v['parentSourceManifestSHA256'] if (D0/e['sourceManifestName']).exists() else H(D0/('SOURCE-CHECKPOINT-C2-4.json' if bee else 'SOURCE-CHECKPOINT-C3-4.json'))==v['parentSourceManifestSHA256'],'exact earlier author source')
if bee:
 need(s['adultSprayStations']==26955 and s['originalMarcescentEnd721Sprays']==201,'actual known source old adult and retained counts')
 e.update(expectedActualRetainedSprayDonors=s['exactDonorSourceComparisons'],expectedActualRetainedSprayDates=s['dates'],retainedSprayWindHeightM=21.6)
 e['nativeSeasonInstanceInspectFrames']=sorted(set(e['nativeSeasonInstanceInspectFrames']+[560,615]))
 e['nativeOpticalScopesAfterActualStockReadback'].append({'frame':651,'shot':'whole','comparison':'Original source f651 marcescent 201 full retained spray rows; no prior complete video.'})
else:
 sys.path.insert(0,str(D/'src'));import cambial_wood as C
 from fruit_node_continuity import GROUP_ATTR,INDEX_ATTR
 sp,a=C.grow_tree(slug);g=C.org(slug,sp,a);r=g['flat pods'];need(len(r)==99,'exact fruit rows')
 n=s['actualSourceFruitStationMapping'];need(all(q[GROUP_ATTR]==x['newFruitCohort'] and q[INDEX_ATTR]==x['newFruitFlowerRow'] for q,x in zip(r,n)),'same exact new mapping')
 d=e['expectedSavedOlderOrganDecks']['flat pods'];need(d['points']==99 and len(set(d['keys'].values()))==1 and next(iter(d['keys'].values()))==s['priorFruitMatureStoredFloat32DeckSHA256'],'previous exact static fruit deck')
 d['keys']={k:s['newActualMatureStoredFloat32FruitDeckSHA256'] for k in d['keys']}
 zz={x['stationIndex']:x for x in e['expectedCurrentSeasonalChangedRows'] if x['group']=='flat pods'};need(len(zz)==99,'same local fruit row changes')
 for i,q in enumerate(r):
  t=zz[i];t['owner']=q['owner'];t['newBirth']=q['birth'];t['newFruitOpenSpan']=C.phenology_spans('flat pods',q)[0]
 flds=e['exactCurrentAllScalarOrganFields']['flat pods'];flds['Start frame']=F([q['birth'] for q in r]);flds['Open span']=F([C.phenology_spans('flat pods',q)[0] for q in r])
 z=np.asarray([(q['birth'],q['end'],q['scale'],*C.phenology_spans('flat pods',q)) for q in r]);b,ex,w,u,d0=z.T
 for t in e['newSeasonSourceProxyWeights']:
  f=t['frame'];x=w*C.smooth((f-b)/u)*C.smooth((ex-f)/d0);t['newFruitEffectiveScaleSquared']=float(np.sum(x*x)/np.sum(w*w))
 axis_ord={k:i for i,k in enumerate(a)}
 e['expectedActualFruitNodeContinuity']={'sourceProofSHA256':H(p),'newFruitDeckSHA256':s['newActualMatureStoredFloat32FruitDeckSHA256'],'nativeCohortOrdinalSHA256':s['actualNewFruitCohortOrdinalSHA256'],'nativeFascicleRowSHA256':s['actualNewFruitSourceFascicleRowSHA256'],'ownerOrdinalSHA256':F([axis_ord[q['owner']] for q in r]),'nativeAxesForEuler':[q['axis'] for q in r],'originalFullSizeDates':[x['oldFruitFullDate'] for x in n],'nodeWitnessRow':65,'witnessExpectedSourceGroup':2,'witnessExpectedSourceRow':2012,'witnessPriorMoveM':n[65]['relocationM'],'witnessLocalFlowerEnd':n[65]['actualFlowerEnd'],'witnessLocalFruitStart':n[65]['newFruitBirth'],'witnessOriginalFullSizeDate':n[65]['oldFruitFullDate']}
 e['nativeSeasonInstanceInspectFrames']=sorted(set(e['nativeSeasonInstanceInspectFrames']+[397]))
 e['nativeOpticalScopesAfterActualStockReadback'] += [{'frame':f,'shot':'fruit-node','comparison':'Fixed same actual verified old flower/fruit base row65, independent temporary detail camera, not saved portrait or whole-tree comparator.'} for f in (347,397,470)]
e['nativeInspectFrames']=sorted(set(e['nativeSeasonInstanceInspectFrames']+e['nativeTopologyInspectFrames']))
e['schema']='Exact additive current continuity stock expectations; source-only prior stock and new geometry evidence, not actual new native output.'
o=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json'
with o.open('x') as h:json.dump(e,h,indent=2,sort_keys=True);h.write('\n')
need(o.stat().st_size<1024*1024,'original expected text bound unchanged')
print(json.dumps({'edition':D.name,'expectationSHA256':H(o),'bytes':o.stat().st_size,'actualFutureStockDates':e['nativeInspectFrames'],'nativeStarted':False}))
