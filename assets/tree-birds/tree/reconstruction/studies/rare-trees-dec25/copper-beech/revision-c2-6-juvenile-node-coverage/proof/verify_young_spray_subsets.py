#!/usr/bin/env python3
"""Exact actual earlier juvenile spray to new nested source-blade geometry."""
from pathlib import Path
import hashlib,json,ast,sys,random,math,importlib.util
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parents[1];R=D.parents[1];P=D.parent/'revision-c2-5-1-open-lamina';B=D.parent/'revision-c2-5-staged-blade-shedding'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(x,m):
 if not x:raise ValueError(m)
need(H(P/'SOURCE-CHECKPOINT-C2-5-1.json')=='3f3b7df32ae857cea3858225edc912156bc37f37695f27ff1ca22f77d9cdaf2e','exact previous source')
sys.path.insert(0,str(D/'src'));import spray_shedding as S
from leaf_fold_clock import leaf_fold_keys
p=B/'proof/verify_staged_blade_shedding.py';need(H(p)==J(B/'SOURCE-CHECKPOINT-C2-5.json')['files'][p.relative_to(B).as_posix()]['sha256'],'exact earlier pure source extraction harness')
tr=ast.parse(p.read_text());nodes=[n for n in tr.body if (isinstance(n,ast.ClassDef) and n.name in ('V','Mesh')) or (isinstance(n,ast.FunctionDef) and n.name=='snippets')]
ctx={'math':math,'random':random,'ast':ast,'S':S,'need':need};exec(compile(ast.Module(body=nodes,type_ignores=[]),'exact prior mesh extraction source','exec'),ctx)
O=ctx['snippets'](P);N=ctx['snippets'](D)
for t in (O,N):t['assign_leaf_fold']=lambda k,bee,g,kind,t=t:t['assign_key'](k,leaf_fold_keys(bee,g,kind))
old=O['leaf'](None,'old exact full juvenile spray',True,1,'existing nursery material','nursery spray')
variants=[];full=N['leaf'](None,'new exact full juvenile spray',True,1,'existing nursery material','nursery spray',variants)
def geometry(o):
 p=o.p;return p.v,p.alt,p.cols,p.faces,p.m,o.keys,o.materials,o.shape
need(geometry(old)==geometry(full) and full is variants[0] and len(variants)==6,'exact old full juvenile donor retained')
def face_ids(o):
 p=o.p;return Counter(tuple((p.v[i],p.alt[i],p.cols[i]) for i in q)+(p.m[j],) for j,q in enumerate(p.faces))
res=[];prior=face_ids(old)
for count,alive,o in zip(S.COUNTS,S.live_blades(1),variants):
 obs=face_ids(o);need(not (obs-prior),'each new source donor only actual earlier real faces/alt/tint')
 need(len(o.p.faces)==12+60*count and len(o.p.v)==15+78*count and len(alive)==count and o.keys==old.keys and o.materials==old.materials,'true former leaf count/dimensions/same nursery fold and material')
 prior=obs
 res.append({'retainedBlades':count,'actualOriginalBladeIndexSubset':alive,'sourceFaces':len(o.p.faces),'sourceVertices':len(o.p.v),'actualPreviousRealLaminarGeometryAltAndTintSubset':True})
q=J(D/'proof/JUVENILE-NODE-COVERAGE-SOURCE-CHECK.json');w=next(x for x in q['dates'] if x['frame']==267)['newJuvenileSpraySelectiveLoss']
report={'kind':'Exact old source juvenile donor and new subset source geometry proof, not Blender/native optical','actualOldFullJuvenileMeshExact':True,'actualNestedLeafSourceVariants':res,'actualSourceF267SelectiveJuvenileWitness':w,'sourceIndividualEarlyLeafFrozenDeckProofSHA256':H(D/'proof/JUVENILE-NODE-COVERAGE-SOURCE-CHECK.json'),'limits':['No new old-source young spray station or physical dimensions. Actual full-size survivor mesh source is the old donor shape (including existing nursery fold). Old temporary fine spray support ends at unchanged old actor end; old detached representatives not yet one-to-one with every discarded blade. The newly added fixed individual juvenile leaves have true independent release anchor.']}
out=D/'proof/YOUNG-SPRAY-SUBSET-SOURCE-CHECK.json'
with out.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write('\n')
print('young exact old full and six source variants',H(out))
