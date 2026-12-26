#!/usr/bin/env python3
"""Independent actual saved source coordinates, exact motion/collision and
synchronized age-fill proof. Pure Python: no Blender, no changed original.
"""
from pathlib import Path
from collections import defaultdict
import hashlib,json,sys,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;CURRENT=Q.parent;D=CURRENT.parent/'revision-c2-7-deformed-host-continuity'
sys.path[:0]=[str(D/'src'),str(D/'proof'),str(CURRENT/'src'),str(D/'actual-c27-stock-failure-source-diagnosis-v1')]
import cambial_wood as C
from true_host_seats import TrueHostSeats
from host_wind_routes import HostWindRoutes,wind_offsets,deformed,route_residual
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
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);R=HostWindRoutes(a,L,meta,pilot['actualRouteTargetSourceAxes']+extra_axes);rows=C.org('copper-beech',sp,a);selected=set(pol['selectedStrictDetachedAxes']);rots=pol['collisionDeflectionPolicy'];M.rotations=np.repeat(np.eye(3)[None],len(a),axis=0)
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


from host_wind_routes import wind_offsets
E2=J(Q/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json');rr=rows[group];own=np.asarray([M.ord[q['owner']] for q in rr]);seat=np.asarray([q['seat'] for q in rr]);normal=np.asarray([q['normal'] for q in rr]);out=[]
for t in E2['actualIndividuallyCorrectedAgeFillNativeTargets']:
 f=t['frame'];i=t['originalRow'];st=C.roots_at(a,f);v=np.asarray(M.station_points(wood[f],st,own,seat,normal),dtype='<f4');need(F(v)==E2['actualExpectedSourceMeasuredStationPoseHashes'][group][str(f)],'exact corrected source actual agefill')
 p=(v+wind_offsets(v,f))[i].astype(float);x=(wood[f]+wind_offsets(wood[f],f)).astype(float);b,n=t['parentBase'],t['parentSide'];u=t['parentSectionFraction'];P0=x[b:b+n]*(1-u)+x[b+n:b+2*n]*u;C0=P0.mean(0);R=P0-C0;A=np.cross(R[0],R[max(1,n//4)]);A/=np.linalg.norm(A);X=R[0]-A*(R[0]@A);X/=np.linalg.norm(X);Y=np.cross(A,X);P=np.array(((p-C0)@X,(p-C0)@Y));poly=np.column_stack((R@X,R@Y));v2=np.roll(poly,-1,axis=0);dn=v2[:,1]-poly[:,1];ok=((poly[:,1]>P[1])!=(v2[:,1]>P[1]));ins=np.count_nonzero(ok&(P[0]<poly[:,0]+np.divide((P[1]-poly[:,1])*(v2[:,0]-poly[:,0]),dn,out=np.zeros(n),where=np.abs(dn)>1e-20)))%2==1
 dd=v2-poly;u0=np.clip(np.sum((P-poly)*dd,1)/np.maximum(np.sum(dd*dd,1),1e-30),0,1);dist=float(np.min(np.linalg.norm(P-poly-u0[:,None]*dd,axis=1)))
 out.append({'frame':f,'row':i,'actualOriginalHost':t['actualOwner'],'sourcePhysicalWindPredicateMarginM':dist if ins else -dist,'sameSourceStrictThresholdM':4e-6})
 need(ins or dist<4e-6,'source actual corrected age-fill wind position still outside physically measured native-like host')
r={'kind':'Independent source native-like wind predicate of two actually corrected age-fill instance bases before actual native readback','actualExactPriorNativeSourceRawSHA256':B['neutralRawSHA256'],'sourceExpectationSHA256':H(Q/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json'),'witnesses':out,'nativeStarted':False}
p=Q/'SOURCE-AGEFILL-WIND-CONTACT-PREFLIGHT.json'
with p.open('x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write(chr(10))
print(out,H(p),flush=True)
