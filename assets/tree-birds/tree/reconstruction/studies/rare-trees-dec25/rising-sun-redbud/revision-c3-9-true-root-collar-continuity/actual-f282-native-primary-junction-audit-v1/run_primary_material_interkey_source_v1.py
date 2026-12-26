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
from primary_coupled_candidate_v1 import PrimaryCoupledCandidate
p1=Q/'ACTUAL-MATURE-PRIMARY-AERIAL-LOFT-PILOT-V2.json';p2=Q/'ACTUAL-MATURE-PRIMARY-ARM00-COMBINED-LINEAR-PILOT.json';base=J(p1)['selectedPoliciesNotProductionReady'];base['arm/00']=J(p2)['actualNoContactPolicies'][0]['parameters'];p3=Q/'ACTUAL-TINY-PRIMARY-BRANCH-DEPARTURE-PILOT-V2.json';tiny={str(q['frame'])+'/'+q['axis']:q['actualClearCandidates'][0]['parameters'] for q in J(p3)['actualTrialWitnesses'] if q['actualClearCandidates']}
p4=Q/'ACTUAL-TINY-PRIMARY-ARM00-PHYSICAL-CLEARANCE-PILOT.json';tiny.update({str(q['frame'])+'/'+q['axis']:q['actualClearCandidates'][0]['parameters'] for q in J(p4)['actualTrialWitnesses'] if q['actualClearCandidates']});assert len(tiny)==5
policy={'matureBasePrimaryPolicy':base,'tinySourcePolicy':tiny,'arm00ApertureSurfaceWeight':.85}
# Include the exact separately sealed source root crest, whose 35 source
# pose hashes were independently replayed from the same prior native.
R0=D.parent/'revision-c3-10-1-aperture-root-crest';sys.path.insert(0,str(R0/'src'));from root_crest_author import RootCrestAuthor;from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32
rp=J(R0/'src/ROOT03-EXPOSED-CREST-POLICY.json');assert H(R0/'src/ROOT03-EXPOSED-CREST-POLICY.json')=='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5';tv,tf,tr=exact_terrain_grid();assert h32(tv)==rp['actualOriginalSoilPositionSHA256'];grade=ActualPolarGround(tv,tf,tr)
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);root=RootCrestAuthor(a,L,faces,deck[282],grade,rp)
old={}
for f in dates:
 yy,_,_=root.apply(deck[f],f);assert h32(yy)==rp['actualAll35NewSourcePoseSHA256'][str(f)];old[f]=yy
from primary_attachment_material import material_seat,matrix_xyz
from leaf_mass_contact import rotations
from collections import defaultdict,Counter
import importlib.util
proof=Q/'ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json';assert H(proof)=='67574e34b340f27cc08f1144a6b10da204700210346c760d1b90ac15335606fa';actual=J(proof);assert actual['actualPrimarySourcePolicy']==policy;G=PrimaryCoupledCandidate(a,L,faces,meta,old[282],policy)
new={}
for f in dates:
 y,rows,ids,rosters=G.apply(old[f],f);G.reset(rosters);p0=next(q for q in actual['actualAllSourceKeyTrialWitnesses'] if q['frame']==f);assert F(y)==p0['actualNewPrimaryGeometryWoodSHA256'];new[f]=y
rows=C.org('rising-sun-redbud',sp,a);gs=[g for g,rs in rows.items() if any(q['owner'] in G.keys for q in rs)];expect=J(D/'src/DISTAL-HOST-STATION-EXPECTATIONS.json');look=defaultdict(list);groups={}
for g in gs:
 size=len(rows[g]);groups[g]=size
 for f in dates:
  sha=expect['correctedStoredPointDeckHashesByGroup'][g][str(f)];look[(size*12,sha)].append((g,f))
wanted={q[0] for q in look};got={};att={}
parser=D/'actual-native-leaf-fall-mass-continuity-audit-v1/read_actual_redbud_native_leaf_soil_geometry.py';spec=importlib.util.spec_from_file_location('sdna',parser);raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw)
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 pos=12;blocks=[];ptrs={};dupes=set()
 while pos+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+z
  if p:
   if p in ptrs:dupes.add(p)
   else:ptrs[p]=(c,i,j,s,nr)
  blocks.append((c,i,j,s,nr,p))
  if c==b'DNA1':dna=bytes(m[i:j])
  if c==b'DATA' and z in wanted:
   q=(z,hashlib.sha256(m[i:j]).hexdigest())
   if q in look:
    v=np.frombuffer(m[i:j],dtype='<f4').reshape(-1,3).copy()
    for g in look[q]:got[g]=v
  if c==b'ENDB':assert j==len(m);break
  pos=j
 assert set(got)==set(k for q in look.values() for k in q)
 f0=raw.forms(dna);by={n:(i,s,l) for i,(n,s,l) in enumerate(f0)}
 def p0(v):return struct.unpack_from('<Q',m,v)[0]
 def get(p,size=None):
  assert p in ptrs and p not in dupes
  c,a0,z,s,n=ptrs[p]
  if size:assert z-a0==size
  return a0,z
 for c,p,q,s,nr,d in blocks:
  if s!=by[b'Mesh'][0] or q-p!=1712 or nr!=1:continue
  name=m[p+40:p+106].split(b'\0',1)[0][2:].decode('utf8')
  if not name.startswith('Attachment cloud • '):continue
  g=name[len('Attachment cloud • '):].removesuffix(' · mesh')
  if g not in groups:continue
  nn=struct.unpack_from('<i',m,p+240)[0];assert nn==groups[g];A,B=get(p0(p+264))
  for z in range(A,B,120):
   name=m[z+32:z+100].split(b'\0',1)[0]
   if name==b'Station attitude':
    a0,b0=get(p0(z+104),nn*12);att[g]=np.frombuffer(m[a0:b0],dtype='<f4').reshape(nn,3).copy()
 assert set(att)==set(gs)
from leaf_mass_contact import euler_at_release,h32
dense=Q/'ACTUAL-PRIMARY-MATERIAL-ORGAN-DENSE-AGE-RELEASE-V1.json';assert H(dense)=='b8738320bd569dbe1769d5f7b7d247a27dd591a0b45214f0d1c2935ac354ff5a';e1=J(dense);g='juvenile node leaf';idx=e1['actualChangedOriginalRows'];times=e1['actualCorrectionSourceFrameTimes']
cfile=Q/e1['actualCorrectionSourceCSVName'];assert H(cfile)==e1['actualCorrectionSourceCSVSHA256'];corr=np.loadtxt(cfile,dtype='<f4',delimiter=',',ndmin=2).reshape(len(times),len(idx),3);assert h32(corr)==e1['actualCorrectionSourceNumericFloat32SHA256']
birth=np.asarray([np.float32(rows[g][i]['birth']) for i in idx],dtype='<f4');release=np.asarray([np.float32(rows[g][i]['drop']) for i in idx],dtype='<f4');phase=np.asarray([np.float32(rows[g][i]['flutter']) for i in idx],dtype='<f4')
source_dates=np.asarray(dates,float);pointold={f:got[g,f] for f in dates};basis=pointold[1]
def deckeval(deck,f):
 j=int(np.clip(np.searchsorted(source_dates,f,'right')-1,0,len(dates)-1));d0=dates[j];d1=dates[min(j+1,len(dates)-1)];w=0. if d0==d1 else float((f-d0)/(d1-d0));b=deck[1];return (b+(deck[d0]-b)*np.float32(1-w)+(deck[d1]-b)*np.float32(w)).astype('<f4')
def corrected_native(f,S,times,corr):
 j=int(np.clip(np.searchsorted(times,f,'right')-1,0,len(times)-1));k=min(j+1,len(times)-1);w=0. if j==k else float((f-times[j])/(times[k]-times[j]));b=basis[idx];d=(corr[j]-b)*np.float32(1-w)+(corr[k]-b)*np.float32(w);return (S[idx]+d).astype('<f4')
newE=np.asarray([e1['actualEveryRealAffectedJuvenileMaterialEuler'][str(i)]['actualNewFixedMaterialEuler'] for i in idx],dtype='<f4')
# Adaptive physical support samples between all exact original half source
# keys and each owner's true birth/release. No new source wood geometry.
allpasses=[]
for attempt in range(3):
 ts=np.asarray(times,float);samples=np.unique(np.asarray(list(ts)+list((ts[:-1]+ts[1:])*.5),dtype='<f4'));samples=samples[(samples>=birth.min())&(samples<=release.max())]
 held={};minmargin=1.;maxerr=0.;minout=1.;counts=0;release_out={};badrows=[]
 for f0 in samples:
  f=float(f0);active=(birth<=f0)&(f0<=release)
  if not active.any():continue
  X=deckeval(old,f);Y=deckeval(new,f);S=deckeval(pointold,f);est=corrected_native(f,S,ts,corr);live=euler_at_release(newE,phase,np.full(len(idx),f0,dtype='<f4'));mats=rotations(live);insert=np.zeros((len(idx),3),dtype='<f4')+basis[idx];bad=False
  for j in np.flatnonzero(active):
   i=idx[j];o,p,R,info=material_seat(X,Y,a,L,rows[g][i],f);desired=p.astype('<f4');pre=(basis[i].astype(float)+desired.astype(float)-S[i].astype(float)).astype('<f4');insert[j]=pre
   err=float(np.linalg.norm(est[j].astype(float)-desired.astype(float)));ma=info['actualPhysicalNewRingInsideRadialMarginM']-err;out=float(mats[j,:,1]@np.asarray(info['actualNewRadialDirection']));minmargin=min(minmargin,ma);maxerr=max(maxerr,err);minout=min(minout,out);counts+=1
   if ma<=1e-6:bad=True;badrows.append({'actualSourceFrame':f,'actualOriginalRow':i,'actualConservativePhysicalRadialMarginM':ma,'actualPointInterpolationErrorM':err})
   assert out>.1
   if f0==release[j]:release_out[str(i)]=est[j].tolist()
  if bad:held[f]=insert
 allpasses.append({'actualAdaptiveAttempt':attempt,'actualSourceCorrectionFrameCount':len(times),'actualRealLivingNodeInterkeySamples':counts,'actualMinimumConservativePhysicalRadialMarginM':minmargin,'actualMaximumPhysicalInterpolatedPointErrorM':maxerr,'actualWorstMaterialDonorOutwardDotWithOriginalFlutter':minout,'actualFailedMarginSamples':badrows,'actualAdditionalPhysicalCorrectionTimes':len(held)})
 print('PASS',attempt,'keys',len(times),'samples',counts,'margin',minmargin,'err',maxerr,'extra',len(held),flush=True)
 if not held:break
 # Every inserted frame is a real measured existing native material
 # position, no proxy shape or stage. Current zero values on inactive
 # rows maintain original source actor geometry. Existing time keys
 # and actual birth/release data stay byte exact.
 current={float(t):corr[j] for j,t in enumerate(times)}
 for f,ar in held.items():assert f not in current,'already exact keyed source physically fails';current[f]=ar
 times=sorted(current);corr=np.asarray([current[f] for f in times],dtype='<f4')
else:raise AssertionError('physical material source still held at interkey')
assert all(release_out[k]==e1['actualNewSourceRestPositionAtExactReleaseByRow'][k] for k in release_out)
full_sha=[]
for q in corr:
 b=basis.copy();b[idx]=q;full_sha.append(h32(b))
p=Q/'ACTUAL-PRIMARY-JUVENILE-MATERIAL-INTERKEY-CORRECTIONS-V1.csv';v=corr.reshape(len(times),-1)
with p.open('x') as h:np.savetxt(h,v,delimiter=',',fmt='%.9g')
assert np.array_equal(np.loadtxt(p,dtype='<f4',ndmin=2,delimiter=','),v)
out={**e1,'kind':'Actual original living primary-node material transfer plus exact adaptive between-correction-key physical source support and original flutter; no native','actualCorrectionSourceFrameTimes':times,'actualCorrectionSourceCSVName':p.name,'actualCorrectionSourceCSVBytes':p.stat().st_size,'actualCorrectionSourceCSVSHA256':H(p),'actualCorrectionSourceNumericFloat32SHA256':h32(v),'actualFullRelativeCorrectionKeyCoordinateSHA256':full_sha,'actualPriorDenseCorrectionProofSHA256':H(dense),'actualAdaptivePhysicalSourceInterkeyProof':allpasses,'actualAllLivingMaterialPhysicalInterkeySamplesPass':True,'actualNewSourceRestPositionAtExactReleaseByRow':release_out,'actualStillNeedsGroundContactProof':True,'nativeStarted':False}
q=Q/'ACTUAL-PRIMARY-MATERIAL-ORGAN-INTERKEY-RELEASE-PASS-V1.json'
with q.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(q),H(p),flush=True)
