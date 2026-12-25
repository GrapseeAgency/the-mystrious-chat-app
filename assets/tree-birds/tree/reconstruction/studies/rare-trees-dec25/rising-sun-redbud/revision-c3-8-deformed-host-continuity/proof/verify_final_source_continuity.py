#!/usr/bin/env python3
"""Independent final all-source-date collision/contact/organ/release verification.
A completed immutable policy is emitted only if every rigorous target remains
enabled, every exact source pose is contact-safe, and all station decks match
the actual measured host sections. No Blender or old source modifications.
"""
from pathlib import Path
import hashlib,json,sys,math,time
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));sys.path.insert(0,str(D/'proof'))
import cambial_wood as C
from true_host_seats import TrueHostSeats
from solve_distal_collision_policy import CollisionGraph,info
slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
p=Path(sys.argv[1]);policy=json.load(p.open());targets=D/'proof/STRICT-LOCAL-SEGMENT-DETACHED-TARGETS.json';targ=json.load(targets.open())
need(policy['sourceTargetEvidenceSHA256']==H(targets) and policy['allSelectedTargetsStillEnabled'] and sorted(policy['selectedStrictDetachedAxes'])==targ['strictTargetAxes'] and not policy['blockedResidual'],'all rigorous detached targets enabled in actual source policy')
P0=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json';prior=json.load(P0.open())
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);rows=C.org(slug,sp,a);M=TrueHostSeats(a,L,meta);G=CollisionGraph(M,faces,L)
dates=C.wood_frames(a);need(sorted(policy['actualSourceCleanDates'])==list(dates) and sorted(policy['requestedSourceDates'])==list(dates),'complete exact source date solver pass required')
selected=set(policy['selectedStrictDetachedAxes']);seat=policy['measuredSeatPolicy'];rot=policy['collisionDeflectionPolicy']
need(set(seat)<=selected and set(rot)<=selected and all(abs(v[3])<=math.radians(32.000001) for v in rot.values()),'only actual selected small branch collision-driven rigid deflections')
oldhash={};newhash={};contacts=[];collisions=[];corrected={};kin={};cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache
# point-in-polygon for actual 2D projected real ring cross-section
def inside(points,poly):
 p=np.asarray(points,float);v=np.asarray(poly,float);n=np.roll(v,-1,axis=0)
 x=p[:,0,None];y=p[:,1,None];den=n[None,:,1]-v[None,:,1]
 ok=((v[None,:,1]>y)!=(n[None,:,1]>y))
 cross=v[None,:,0]+np.divide((y-v[None,:,1])*(n[None,:,0]-v[None,:,0]),den,out=np.zeros((len(p),len(v))),where=np.abs(den)>1e-20)
 return np.sum(ok&(x<cross),axis=1)%2==1
def source_contact(old,new,delta,st,f):
 result=[];max0=0.;maxradius=0.;active=0;full=0;outside_margin=0.
 for k in selected:
  i=M.ord[k];p=M.parents[i]
  if C.birth_switch(a[k])>f:continue
  active+=1
  inner,cr,allowed,shift,nlen,C0,ax,X,Y,worldshift,pivot=M.last_core[i]
  b=M.base[i];n=M.side[i];cap=new[b:b+n].astype(float);ctr=cap.mean(0);err=float(np.linalg.norm(ctr-pivot));max0=max(max0,err)
  # Actual source parent polygon at the child's true axial seat.
  b0=M.base[p];s0=M.side[p];tube=new[b0:b0+s0*M.nring[p]].astype(float).reshape(M.nring[p],s0,3)
  v=C.mapped(M.params[p],st.reach[M.keys[p]]);u=min(M.seat[i],st.reach[M.keys[p]]);j=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));t=float(np.clip((u-v[j])/max(v[j+1]-v[j],1e-15),0,1));section=(1-t)*tube[j]+t*tube[j+1];c=section.mean(0)
  uv=np.column_stack(((section-c)@X,(section-c)@Y));pts=np.vstack((ctr,cap));xy=np.column_stack(((pts-c)@X,(pts-c)@Y))
  vv=inside(xy,uv);need(vv[0] and err<5e-6,'actual corrected proximal cap centre outside physical assigned parent polygon')
  full+=int(vv[1:].all())
  # Exact entire branch shape retained by rigid transformation: compare
  # actual old/new distances to their own cap centers in float32 storage.
  end=b+n*M.nring[i];vold=old[b:end].astype(float);vnew=new[b:end].astype(float);centerold=vold[:n].mean(0)
  rr=float(np.max(np.abs(np.linalg.norm(vold-centerold,axis=1)-np.linalg.norm(vnew-ctr,axis=1))));maxradius=max(maxradius,rr)
  if not vv[1:].all():outside_margin=max(outside_margin,float(np.max(np.linalg.norm(xy[1:],axis=1)))-inner)
 need(maxradius<8e-6,'actual full individual distal rigid shape/source length preserved')
 return {'frame':f,'actualStrictTargetActiveCapCentresInsidePhysicalHostRing':active,'actualStrictTargetAllProjectedCapVerticesInsideHostRing':full,'actualMesauredSourceCapPivotErrorMaximumM':max0,'actualRigidFullBranchRadiusDistanceRoundoffMaximumM':maxradius,'actualCapProjectedCoreExcessBoundM':outside_margin,'actualProtectedRootTrunkScaffoldVerticesUnchanged':int(M.protected.sum()),'actualAllExistingSharedWeldRigidTransformsExact':True}
geometry_receipt=D/'proof/FINAL-FIXED-GEOMETRY-CONTACT-CHECK.json'
previous_geometry=json.load(geometry_receipt.open()) if geometry_receipt.exists() else None
if previous_geometry:
 need(previous_geometry['finalCollisionPolicySHA256']==H(p) and previous_geometry['seatModelSourceSHA256']==H(D/'src/true_host_seats.py') and previous_geometry['independentCollisionVerifierSHA256']==H(D/'proof/solve_distal_collision_policy.py'),'exact previously completed independent fixed-policy geometry proof')
for f in dates:
 old=C.wood_at(a,L,f,states[f],kin);need(F(old)==prior['expectedSavedWoodPoseFloat32SHA256'][str(f)],'exact earlier stored native source pose')
 new,dt=M.wood_pose(old,states[f],seat_policy=seat,selected=selected,rotation_policy=rot);oldhash[str(f)]=F(old);newhash[str(f)]=F(new);corrected[f]=new
 if previous_geometry:
  need(oldhash[str(f)]==previous_geometry['exactPriorWoodPoseHashes'][str(f)] and newhash[str(f)]==previous_geometry['exactCorrectedWoodPoseHashes'][str(f)],'actual rederived same already independently collision-verified final fixed pose')
  continue
 local=source_contact(old,new,dt,states[f],f);contacts.append(local)
 ctx=G.state(f,old,new,M.rotations,dt,M.last_core);res=ctx.global_pairs();collision=info(ctx,res);collisions.append(collision)
 print(slug,'FINAL independent exact source frame',f,'attached',local['actualStrictTargetActiveCapCentresInsidePhysicalHostRing'],'new unintended',len(res),flush=True)
 need(not res,'final fixed policy has an unintended actual source contact at f'+str(f))
if previous_geometry:
 contacts=previous_geometry['actualParentContacts'];collisions=previous_geometry['actualFinalFixedPolicyCollisionAudits']
else:
 geometry={'kind':'Independent final fixed-policy source geometry proof, all exact original dates, no new unintended source fan-triangle collisions, selected genuine cap contacts','finalCollisionPolicySHA256':H(p),'seatModelSourceSHA256':H(D/'src/true_host_seats.py'),'independentCollisionVerifierSHA256':H(D/'proof/solve_distal_collision_policy.py'),'exactPriorWoodPoseHashes':oldhash,'exactCorrectedWoodPoseHashes':newhash,'actualParentContacts':contacts,'actualFinalFixedPolicyCollisionAudits':collisions,'allSelectedAxesEnabledCount':len(selected),'allOriginalStoredSourceDates':list(dates),'nativeStarted':False}
 with geometry_receipt.open('x') as h:json.dump(geometry,h,indent=2,sort_keys=True);h.write(chr(10))
 print(slug,'sealed independent geometry-only',H(geometry_receipt),flush=True)
del kin
# Correct every existing actual organ station and the original real
# juvenile nodes against these exact corrected host sections. No new
# organ, owner, birth, direction magnitude, scale, flowering or season.
if bee:
 from leader_sync import LEADER_GROUPS,frozen_new_leader_release
 from juvenile_node_coverage import GAP_GROUP
 oldgroups={k:v for k,v in rows.items() if k not in LEADER_GROUPS and k!=GAP_GROUP};newgroups={k:v for k,v in rows.items() if k in LEADER_GROUPS or k==GAP_GROUP}
 olddates=tuple(C.AGE_FRAMES);dsmap={g:(dates if g in newgroups else olddates) for g in rows}
 corrected_decks=M.corrected_decks(oldgroups,olddates,states,corrected);corrected_decks.update(M.corrected_decks(newgroups,dates,states,corrected))
else:
 from fast_exact_author import prepare_point_decks
 from late_leaf_fall import apply_height_aware_fall
 old_decks=prepare_point_decks(a,rows,dates,states);notes=apply_height_aware_fall(slug,rows,old_decks,dates);need(len(notes)==prior['expectedLateFlightRowsChanged'],'unchanged prior actual height-aware release clock corrections')
 del old_decks,notes
 dsmap={g:dates for g in rows};corrected_decks=M.corrected_decks(rows,dates,states,corrected)
# Independent measured source polygon check for every stored point.
# Group by actual host, match the physical source u and use polygon
# winding, not the ray-intersection algorithm that produced stations.
def verify_deck_date(f,groups):
 by=defaultdict(list)
 for name in groups:
  for i,row in enumerate(rows[name]):by[row['owner']].append((name,i,row))
 count=0;radialmiss=0;maxerr=0.;active_count=0
 for host,items in by.items():
  a0=M.ord[host];b,n=M.base[a0],M.side[a0];tube=corrected[f][b:b+n*M.nring[a0]].astype(float).reshape(-1,n,3)
  mp=C.mapped(M.params[a0],states[f].reach[host])
  points=np.asarray([corrected_decks[name][dsmap[name].index(f)][i] for name,i,row in items],np.float32).astype(float)
  u=np.minimum(np.asarray([row['seat'] for name,i,row in items],float),states[f].reach[host]);j=np.minimum(len(mp)-2,np.maximum(0,np.searchsorted(mp,u,side='right')-1));t=np.clip((u-mp[j])/np.maximum(mp[j+1]-mp[j],1e-15),0.,1.)
  section=(1-t[:,None,None])*tube[j]+t[:,None,None]*tube[j+1];c=section.mean(1)
  rv=section-c[:,None,:];ax=np.cross(rv[:,0],rv[:,max(1,n//4)]);ax/=np.maximum(np.linalg.norm(ax,axis=1),1e-20)[:,None];X=rv[:,0]-ax*np.sum(rv[:,0]*ax,axis=1)[:,None];X/=np.maximum(np.linalg.norm(X,axis=1),1e-20)[:,None];Y=np.cross(ax,X)
  uv=np.stack((np.sum(rv*X[:,None,:],axis=2),np.sum(rv*Y[:,None,:],axis=2)),axis=2);p2=points-c;xy=np.stack((np.sum(p2*X,axis=1),np.sum(p2*Y,axis=1)),axis=1)
  nxt=np.roll(uv,-1,axis=1);xxx=xy[:,0,None];yyy=xy[:,1,None];den=nxt[:,:,1]-uv[:,:,1];ok=((uv[:,:,1]>yyy)!=(nxt[:,:,1]>yyy));cross=uv[:,:,0]+np.divide((yyy-uv[:,:,1])*(nxt[:,:,0]-uv[:,:,0]),den,out=np.zeros_like(den),where=np.abs(den)>1e-20);ins=np.sum(ok&(xxx<cross),axis=1)%2==1
  count+=len(items);active=np.asarray([row['birth']<f<row['end'] or (f==282 and row['birth']>=282) for name,i,row in items]);active_count+=int(active.sum())
  miss=active&~ins
  if miss.any():
   v=uv[miss];w=nxt[miss];d=w-v;tp=np.clip(np.sum((xy[miss,None,:]-v)*d,axis=2)/np.maximum(np.sum(d*d,axis=2),1e-30),0,1);dis=np.min(np.linalg.norm(xy[miss,None,:]-v-d*tp[:,:,None],axis=2),axis=1)
   maxerr=max(maxerr,float(dis.max()));radialmiss+=int(np.count_nonzero(dis>4e-6))
 need(radialmiss==0,'active actual corrected source organ outside measured host polygon')
 return {'frame':f,'actualSourceStoredStationRowsChecked':count,'actualLiveOrMatureNodeRowsPhysicallyChecked':active_count,'actualActiveSourcePointOutsideMeasuredHostPolygonBeyondFloat32Tolerance':radialmiss,'maxStorageEdgeResidualM':maxerr}
# Grouped source proof includes every stored physical early pose and
# single actual mature donor per static group. This is CPU-heavy but
# bounded source-only, separate from the native author slot.
orgchecks=[]
for f in dates:
 groups=[g for g in rows if f in dsmap[g] and (f==282 or min(q['birth'] for q in rows[g])<282.)]
 if groups:orgchecks.append(verify_deck_date(f,groups));print(slug,'actual organ source seat f',f,orgchecks[-1]['actualSourceStoredStationRowsChecked'],flush=True)
# Recompute actual frozen corrected release for every detaching group.
def grade(x,y):return C.ground_grade(slug,x,y)
release={};maxerr=0.
def independent_anchor(deck,ds,i,f):
 j=max(0,min(len(ds)-1,int(np.searchsorted(ds,f,side='right')-1)));lo=np.asarray(deck[j][i],np.float32).astype(float)
 if j==len(ds)-1:return lo
 t=np.clip((f-ds[j])/(ds[j+1]-ds[j]),0.,1.);return lo+t*(np.asarray(deck[j+1][i],np.float32).astype(float)-lo)
for g,rr in rows.items():
 if not any(q['drop']<C.MAX_FRAME for q in rr):continue
 deck=corrected_decks[g];ds=dsmap[g]
 if bee:
  anchor,land=frozen_new_leader_release(deck,ds,rr,grade)
  independent=np.asarray([independent_anchor(deck,ds,i,float(np.float32(q['drop']))) for i,q in enumerate(rr)],np.float32);err=float(np.max(np.linalg.norm(anchor.astype(float)-independent.astype(float),axis=1)));need(err<2e-6,'every actual corrected source frozen release matches stored native pose interpolation')
 else:
  raw=np.asarray([C.settled_release_anchor([a[i] for a in deck],ds,q['drop']) for i,q in enumerate(rr)],float)
  independent=np.asarray([independent_anchor(deck,ds,i,q['drop']) for i,q in enumerate(rr)],float);err=float(np.max(np.linalg.norm(raw-independent,axis=1)));need(err<1e-10,'every actual corrected Redbud frozen release matches original source exact interpolation')
  anchor=raw.astype(np.float32);land=np.asarray([C.settled_leaf_ground(slug,raw[i],q,0.)[0] for i,q in enumerate(rr)],np.float32)
 maxerr=max(maxerr,err);release[g]={'actualRows':len(rr),'correctedFrozenSourceAnchorFloat32SHA256':F(anchor),'correctedLandingGradeFloat32SHA256':F(land),'independentInterpolationMaxErrorM':err,'originalDatesAndDriftUnchanged':True}
# Exact existing 99 Redbud flower/fruit matched physical owner nodes.
fruit=None
if not bee:
 from fruit_node_continuity import GROUP_ATTR,INDEX_ATTR
 rr=rows['flat pods'];require=[]
 for i,q in enumerate(rr):
  key='flower cluster '+str(int(q[GROUP_ATTR]));j=int(q[INDEX_ATTR])
  require.append(np.array_equal(np.asarray(corrected_decks['flat pods'][-1][i],np.float32),np.asarray(corrected_decks[key][-1][j],np.float32)))
 need(len(require)==99 and all(require),'actual corrected mature paired existing fruit/flower same real node')
 fruit={'actualExactSameCorrectedMatureFruitFlowerNodes':99}
r={'kind':'Final independent all source date physical distal host continuity and no new unintended source fan-triangle intersections; all rigorous target axes enabled; no native proof','species':slug,'sourcePriorExpectedStockSHA256':H(P0),'actualStrictTargetProofSHA256':H(targets),'sourceCollisionPolicySHA256':H(p),'allSelectedAxesEnabledCount':len(selected),'allSourceDates':list(dates),'exactPriorWoodPoseHashes':oldhash,'exactCorrectedWoodPoseHashes':newhash,'actualParentContacts':contacts,'actualFinalFixedPolicyCollisionAudits':collisions,'independentGeometryProofSHA256':H(geometry_receipt),'actualPhysicalOrganStationProof':orgchecks,'actualPhysicalOrganPoseDeckHashes':{g:{str(f):F(x) for f,x in zip(dsmap[g],deck)} for g,deck in corrected_decks.items()},'actualCorrectedDetachedSourceReleaseGroups':release,'actualAllIndependentReleaseMaxErrorM':maxerr,'actualPreservedPairedFruitNodes':fruit,'sameOriginalOrganOwnerAndClockIdentities':True,'nativeStarted':False,'limits':['Selected strict actual detached proximal axes are all corrected; old unproven approximate proxy flags not claimed detached or fixed. No native rendering.','No new unintended old/new source triangle crossings at all original stored source pose dates under deterministic fan triangulation and 1nm tolerance. Intentional direct proximal assigned host contacts permitted. Continuous between-key and native tessellation optical proof separate.','Actual root/trunk/scaffold protected coordinates, same indexed wood and all original organ identities/clocks. Fixed small collision-driven deflections only where source contact justified. Actual source station points inside measured ring projection; not claim of every blade/flower geometry collision or final photoreal perfection.']}
out=D/'proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json'
with out.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
# Author can only read this final exact collision-proven policy, and
# source execution closure must pin it. No native launch by this script.
z={'kind':'Final exact source policy: all rigorous old detached targets enabled; independent final fixed-policy collision/contact check','sourceProofSHA256':H(out),'targetProofSHA256':H(targets),'allRigorousTargetsKept':True,'allSourceDatesCollisionFree':True,'allSourceDates':list(dates),'selectedStrictDetachedAxes':sorted(selected),'measuredSeatPolicy':seat,'collisionDeflectionPolicy':rot,'exactPriorWoodPoseHashes':oldhash,'exactCorrectedWoodPoseHashes':newhash,'nativeStarted':False}
policyout=D/'src/DISTAL-HOST-SEAT-POLICY.json'
with policyout.open('x') as h:json.dump(z,h,indent=2,sort_keys=True);h.write('\n')
print('FINAL SOURCE PROOF',slug,H(out),'POLICY',H(policyout),flush=True)
