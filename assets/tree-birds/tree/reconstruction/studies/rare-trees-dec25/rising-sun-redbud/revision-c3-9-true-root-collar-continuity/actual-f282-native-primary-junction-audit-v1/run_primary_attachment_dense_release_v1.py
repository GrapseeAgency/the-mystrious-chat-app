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
a0=J(Q/'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json');assert H(Q/'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json')=='808d31df286c136dbd0efab805bf219beccd1f4d791cf4d1177583de4acaf56f';affected=a0['actualRealSourceActorsAffected'];g='juvenile node leaf';idx=affected[g];assert len(idx)==21
birth=np.asarray([np.float32(rows[g][i]['birth']) for i in idx],dtype='<f4');release=np.asarray([np.float32(rows[g][i]['drop']) for i in idx],dtype='<f4')
phase=np.asarray([np.float32(rows[g][i]['flutter']) for i in idx],dtype='<f4')
# Each relevant frame is an actual original source age, midpoint or
# owner-specific native float32 birth/release, never a rescheduled event.
times={1.,282.}
times.update(float(v) for v in np.arange(np.floor(float(birth.min())*2)/2-.5,np.ceil(float(release.max())*2)/2+1.,.5))
for b,d in zip(birth,release):
 times.update((float(np.float32(b-.5)),float(b),float(d),float(np.float32(d+.5))))
times=sorted(set(float(np.float32(f)) for f in times));assert times[0]==1 and times[-1]==282
source_dates=np.asarray(dates,float)
def deckeval(deck,f):
 j=int(np.clip(np.searchsorted(source_dates,f,'right')-1,0,len(dates)-1));d0=dates[j];d1=dates[min(j+1,len(dates)-1)]
 w=0. if d0==d1 else float((f-d0)/(d1-d0));b=deck[1];return (b+(deck[d0]-b)*np.float32(1-w)+(deck[d1]-b)*np.float32(w)).astype('<f4')
pointold={f:got[g,f] for f in dates};basis=pointold[1];corr=np.repeat(basis[np.asarray(idx)][None,:,:],len(times),axis=0);records={i:[] for i in idx};release_old={};release_new={};maxerr=0.;minmargin=float('inf');mature_transfer={};full_deck_sha=[]
# Actual known original donor Euler and source clock for every source
# actor. Do not alter original source dimensions, count or release time.
for ti,f in enumerate(times):
 if f>=float(birth.min()) and f<=float(release.max()):
  X=deckeval(old,f);Y=deckeval(new,f);S=deckeval(pointold,f)
  for j,i in enumerate(idx):
   if not (float(birth[j])<=f<=float(release[j])):continue
   q=rows[g][i];o,p,R,info=material_seat(X,Y,a,L,q,f);assert info['actualPhysicalNewRingInsideRadialMarginM']>0,(f,i,info)
   # Additive relative correction; original native shape keys remain.
   # The helper applies source correction only on the 21 real rows.
   desired=np.asarray(p,dtype='<f4');d=(desired.astype(float)-S[i].astype(float));corr[ti,j]=(basis[i].astype(float)+d).astype('<f4');cur=(S[i]+(corr[ti,j]-basis[i])).astype('<f4')
   err=float(np.linalg.norm(cur.astype(float)-desired.astype(float)));maxerr=max(maxerr,err);margin=info['actualPhysicalNewRingInsideRadialMarginM']-err;minmargin=min(minmargin,margin);assert margin>1e-7
   E0=rotations(att[g][i:i+1])[0];R0=R@E0;eu=matrix_xyz(R0);assert np.max(np.abs(rotations(eu[None,:])[0]-R0))<1e-6
   records[i].append({'frame':f,'actualNewRadialDirection':info['actualNewRadialDirection'],'actualTransportedEuler':eu.tolist(),'newPhysicalNodeMarginM':margin,'actualExactSourceExistingMaterialEdge':info['actualOldSourceMaterialEdge'],'actualOldToNewStoredNodeShiftM':float(np.linalg.norm(cur.astype(float)-S[i].astype(float)))})
   if f==float(release[j]):release_old[str(i)]=S[i].tolist();release_new[str(i)]=cur.tolist()
 full=basis.copy();full[idx]=corr[ti];full_deck_sha.append(h32(full))
assert set(release_new)==set(map(str,idx))
# A real local donor attitude representative at a sampled physical date
# keeps the entire active source phase outward under original flutter.
orient={};original_margin=[];new_margin=[]
for j,i in enumerate(idx):
 rr=records[i];F=np.asarray([q['frame'] for q in rr],dtype='<f4');N=np.asarray([q['actualNewRadialDirection'] for q in rr],float);ph=np.full(len(rr),phase[j],dtype='<f4')
 o0=euler_at_release(np.repeat(att[g][i:i+1],len(rr),axis=0),ph,F);dots=np.einsum('ni,ni->n',rotations(o0)[:,:,1],N);original_margin.extend(dots.tolist());candidates=[]
 # Each candidate is one actual same material-oriented attitude, not
 # arbitrary global Euler or changing donor size.
 for t in np.unique(np.round(np.linspace(0,len(rr)-1,min(13,len(rr)))).astype(int)):
  e0=np.asarray(rr[t]['actualTransportedEuler'],dtype='<f4');e=euler_at_release(np.repeat(e0[None,:],len(rr),axis=0),ph,F);vv=np.einsum('ni,ni->n',rotations(e)[:,:,1],N);rank=(float(vv.min()),-abs(t-(len(rr)-1)*.45));candidates.append((rank,t,e0,vv))
 candidates.sort(key=lambda q:q[0],reverse=True);rank,jj,eu,dd=candidates[0];new_margin.extend(dd.tolist());orient[str(i)]={'actualChosenPhysicalMaterialFrame':rr[jj]['frame'],'actualOriginalNativeEuler':att[g][i].tolist(),'actualNewFixedMaterialEuler':eu.tolist(),'actualOriginalGlobalAttitudeWorstNewRadialDot':float(dots.min()),'actualMaterialTransportedWorstLiveFlutterRadialDot':float(dd.min()),'actualAllActualSourceSamples':len(rr)};assert dd.min()>0.,(i,dd.min())
# Mature cauliflorous source actors preserve donor shape and row index.
for g0 in ('flower cluster 0','flower cluster 1','flower cluster 2'):
 out={};X=old[282];Y=new[282]
 for i in affected[g0]:
  q=rows[g0][i];o,p,R,info=material_seat(X,Y,a,L,q,282);E0=rotations(att[g0][i:i+1])[0];newE=matrix_xyz(R@E0);assert np.max(np.abs(rotations(newE[None,:])[0]-R@E0))<1e-6 and info['actualPhysicalNewRingInsideRadialMarginM']>0
  assert np.array_equal(o.astype('<f4'),got[g0,282][i]);out[str(i)]={'actualOriginalNativePointM':got[g0,282][i].tolist(),'actualNewMaterialSeatM':p.astype('<f4').tolist(),'actualOriginalNativeEuler':att[g0][i].tolist(),'actualNewMaterialTransportEuler':newE.tolist(),'actualPreservedOwnerAxis':q['owner'],'actualPreservedSeat':q['seat']}
 mature_transfer[g0]=out
# The earlier exact original fruit/fascicle continuity must stay. None
# of the existing paired fruit actors owns the changed proximal flower
# material nodes (check exact existing source row provenance).
from fruit_node_continuity import GROUP_ATTR,INDEX_ATTR
assert not any(int(q[INDEX_ATTR]) in affected['flower cluster '+str(q[GROUP_ATTR])] for q in rows['flat pods'])
q=Q/'ACTUAL-PRIMARY-JUVENILE-NODE-MATERIAL-CORRECTION-PROFILES-V1.csv';dt=np.asarray(corr,dtype='<f4').reshape(len(times),-1)
with q.open('x') as h:np.savetxt(h,dt,delimiter=',',fmt='%.9g')
assert np.array_equal(np.loadtxt(q,dtype='<f4',delimiter=',',ndmin=2),dt)
p=Q/'ACTUAL-PRIMARY-MATERIAL-ORGAN-DENSE-AGE-RELEASE-V1.json'
with p.open('x') as h:json.dump({'kind':'Actual native original material ring source + exact source candidate, dense real leaf age/actual release and same old fascicle nodes. Pure only; no native or donor-size change','actualNativeRawSHA256':H(P),'actualPrimaryKeyProofSHA256':H(proof),'actualOldNativeOrganKeyProofSHA256':H(Q/'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json'),'actualJuvenileSourceGroup':g,'actualOriginalGroupTotalRows':len(rows[g]),'actualChangedOriginalRows':idx,'actualAllOtherGroupRowsRemainExact':len(rows[g])-len(idx),'actualPreservedOriginalShapeKeysAndAdditionalSparseRelativeCorrections':True,'actualOriginalPointBasisSHA256':h32(basis),'actualCorrectionSourceFrameTimes':times,'actualCorrectionSourceCSVName':q.name,'actualCorrectionSourceCSVBytes':q.stat().st_size,'actualCorrectionSourceCSVSHA256':H(q),'actualCorrectionSourceNumericFloat32SHA256':h32(dt),'actualFullRelativeCorrectionKeyCoordinateSHA256':full_deck_sha,'actualMaxStoredRelativeCorrectionPointErrorM':maxerr,'actualMinimumPhysicalRadialInsideMarginAtAuthoredSourceSamplesM':minmargin,'actualOriginalNewHostOutwardDotMinimum':float(min(original_margin)),'actualConstrainedMaterialEulerOriginalFlutterOutwardDotMinimum':float(min(new_margin)),'actualEveryRealAffectedJuvenileMaterialEuler':orient,'actualOriginalStoredSourceRestPositionAtExactReleaseByRow':release_old,'actualNewSourceRestPositionAtExactReleaseByRow':release_new,'actualMatureFascicleSameMaterialSeatAndEuler':mature_transfer,'actualAllOriginalPairedFruitNodesUnaffected':True,'actualStillNeedsBetweenCorrectionKeyAndGroundContactProof':True,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),H(q),'keys',len(times),'margin',minmargin,'err',maxerr,'outward',min(new_margin),flush=True)
