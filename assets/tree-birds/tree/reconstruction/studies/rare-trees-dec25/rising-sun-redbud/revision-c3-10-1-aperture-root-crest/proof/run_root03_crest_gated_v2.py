#!/usr/bin/env python3
"""Pure exact actual C3.9 all stored dated primary branch trial. Holds
original source; no native, source author, or hidden contact excuse."""
from pathlib import Path
import hashlib,struct,json,mmap,sys,time
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(D/'src'));import cambial_wood as C
from primary_aerial_candidate_v2 import Candidate
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E);n=e['expectedWoodVertices'];dates=e['expectedWoodDates'];want={v:int(k) for k,v in e['oldAndNewSourceWoodPoseHashes']['new'].items()};assert sorted(want.values())==dates
P=D/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(P)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73';deck={}
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 o=12
 while o+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,o);i=o+24;j=i+z
  if c==b'DATA' and z==n*12:
   v=want.get(hashlib.sha256(m[i:j]).hexdigest())
   if v is not None:deck[v]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  o=j
 assert set(deck)==set(dates)
from root_plate_crest_candidate_v2 import RootCrestCandidate
from root_collar_fairing import exact_sat
newsource=D.parent/'revision-c3-10-actual-leaf-flight-and-soil/src';sys.path.insert(0,str(newsource));from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32,redbud_wind_offsets
p,fs,rad=exact_terrain_grid();expected=J(newsource/'ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualOriginalTrueNativeTerrainSource'];assert h32(p)==expected['actualOriginalNativeSoilPositionsSHA256'];grade=ActualPolarGround(p,fs,rad)
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=RootCrestCandidate(a,L,faces);k='root/03';mature=deck[282];ids=G.roster[k]['moved'];outside=np.ones(n,bool);outside[ids]=False
def radius(x):
 b,n,t=L[k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
mR=radius(mature);key=[];new={}
for f in dates:
 x=deck[f];ratio=radius(x)/mR;w=float(np.clip((ratio-.22)/(.85-.22),0,1));w=w*w*(3-2*w)
 y,detail=G.solve(k,x,f,grade,.5*w,.15*w) if w else (x.copy(),{'actualNoCrestAlterationBeforeLocalRootGrowth':True})
 assert y is not None and np.array_equal(y[outside],x[outside]);changed=not np.array_equal(x,y)
 if changed:
  oc,nc=G.contacts_before_after(k,x,y,f);assert not nc-oc and len(nc)==0,(f,len(nc),len(nc-oc))
 else:oc=nc=set()
 new[f]=y;key.append({'frame':f,'actualSourceMatureRadiusFraction':ratio,'actualSmoothGrowthWeight':w,'actualOriginalWoodSHA256':F(x),'actualNewWoodSHA256':F(y),'actualAnyCrestGeometryChanged':changed,'actualOldContactCountWhenChanged':len(oc),'actualNewContactCountWhenChanged':len(nc),'actualPhysicalDetails':detail})
 print('KEY',f,changed,flush=True)
# All original source face births/deaths are kept. For each changed
# interkey segment, restrict nonadjacent triangles using conservative
# swept source bounds of both original and corrected geometry plus
# exact original wind-amplitude envelope. Then evaluate actual native
# source-like float32 interpolation and half-frame mature/young wind.
T=G.T;TF=G.TF;moving=np.flatnonzero(np.isin(T,ids).any(1));ST=G.start[TF];EN=G.end[TF]
H0=float(sp['H'])
def envelope(u):
 z=u[:,2].astype(float);lift=np.clip(z/H0,0,1)**1.52;young=np.clip(z/.34,0,1)**1.64
 return lift[:,None]*np.array((.071+.022,.029+.014,.008))+young[:,None]*np.array((.0068,.0032,0.))+5e-6
def pairlist(f0,f1,X0,X1,Y0,Y1):
 # Conservative coordinate minima/maxima over both original and changed
 # linear source positions; wind amplitude depends monotonically on height.
 stack=np.stack((X0,X1,Y0,Y1)).astype(float);lo=stack.min(0);hi=stack.max(0);b=envelope(hi);vl=lo-b;vh=hi+b;TL=vl[T].min(1);TH=vh[T].max(1);active=(ST<=f1)&(f0<EN);mv=moving[active[moving]];near=np.flatnonzero(active&((TL<=TH[mv].max(0))&(TH>=TL[mv].min(0))).all(1));pairs=set()
 for m in mv:
  q=near[((TL[near]<=TH[m])&(TH[near]>=TL[m])).all(1)];q=q[~np.any(T[m,:,None]==T[q,None,:],axis=(1,2))];pairs.update((min(int(m),int(j)),max(int(m),int(j))) for j in q)
 return np.asarray(sorted(pairs),int).reshape(-1,2)
def source_eval(basis,lo,hi,r):
 # Native relative shape-key geometry, preserving original float32
 # operation structure including exact original basis.
 q=basis+(lo-basis)*np.float32(1.-r)+(hi-basis)*np.float32(r)
 return q.astype('<f4')
def contacts(X,tri0,tri1,active):
 A=X[tri0].astype(float);B=X[tri1].astype(float);j=np.flatnonzero(active&((A.min(1)<=B.max(1)+1e-9)&(A.max(1)>=B.min(1)-1e-9)).all(1))
 return set(map(int,j[exact_sat(A[j],B[j])]))
segments=[];samples=0
all_dates=dates+[672]
for f0,f1 in zip(all_dates[:-1],all_dates[1:]):
 d0=min(f0,282);d1=min(f1,282);x0=deck[d0];x1=deck[d1];y0=new[d0];y1=new[d1]
 if np.array_equal(x0,y0) and np.array_equal(x1,y1):continue
 pairs=pairlist(f0,f1,x0,x1,y0,y1);U=T[pairs[:,0]];V=T[pairs[:,1]]
 idx=np.unique(np.r_[U.ravel(),V.ravel()]);U=np.searchsorted(idx,U);V=np.searchsorted(idx,V)
 base0=deck[1][idx];base1=new[1][idx];first=x0[idx];last=x1[idx];nf=y0[idx];nl=y1[idx];oldc=0;newc=0;newly=0
 for frame in np.arange(f0,f1+.001,.5):
  r=0. if d0==d1 else float((frame-f0)/(f1-f0));old=source_eval(base0,first,last,r);cur=source_eval(base1,nf,nl,r);old+=redbud_wind_offsets(old,frame,H0);cur+=redbud_wind_offsets(cur,frame,H0);valid=(ST[pairs[:,0]]<=frame)&(frame<EN[pairs[:,0]])&(ST[pairs[:,1]]<=frame)&(frame<EN[pairs[:,1]])
  oc=contacts(old,U,V,valid);nc=contacts(cur,U,V,valid);oldc+=len(oc);newc+=len(nc);newly+=len(nc-oc);samples+=1
  if nc-oc:print('NEWCONTACT',frame,len(nc-oc),flush=True)
 segments.append({'sourceFromFrame':f0,'sourceToFrame':f1,'actualConservativeSourceRootLocalTrianglePairs':len(pairs),'actualHalfFrameOldContacts':oldc,'actualHalfFrameNewContacts':newc,'actualHalfFrameNewUninheritedContacts':newly})
 print('SEGMENT',segments[-1],flush=True)
q=Q/'ACTUAL-ROOT03-EXPOSED-CREST-GATED-ALL-LIFE-SOURCE-V2.json'
with q.open('x') as h:json.dump({'kind':'Actual original native stored source, age/real aperture coupled root03 crest and all affected half-frame source wind gate; not native or art','actualNativeRawSHA256':H(P),'actualTrueOriginalTerrainCoordinateSHA256':h32(p),'actualRootOnlyChangedOriginalVertexCount':len(ids),'actualAllOtherOriginalSourceVerticesByteExact':int(outside.sum()),'actualRootCrestPolicy':{'lateralAmplificationLimit':.5,'verticalFlattenLimit':.15,'maturityThresholdStart':.22,'maturityThresholdEnd':.85,'verticalFlattenScalesWithActualApertureWidening':True},'allExactSourceKeyWitnesses':key,'actualHalfFrameAllAffectedSourceSampleCount':samples,'allActualAffectedSourceSegments':segments,'allActualNewHalfFrameContacts':sum(a0['actualHalfFrameNewUninheritedContacts'] for a0 in segments),'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(q),flush=True)
