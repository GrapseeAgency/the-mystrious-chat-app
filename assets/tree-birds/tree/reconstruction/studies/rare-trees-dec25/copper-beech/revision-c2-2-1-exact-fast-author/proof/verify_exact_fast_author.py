#!/usr/bin/env python3
"""Paired source-only performance and exact native-storage witness.
Every old wood pose and every original organ row/point/landing/camera value
are checked; no Blender or actual scene output.
"""
import ast,hashlib,importlib.util,json,resource,sys,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c2-2-juvenile-bark'
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from fast_exact_author import prepare_attachment_data,CachedAbsolutePoints
from bark_age_fields import bark_age_fields,FIELDS
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def f32(x):return np.asarray(x,dtype='<f4')
def hb(a):return hashlib.sha256(f32(a).tobytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
O=load('sealed_parent_cambial',P/'src/cambial_wood.py');O.B=load('sealed_parent_plant',P/'src/plant_model.py')
parent=P/'SOURCE-CHECKPOINT-C2-2.json';m=json.loads(parent.read_text())
need(H(parent)=='e15bb9484290ea1b857f7834652c6eb9fa2a84cb31276cca471ad4a07dd5bb8b' and all(H(P/k)==v['sha256'] for k,v in m['files'].items()),'sealed exact parent source')
pins=json.loads((D/'EXECUTION-PINS.json').read_text());need(all(H(D/k)==v for k,v in pins.items()),'candidate execution closure')
for n in ('species_anatomy.py','bark_age_fields.py','botanical_primitives.py','offline_blender_child.py','verify_cambial.py'):
 need((D/'src'/n).read_bytes()==(P/'src'/n).read_bytes(),'original donor or bark code changed')
times={}
def elapsed(key,t):
 v=round(time.perf_counter()-t,6);times[key]=v;print('TIMED '+key+' '+str(v),flush=True);return v
# Both graph builders retain exact geometry code. Source graph generated
# once so timing compares the same graph data, not independent RNG runs.
t=time.perf_counter();s,a=O.grow_tree('copper-beech');faces,meta,L=O.wood_geom(a);elapsed('shared_graph_setup',t)
need((len(a),len(meta),len(faces),len(L.sockets),len(O.wood_frames(a)))==(5048,221272,205257,323,23),'prior native geometry roster')
dates=O.wood_frames(a);F=O.AGE_FRAMES
need(O.AGE_FRAMES==C.AGE_FRAMES and C.wood_frames(a)==dates,'source age deck changed')
# Proven exact old and candidate source organ generation, including all
# RNG-derived fields, corrected early C2.1 clocks, directions and scales.
t=time.perf_counter();old=O.org('copper-beech',s,a);elapsed('original_organ_roster',t)
t=time.perf_counter();new=C.org('copper-beech',s,a);elapsed('optimized_organ_roster',t)
need(old==new and sum(map(len,old.values()))==54471,'some exact original organ row/clock/donor field differs')
del new
# Exact original builder computed rootposes at FRAMES, then each wood
# pose recomputed full graph state. Candidate shares identical states.
t=time.perf_counter();op={f:O.roots_at(a,f) for f in F};ow=[]
for i,f in enumerate(dates):
 ow.append(O.wood_at(a,L,f))
 if i in (5,11,17,22):print('OLD_WOOD '+str(i+1)+'/23',flush=True)
elapsed('original_full_root_and_wood_pose_deck',t)
t=time.perf_counter();sc={};np0={f:C.roots_at(a,f,sc) for f in dates};del sc;kc={};nw=[]
for i,f in enumerate(dates):
 nw.append(C.wood_at(a,L,f,np0[f],kc))
 if i in (5,11,17,22):print('NEW_WOOD '+str(i+1)+'/23',flush=True)
del kc
elapsed('optimized_full_root_and_wood_pose_deck',t)
woodw=[]
for f,x,y in zip(dates,ow,nw):
 need(np.array_equal(x,y),f'exact float32 wood mismatch f{f}')
 woodw.append({'frame':f,'vertexCount':len(x),'storedFloat32SHA256':hb(x)})
for f in F:
 for k in a:
  need(op[f].reach[k]==np0[f].reach[k] and op[f].base[k]==np0[f].base[k] and np.array_equal(op[f][k],np0[f][k]),'underlying root-state double value changed')
root0=O.root_plate_view('copper-beech',a,L,ow[-1]);root1=C.root_plate_view('copper-beech',a,L,nw[-1]);need(root0==root1,'root camera witnesses differ')
del ow,nw
# Old output author used scalar per-row deck and old grade path for
# all rows. The new version retains exact native float32 stored positions.
def grade(x,y):return O.ground_grade('copper-beech',x,y)
t=time.perf_counter();od={};ol={}
for key,rows in old.items():
 if min(q['birth'] for q in rows)>=F[-1]:
  ma=[O.organ_point_cached(a,op[282],q,282) for q in rows];od[key]=[ma]*len(F)
 else:od[key]=[[O.organ_point_cached(a,op[f],q,f) for q in rows] for f in F]
 landing=[]
 for q in rows:
  ff=max(1.,min(q['drop'],282.))
  x,y,_=O.organ_point_cached(a,op[ff],q,ff) if ff in op else O.organ_point(a,q,ff)
  dx,dy,dz=q['drift'];landing.append((dx,dy,grade(x+dx,y+dy)+dz))
 ol[key]=landing
 print('OLD_ORGAN_DECK '+key,flush=True)
elapsed('original_full_attachment_and_landing_decks',t)
t=time.perf_counter();nd,nl=prepare_attachment_data(a,old,F,np0,grade);elapsed('optimized_full_attachment_and_landing_decks',t)
organw=[];sample_count=0;maxdouble=0.
for key,rows in old.items():
 need(len(od[key])==len(nd[key])==len(F),'point pose roster changed')
 sh=[]
 for f,x,y in zip(F,od[key],nd[key]):
  x=np.asarray(x,float);y=np.asarray(y,float);need(x.shape==y.shape==(len(rows),3),'same stored point pose topology')
  err=float(np.max(np.abs(x-y)));maxdouble=max(err,maxdouble)
  if not np.array_equal(f32(x),f32(y)):
   mismatch=np.argwhere(f32(x)!=f32(y));raise RuntimeError(f'float32 point deck mismatch {key} f{f} coords={len(mismatch)} maxdouble={err}')
  sh.append({'frame':f,'sha256':hb(y)});sample_count+=len(rows)
 if not np.array_equal(f32(ol[key]),f32(nl[key])):
  raise RuntimeError('float32 landing attribute mismatch '+key+' double max '+str(float(np.max(np.abs(np.asarray(ol[key])-nl[key])))))
 organw.append({'group':key,'stations':len(rows),'nativeFloat32PointDeck':sh,'nativeFloat32LandingFieldSHA256':hb(nl[key])})
del od,ol,nd,nl
# Original exact camera lens plans and true keyed source witness list.
lens=(1,18,38,58,82,106,132,161,193,226,254,282)
def original_camera(f):
 p=[]
 for k,q in a.items():
  if q.get('crown_overlap_b2'):continue
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):p.append(O.absolute_point(a,k,u,f))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
   for q in old.get(ky,[]):
    if not a[q['owner']].get('crown_overlap_b2') and q['birth']<=f<q['end']:p.append(O.organ_point(a,q,f))
 return np.array(p,float)
def optimized_camera(f):
 p=[];cache=CachedAbsolutePoints(a,f)
 for k,q in a.items():
  if q.get('crown_overlap_b2'):continue
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):p.append(cache.point(k,u))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
   for q in old.get(ky,[]):
    if not a[q['owner']].get('crown_overlap_b2') and q['birth']<=f<q['end']:p.append(C.organ_point_cached(a,np0[f],q,f))
 return np.array(p,float)
t=time.perf_counter();oc={f:original_camera(f) for f in lens}
focus=old['male catkins'];oldchosen=sorted((r for r in focus if 1.8<O.organ_point(a,r,282)[2]<12.),key=lambda r:O.organ_point(a,r,282)[1])[0];oldseat=O.organ_point(a,oldchosen,282)
elapsed('original_camera_seat_witness_calculations',t)
t=time.perf_counter();nc={f:optimized_camera(f) for f in lens}
newchosen=sorted((r for r in focus if 1.8<C.organ_point_cached(a,np0[282],r,282)[2]<12.),key=lambda r:C.organ_point_cached(a,np0[282],r,282)[1])[0];newseat=C.organ_point_cached(a,np0[282],newchosen,282)
elapsed('optimized_camera_seat_witness_calculations',t)
need(oldchosen==newchosen and np.array_equal(oldseat,newseat),'original exact organ detail camera seat changed')
for f in lens:need(np.array_equal(oc[f],nc[f]),'camera source double witness changed f'+str(f))
camw=[{'frame':f,'seatCount':len(oc[f]),'sourceDoubleSHA256':hashlib.sha256(oc[f].astype('<f8',copy=False).tobytes()).hexdigest()} for f in lens]
# Exact juvenile bark material remains unchanged; computed field bits
# checked against previously sealed C2.2 proof.
bf=bark_age_fields('copper-beech',a,L,meta);bp=json.loads((P/'proof/LOCAL-BARK-AGE-SOURCE-CHECK.json').read_text())
bh={k:hb(v) for k,v in zip(FIELDS,bf)};need(bh==bp['fieldRawFloat32SHA256'],'exact local bark source values changed')
s0=sum(v for k,v in times.items() if k.startswith('original_'));s1=sum(v for k,v in times.items() if k.startswith('optimized_'))
need(s1<s0,'source computational speedup not measured')
rec={'schema':'Copper C2.2.1 exact paired source-only author performance','parentSourceManifestSHA256':H(parent),'sourceOnly':True,'nativeExecuted':False,'originalAndOptimizedSameGraphUsed':True,'actualOldTimeoutReceiptSHA256':H(D/'proof/C2-1-ACTUAL-AUTHOR-TIMEOUT-RECEIPT.json'),'sourceModelCounts':{'axes':5048,'vertices':221272,'polys':205257,'sharedGrafts':323,'woodPoseCount':23,'organStations':54471},'exactAllOriginalOrganRowsAndPhenologyFields':True,'rootStateDoubleEqualityEveryOriginalAge':True,'woodPoseStoredFloat32Witnesses':woodw,'all23WoodPoseFloat32BytesIdentical':True,'rootPlateCameraSourceWitnessExact':True,'organSourceWitnesses':organw,'nativeFloat32PointPoseRowCountIncludingRepeatedMature':sample_count,'allStoredFloat32PointPosesAndLandingFieldsIdentical':True,'maximumUnroundedAttachmentVectorArithmeticDifferenceM':maxdouble,'allExactUnroundedCameraWitnessArraysIdentical':True,'cameraSourceWitnesses':camw,'detailOrganSeatDoubleEqual':True,'exactParentBarkAttributes':bh,'donorsAndBarkShaderCodeByteIdentical':True,'sourceWallSeconds':times,'sourceComparedOriginalSeconds':round(s0,6),'sourceComparedOptimizedSeconds':round(s1,6),'sourceSpeedupRatio':round(s0/s1,5),'sourceSecondsSavedMeasured':round(s0-s1,6),'proofProcessRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'limits':'Same single-thread NumPy source computations on shared host, not Blender native author deadline or optical proof. The old bounded C2.1 stopped after wood; there were no per-stage timings to prove a specific native hang. New exact computations and more detailed stage receipts reduce measured deadline risk but native 260s cap remains fail-closed.'}
p=D/'proof/C2-2-1-EXACT-FAST-SOURCE-CHECK.json'
with p.open('x') as h:json.dump(rec,h,indent=2,sort_keys=True);h.write('\n')
print('FINAL '+json.dumps({'proofSHA256':H(p),'originalSeconds':rec['sourceComparedOriginalSeconds'],'optimizedSeconds':rec['sourceComparedOptimizedSeconds'],'secondsSaved':rec['sourceSecondsSavedMeasured'],'speedup':rec['sourceSpeedupRatio'],'pointRows':sample_count,'maxUnroundedDiffM':maxdouble,'timings':times},sort_keys=True),flush=True)
