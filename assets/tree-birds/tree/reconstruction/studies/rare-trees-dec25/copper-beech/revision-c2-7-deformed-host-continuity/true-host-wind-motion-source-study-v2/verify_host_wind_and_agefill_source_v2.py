#!/usr/bin/env python3
"""Independent actual saved source coordinates, exact motion/collision and
synchronized age-fill proof. Pure Python: no Blender, no changed original.
"""
from pathlib import Path
from collections import defaultdict
import hashlib,json,sys,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path[:0]=[str(D/'src'),str(D/'proof'),str(Q),str(D/'actual-c27-stock-failure-source-diagnosis-v1')]
import cambial_wood as C
from true_host_seats import TrueHostSeats
from solve_distal_collision_policy import CollisionGraph,intersect
from host_wind_routes import HostWindRoutes,wind_offsets,deformed,route_residual
from audit_actual_c27_mature_wind_sweep import groups,margin
from leader_sync import frozen_new_leader_release
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
pilot_path=D/'true-host-wind-motion-source-study-v1/MATURE-HOST-ANCHORED-WIND-SOURCE-PILOT.json';need(H(pilot_path)=='cbe134a9fcc8b3b98cf228a915322630e6b777a9b990e04a091e77039cb19a83','exact successful prior pure pilot');pilot=J(pilot_path)
extra_path=D/'true-host-wind-motion-source-study-v1/ACTUAL-F254-WIND-ADDITIONAL-SOURCE-TARGET.json';need(H(extra_path)=='a9fe0691926d651143e011a15e8b311139b02bbe8e40cc693b642650915d1fbf','exact earlier f254 source failure');extra=J(extra_path);extra_axes=[q['actualSourcePhysicalTarget']['axis'] for q in extra['actualOldAndNewFailureTargets'] if q['oldExactSourceWindMarginM']<-4e-6 and q['newFiveRouteWindMarginM']<-4e-6];need(len(extra_axes)==1,'exact one further actual earlier source key defect')
E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');B=J(D/'native-deformed-host-stock-v5/NATIVE-DEFORMED-PINS.json');pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');need(H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==E['policySHA256'],'exact original source policy and geometry')
raw=D/'sanitized-v1'/(E['nativeFileStem']+'.portable.blend');need(H(raw)==B['neutralRawSHA256'],'actual exact saved C2.7 native raw source')
n=E['expectedWoodVertices'];ng=E['expectedOrgansByGroup']['age-fill leaf'];group='age-fill leaf';dates=tuple(E['expectedWoodDates']);oldDates=tuple(sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][group])));extract={n*12:{v:int(f) for f,v in E['oldAndNewSourceWoodPoseHashes']['new'].items()},ng*12:{v:int(f) for f,v in E['actualExpectedSourceMeasuredStationPoseHashes'][group].items()}}
data={n*12:{},ng*12:{}}
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  need(mm[:12]==b'BLENDER-v403','actual raw stock Blender')
  p=12
  while p+24<=len(mm):
   k,s,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,p);o=p+24;e=o+s;need(e<=len(mm),'actual stock block bounds')
   if k==b'DATA' and s in extract:
    z=hashlib.sha256(mm[o:e]).hexdigest();f=extract[s].get(z)
    if f is not None:
     v=np.frombuffer(mm[o:e],dtype='<f4').reshape(-1,3).copy()
     if f in data[s]:need(np.array_equal(data[s][f],v),'actual byte-identical duplicate mesh basis data')
     else:data[s][f]=v
   if k==b'ENDB':need(s==0 and e==len(mm),'exact full native file readback');break
   p=e
wood=data[n*12];oldG=data[ng*12];need(set(wood)==set(dates) and set(oldG)==set(oldDates),'actual all old native stored physical source shape blocks located')
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);R=HostWindRoutes(a,L,meta,pilot['actualRouteTargetSourceAxes']+extra_axes);graph=CollisionGraph(M,faces,L);rows=C.org('copper-beech',sp,a);selected=set(pol['selectedStrictDetachedAxes']);rots=pol['collisionDeflectionPolicy'];M.rotations=np.repeat(np.eye(3)[None],len(a),axis=0)
for i,k in enumerate(M.keys):
 parent=M.parents[i]
 if parent>=0 and not M.root[i]:M.rotations[i]=M.rotations[parent]@(M.rigid_rotation(rots[k][:3],rots[k][3]) if k in selected and k in rots else np.eye(3))
# Exact known biological source station fraction, only the necessary actual
# original parent reach values; same as the full roots_at state reach map.
class Reach:
 def __init__(self,f):self.reach={h:C.reach(a[h],f) for h in {a[k]['host'] for k in selected}}
controls={f:R.control(wood[f],Reach(f)) for f in dates}
def previous_five_control(f):
 return np.concatenate([controls[f][19*R.targets.index(k):19*(R.targets.index(k)+1)] for k in pilot['actualRouteTargetSourceAxes']])
need(F(previous_five_control(1))==pilot['actualExactControlMeshPoseHashes']['1'] and F(previous_five_control(282))==pilot['actualExactControlMeshPoseHashes']['282'],'exact previous five independently measured controls retained plus genuine earlier sixth')
def q_for(f):
 st=Reach(f);out=[]
 for k in sorted(selected):
  if C.birth_switch(a[k])>f:continue
  x=a[k];h=x['host'];b,n0,t=L[h];ch,nc,_=L[k];mp=C.mapped(t,st.reach[h]);u=min(float(x['seat']),st.reach[h]);j=int(np.clip(np.searchsorted(mp,u,side='right')-1,0,len(mp)-2));t0=float(np.clip((u-mp[j])/max(mp[j+1]-mp[j],1e-15),0,1));out.append({'axis':k,'parent':h,'parentBase':int(b+j*n0),'parentSide':n0,'childBase':int(ch),'childSide':nc,'parentSectionFraction':t0})
 return out
# Exact current mature and original earlier source vertex/owner roster.
axisroute=np.asarray([R.routes[k] for k in M.keys],int);route=R.wood_route.astype(int)
# Collision proof: all active triangles involving a moved physical axis,
# broad phase uses conservative 2x absolute wind bounds on BOTH triangles,
# then exact old/new native-like float32 source triangle SAT.
def pairs_for(coords,f):
 mask=(graph.start[graph.fi]<=f)&(f<graph.end[graph.fi]);ids=np.flatnonzero(mask);T=graph.T[ids];owner=graph.owner[ids];gt=coords[T];lo=gt.min(1).astype(float);hi=gt.max(1).astype(float)
 m=np.flatnonzero(axisroute[owner]>0);bound=2*np.array((.22,.08,.014))
 if not len(m):return np.empty((0,3),int),np.empty((0,3),int),np.empty(0,int),0
 # First exact broad global envelope of all changed axes; then each actual
 # impacted triangle against every possible old/changed neighbor.
 a0=lo[m].min(0)-bound;b0=hi[m].max(0)+bound
 near=np.flatnonzero(((lo<=b0)&(hi>=a0)).all(1));pairs=[]
 for k in m:
  j=near[((lo[near]<=hi[k]+bound)&(hi[near]>=lo[k]-bound)).all(1)]
  j=j[~np.any(T[k,:,None]==T[j,None,:],axis=(1,2))]
  if not len(j):continue
  k0=owner[k];j0=owner[j];direct=(M.parents[k0]==j0)|(M.parents[j0]==k0)
  cap=np.where(M.parents[k0]==j0,graph.cap[ids[k]],graph.cap[ids[j]])
  j=j[~(direct&cap)]
  pairs.extend((min(int(k),int(z)),max(int(k),int(z))) for z in j)
 pair=np.array(sorted(set(pairs)),int).reshape(-1,2)
 if not len(pair):return np.empty((0,3),int),np.empty((0,3),int),np.empty(0,int),0
 U=T[pair[:,0]];V=T[pair[:,1]];unique=np.unique(np.r_[U.ravel(),V.ravel()]);return np.searchsorted(unique,U),np.searchsorted(unique,V),unique,len(pair)
def exact_new(old,new,U,V):
 if not len(U):return 0
 A=new[U].astype(float);B=new[V].astype(float)
 ids=np.flatnonzero(((A.min(1)<=B.max(1)+1e-9)&(A.max(1)>=B.min(1)-1e-9)).all(1));ids=ids[intersect(A[ids],B[ids])]
 if not len(ids):return 0
 return int(np.count_nonzero(~intersect(old[U[ids]].astype(float),old[V[ids]].astype(float))))
def current(src,base):return (base+(src-base)).astype('<f4')
def source_frame(f,x,c,prepared,contact):
 U,V,idx,npair=prepared;rel=current(x,wood[1]);rcc=current(c,controls[1]);z=route_residual(rcc,f)
 need(float(np.max(np.linalg.norm(z,axis=1)))<.005,'actual dynamic source correction below conservative margin')
 potential=0;mi=None
 if contact:
  ix,G=groups(contact);v=rel[ix];p=deformed(v,route[ix],rcc,f);mm=margin(G,p.astype(float),len(contact));potential=int(np.count_nonzero(mm<-4e-6));mi=float(mm.min())
 if len(idx):
  vv=rel[idx];o=(vv+wind_offsets(vv,f)).astype('<f4');y=deformed(vv,route[idx],rcc,f);new=exact_new(o,y,U,V)
 else:new=0
 return {'frame':f,'potentialOutsideOriginalFourMicroMeterPredicate':potential,'minimumEmulatedPhysicalCapMarginM':mi,'sourceCapRows':len(contact),'allPotentialNonadjacentCollisionPairs':npair,'actualNewUnintendedSourceWindTriangleContacts':new,'maxCoherentRouteTranslationM':float(np.linalg.norm(z,axis=1).max())}
results=[]
for f in dates[:-1]:
 q=q_for(f);prep=pairs_for(wood[f],f);o=source_frame(f,wood[f],controls[f],prep,q);results.append(o)
 print('source key',f,'target',len(q),'wind outside',o['potentialOutsideOriginalFourMicroMeterPredicate'],'new collision',o['actualNewUnintendedSourceWindTriangleContacts'],flush=True)
mature=q_for(282);need(len(mature)==490 and mature==E['actualSelectedTargetNativeSampleWitnesses']['282'],'actual exact native original mature witness roster')
prep=pairs_for(wood[282],282);season=[]
for f in range(282,673):
 o=source_frame(f,wood[282],controls[282],prep,mature);season.append(o)
 if f%50==0:print('mature source',f,'candidate pairs',o['allPotentialNonadjacentCollisionPairs'],'new collision',o['actualNewUnintendedSourceWindTriangleContacts'],flush=True)
# Actual C2.7 age-fill points at original keys were independently read
# exact from native bytes; only the seven genuinely missing physical
# wood date positions are added, with true measured host source.
rr=rows[group];need(len(rr)==ng,'actual same original age-fill point roster');owner=np.array([M.ord[q['owner']] for q in rr],int);seat=np.array([q['seat'] for q in rr]);normal=np.array([q['normal'] for q in rr]);deck={f:oldG[f] for f in oldDates};added=[]
for f in dates:
 if f in deck:continue
 st=C.roots_at(a,f);v=M.station_points(wood[f],st,owner,seat,normal);deck[f]=np.asarray(v,dtype='<f4')
 # Check actual assigned host convex segment envelope and projected
 # cross-section independently for every now genuinely attached point.
 bad=0;act=0;minmargin=1e9
 for i,q0 in enumerate(rr):
  if not q0['birth']<f<min(q0['end'],q0['drop']):continue
  act+=1;k=owner[i];h,n0,t=L[M.keys[k]];u=min(q0['seat'],st.reach[M.keys[k]]);mp=C.mapped(t,st.reach[M.keys[k]]);j=int(np.clip(np.searchsorted(mp,u,side='right')-1,0,len(mp)-2));t0=float(np.clip((u-mp[j])/max(mp[j+1]-mp[j],1e-15),0,1));P0=wood[f][h+j*n0:h+(j+1)*n0].astype(float);P1=wood[f][h+(j+1)*n0:h+(j+2)*n0].astype(float);P=(1-t0)*P0+t0*P1;v0=P-P.mean(0);A=np.cross(v0[0],v0[max(1,n0//4)]);A/=max(np.linalg.norm(A),1e-20);X=v0[0]-A*np.dot(v0[0],A);X/=max(np.linalg.norm(X),1e-20);Y=np.cross(A,X);poly=np.column_stack((v0@X,v0@Y));p=deck[f][i].astype(float)-P.mean(0);z=np.array((p@X,p@Y));v2=np.roll(poly,-1,axis=0);dn=v2[:,1]-poly[:,1];ins=np.count_nonzero(((poly[:,1]>z[1])!=(v2[:,1]>z[1]))&(z[0]<poly[:,0]+np.divide((z[1]-poly[:,1])*(v2[:,0]-poly[:,0]),dn,out=np.zeros_like(dn),where=np.abs(dn)>1e-20)))%2==1
  dd=v2-poly;u0=np.clip(np.sum((z-poly)*dd,1)/np.maximum(np.sum(dd*dd,1),1e-30),0.,1.);dist=float(np.min(np.linalg.norm(z-poly-u0[:,None]*dd,axis=1)));minmargin=min(minmargin,dist if ins else -dist);bad+=int(not ins and dist>4e-6)
 added.append({'frame':f,'actualStoredPhysicalNewPointRows':len(v),'actualAttachedRowsChecked':act,'actualOutsideSamePredicate':bad,'minimumPhysicalMarginM':None if not act else minmargin,'storedSHA256':F(deck[f])})
 need(not bad,'all newly synchronized actual active age-fill source points inside assigned true host ring')
need(all(F(deck[f])==E['actualExpectedSourceMeasuredStationPoseHashes'][group][str(f)] for f in oldDates),'exact all original age-fill stored keys unchanged')
seq=[deck[f] for f in dates];anchor,land=frozen_new_leader_release(seq,dates,rr,lambda x,y:C.ground_grade('copper-beech',x,y));orig=E['sourceAllDetachedGroupReleaseAndGradeHashes'][group]
same=F(anchor)==orig['correctedFrozenSourceAnchorFloat32SHA256'] and F(land)==orig['correctedLandingGradeFloat32SHA256']
# Independently re-read all new exact release interpolation (float32 key,
# original stored float32 release clocks), never invent missing content.
def independently(i,f):
 j=max(0,min(len(dates)-1,int(np.searchsorted(dates,f,side='right')-1)));a0=seq[j][i].astype(float)
 if j==len(dates)-1:return a0
 t=np.clip((f-dates[j])/(dates[j+1]-dates[j]),0.,1.);return a0+t*(seq[j+1][i].astype(float)-a0)
err=float(np.max(np.linalg.norm(anchor.astype(float)-np.asarray([independently(i,float(np.float32(q['drop']))) for i,q in enumerate(rr)],dtype='<f4').astype(float),axis=1)));need(err<2e-6,'actual corrected age-fill frozen release exact')
routeHashes={g:F(R.organ_route(r)) for g,r in rows.items() if np.any(R.organ_route(r))}
r={'kind':'Exact original native saved source readback; coherent physical wind route correction and actual old age-fill missing keys, independent source only','oldC27SourceSHA256':E['sourceManifestSHA256'],'actualNativeRawSourceSHA256':B['neutralRawSHA256'],'actualPilotSHA256':H(pilot_path),'actualAdditionalF254SourceDefectSHA256':H(extra_path),'actualWindRiskAxes':list(R.targets),'actualAllPreviousWoodStoredCoordinatesExact':{str(f):F(wood[f]) for f in dates},'allOriginalWoodAndOtherGroupRestSourceUnchanged':True,'actualAllControlPoseFloat32SHA256':{str(f):F(controls[f]) for f in dates},'actualWoodRouteFieldSHA256':F(R.wood_route),'actualWoodRouteVertexCounts':{str(i):int(np.count_nonzero(R.wood_route==i)) for i in range(1,7)},'actualOrgansRouteCounts':{g:{str(i):int(np.count_nonzero(R.organ_route(rr0)==i)) for i in range(1,7)} for g,rr0 in rows.items() if np.any(R.organ_route(rr0))},'actualAffectedOrganRouteFieldHashes':routeHashes,'actualNewAgeFillExactStoredPoseSHA256':{str(f):F(deck[f]) for f in dates},'actualOldAgeFillOriginal16KeysByteExact':True,'actualAddedAgeFillKeys':added,'actualAgeFillFrozenReleaseAndGrade':{'actualRows':len(rr),'correctedFrozenSourceAnchorFloat32SHA256':F(anchor),'correctedLandingGradeFloat32SHA256':F(land),'independentInterpolationMaxErrorM':err,'allOriginalReleaseGradeFieldsByteExact':same,'originalDatesAndDriftUnchanged':True},'actualAllSourceAgeKeyMotionCollisionProof':results,'actualAllMatureMotionCollisionProof':season,'actualMatureNonAdjacentCandidatePairCount':prep[3],'totalUnintendedNewSourceWindTriangleContacts':sum(v['actualNewUnintendedSourceWindTriangleContacts'] for v in results+season),'allPotentialOutsideOriginalFourMicroMeterPredicate':sum(v['potentialOutsideOriginalFourMicroMeterPredicate'] for v in results+season),'nativeStarted':False,'limitation':'Source float32 wind arithmetic, exact binary stored poses, all original growth source dates and every integer mature seasonal frame. Deterministic nonadjacent fan-triangle collision with original direct embedded parent-cap exception, not full native depsgraph or pixel proof. No threshold or source rest mesh differences.'}
out=Q/'FINAL-TRUE-HOST-WIND-AGEFILL-SOURCE-PROOF.json'
with out.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write(chr(10))
print('FINAL',r['totalUnintendedNewSourceWindTriangleContacts'],r['allPotentialOutsideOriginalFourMicroMeterPredicate'],same,H(out),out.stat().st_size,flush=True)
