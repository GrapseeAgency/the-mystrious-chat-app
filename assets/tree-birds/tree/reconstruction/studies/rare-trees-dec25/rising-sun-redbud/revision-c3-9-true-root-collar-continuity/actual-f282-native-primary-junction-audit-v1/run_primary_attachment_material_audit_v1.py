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
summary=[];fail=[];affected={}
for g in gs:
 for i,q in enumerate(rows[g]):
  k=q['owner']
  if k not in G.keys:continue
  b=q['birth'];e1=min(q['end'],q['drop']);selected=[]
  for f in dates:
   # All mature-only organs use the mature existing source pose even
   # though the real visible lifecycle begins later. For young source
   # rows only dates touching real visible attachment are included here;
   # exact half-frame source support follows in separate gate.
   if b>=282 and f!=282:continue
   if b<282 and not (b-12<=f<=e1+12):continue
   if f<L.axis_birth[k]:continue
   o,p,rot,info=material_seat(old[f],new[f],a,L,q,f)
   if not info['changedRing']:continue
   actual0=got[g,f][i];err=float(np.linalg.norm(np.asarray(o,dtype='<f4').astype(float)-actual0.astype(float)))
   if err>1e-6:fail.append({'group':g,'row':i,'frame':f,'actualOldPointErrorM':err})
   euler0=att[g][i:i+1];R0=rotations(euler0)[0];euler1=matrix_xyz(rot@R0);wantR=rot@R0;errR=float(np.max(np.abs(rotations(euler1[None,:])[0]-wantR)));assert errR<1e-6
   axis_local=1 if 'leaf' in g or g=='young heart' else 2
   dot0=float(R0[:,axis_local]@np.asarray(info['actualOldRadialDirection']));dot1=float(R0[:,axis_local]@np.asarray(info['actualNewRadialDirection']));dot2=float(wantR[:,axis_local]@np.asarray(info['actualNewRadialDirection']))
   selected.append({'frame':f,'actualOriginalStoredSourcePointM':actual0.tolist(),'actualOldSourceMaterialSeatRecalcErrorM':err,'actualNewPhysicalMaterialSeatM':p.astype('<f4').tolist(),'actualMaterialSeatShiftM':float(np.linalg.norm(p-actual0.astype(float))),'actualNewGeometricInsideRingMarginM':info['actualPhysicalNewRingInsideRadialMarginM'],'actualSameOriginalSourceMaterialEdge':info['actualOldSourceMaterialEdge'],'actualMaterialEdgeFraction':info['actualSameMaterialEdgeInterpolationFraction'],'actualNativeOldEuler':euler0[0].tolist(),'actualMaterialRotationTransportedEuler':euler1.tolist(),'actualEulerMatrixTransportError':errR,'actualOriginalDonorOutwardDotOldHost':dot0,'actualUnmodifiedDonorOutwardDotNewHost':dot1,'actualTransportedDonorOutwardDotNewHost':dot2})
  if selected:
   affected.setdefault(g,[]).append(i);summary.append({'actualSourceGroup':g,'actualOriginalRow':i,'actualOwner':k,'actualSeatOriginalParameter':q['seat'],'actualBirthFrame':b,'actualAttachedExitFrame':e1,'actualOriginalReleaseFrame':q['drop'],'actualSourceKeyWitnesses':selected})
print('Affected source actor rows', {g:len(v) for g,v in affected.items()},'old actual material point errors',len(fail),flush=True)
p=Q/'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json'
with p.open('x') as h:json.dump({'kind':'Actual prior native attachment stored point/euler records, exact current source branch candidate positions, same material-seat and original donor attitude witnesses at source keys only','actualNativeRawSHA256':H(P),'actualPrimaryCoupledKeyProofSHA256':H(proof),'actualRealSourceActorsAffected':affected,'actualOldSourceRecalcImperfectionsOverOneMicrometer':fail,'actualAllNewPhysicalMaterialSeatWitnesses':summary,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
