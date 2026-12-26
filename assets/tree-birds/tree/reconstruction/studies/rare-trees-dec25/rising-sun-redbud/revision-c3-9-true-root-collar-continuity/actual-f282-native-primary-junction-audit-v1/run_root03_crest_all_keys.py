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
from root_plate_crest_candidate import RootCrestCandidate
newsource=D.parent/'revision-c3-10-actual-leaf-flight-and-soil/src';sys.path.insert(0,str(newsource));from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32
p,fs,rad=exact_terrain_grid();expected=J(newsource/'ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualOriginalTrueNativeTerrainSource'];assert h32(p)==expected['actualOriginalNativeSoilPositionsSHA256'];grade=ActualPolarGround(p,fs,rad)
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=RootCrestCandidate(a,L,faces);k='root/03';mature=deck[282];ids=G.roster[k]['moved'];outside=np.ones(n,bool);outside[ids]=False
def radius(x):
 b,n,t=L[k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
mR=radius(mature);allr=[]
def smooth(q):q=np.clip(q,0.,1.);return float(q*q*(3-2*q))
for f in dates:
 x=deck[f];ratio=radius(x)/mR
 # A genuine age-dependent broadened exposed root crease: first tiny
 # physical root stays unchanged; maturity factor advances gradually.
 w=smooth((ratio-.22)/(.85-.22));opts=[]
 for amp,flat in ((.5,.15),(.35,.15),(.18,.15)):
  if w==0:continue
  y,detail=G.solve(k,x,f,grade,amp*w,flat*w)
  if y is None:opts.append({'parameters':[amp,flat],'validPhysicalCandidate':False,'details':detail});continue
  assert np.array_equal(y[outside],x[outside]);oc,nc=G.contacts_before_after(k,x,y,f);opts.append({'parameters':[amp,flat],'validPhysicalCandidate':True,'newUninheritedContacts':len(nc-oc),'oldContacts':len(oc),'newContacts':len(nc),'newPoseSHA256':F(y),'details':detail})
 allr.append({'frame':f,'actualMaturityRadiusFraction':ratio,'actualSmoothLocalRootCrestAgeWeight':w,'actualOptions':opts})
 print(f,round(ratio,3),round(w,3),[(r['parameters'],r.get('newContacts'),r.get('newUninheritedContacts')) for r in opts],flush=True)
p0=Q/'ACTUAL-ROOT03-EXPOSED-CREST-ALL-KEY-TRIAL.json'
with p0.open('x') as h:json.dump({'kind':'Actual C3.9 root03 all original 35 source dated positions, age-resolved real soil-bound crest pilot, no native','actualNativeRawSHA256':H(P),'actualTrueOriginalTerrainPositionsSHA256':h32(p),'actualAllSourceTrials':allr,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p0),flush=True)
