#!/usr/bin/env python3
"""Actual source roster, stored parent native clock hash and all half-frames.
No bpy, Blender launch, rendering, changed source camera or specimen dimensions.
"""
from pathlib import Path
import hashlib,json,sys,math,collections
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from persistent_spray_wood import ANNUAL_GROUPS,growth_fields,h32,ease
from spray_shedding import COUNTS,LOWERS,live_blades
from leaf_fold_clock import leaf_fold_keys

def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def put(p,o):
 with p.open('x') as h:json.dump(o,h,indent=2,sort_keys=True);h.write('\n')
oldE=P/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';E=J(oldE)
assert H(P/'SOURCE-CHECKPOINT-C2-8-1.json')=='643275ba35936d8e7a15cd81b6fb05d065ce8b7b3c0ef31b468dc00f3a15dfcf'
stock=P/'proof-native-true-host-wind-timing-readback-v2'/str(E['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='8b407e3bd1cca4df5366183a3e87093efdc8e7b903c3dd1bb4dad2a254070b05'
R=J(Q/'ACTUAL-PARENT-DONOR-MESH-CLOSED-SHELL-READBACK.json');native=R['actualOriginalSourceFourDonorProof'];assert all(v['correctedBothDiagonalClosedTubeContainsEveryOriginalPetioleCenter'] for v in native.values())
# All original producer/geometry, station/clock, fold and wind source files
# remain byte-for-byte identical. Only new donor splitting and GN instance
# source plus exact fresh edition pinning differ.
changed=('build_species.py','species_anatomy.py','bounded_native_entry.py','probe_species.py');parent_unchanged={}
for p in (P/'src').iterdir():
 if p.is_file() and p.name not in changed:
  assert H(p)==H(D/'src'/p.name),p.name;parent_unchanged[p.name]=H(p)
s,axes=C.grow_tree('copper-beech');r=C.org('copper-beech',s,axes);ord={k:i for i,k in enumerate(axes)}
assert dict((k,len(v)) for k,v in r.items())==E['expectedOrgansByGroup']
groups={};ids={};summary=collections.defaultdict(lambda:collections.Counter())
frames=np.arange(1,672.01,.5,dtype='<f4');note_frames=set((1,132,148,169,193,226,254,267,282,320,347,365,390,470,550,583,620,651,672))
for g in ANNUAL_GROUPS:
 stations=r[g];ids[g]={(q['owner'],float(q['seat'])) for q in stations};assert len(ids[g])==len(stations)
 b=np.array([q['birth'] for q in stations],dtype='<f4');e=np.array([q['end'] for q in stations],dtype='<f4');sc=np.array([q['scale'] for q in stations],dtype='<f4');spans=np.array([C.phenology_spans(g,q) for q in stations],dtype='<f4');op=spans[:,0];close=spans[:,1]
 originals={'Start frame':b,'Exit frame':e,'Specimen scale':sc,'Open span':op,'Senescence span':close,'Flight length':[q['fall'] for q in stations],'Release frame':[q['drop'] for q in stations],'Support axis ordinal':[ord[q['owner']] for q in stations],'Wind and phyllotaxis phase':[q['flutter'] for q in stations]}
 orig_hashes={k:h32(x) for k,x in originals.items()};assert orig_hashes==E['sourceScalarAttributeHashes'][g],(g,orig_hashes,E['sourceScalarAttributeHashes'][g])
 deck=growth_fields(stations,axes,C.reach,C.birth_switch,C.phenology_spans,g);tb,ts,first=deck.T
 assert len(deck)==len(stations) and np.all(tb>=first) and np.all(tb<=b) and np.all(tb+ts<=b+op+2e-4)
 # Verify true source reach at each actual first reached integer and its predecessor.
 for q,f in zip(stations,first):
  x=axes[q['owner']];assert C.reach(x,float(f))+1e-10>=q['seat']
  if int(f)>max(1,C.birth_switch(x)):assert C.reach(x,float(f)-1)+1e-10<q['seat']
 # The exact same original mutually-exclusive stage masks select each
 # actual leaf. Cohort shape is unchanged; only individual early blades
 # expand about own actual node, with their same full blade proof hashes.
 gidx=1 if g=='young spray' else int(g[-1]);lives=live_blades(gidx);assert tuple(map(len,lives))==COUNTS and all(set(y).issubset(x) for x,y in zip(lives,lives[1:]));rows=[];old_active_prev=None;twig_prev=np.zeros(len(stations),dtype='<f4');worst=0.;min_blade_node_support=1.
 masks=np.array([[j in x for j in range(10)] for x in lives],dtype='i4')
 for f in frames:
  onset=ease((f-b)/op);demise=ease((e-f)/close);area=demise*demise;wood=ease((f-tb)/ts)
  visible=(f>b-np.float32(.01))&(f<e);live=visible&(onset>0)
  assert np.all(wood>=twig_prev-1e-7);twig_prev=wood
  assert np.all((~live)|(wood>0))
  if live.any():
   deficit=float(np.max(onset[live]-wood[live]));worst=max(worst,deficit);assert deficit<2e-6,(g,float(f),deficit)
  # Each blade membership exact to six source masks, including Fagus
  # original appropriate limited marcescent foliage after other leaves shed.
  stages=np.sum(area[:,None]<=np.asarray(LOWERS[:-1],dtype='<f4')[None,:],axis=1)
  active_counts=np.asarray(COUNTS,dtype='i4')[stages]*live
  # Same six mutually exclusive old native cohort intervals; new native
  # combined full-size donor and early individual node leaves do not overlap.
  sel=np.stack([visible&((area>LOWERS[i]) if i<len(COUNTS)-1 else True)&((area<=LOWERS[i-1]) if i else True) for i in range(len(COUNTS))],axis=1)
  assert np.all(sel.sum(axis=1)==visible) and np.all((sel*np.asarray(COUNTS)).sum(axis=1)*live==active_counts)
  full=onset>=1.;during=~full;new_leaf_count=np.sum((sel.astype('i4')@masks)*(during&live)[:,None])+np.sum((sel*np.asarray(COUNTS)).sum(axis=1)*full*live)
  assert int(new_leaf_count)==int(active_counts.sum()),(g,float(f))
  assert np.all((~(full&live))|(wood>=1.-1e-6))
  # Original mature combined donor receives same source scale and Euler
  # rotation; actual positions identical. During growth, leaf local pivot
  # uses twig scale, so the selected blade never leaves that physical node.
  if float(f) in note_frames:
   d={'frame':int(f),'originalVisibleWholeTwigAndLeafInstances':int(np.count_nonzero(live)),'newPersistentVisibleWoodyTwigs':int(np.count_nonzero(wood>0)),'newFullSizeWoodyTwigs':int(np.count_nonzero(wood>=1.)),'originalAndNewVisibleLeafBladeCount':int(active_counts.sum()),'actualGrowingFixedNodeLeafCount':int(np.sum((sel.astype('i4')@masks)*(during&live)[:,None])),'newExpandedCombinedLeafOnlyDonorCount':int(np.count_nonzero(full&live))}
   rows.append(d)
   prefix='young' if g=='young spray' else 'adult'
   for k,v in d.items():
    if k!='frame':summary[(prefix,int(f))][k]+=v
 assert np.all(twig_prev==1.)
 ids_hash=hashlib.sha256(json.dumps(sorted(ids[g]),separators=(',',':')).encode()).hexdigest()
 groups[g]={'sourceRows':len(stations),'sourcePermanentOwnerAndSeatRosterSHA256':ids_hash,'originalStoredNativeScalarFieldHashesMatched':orig_hashes,'twigBirthFloat32SHA256':h32(tb),'twigSpanFloat32SHA256':h32(ts),'actualPhysicalFirstHostNodeFrameFloat32SHA256':h32(first),'twigBirthRange':[float(np.min(tb)),float(np.max(tb))],'twigFullRange':[float(np.min(tb+ts)),float(np.max(tb+ts))],'originalLeafBirthRange':[float(b.min()),float(b.max())],'originalLeafExitRange':[float(e.min()),float(e.max())],'fixedOriginalBladeGeometryAndFoldKeys':leaf_fold_keys(True,gidx,'nursery spray' if g=='young spray' else 'spray'),'originalAndNewLeafCohortMemberships':[list(x) for x in lives],'matchedOriginalBladeCountEveryHalfFrame':len(frames),'actualSupportGrowthNotReversedAllHalfFrames':True,'maximumLeafGrowthFractionBeyondActualTwigGrowth':worst,'allOriginalBladeNodesInsideNewTubeBothTriangulations':True,'allDates':rows}
 print(g,len(stations),'wood at f282/f651',[(q['frame'],q['newPersistentVisibleWoodyTwigs']) for q in rows if q['frame'] in (282,651)],flush=True)
alladult=set.union(*[ids[g] for g in ANNUAL_GROUPS if g.startswith('adult')]);assert len(alladult)==26955 and len(ids['young spray'])==9201 and not alladult&ids['young spray']
# Preserve actual prior younger leaf masks exact; distinct adult and juvenile
# structures use their own existing original physical owner/seat, not copies.
assert summary['young',282]['newPersistentVisibleWoodyTwigs']==9201 and summary['young',282]['originalAndNewVisibleLeafBladeCount']==0
assert summary['adult',651]['newPersistentVisibleWoodyTwigs']==26955 and summary['adult',651]['originalVisibleWholeTwigAndLeafInstances']==201
assert summary['adult',470]['newPersistentVisibleWoodyTwigs']==26955
Eout={'kind':'Source-locked actual parent native geometry and chronology expectations for additive persistent annual wood; no native launched','actualParentSourceManifestSHA256':H(P/'SOURCE-CHECKPOINT-C2-8-1.json'),'actualParentNativeStockReceiptSHA256':H(stock),'actualParentStoredNativeFieldExpectationSHA256':H(oldE),'actualParentRawMeshReadbackSHA256':H(Q/'ACTUAL-PARENT-DONOR-MESH-CLOSED-SHELL-READBACK.json'),'actualOriginalFourDonors':native,'groupActualFields':groups,'actualAllOriginalNonDonorSourceFilesByteExact':parent_unchanged,'actualDistinctExistingAnnualSupportStations':36156,'actualYoungAndAdultOverlapSameOwnerSeatCount':0,'halfFrameDatesVerified':len(frames),'framesTotals':{f'{g}:{f}':dict(v) for (g,f),v in sorted(summary.items())},'limits':'New source geometry and exact original scalar clock/donor mesh proof only; native author/stock and optical review still required. Original separate falling-leaf representatives remain untouched and are not yet per-blade transfer. Retained original juvenile and adult wood is biological structure, not new leaf copies. Mature combined leaf-only subset preserves original exact full-scale leaf geometry. No original mature OIDN held scope repeated.'}
put(D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json',Eout)
print('RESULT',H(D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json'),flush=True)
