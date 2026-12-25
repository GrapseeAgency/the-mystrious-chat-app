#!/usr/bin/env python3
"""Pure source parity using the stock Blender distribution's standalone Python.
No bpy import, Blender process, render, scene save or previous-source write.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
slug=D.parent.name;bee=slug=='copper-beech'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
p=D/'src/DISTAL-HOST-SEAT-POLICY.json';q=D/'proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json';policy=json.load(p.open());proof=json.load(q.open());need(policy['sourceProofSHA256']==H(q) and policy['allSourceDatesCollisionFree'] and policy['allRigorousTargetsKept'],'exact final independently verified source policy')
need(sys.version_info[:2]==(3,11) and np.__version__=='1.24.3','actual signed stock runtime bundled Python/Numpy source parity')
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);rows=C.org(slug,sp,a);model=TrueHostSeats(a,L,meta);dates=C.wood_frames(a)
need(list(dates)==policy['allSourceDates'],'exact all physical source pose dates')
cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache;kin={};corrected={}
for f in dates:
 old=C.wood_at(a,L,f,states[f],kin);need(F(old)==policy['exactPriorWoodPoseHashes'][str(f)],'bundled prior native-matched source hash mismatch')
 new,_=model.wood_pose(old,states[f],policy['measuredSeatPolicy'],set(policy['selectedStrictDetachedAxes']),policy['collisionDeflectionPolicy'])
 need(F(new)==policy['exactCorrectedWoodPoseHashes'][str(f)],'bundled corrected exact source wood hash mismatch f'+str(f));corrected[f]=new
del kin
if bee:
 from leader_sync import LEADER_GROUPS,frozen_new_leader_release
 from juvenile_node_coverage import GAP_GROUP
 oldgroups={k:v for k,v in rows.items() if k not in LEADER_GROUPS and k!=GAP_GROUP};newgroups={k:v for k,v in rows.items() if k in LEADER_GROUPS or k==GAP_GROUP};ds0=tuple(C.AGE_FRAMES)
 ds={g:(dates if g in newgroups else ds0) for g in rows};deck=model.corrected_decks(oldgroups,ds0,states,corrected);deck.update(model.corrected_decks(newgroups,dates,states,corrected))
else:
 from fast_exact_author import prepare_point_decks
 from late_leaf_fall import apply_height_aware_fall
 old_deck=prepare_point_decks(a,rows,dates,states);apply_height_aware_fall(slug,rows,old_deck,dates);del old_deck
 ds={g:dates for g in rows};deck=model.corrected_decks(rows,dates,states,corrected)
count=0
for g,poses in deck.items():
 for f,x in zip(ds[g],poses):
  need(F(x)==proof['actualPhysicalOrganPoseDeckHashes'][g][str(f)],'bundled exact measured physical organ source pose differs '+g+' f'+str(f));count+=1
def grade(x,y):return C.ground_grade(slug,x,y)
rnum=0
for g,rr in rows.items():
 if g not in proof['actualCorrectedDetachedSourceReleaseGroups']:continue
 if bee:anchor,land=frozen_new_leader_release(deck[g],ds[g],rr,grade)
 else:
  anchor0=np.asarray([C.settled_release_anchor([x[i] for x in deck[g]],ds[g],q['drop']) for i,q in enumerate(rr)],float)
  anchor=anchor0.astype(np.float32);land=np.asarray([C.settled_leaf_ground(slug,anchor0[i],q,0.)[0] for i,q in enumerate(rr)],np.float32)
 v=proof['actualCorrectedDetachedSourceReleaseGroups'][g];need(F(anchor)==v['correctedFrozenSourceAnchorFloat32SHA256'] and F(land)==v['correctedLandingGradeFloat32SHA256'],'bundled exact measured frozen release/grade mismatch '+g);rnum+=len(rr)
out={'kind':'Actual stock distribution bundled standalone Python source equality to independently verified final corrected source policy; no native Blender run','actualPythonVersion':sys.version.split()[0],'actualNumpyVersion':np.__version__,'actualStandalonePythonBinarySHA256':H(Path(sys.executable)),'sourcePolicySHA256':H(p),'sourceProofSHA256':H(q),'actualAllPriorAndNewWoodPoseFloat32HashesMatch':len(dates),'actualAllMeasuredOrganStoredPointDeckFloat32HashesMatch':count,'actualAllCorrectedFrozenReleaseAndGradeRowsMatch':rnum,'actualNativeStarted':False}
with (D/'proof'/'BUNDLED-PYTHON-SOURCE-PARITY.json').open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps(out,sort_keys=True))
