#!/usr/bin/env python3
"""Independent pure-source actual old/new flowering-node fruit continuity."""
from pathlib import Path
import hashlib,json,sys,ast,copy,importlib.util
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c3-4-spring-handoff'
def need(b,m):
 if not b:raise ValueError(m)
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
m=P/'SOURCE-CHECKPOINT-C3-4.json';need(H(m)=='ec15afee7036672cdb89f5fde03e4a160bb2986f31c2a2675a4a15dc6acb3dd8','exact old source')
need(all(H(P/n)==v['sha256'] and (P/n).stat().st_size==v['bytes'] for n,v in J(m)['files'].items()),'parent immutable')
for q in (P/'src').glob('*.py'):
 if q.name not in ('bounded_native_entry.py','build_species.py','probe_species.py','cambial_wood.py'):
  need(H(q)==H(D/'src'/q.name),'unrelated prior exact source changed: '+q.name)
p=(P/'src/cambial_wood.py').read_text().replace('from season_handoff import apply_season_handoff,OPEN_ATTR','from season_handoff import apply_season_handoff,OPEN_ATTR\nfrom fruit_node_continuity import connect_pods').replace(' apply_season_handoff(slug,a,groups,phenology_spans)\n return groups',' apply_season_handoff(slug,a,groups,phenology_spans)\n connect_pods(slug,a,groups,phenology_spans,roots_at,organ_point_cached)\n return groups')
need(p==(D/'src/cambial_wood.py').read_text(),'only actual fruit source call added')
pins=J(D/'EXECUTION-PINS.json');need(all(H(D/n)==v for n,v in pins.items()),'exact new source execution closure')
for p in (D/'src').glob('*.py'):ast.parse(p.read_text(),filename=p.name)
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from fast_exact_author import AttachmentBatch
from fruit_node_continuity import connect_pods,GROUP_ATTR,INDEX_ATTR
from season_handoff import OPEN_ATTR
s=importlib.util.spec_from_file_location('exact_old_c34',P/'src/cambial_wood.py');O=importlib.util.module_from_spec(s);s.loader.exec_module(O)
slug=D.parent.name;sp,a=C.grow_tree(slug);old=O.org(slug,sp,a);g=copy.deepcopy(old);changes=connect_pods(slug,a,g,C.phenology_spans,C.roots_at,C.organ_point_cached)
need(sum(map(len,old.values()))==23290 and len(g['flat pods'])==99 and len(changes)==99,'same prior physical roster')
for k in old:
 if k!='flat pods':need(old[k]==g[k],'nonfruit row changed '+k)
flowers={k:v for k,v in old.items() if k.startswith('flower cluster ')};allf=[q for rr in flowers.values() for q in rr]
need(len(allf)==7365,'original flower roster exact')
oldp,newp=old['flat pods'],g['flat pods']
by=defaultdict(list)
for q in allf:by[q['owner']].append(q)
same_old=sum(bool(by[q['owner']]) for q in oldp)
exact_old=sum(any(q['seat']==f['seat'] and q['normal']==f['normal'] for f in by[q['owner']]) for q in oldp)
need(same_old==61 and exact_old==0,'known actual original source mismatch')
targets=[];pairs=set();nrows=[]
for i,(x,y,note) in enumerate(zip(oldp,newp,changes)):
 q=flowers['flower cluster '+str(y[GROUP_ATTR])][y[INDEX_ATTR]]
 uid=(y[GROUP_ATTR],y[INDEX_ATTR]);need(uid not in pairs,'actual unique existing flower source seat');pairs.add(uid);targets.append(q)
 need(all(y[k]==q[k] for k in ('owner','seat','normal')),'actual same flower bark base')
 diff={k for k in set(x)|set(y) if x.get(k)!=y.get(k)}
 need(diff<=set(('owner','seat','axis','normal','birth',OPEN_ATTR,GROUP_ATTR,INDEX_ATTR)),'unrelated earlier fruit scale/clock/RNG mutation')
 prior_full=x['birth']+O.phenology_spans('flat pods',x)[0];new_full=y['birth']+C.phenology_spans('flat pods',y)[0]
 need(abs(prior_full-new_full)<1e-12,'same fully expanded fruit date')
 need(C.phenology_spans('flat pods',y)[1]==O.phenology_spans('flat pods',x)[1],'same late fruit senescence window')
 need(abs(np.linalg.norm(y['axis'])-1)<1e-12 and y['axis'][2]<-.98,'true hanging downward legumes')
 need(-1.251<=y['birth']-q['end']<=.251 and note['sourceBaseGapM']<1e-12,'local final-fade tiny ovary onset')
 nrows.append({**note,'oldFruitFullDate':prior_full,'newFruitFullDate':new_full,'preservedFruitScale':x['scale'],'preservedOriginalEnd':x['end'],'newFruitCohort':uid[0],'newFruitFlowerRow':uid[1]})
# In the actual source fast author, every mature flower and fruit group uses
# the static mature point deck (births after the final 282 age key). Directly
# compare exact native-storage float32 inputs for all 99 new fruit bases.
dates=C.wood_frames(a);need(dates[-1]==282 and all(q['birth']>282 for q in targets+newp),'same exact static mature attachment rule')
st=C.roots_at(a,dates[-1]);target=AttachmentBatch(a,targets).coords(st);new=AttachmentBatch(a,newp).coords(st);prior=AttachmentBatch(a,oldp).coords(st)
need(np.array_equal(np.asarray(target,dtype='<f4'),np.asarray(new,dtype='<f4')),'actual native-storage point inputs exact same flowers')
dist=np.linalg.norm(target-new,axis=1);need(float(dist.max())<1e-12,'actual geometric node equality')
oldnearest=np.asarray([n['previousNearestM'] for n in changes]);move=np.asarray([n['relocationM'] for n in changes])
need(.017<float(np.median(oldnearest))<.021 and float(oldnearest.max())>.17,'independent actual original node distance')
doc={'kind':'source-only exact native attachment input and phenology proof; no independently reopened Blender/native optics','oldSourceManifestSHA256':H(m),'newExecutionClosureSHA256':H(D/'EXECUTION-PINS.json'),'samePriorAllNonFruitStations':sum(map(len,g.values()))-99,'samePriorFlowers':len(allf),'preservedPriorFruitStations':99,'priorPodsOnAnyFloweringOwner':same_old,'priorPodsAtExactFlowerBase':exact_old,'priorPodsNearestAnyOriginalFlowerM':{'min':float(oldnearest.min()),'median':float(np.median(oldnearest)),'max':float(oldnearest.max())},'newPodsAtExactlyMatchedUniqueOriginalFlowerBase':len(pairs),'newNodeRelocationM':{'min':float(move.min()),'median':float(np.median(move)),'max':float(move.max())},'newActualSourceFloat64FruitToMatchedFlowerBaseMaxErrorM':float(dist.max()),'newActualMatureStoredFloat32FruitDeckSHA256':F(new),'selectedActualPriorFlowerMatureStoredFloat32DeckSHA256':F(target),'priorFruitMatureStoredFloat32DeckSHA256':F(prior),'actualNewFruitCohortOrdinalSHA256':F([q[GROUP_ATTR] for q in newp]),'actualNewFruitSourceFascicleRowSHA256':F([q[INDEX_ATTR] for q in newp]),'allMatureStaticUnderActualNativeDeckLogic':True,'woodAndUnrelatedDonorSourcesExact':True,'sameOriginalFruitMaturityAndExitAndScale':True,'actualSourceFruitStationMapping':nrows,'limits':['Existing paired fruit donor shares actual old fascicle base, not individually traced pollinated ovary/pedicel history.','Source matching preserves prior pod distribution as far as possible by nearest unique actual flowering fascicle; prior owner changed where physically necessary.','Only fruit source locations/attitude/early onset and corresponding native point fields are changed.','No actual independent native reopen or rendered close quality yet.']}
out=D/'proof/FRUIT-NODE-CONTINUITY-SOURCE-CHECK.json'
with out.open('x') as h:json.dump(doc,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps({k:v for k,v in doc.items() if k!='actualSourceFruitStationMapping'}))
print('sourceProofSHA256',H(out))
