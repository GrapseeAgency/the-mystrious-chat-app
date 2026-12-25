#!/usr/bin/env python3
"""One exact low-priority source comparison of old and new local phenology."""
from pathlib import Path
import hashlib,json,sys,ast,copy,math
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parents[1];slug=D.parent.name;bee=slug=='copper-beech'
spec={
'rising-sun-redbud':('revision-c3-4-spring-handoff','revision-c3-3-grounded-fall-bark','SOURCE-CHECKPOINT-C3-3.json','a181382bd1e46c998315537b48d392ae75cea1a40fca487eb7b5522c1f33c8cc'),
'copper-beech':('revision-c2-4-seasonal-handoff','revision-c2-3-1-synced-leader','SOURCE-CHECKPOINT-C2-3-1.json','a15184fe8cefb52402b65e2fb22c49552bda8efb418922e0fc75b949205098de')}
def need(b,m):
 if not b:raise RuntimeError(m)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
ed,old,mf,ph=spec[slug];P=D.parent/old;m=P/mf;need(D.name==ed and H(m)==ph,'exact parent source')
need(all(H(P/n)==v['sha256'] for n,v in J(m)['files'].items()),'earlier exact source immutable')
for name in ('plant_model.py','bark_age_fields.py','fast_exact_author.py','apical_growth.py','botanical_primitives.py','offline_blender_child.py'):
 need(H(D/'src'/name)==H(P/'src'/name),'unchanged earlier anatomy/attachment code')
if bee:need(H(D/'src/leader_sync.py')==H(P/'src/leader_sync.py'),'same actual prior new leaf synchronization/release')
else:need(H(D/'src/late_leaf_fall.py')==H(P/'src/late_leaf_fall.py') and H(D/'src/bark_axis_texture.py')==H(P/'src/bark_axis_texture.py'),'same exact evidence-led root corrections')
s=(P/'src/cambial_wood.py').read_text();s=s.replace('from apical_growth import new_leader_tissues','from apical_growth import new_leader_tissues\nfrom season_handoff import apply_season_handoff,OPEN_ATTR')
s=s.replace(' groups.update(new_leader_tissues(slug,a,groups,wood_frames(a),reach,tangents,sample))\n return groups',' groups.update(new_leader_tissues(slug,a,groups,wood_frames(a),reach,tangents,sample))\n apply_season_handoff(slug,a,groups,phenology_spans)\n return groups')
s=s.replace(" ph=(row['flutter']%(2*PI))/(2*PI)"," ph=(row['flutter']%(2*PI))/(2*PI)\n if OPEN_ATTR in row:return (float(row[OPEN_ATTR]),15.+9.*ph)")
need(s==(D/'src/cambial_wood.py').read_text(),'only actual seasonal roster/fruit growth source wrapper change')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from season_handoff import apply_season_handoff,OPEN_ATTR,folded_corolla_local
import importlib.util
s=importlib.util.spec_from_file_location('prior_exact_source',P/'src/cambial_wood.py');O=importlib.util.module_from_spec(s);s.loader.exec_module(O)
sp,a=C.grow_tree(slug);oldg=O.org(slug,sp,a);g=copy.deepcopy(oldg);apply_season_handoff(slug,a,g,C.phenology_spans)
changes=[]
for name,rr in oldg.items():
 need(len(g[name])==len(rr),'same original actual station count')
 for i,(oldr,newr) in enumerate(zip(rr,g[name])):
  diff={k for k in set(oldr)|set(newr) if oldr.get(k)!=newr.get(k)}
  if diff:
   eligible=(name in ('male catkins','paired female florets','four-valved nut cupule') if bee else name.startswith('adult leaf ') or name=='flat pods')
   need(eligible and diff<=({'birth','end',OPEN_ATTR} if bee and name in ('male catkins','paired female florets') else {'birth',OPEN_ATTR}),'unexpected original owner/geometry/timing mutation '+name)
   need(all(oldr[k]==newr[k] for k in ('owner','seat','axis','normal','scale','drop','fall','drift','flutter')),'original physical dimensions and seats unchanged')
   changes.append({'group':name,'stationIndex':i,'owner':oldr['owner'],'originalBirth':oldr['birth'],'newBirth':newr['birth'],'originalEnd':oldr['end'],'newEnd':newr['end'],'newFruitOpenSpan':newr.get(OPEN_ATTR)})
  else:need(C.phenology_spans(name,newr)==O.phenology_spans(name,oldr),'unaffected earlier organ span changed')
need(sum(map(len,g.values()))==(54505 if bee else 23290),'all previous old/leader row roster preserved')
def categories(g):
 flowers=[(k,x) for k,rr in g.items() if k.startswith('flower cluster') or k in ('male catkins','paired female florets') for x in rr]
 leaves=[(k,x) for k,rr in g.items() if k.startswith('adult spray' if bee else 'adult leaf') for x in rr]
 fruit=[(k,x) for k,rr in g.items() if k==('four-valved nut cupule' if bee else 'flat pods') for x in rr]
 return flowers,leaves,fruit
def array(rows,fn):
 return np.asarray([(x['birth'],x['end'],x['scale'],*fn(k,x)) for k,x in rows],float)
def W(z,f):
 b,e,s,u,d=z.T;v=s*C.smooth((f-b)/u)*C.smooth((e-f)/d);return float(np.sum(v*v)/np.sum(s*s))
z0=[array(rr,O.phenology_spans) for rr in categories(oldg)];z1=[array(rr,C.phenology_spans) for rr in categories(g)]
frames=(340,347,355,365,375,380,385,390,395,400,405,410,415,420,430,440,450,470,490,510,530,550,560,583,651)
weights=[]
for f in frames:
 weights.append({'frame':f,'priorFlowerEffectiveScaleSquared':W(z0[0],f),'newFlowerEffectiveScaleSquared':W(z1[0],f),'priorLeafEffectiveScaleSquared':W(z0[1],f),'newLeafEffectiveScaleSquared':W(z1[1],f),'priorFruitEffectiveScaleSquared':W(z0[2],f),'newFruitEffectiveScaleSquared':W(z1[2],f)})
need(np.array_equal(z0[1][:,2],z1[1][:,2]),'original whole leaf sizes unchanged')
def paired_leaf_order(gs,fn):
 leaves=defaultdict(list)
 for k,rr in gs.items():
  if k.startswith('adult spray '):
   for r in rr:leaves[r['owner']].append((k,r))
 r=[]
 for k in ('male catkins','paired female florets'):
  for x in gs[k]:
   y=min(leaves[x['owner']],key=lambda v:abs(v[1]['seat']-x['seat']))
   r.append((x['birth']-y[1]['birth'],x['birth']-(y[1]['birth']+.35*fn(*y)[0])))
 return {'count':len(r),'flowerBeforeLocalLeafBirth':sum(x[0]<-1e-8 for x in r),'flowerBeforeLocal35PercentExpansionStart':sum(x[1]<-1e-8 for x in r),'minBirthDifferenceFrames':min(x[0] for x in r),'minLocalExpansionDifferenceFrames':min(x[1] for x in r)}
if bee:
 x0=paired_leaf_order(oldg,O.phenology_spans);x1=paired_leaf_order(g,C.phenology_spans);need(x0['flowerBeforeLocalLeafBirth']==212 and x0['flowerBeforeLocal35PercentExpansionStart']==376 and x1['flowerBeforeLocalLeafBirth']==0 and x1['flowerBeforeLocal35PercentExpansionStart']==0,'local beech leaf-first actual source correction')
 female={r['owner']:r for r in g['paired female florets']}
 fec=[]
 for o,n in zip(oldg['four-valved nut cupule'],g['four-valved nut cupule']):
  f=female[n['owner']];need(f['seat']==n['seat'],'same true female floret and cupule support seat')
  fec.append({'priorFruitBirthMinusPriorFemaleEndFrames':o['birth']-next(r['end'] for r in oldg['paired female florets'] if r['owner']==o['owner']),'newBirthMinusNewFemaleEndFrames':n['birth']-f['end'],'oldFullSizeFrame':o['birth']+O.phenology_spans('four-valved nut cupule',o)[0],'newFullSizeFrame':n['birth']+C.phenology_spans('four-valved nut cupule',n)[0]})
 need(all(abs(r['oldFullSizeFrame']-r['newFullSizeFrame'])<1e-8 for r in fec),'mature fruit size time unchanged')
 additional={'priorLocalFlowerOrder':x0,'newLocalFlowerOrder':x1,'actualSameOwnerSeatFemaleToCupuleCount':len(fec),'sourcePairedFruitHandoff':fec,'actualNativeCopperSeasonEvidenceLimit':'Only prior f470 purple summer native scout exists; no current spring/autumn rendered sequence claimed. Local female/leaf chronology is actual source evidence.'}
else:
 both0=sum(W(z0[0],f)>.03 and W(z0[1],f)>.03 for f in range(365,421));both1=sum(W(z1[0],f)>.03 and W(z1[1],f)>.03 for f in range(365,421))
 need(both1>both0+5 and W(z1[1],395)>.06 and W(z1[1],365)==0. and abs(W(z1[1],470)-W(z0[1],470))<1e-12,'source gradual pink-to-leaf overlap without corrupting peak and mature state')
 # Physical folded corolla local tip dimensions and roots, on actual
 # existing source grid positions. Native old open geometry expression is
 # unchanged and is still the Basis; alternate only, no resized flowers.
 rows=[]
 for w,h,k,x0 in ((.0045,.0074,0,0),(.0029,.0056,1,-.0021),(.0029,.0058,1,.0021),(.0021,.0045,2,-.001),(.0021,.0045,2,.001)):
  oldp=[];newp=[]
  for j in range(8):
   q=j/7;oo=[];nn=[]
   for i in range(7):
    t=(i-3)/3;ww=w*t*max(.014,math.sin(math.pi*q)**.72);curve=h*(.19*q+.42*q*q)+(.0016 if k==0 else .0007)*t*t*math.sin(math.pi*q)
    oo.append((.003+h*q,x0*(.63+q)+ww,(1 if k==0 else -1 if k==2 else .35)*curve));nn.append(folded_corolla_local(w,h,k,x0,q,t))
   oldp.append(oo);newp.append(nn)
  oldp=np.array(oldp);newp=np.array(newp);need(np.array_equal(oldp[0],newp[0]),'actual petal basal root geometry unchanged')
  minarea=min(float(np.linalg.norm(np.cross(vv[1]-vv[0],vv[2]-vv[0]))*.5+np.linalg.norm(np.cross(vv[2]-vv[0],vv[3]-vv[0]))*.5) for i in range(7) for j in range(6) for vv in [newp[[i,i,i+1,i+1],[j,j+1,j+1,j]]])
  need(minarea>1e-15 and np.isfinite(newp).all(),'genuine folded petal faces')
  rows.append({'existingOpenPetalGridBoundsM':[oldp.reshape(-1,3).min(axis=0).tolist(),oldp.reshape(-1,3).max(axis=0).tolist()],'newFoldedPetalGridBoundsM':[newp.reshape(-1,3).min(axis=0).tolist(),newp.reshape(-1,3).max(axis=0).tolist()],'unchangedBasePoint':True,'actualMinimumNewFoldedSourceQuadAreaM2':minarea})
 additional={'priorFlowerAndLeafOverlapFrameCountScaleSquaredAbove3Percent':both0,'newFlowerAndLeafOverlapFrameCountScaleSquaredAbove3Percent':both1,'newSourcePetalFoldGeometry':rows,'fullyOpenExistingPetalBasisIdenticalByCodeAtF347':True,'noDonorEnlargement':True}
refs=[]
if bee:
 p=D.parent/'revision-b2/film-21s-b2/frames/native-0234.json';v=J(p);need(v['actualNativeRender'] and v['sourceFrame']==470 and H(p.with_suffix('.png'))==v['sanitizedPNG_SHA256'],'actual older summer scout')
 refs.append({'actualPriorFrame':470,'pngSHA256':v['sanitizedPNG_SHA256'],'receiptSHA256':H(p),'visual':'Real old native burgundy summer canopy and gray trunk; no full autumn or spring video exists, flower chronology correction supported by source, not nonexistent images.'})
else:
 for ix,note in ((173,'Earlier true pink fine fascicles on wood, mostly bare leaf canopy.'),(195,'Older flower-to-leaf interval appears near-bare a second time.'),(202,'First new orange/apricot foliage appears abruptly after interval.'),(234,'Mature gold-lime canopy, original true leaf dimensions.'),(291,'Actual earlier autumn leaf fall.'),(325,'Bare rest with actual old litter ring.')):
  p=D.parent/'revision-b2/film-21s-b2/frames'/f'native-{ix:04}.json';v=J(p);need(v['actualNativeRender'] and H(p.with_suffix('.png'))==v['sanitizedPNG_SHA256'],'actual older native image exact')
  refs.append({'actualPriorFrame':v['sourceFrame'],'pngSHA256':v['sanitizedPNG_SHA256'],'receiptSHA256':H(p),'visual':note})
out={'schema':'Evidence-led exact source biological spring/fruit handoff, actual older native art only','species':slug,'parentSourceManifestSHA256':ph,'sourceOnly':True,'nativeExecuted':False,'allPreviousStationCountExact':sum(map(len,g.values())),'unchangedOriginalOwnerSeatNormalSizeDropDriftAndDimensions':True,'unchangedWoodBarkRootAndPriorApicalSourceCode':True,'changedOnlyNarrowLocalSpringBirthOrFlowerEndAndFruitOpenSpanRows':len(changes),'changedRowCountsByGroup':{k:sum(x['group']==k for x in changes) for k in set(x['group'] for x in changes)},'actualSourceChangedRows':changes,'sourceCounts':{'flower':len(z0[0]),'adultFoliage':len(z0[1]),'fruit':len(z0[2])},'actualSourceScaleSquaredProxyWeights':weights,'actualOlderNativeOpticalEvidence':refs,'sameMatureFoliagePhysicalAndAutumnCounts':True,'actualNewFruitFullExpansionFramePreserved':all(abs(x['birth']+O.phenology_spans(k,x)[0]-y['birth']-C.phenology_spans(k,y)[0])<1e-8 for (k,x),(_,y) in zip(categories(oldg)[2],categories(g)[2])),'limits':'Scale-squared instance occupancy proxy uses actual source rows/span definitions; blossom, leaf and fruit proxies normalized separately and not rendered pixel-area or donor-shape occlusion. New open corolla dimensions unchanged; no claim of new render or complete reproductive histology. Native material color and geometry key shape still require actual independent author/readback/optical check. Parent actual root and apical proof untouched.',**additional}
p=D/'proof/SEASONAL-HANDOFF-SOURCE-CHECK.json'
with p.open('x') as h:json.dump(out,h,sort_keys=True,indent=2);h.write('\n')
print(slug,'SEASONAL_HANDOFF_PASS',H(p),out['changedRowCountsByGroup'],[(x['frame'],round(x['priorFlowerEffectiveScaleSquared'],4),round(x['newFlowerEffectiveScaleSquared'],4),round(x['priorLeafEffectiveScaleSquared'],4),round(x['newLeafEffectiveScaleSquared'],4),round(x['priorFruitEffectiveScaleSquared'],4),round(x['newFruitEffectiveScaleSquared'],4)) for x in weights if x['frame'] in (365,385,395,400,410,440,470)],flush=True)
