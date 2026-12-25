#!/usr/bin/env python3
"""Actual existing source mesh seat audit, not a new branch, render, or contact substitute."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
m=D/('SOURCE-CHECKPOINT-C2-6.json' if bee else 'SOURCE-CHECKPOINT-C3-7.json');q=Q.parent/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json'
e=json.loads(q.read_text());need(h(m)==e['sourceManifestSHA256'],'exact current source')
need(all(h(D/n)==v['sha256'] for n,v in json.loads(m.read_text())['files'].items()),'all existing source unchanged')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a)
need(len(meta)==e['actualExpectedModelCounts']['woodVertices'] and len(faces)==e['actualExpectedModelCounts']['woodPolygons'],'exact current old topology')
candidates=[k for k,x in a.items() if k!='stem' and not x['root'] and k not in L.sockets]
# Use actual per-ring vertex arrays, not nominal radius or center alone.
# Local actual parent mesh's linearly interpolated polygon envelope is a
# diagnostic; irregular bark and angled/folded ring planes mean an exact
# triangle solid intersection is still a separate proof if flagged.
def profile(tube):
 centres=tube.mean(axis=1);v=centres[1:]-centres[:-1];length=np.linalg.norm(v,axis=1)
 radii=np.linalg.norm(tube-centres[:,None,:],axis=2)
 return centres,v,length,radii.min(axis=1),radii.max(axis=1)
def envelope(p,prof):
 c,v,l,mi,ma=prof
 u=np.clip(np.sum((p[:,None,:]-c[:-1][None,:,:])*v[None,:,:],axis=2)/np.maximum(l*l,1e-20),0,1)
 j=np.argmin(np.linalg.norm(p[:,None,:]-c[:-1][None,:,:]-u[:,:,None]*v[None,:,:],axis=2),axis=1)
 t=u[np.arange(len(p)),j];pos=c[j]+t[:,None]*v[j];rad=np.linalg.norm(p-pos,axis=1)
 lo=(1-t)*mi[j]+t*mi[j+1];hi=(1-t)*ma[j]+t*ma[j+1]
 return rad-lo,rad-hi,j,rad,lo,hi
dates=(132,282);result=[]
for f in dates:
 xyz=C.wood_at(a,L,f);need(F(xyz)==e['expectedSavedWoodPoseFloat32SHA256'][str(f)],'actual source exact stored native pose source hash at f'+str(f))
 cache={};out=[]
 def tube(k):
  if k not in cache:
   b,n,t=L[k];v=xyz[b:b+n*len(t)].reshape(len(t),n,3).astype(float);cache[k]=(v,profile(v))
  return cache[k]
 for k in candidates:
  x=a[k];host=x['host']
  if C.birth_switch(x)>f or C.birth_switch(a[host])>f:continue
  dv,p0=tube(k);pv,p1=tube(host);r0=dv[0];centre=r0.mean(axis=0);childR=float(np.max(np.linalg.norm(r0-centre,axis=1)))
  # Base ring centre plus all actual base ring vertices. First two further
  # rings sampled too to avoid implying a fully disconnected axis merely
  # from an imperfectly seated cap at one endpoint.
  pts=np.concatenate((centre[None,:],dv[:min(3,len(dv))].reshape(-1,3)))
  inner,outer,seg,rad,lo,hi=envelope(pts,p1);n=len(r0)+1;eps=max(.0002,.06*childR)
  row={'axis':k,'parent':host,'level':x['level'],'currentActualChildBaseRadiusM':childR,'sourceNominalChildRadiusM':float(x['R']),'sourceBirthSwitch':C.birth_switch(x),'actualBaseCentreOuterRingEnvelopeClearanceM':float(outer[0]),'actualBaseRingMinOuterEnvelopeClearanceM':float(np.min(outer[1:n])),'actualBaseRingMaxOuterEnvelopeClearanceM':float(np.max(outer[1:n])),'actualBaseRingMaxInnerEnvelopeClearanceM':float(np.max(inner[1:n])),'actualFirstThreeRingsMinOuterEnvelopeClearanceM':float(np.min(outer[1:])),'actualParentNearestRingSegmentIndex':int(seg[0]),'actualParentLocalMaxRingRadiusM':float(hi[0]),'localProxyEpsilonM':eps,'baseCentreOutsideOuterRingProxy':bool(outer[0]>eps),'baseRingAllOutsideOuterRingProxy':bool(np.min(outer[1:n])>eps),'firstThreeRingsAllOutsideOuterRingProxy':bool(np.min(outer[1:])>eps),'baseRingAllWithinInnerRingProxy':bool(np.max(inner[1:n])<-eps),'notExactSolidIntersection':True}
  out.append(row)
 levels={}
 for lev in sorted(set(x['level'] for x in out)):
  v=[x for x in out if x['level']==lev]
  levels[str(lev)]={'actualUnweldedAxes':len(v),'baseCentreOutsideOuterRingProxy':sum(x['baseCentreOutsideOuterRingProxy'] for x in v),'baseRingAllOutsideOuterRingProxy':sum(x['baseRingAllOutsideOuterRingProxy'] for x in v),'firstThreeRingsAllOutsideOuterRingProxy':sum(x['firstThreeRingsAllOutsideOuterRingProxy'] for x in v),'baseRingAllWithinInnerRingProxy':sum(x['baseRingAllWithinInnerRingProxy'] for x in v)}
 byclear=sorted(out,key=lambda z:z['actualBaseRingMinOuterEnvelopeClearanceM'],reverse=True)[:20]
 bysize=sorted((x for x in out if x['baseRingAllOutsideOuterRingProxy']),key=lambda z:z['currentActualChildBaseRadiusM'],reverse=True)[:20]
 result.append({'frame':f,'exactPreviouslyEstablishedNativeStoredPoseFloat32SHA256':F(xyz),'unweldedActiveAerialAxisCount':len(out),'byLevel':levels,'largestBaseClearanceProxyWitnesses':byclear,'largestRadiusFlaggedPotentialSeatWitnesses':bysize})
 print(slug,f,'actual source old nonwelded axes',len(out),'base all outside proxy',sum(x['baseRingAllOutsideOuterRingProxy'] for x in out),'first 3 rings all outside',sum(x['firstThreeRingsAllOutsideOuterRingProxy'] for x in out),flush=True)
 del xyz,cache
z={'kind':'Source actual previous native-matched wood geometry local distal seating census; read-only source diagnostic, no new woody shape or native proof','species':slug,'sourceManifestSHA256':h(m),'sourceExpectedStockReadinessSHA256':h(q),'dates':result,'scope':['Existing actual source base ring plus first three ring coordinates versus local actual parent centerline and interpolated min/max circumradii. Flags possible physically separated cap after previous host collar shift; exact triangle solid intersection and optical proof not inferred.','Unwelded capped fine tubes are not physically topologically welded. Many are embedded rather than detached; count and inspect exact source candidates before proposing a local fix.','No source mutation or new Blender process. Same old mature shape hashes and unchanged current juvenile/pigment sources.']}
with (Q/'ACTUAL-SOURCE-DISTAL-SEAT-CENSUS.json').open('x') as f:json.dump(z,f,indent=2,sort_keys=True);f.write('\n')
print('receipt',h(Q/'ACTUAL-SOURCE-DISTAL-SEAT-CENSUS.json'))
