#!/usr/bin/env python3
"""Source pilot for actual C2.7 windy cap failure with exact rest unchanged."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path[:0]=[str(D/'src'),str(Q),str(D/'actual-c27-stock-failure-source-diagnosis-v1')]
import cambial_wood as C
from true_host_seats import TrueHostSeats
from host_wind_routes import HostWindRoutes,deformed,route_residual
from audit_actual_c27_mature_wind_sweep import groups,margin,sweep
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
wpath=D/'actual-c27-stock-failure-source-diagnosis-v1/ACTUAL-C27-MATURE-WIND-SOURCE-SWEEP.json';need(H(wpath)=='0945be6049500b611723dc01a8baba520e02bd39c98b1b3d2e3f0ca80398bfd2','exact source all mature wind defect');W=J(wpath)
E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');need(H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==E['policySHA256'],'exact prior source measured host geometry')
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);R=HostWindRoutes(a,L,meta,[q0['axis'] for q0 in W['allPotentialOutsideAxes']]);rows=C.org('copper-beech',sp,a);selected=set(pol['selectedStrictDetachedAxes'])
states={f:C.roots_at(a,f) for f in (1,282)};p={};controls={}
for f,st in states.items():
 raw=C.wood_at(a,L,f,st);need(F(raw)==pol['exactPriorWoodPoseHashes'][str(f)],'old source original key');p[f],_=M.wood_pose(raw,st,pol['measuredSeatPolicy'],selected,pol['collisionDeflectionPolicy']);need(F(p[f])==pol['exactCorrectedWoodPoseHashes'][str(f)],'actual native current prior corrected wood exact unchanged')
 controls[f]=R.control(p[f],st)
rows0=E['actualSelectedTargetNativeSampleWitnesses']['282'];q=R.source_targets(states[282]);need(all(v in rows0 for v in q),'same exact first measured current native cap ring witnesses')
idx,G=groups(rows0);v=(p[1][idx]+(p[282][idx]-p[1][idx])).astype('<f4');control=(controls[1]+(controls[282]-controls[1])).astype('<f4');rr=R.wood_route[idx]
oldS,old=sweep(p[1],p[282],rows0);need(int(np.count_nonzero(old<-4e-6))==611,'exact failure source mature wind reproduced')
A=[];delta=[]
for f in range(282,673):
 z=deformed(v,rr,control,f);A.append(margin(G,z.astype(float),len(rows0)));delta.append(route_residual(control,f))
A=np.array(A);delta=np.array(delta);bad=A<-4e-6
out={'kind':'Exact C2.7 rest/source preserved, repaired dynamic true host wind residual source arithmetic mature pilot only; no Blender','sourceManifestSHA256':E['sourceManifestSHA256'],'priorWindSweepSHA256':H(wpath),'routeModuleSHA256':H(Q/'host_wind_routes.py'),'exactUnchangedMatureWoodSourceSHA256':F(p[282]),'actualRouteTargetSourceAxes':list(R.targets),'actualFullDescendantWoodAxisRoutes':{k:v for k,v in R.routes.items() if v},'actualAffectedWoodVerticesByRoute':{str(i):int(np.count_nonzero(R.wood_route==i)) for i in range(1,6)},'actualAffectedOrganRowsByGroupAndRoute':{g:{str(i):int(np.count_nonzero(R.organ_route(r)==i)) for i in range(1,6)} for g,r in rows.items() if np.any(R.organ_route(r))},'actualExactControlMeshPoseHashes':{str(f):F(v0) for f,v0 in controls.items()},'actualControlPoints':len(control),'matureIntegerFrames':[282,672],'allOriginalSelectedCapSourceFramePairs':int(A.size),'priorOutsidePairs':611,'newPotentialOutsidePairs':int(np.count_nonzero(bad)),'newMinimumProjectedMarginM':float(A.min()),'maximumDynamicPhysicalTranslationM':float(np.max(np.linalg.norm(delta.reshape(-1,3),axis=1))),'newStrictlyPositiveAllMatureSourceMargins':bool(A.min()>0.),'remainingPotentialOutsideAxes':[rows0[i]['axis'] for i in np.flatnonzero(bad.any(0))],'nativeStarted':False,'limit':'Current exact original native source f282 rest geometry unchanged. Emulation uses same source relative shape and single-precision node arithmetic through each source frame. Separate all-date source and exact native reopen required; no optical claim.'}
p=Q/'MATURE-HOST-ANCHORED-WIND-SOURCE-PILOT.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write(chr(10))
print('RESULT',out['newPotentialOutsidePairs'],out['newMinimumProjectedMarginM'],out['maximumDynamicPhysicalTranslationM'],H(p),flush=True)
print('routes',out['actualFullDescendantWoodAxisRoutes'],'org',out['actualAffectedOrganRowsByGroupAndRoute'],flush=True)
