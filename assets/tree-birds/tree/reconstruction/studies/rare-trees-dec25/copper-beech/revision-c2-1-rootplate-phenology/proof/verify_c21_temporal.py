#!/usr/bin/env python3
"""Source-only, exact paired clock/attachment/scale review; never imports bpy."""
from pathlib import Path
import ast,collections,copy,hashlib,importlib.util,json,math,sys,time
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c2-rootplate'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def astmap(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def need(b,msg):
 if not b:raise RuntimeError(msg)
sys.path.insert(0,str(D/'src'));old=load('sealed_c2',P/'src/cambial_wood.py');new=load('additive_c21',D/'src/cambial_wood.py')
m=astmap(P/'src/cambial_wood.py');n=astmap(D/'src/cambial_wood.py')
need(set(n)==set(m)|{'correct_early_tissue_birth'} and all(m[k]==n[k] for k in m if k!='org'),'unexpected wood function change')
# Exact original and candidate organ functions run independently against
# one deterministic frozen B2 generator output; no stochastic regeneration.
s,a=old.grow_tree('copper-beech');g=old.B.org('copper-beech',s,a.baseline)
real=old.B.org;old.B.org=lambda *args:copy.deepcopy(g)
try:
 before=old.org('copper-beech',s,a);after=new.org('copper-beech',s,a)
finally:old.B.org=real
need(list(before)==list(after),'group or order changed')
changes=[];priorEarly=collections.Counter();afterEarly=collections.Counter();beyondBefore=collections.Counter();beyondAfter=collections.Counter()
for group,rows in before.items():
 need(len(rows)==len(after[group]),'station roster changed')
 for i,(r,q) in enumerate(zip(rows,after[group])):
  need({k:v for k,v in r.items() if k!='birth'}=={k:v for k,v in q.items() if k!='birth'},'non-birth station field changed')
  owner=a[q['owner']]; b0,b1=r['birth'],q['birth']; sw=old.birth_switch(owner)
  if math.floor(b0)+1<sw:priorEarly[group]+=1
  if math.floor(b1)+1<sw:afterEarly[group]+=1
  if group in ('nursery leaf','age-fill leaf'):
   if old.reach(owner,math.floor(b0)+1)+1e-7<q['seat']:beyondBefore[group]+=1
   if new.reach(owner,math.floor(b1)+1)+1e-7<q['seat']:beyondAfter[group]+=1
   need(new.reach(owner,b1)+1e-7>=q['seat'],'pre-node fixed tissue')
  if group=='dormant bud':need(b1>=sw,'terminal bud before actual wood active')
  if b1!=b0:
   need(group in ('dormant bud','nursery leaf','age-fill leaf') and b1>b0 and b1<q['end'] and b1<=q['drop'],'unapproved temporal change')
   changes.append({'group':group,'stationOrdinal':i,'owner':q['owner'],'seat':q['seat'],'beforeBirth':b0,'afterBirth':b1,'woodFaceSwitch':sw,'delayFrames':b1-b0})
need(sum(priorEarly.values())==92 and sum(afterEarly.values())==0 and not beyondAfter,'known temporal source defect not corrected')
need(all(c['afterBirth']<=282 for c in changes),'mature season chronology changed')
def state(groups,f):
 out={}
 for k,rows in groups.items():
  z=collections.Counter()
  for r in rows:
   # Original native smooth opening/closing formula, sampled at authored
   # integer dates; these are clock witnesses, not evaluated instances.
   rise,close=new.phenology_spans(k,r)
   u=max(0.,min(1.,(f-r['birth'])/rise));v=max(0.,min(1.,(r['end']-f)/close))
   size=r['scale']*u*u*(3-2*u)*v*v*(3-2*v)
   if size<=0.:continue
   key='attached' if f<r['drop'] else 'flight' if f<r['drop']+r['fall'] else 'landed'
   z[key]+=1
  out[k]=dict(z)
 return out
dates=(1,5,18,38,58,95,96,132,193,226,269,270,272,278,282,290,365,470,548,583,651,672)
states=[{'frame':f,'before':state(before,f),'after':state(after,f)} for f in dates]
need(all(x['before']==x['after'] for x in states if x['frame']>=290),'mature seasonal state count changed')
res={'schema':'CopperC2.1ExactSourceTemporalCorrection','parentSourceManifestSHA256':sha(P/'SOURCE-CHECKPOINT-C2.json'),'sourceOnly':True,'nativeExecuted':False,'unchangedCambialFunctions':len(m)-1,'axes':len(a),'stationCount':sum(map(len,before.values())),'stationGroups':len(before),'changedBirthFieldCount':len(changes),'changedBirthsByCohort':dict(collections.Counter(x['group'] for x in changes)),'oldVisibleBeforeWoodActive':dict(priorEarly),'newVisibleBeforeWoodActive':dict(afterEarly),'oldFixedSeatBeyondReachAtFirstNonzeroIntegerFrame':dict(beyondBefore),'newFixedSeatBeyondReachAtFirstNonzeroIntegerFrame':dict(beyondAfter),'allOtherStationFieldsIdentical':True,'allMatureSeasonClockSnapshotsIdentical':True,'oldClockCopiedOnceThenIndependentExactFunctions':True,'changedRows':changes,'clockWitnesses':states,'limits':'Pure-source clock/formula and structural AST identity, not actual native depsgraph or pixels. Terminal buds follow living tip, no claim emitted buds have strict mature seat before tip is grown. Remaining fine distal overlaps, potential source/interpolated seat differences and actual art require native proof.'}
out=D/'proof/C2-1-TEMPORAL-SOURCE-CHECK.json'
with out.open('x') as h:json.dump(res,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps({k:res[k] for k in ('axes','stationCount','changedBirthFieldCount','changedBirthsByCohort','oldVisibleBeforeWoodActive','newVisibleBeforeWoodActive','oldFixedSeatBeyondReachAtFirstNonzeroIntegerFrame','newFixedSeatBeyondReachAtFirstNonzeroIntegerFrame','allOtherStationFieldsIdentical','allMatureSeasonClockSnapshotsIdentical')},sort_keys=True))
print(sha(out))
