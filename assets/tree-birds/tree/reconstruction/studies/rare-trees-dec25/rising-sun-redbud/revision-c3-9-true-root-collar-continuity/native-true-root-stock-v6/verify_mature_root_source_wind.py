#!/usr/bin/env python3
"""Actual C3.9 mature rooted source topology under original Redbud wind.
No native process. Each candidate fan-triangle pair conservatively covers
all mature source wind positions and exact source-like float32 motion.
"""
from pathlib import Path
import hashlib,json,struct,mmap,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-8-deformed-host-continuity'
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from root_continuity_author_source import RootPlateContinuity
from root_collar_fairing import exact_sat
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
E=J(P/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');B=J(P/'native-deformed-host-stock-v5/NATIVE-DEFORMED-PINS.json');old=P/'sanitized-v1'/(E['nativeFileStem']+'.portable.blend');need(H(old)==B['neutralRawSHA256'],'actual prior native source exact')
p=D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json';pol=J(p);n=E['expectedWoodVertices'];want={pol['exactC38PriorWoodPoseHashes'][str(f)]:f for f in (1,282)};poses={}
with old.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  o=12
  while o+24<=len(mm):
   k,s,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,o);i=o+24;j=i+s
   if k==b'DATA' and s==n*12:
    val=want.get(hashlib.sha256(mm[i:j]).hexdigest())
    if val is not None:
     v=np.frombuffer(mm[i:j],dtype='<f4').reshape(n,3).copy();poses[val]=v
   if k==b'ENDB':break
   o=j
need(set(poses)=={1,282},'exact native original source basis and mature')
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);R=RootPlateContinuity(a,L,faces,poses[282],pol['actualMatureRootPolicy'],pol['sourceRootRadiusMaturityThresholdFraction'],pol['actualMappedRootAxes']);g=R.g
new={}
for f in (1,282):
 y,_=R.apply(poses[f],f);need(F(y)==pol['exactCorrectedRootWoodPoseHashes'][str(f)],'exact final source root pose');new[f]=y
v=(new[1]+(new[282]-new[1])).astype('<f4');active=(g.start[g.TF]<=282)&(282<g.end[g.TF]);T=g.T[active];moved=np.flatnonzero(np.isin(T,R.moved).any(1))
# Actual original wind is bounded per vertex by the exact height field
# and sum of the original sine amplitudes; include 4um rounding cushion.
lift=np.clip(v[:,2].astype(float)/4.65,0,1)**1.52;b=lift[:,None]*np.array((.071+.022,.029+.014,.008))+4e-6
lo=(v.astype(float)[T]-b[T]).min(1);hi=(v.astype(float)[T]+b[T]).max(1)
pairs=set();bboxlo=lo[moved].min(0);bboxhi=hi[moved].max(0);near=np.flatnonzero(((lo<=bboxhi)&(hi>=bboxlo)).all(1))
for k in moved:
 j=near[((lo[near]<=hi[k])&(hi[near]>=lo[k])).all(1)];j=j[~np.any(T[k,:,None]==T[j,None,:],axis=(1,2))]
 pairs.update((min(int(k),int(x)),max(int(k),int(x))) for x in j)
p0=np.asarray(sorted(pairs),int).reshape(-1,2);U=T[p0[:,0]];V=T[p0[:,1]];idx=np.unique(np.r_[U.ravel(),V.ravel()]);U=np.searchsorted(idx,U);V=np.searchsorted(idx,V);base=v[idx]
def world(f):
 F0=np.float32;x,y,z=base.T;sec=F0(f/24.);lift=np.power(np.clip(z/F0(4.65),F0(0),F0(1)),F0(1.52));a=np.sin(F0(sec*F0(1.79))+(x*F0(.73)+z*F0(-.38)));b=np.sin(F0(sec*F0(3.73))+y*F0(1.12));off=np.stack((lift*(a*F0(.071)+b*F0(.022)),lift*(a*F0(.029)+b*F0(.014)),lift*b*F0(.008)),1);return (base+off).astype('<f4')
def count(x):
 a=x[U].astype(float);b=x[V].astype(float);j=np.flatnonzero(((a.min(1)<=b.max(1)+1e-9)&(a.max(1)>=b.min(1)-1e-9)).all(1));return int(np.count_nonzero(exact_sat(a[j],b[j])))
need(count(base)==0,'actual new source mature root rest local triangles already intersect')
rows=[]
for f in range(282,673):rows.append({'frame':f,'actualEmulatedRootLocalNonadjacentTriangleContacts':count(world(f))})
p=Q/'MATURE-TRUE-ROOT-SOURCE-WIND-PREFLIGHT.json'
r={'kind':'Exact C3.9 true proximal root source topology mature seasonal wind arithmetic preflight, not native','sourceRootPolicySHA256':H(D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json'),'actualCurrentMatureRootWoodSourceSHA256':F(new[282]),'actualAllSourceMatureWindIntegerFrames':391,'actualCandidateRootAndOtherNonAdjacentTrianglePairs':len(p0),'actualEmulatedTotalRootLocalTriangleContacts':sum(q['actualEmulatedRootLocalNonadjacentTriangleContacts'] for q in rows),'actualMatureSourceFrames':rows,'nativeStarted':False}
with p.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write(chr(10))
print('FINAL',r['actualEmulatedTotalRootLocalTriangleContacts'],len(p0),H(p),flush=True)
