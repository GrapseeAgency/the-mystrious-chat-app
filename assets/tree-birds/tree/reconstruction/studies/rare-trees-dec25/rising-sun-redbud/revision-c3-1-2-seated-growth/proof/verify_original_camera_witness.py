#!/usr/bin/env python3
"""Exact guide-only camera reserve; never creates visible dummy tissue."""
import hashlib,json,importlib.util,sys,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c3-1-1-exact-fast-author';sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from fast_exact_author import CachedAbsolutePoints
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
O=load('old_redbud_exact_source',P/'src/cambial_wood.py')
p0=P/'proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json';p1=D/'proof/SEATED-GROWTH-SOURCE-CHECK.json';need(H(p0)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa' and H(p1)=='369a0c946faac16c8ca1d1a6169bcc9d32ea9a8cea9ed4ec9327715edf62ea72','exact previous proofs')
oldproof=json.loads(p0.read_text());newproof=json.loads(p1.read_text())
s,a=C.grow_tree('rising-sun-redbud');old=O.org('rising-sun-redbud',s,a);new=C.org('rising-sun-redbud',s,a)
need(list(old)==list(new) and sum(map(len,new.values()))==23266,'same exact row roster')
changes=[]
for group,rows in old.items():
 for i,(x,y) in enumerate(zip(rows,new[group])):
  need({n:v for n,v in x.items() if n!='birth'}=={n:v for n,v in y.items() if n!='birth'},'unexpected row change')
  if x['birth']!=y['birth']:changes.append({'group':group,'stationIndex':i,'owner':x['owner'],'seat':x['seat'],'oldBirthFrame':x['birth'],'newBirthFrame':y['birth'],'ownerFaceActivation':C.birth_switch(a[x['owner']])})
need(changes==newproof['changedRows'] and a.original_camera_births=={(q['group'],q['stationIndex']):q['oldBirthFrame'] for q in changes},'actual corrected row values diverged or wrong conservative guide birth map')
# Make exact source camera seat guide arrays in previous proof order,
# with original guide births only. Actual tissue list remains new.
dates=(1,18,38,58,82,106,132,161,193,226,254,282);prev={x['frame']:x for x in oldproof['cameraSourceWitnesses']}
sc={};states={f:C.roots_at(a,f,sc) for f in dates};del sc
fs,meta,L=C.wood_geom(a);mature=C.wood_at(a,L,282,states[282]);env=mature[mature[:,2]>=-.035].copy()
need(hashlib.sha256(np.asarray(env,dtype='<f4').tobytes()).hexdigest()==oldproof['matureFullTubeEnvelopeFloat32SHA256'],'same exact mature camera envelope')
actual=[]
for f in dates:
 if f==282:
  seat=np.asarray([C.organ_point_cached(a,states[282],q,282) for k,rows in new.items() if k.startswith('adult leaf ') for q in rows],float);offs=np.asarray([(0,0,0),(.30,0,0),(-.30,0,0),(0,.30,0),(0,-.30,0),(0,0,.30),(0,0,-.30)])
  arr=np.concatenate((env.astype(float),*(seat+o for o in offs)));reserved=0
 else:
  pts=[];cache=CachedAbsolutePoints(a,f);reserved=0
  for k,q in a.items():
   if not q['root'] and (k=='stem' or q['birth']<=f):
    for u in (.23,.60,1.):pts.append(cache.point(k,u))
  if f<190:
   for group in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
    expected=[i for i,q in enumerate(old.get(group,[])) if q['birth']<=f<q['end']]
    observed=[i for i,q in enumerate(new.get(group,[])) if a.original_camera_births.get((group,i),q['birth'])<=f<q['end']]
    need(expected==observed,'original conservative camera guide order changed')
    for i in observed:
     q=new[group][i]
     if q['birth']>f:reserved+=1
     pts.append(C.organ_point_cached(a,states[f],q,f))
  arr=np.asarray(pts,float)
 h=hashlib.sha256(arr.astype('<f8',copy=False).tobytes()).hexdigest()
 need(len(arr)==prev[f]['seatCount'] and h==prev[f]['sourceDoubleSHA256'],'exact prior original camera source guide array changed f'+str(f))
 actual.append({'frame':f,'exactOriginalCameraGuideSHA256':h,'guidePointCount':len(arr),'extraConservativeGuideOnlyBeforeCorrectedTissueStarts':reserved})
report={'schema':'Exact prior portrait fit guide preserved despite corrected live tissue birth','sourceOnly':True,'nativeExecuted':False,'parentExactCameraProofSHA256':H(p0),'seatedGrowthProofSHA256':H(p1),'actualPriorCorrected108BirthFieldRowsExact':True,'conservativeGuideBirthMapCount':len(changes),'allOriginalPortraitGuideArraysDoubleByteIdentical':True,'allOriginalMatureFullEnvelopePreserved':True,'frameWitnesses':actual,'scope':'Guide coordinates only for original exact conservative camera fit, not actual visible tissue or geometry. Current living tissue starts on real host; old invalid activation never reintroduced. Exact C3 camera fitting algorithm, all point rows, actual root/wood source and synchronized release proof unchanged. Native optical proof still pending.'}
p=D/'proof/ORIGINAL-CAMERA-WITNESS-SOURCE-CHECK.json';p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('proof',H(p),'guide-only reserved',[(v['frame'],v['extraConservativeGuideOnlyBeforeCorrectedTissueStarts']) for v in actual])
