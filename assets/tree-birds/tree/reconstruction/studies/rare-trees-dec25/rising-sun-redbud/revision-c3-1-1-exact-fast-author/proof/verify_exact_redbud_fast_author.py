#!/usr/bin/env python3
"""Exact optional author-only performance assessment with original C3 litter."""
import hashlib,importlib.util,json,resource,sys,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c3-1-juvenile-bark'
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from fast_exact_author import prepare_point_decks,CachedAbsolutePoints
from bark_age_fields import bark_age_fields,FIELDS
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F32(a):return np.asarray(a,dtype='<f4')
def HB(a):return hashlib.sha256(F32(a).tobytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
O=load('sealed_redbud_parent_cambial',P/'src/cambial_wood.py');O.B=load('sealed_redbud_parent_plant',P/'src/plant_model.py')
parent=P/'SOURCE-CHECKPOINT-C3-1.json';m=json.loads(parent.read_text())
need(H(parent)=='62b723e486f2da03d78905a3a7380a49749ae1beed84d44b49d77ed5f8884a23' and all(H(P/k)==v['sha256'] for k,v in m['files'].items()),'sealed parent source pins')
pins=json.loads((D/'EXECUTION-PINS.json').read_text());need(all(H(D/k)==v for k,v in pins.items()),'exact new closure')
for n in ('species_anatomy.py','bark_age_fields.py','botanical_primitives.py','offline_blender_child.py','verify_cambial.py'):
 need((D/'src'/n).read_bytes()==(P/'src'/n).read_bytes(),'original donor or bark code changed')
times={}
def elapsed(k,t):
 times[k]=round(time.perf_counter()-t,6);print('TIMED '+k+' '+str(times[k]),flush=True)
t=time.perf_counter();s,a=O.grow_tree('rising-sun-redbud');faces,meta,L=O.wood_geom(a);elapsed('shared_graph_setup',t)
need((len(a),len(meta),len(faces),len(L.sockets),len(O.wood_frames(a)))==(2112,99506,93591,191,23),'exact parent structural roster')
d=O.wood_frames(a);F=O.AGE_FRAMES;need(F==C.AGE_FRAMES and d==C.wood_frames(a),'age deck changed')
t=time.perf_counter();old=O.org('rising-sun-redbud',s,a);elapsed('original_organ_roster',t)
t=time.perf_counter();new=C.org('rising-sun-redbud',s,a);elapsed('optimized_organ_roster',t)
need(list(new)==list(old) and new==old and sum(map(len,old.values()))==23266,'exact original row dictionary or ordered group list changed')
del new
t=time.perf_counter();op={f:O.roots_at(a,f) for f in F};ow=[]
for i,f in enumerate(d):
 ow.append(O.wood_at(a,L,f))
 if i in (5,11,17,22):print('OLD_WOOD '+str(i+1)+'/23',flush=True)
elapsed('original_full_root_and_wood_pose_deck',t)
t=time.perf_counter();cache={};np0={f:C.roots_at(a,f,cache) for f in d};del cache;kc={};nw=[]
for i,f in enumerate(d):
 nw.append(C.wood_at(a,L,f,np0[f],kc))
 if i in (5,11,17,22):print('NEW_WOOD '+str(i+1)+'/23',flush=True)
del kc;elapsed('optimized_full_root_and_wood_pose_deck',t)
woodw=[]
for f,x,y in zip(d,ow,nw):
 need(np.array_equal(x,y),'wood float32 mismatch f'+str(f));woodw.append({'frame':f,'vertexCount':len(x),'storedFloat32SHA256':HB(x)})
for f in F:
 for k in a:need(op[f].reach[k]==np0[f].reach[k] and op[f].base[k]==np0[f].base[k] and np.array_equal(op[f][k],np0[f][k]),'exact root-state double mismatch')
r0=O.root_plate_view('rising-sun-redbud',a,L,ow[-1]);r1=C.root_plate_view('rising-sun-redbud',a,L,nw[-1]);need(r0==r1,'root camera source differs')
envelope0=ow[-1][ow[-1][:,2]>=-.035].copy();envelope1=nw[-1][nw[-1][:,2]>=-.035].copy();need(np.array_equal(envelope0,envelope1),'full mature tube envelope differs')
del ow,nw
t=time.perf_counter();od={}
for key,rows in old.items():
 if min(q['birth'] for q in rows)>=F[-1]:
  ma=[O.organ_point_cached(a,op[282],q,282) for q in rows];od[key]=[ma]*len(F)
 else:od[key]=[[O.organ_point_cached(a,op[f],q,f) for q in rows] for f in F]
elapsed('original_full_attachment_point_decks',t)
t=time.perf_counter();nd=prepare_point_decks(a,old,F,np0);elapsed('optimized_full_attachment_point_decks',t)
organw=[];sample_count=0;maxdouble=0.
for key,rows in old.items():
 sh=[]
 for f,x,y in zip(F,od[key],nd[key]):
  x=np.asarray(x,float);y=np.asarray(y,float);need(x.shape==y.shape==(len(rows),3),'point deck topology');err=float(np.max(np.abs(x-y)));maxdouble=max(maxdouble,err)
  # The actual C3 release-anchor interpolator uses float32 conversion.
  # Require exact doubles too, as they are needed by native camera seats.
  need(np.array_equal(x,y) and np.array_equal(F32(x),F32(y)),f'point deck double/float32 mismatch {key} f{f}, max {err}')
  sh.append({'frame':f,'sha256':HB(y)});sample_count+=len(rows)
 organw.append({'group':key,'stations':len(rows),'nativeFloat32PointDeck':sh})
# C3 special release/grade/tilt and dry-shrink native source block
# must be byte identical. Only its input point decks changed by math re-use.
def span(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
oldbuild=(P/'src/build_species.py').read_text();newbuild=(D/'src/build_species.py').read_text()
for aa,bb in [("def attitude(v,local):","assets=donors"),(" native_drop=any(q['drop']<MAX_FRAME for q in stations)"," age_keys(ob,pointposes,growth_labels)"),("    if not bee:\n     lx,ly,lz=self.components","   else:self.slot(loc.inputs['Offset'],wind)"),("def fit_positions(f,dist,ch,tz,kind,fin=True):","scene.render.resolution_x=432"),(" if not bee and f==282:\n  # Full actual mature tube geometry."," scaled=1.")]:
 need(span(oldbuild,aa,bb)==span(newbuild,aa,bb),'C3 physical litter or original optics code changed')
def release_fields(module,decks,states):
 result={}
 for key,rows in old.items():
  if any(q['drop']<module.MAX_FRAME for q in rows):
   rel=[];land=[];rest=[]
   for i,row in enumerate(rows):
    pt=module.settled_release_anchor([pose[i] for pose in decks[key]],F,row['drop'])
    # Native Blender's unchanged attitude function itself is not executed
    # here. An identical deterministic test yaw exercises exact ground/
    # tilt math; actual native yaw input has exact same source row and
    # unchanged native function, to be confirmed on native stock reopen.
    yaw=2.*row['flutter'];pos,tilt=module.settled_leaf_ground('rising-sun-redbud',pt,row,yaw)
    rel.append(pt);land.append(pos);rest.append(tilt)
   result[key]=(np.array(rel,float),np.array(land,float),np.array(rest,float))
  else:
   land=[]
   for row in rows:
    ff=max(1.,min(row['drop'],282.));x,y,_=module.organ_point_cached(a,states[ff],row,ff) if ff in states else module.organ_point(a,row,ff)
    dx,dy,dz=row['drift'];land.append((dx,dy,module.ground_grade('rising-sun-redbud',x+dx,y+dy)+dz))
   result[key]=(np.array(land,float),)
 return result
t=time.perf_counter();rl0=release_fields(O,od,op);elapsed('original_C3_release_grade_rest_source',t)
t=time.perf_counter();rl1=release_fields(C,nd,np0);elapsed('optimized_C3_release_grade_rest_source',t)
releasew=[];drops=0
for key,parts in rl0.items():
 other=rl1[key];need(len(parts)==len(other) and all(np.array_equal(x,y) and np.array_equal(F32(x),F32(y)) for x,y in zip(parts,other)),'grounded C3 release/grade/tilt input math changed '+key)
 if len(parts)==3:drops+=len(parts[0])
 releasew.append({'group':key,'rows':len(parts[0]),'sourceStoredFloat32SHA256':[HB(q) for q in parts],'fields':['actualReleaseAnchor','driftAndTrueGrade','sameSourceTestYawGradeRestTilt'] if len(parts)==3 else ['driftAndTrueGrade']})
del od,nd,rl0,rl1
lens=(1,18,38,58,82,106,132,161,193,226,254,282)
def cam(module,state,f,cached):
 if f==282:
  # Existing C3.1 native camera special mature full tube and leaf bound
  # retains its exact source envelope and conservative donor offsets.
  seat=np.asarray([module.organ_point_cached(a,state[282],q,282) for k,r in old.items() if k.startswith('adult leaf ') for q in r],float)
  offsets=np.array([(0,0,0),(.30,0,0),(-.30,0,0),(0,.30,0),(0,-.30,0),(0,0,.30),(0,0,-.30)])
  return np.concatenate(((envelope1 if cached else envelope0).astype(float),*(seat+o for o in offsets)))
 p=[];cache=CachedAbsolutePoints(a,f) if cached else None
 for k,q in a.items():
  if not q['root'] and (k=='stem' or q['birth']<=f):
   for u in (.23,.60,1.):p.append(cache.point(k,u) if cached else module.absolute_point(a,k,u,f))
 if f<190:
  for ky in ('nursery leaf','juvenile leaf','age-fill leaf','young spray','young heart','young detached leaf'):
   for q in old.get(ky,[]):
    if q['birth']<=f<q['end']:p.append(module.organ_point_cached(a,state[f],q,f) if cached else module.organ_point(a,q,f))
 return np.array(p,float)
focus=old['flower cluster 0']
t=time.perf_counter();cam0={f:cam(O,op,f,False) for f in lens};chosen0=sorted((r for r in focus if 1.8<O.organ_point(a,r,282)[2]<2.9),key=lambda r:O.organ_point(a,r,282)[1])[0];seat0=O.organ_point(a,chosen0,282);elapsed('original_camera_seat_witness_calculations',t)
t=time.perf_counter();cam1={f:cam(C,np0,f,True) for f in lens};chosen1=sorted((r for r in focus if 1.8<C.organ_point_cached(a,np0[282],r,282)[2]<2.9),key=lambda r:C.organ_point_cached(a,np0[282],r,282)[1])[0];seat1=C.organ_point_cached(a,np0[282],chosen1,282);elapsed('optimized_camera_seat_witness_calculations',t)
need(chosen0==chosen1 and np.array_equal(seat0,seat1),'exact native organ detail camera seat differs')
for f in lens:need(np.array_equal(cam0[f],cam1[f]),'original exact portrait camera input array differs f'+str(f))
camw=[{'frame':f,'seatCount':len(cam0[f]),'sourceDoubleSHA256':hashlib.sha256(cam0[f].astype('<f8',copy=False).tobytes()).hexdigest()} for f in lens]
bf=bark_age_fields('rising-sun-redbud',a,L,meta);bp=json.loads((P/'proof/LOCAL-BARK-AGE-SOURCE-CHECK.json').read_text());bh={n:HB(v) for n,v in zip(FIELDS,bf)}
need(bh==bp['fieldRawFloat32SHA256'],'exact C3.1 juvenile bark field hash changed')
s0=sum(v for k,v in times.items() if k.startswith('original_'));s1=sum(v for k,v in times.items() if k.startswith('optimized_'))
need(s1<s0*.8 and s0-s1>20.,'no material measured author-only source efficiency improvement; retain original source')
report={'schema':'Redbud C3.1.1 optional exact source-only author performance','parentSourceManifestSHA256':H(parent),'sourceOnly':True,'nativeExecuted':False,'noActualC31TimeoutClaimed':True,'sourceModelCounts':{'axes':2112,'vertices':99506,'polys':93591,'sharedGrafts':191,'woodPoseCount':23,'organStations':23266},'allOriginalRowDictionariesAndOrderedGroupsExact':True,'all23WoodPoseFloat32BytesIdentical':True,'allOriginalRootStateDoubleValuesExact':True,'woodPoseStoredFloat32Witnesses':woodw,'rootPlateCameraSourceWitnessExact':True,'matureFullTubeEnvelopeFloat32SHA256':HB(envelope0),'pointPoseRowCountIncludingRepeatedMature':sample_count,'allStoredPointPoseDoubleAndFloat32Exact':True,'maximumPointVectorUnroundedDiffM':maxdouble,'pointDeckSourceWitnesses':organw,'allFrozenC3ReleaseAnchorAndGradeFieldsExact':True,'allOriginalNativeGroundReleaseRestDryContractionCodeByteIdentical':True,'fallingGroupStationCount':drops,'releaseSourceWitnesses':releasew,'restYawScope':'Same-yaw pure-source tilt witness only, original native Blender attitude function and all input row dictionaries byte/number exact; actual native Euler evaluation not run.','allExactNativeCameraInputSourceDoubleArrays':True,'C3MaturePortraitFullGeometryEnvelopeAndProjectionSourcePreserved':True,'cameraSourceWitnesses':camw,'detailCameraSeatExact':True,'exactParentBarkAttributes':bh,'donorAndBarkCodeByteIdentical':True,'sourceWallSeconds':times,'sourceComparedOriginalSeconds':round(s0,6),'sourceComparedOptimizedSeconds':round(s1,6),'sourceSpeedupRatio':round(s0/s1,5),'sourceSecondsSavedMeasured':round(s0-s1,6),'proofProcessRSSPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'limits':'Same source computations, shared host sequential 1 BLAS thread, not native actual author deadline or rendered quality. Prior Redbud C2 native author succeeded, C3.1 not known failed; this is an optional additive computational-only alternate. No optical or material realism claim from faster source.'}
q=D/'proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json'
with q.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write('\n')
print('FINAL '+json.dumps({'proofSHA256':H(q),'originalSeconds':report['sourceComparedOriginalSeconds'],'optimizedSeconds':report['sourceComparedOptimizedSeconds'],'secondsSaved':report['sourceSecondsSavedMeasured'],'speedup':report['sourceSpeedupRatio'],'pointRows':sample_count,'releaseRows':drops},sort_keys=True),flush=True)
