#!/usr/bin/env python3
"""Exact C3.9 native raw donor geometry, action, and attachment-clock audit.
No Blender process, authored mutation, rendered/camera claim or new flowers."""
from pathlib import Path
import hashlib, importlib.util, json, mmap, struct
from collections import defaultdict, Counter
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def byteshash(q):return hashlib.sha256(q).hexdigest()
def J(p):return json.loads(p.read_text())
src=D/'src/species_anatomy.py';ng=D/'src/build_species.py';parser=D/'actual-native-leaf-fall-mass-continuity-audit-v1/read_actual_redbud_native_leaf_soil_geometry.py'
assert H(src)=='a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334'
assert H(ng)=='5684c83e5eecf3a60a11aca3bad18e31cc58cdade40827b829024f0326c35c25'
assert H(parser)=='c30010132653935db35030ecd8b26462e5fe6490e11f8ef6b3b946cc56eef349'
s=src.read_text();g=ng.read_text()
assert 'assign_key(key,[(1,1.),(315+2*j,1.),(330+2*j,.71),(340+2*j,.18),(347,0.),(672,0.)])' in s
assert "sz=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))" in g
assert "obj.inputs['Object'].default_value=proto" in g
sp=importlib.util.spec_from_file_location('raw',parser);raw=importlib.util.module_from_spec(sp);sp.loader.exec_module(raw)
assert H(raw.RAW)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E)
stock=D/'proof-native-true-root'/str(e['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7'
groups=['flower cluster '+str(j) for j in range(3)];fields=('Start frame','Exit frame','Open span','Senescence span','Support axis ordinal','Specimen scale','Wind and phyllotaxis phase')
counts={g:e['expectedOrgansByGroup'][g] for g in groups}
with raw.RAW.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 assert m[:12]==b'BLENDER-v403';ptrs={};dupes=set();blocks=[];pos=12
 while pos+24<=len(m):
  code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',m,pos);p=pos+24;end=p+n;assert end<=len(m)
  if ptr:
   if ptr in ptrs:dupes.add(ptr)
   else:ptrs[ptr]=(code,p,end,sd,nr)
  blocks.append((code,p,end,sd,nr,ptr))
  if code==b'DNA1':dna=bytes(m[p:end])
  if code==b'ENDB':assert n==0 and end==len(m);break
  pos=end
 F=raw.forms(dna);by={n:(i,z,ls) for i,(n,z,ls) in enumerate(F)}
 def ptr(off):return struct.unpack_from('<Q',m,off)[0]
 def get(p,name=None,size=None,nr=None):
  assert p in ptrs and p not in dupes
  c,a,z,sd,n=ptrs[p]
  if name:assert F[sd][0]==name,(name,F[sd][0])
  if size:assert z-a==size
  if nr:assert n==nr
  return a,z
 for n,z in ((b'Mesh',1712),(b'ID',208),(b'CustomDataLayer',120),(b'Key',312),(b'KeyBlock',184),(b'AnimData',248),(b'bAction',352),(b'FCurve',120),(b'BezTriple',72)):assert by[n][1]==z
 actual={};donors={};curve={};witness={}
 for code,a,z,sd,nr,p in blocks:
  if sd!=by[b'Mesh'][0] or nr!=1 or z-a!=1712:continue
  name=m[a+40:a+106].split(b'\0',1)[0][2:].decode('utf8')
  if name.startswith('Attachment cloud • '):
   group=name[len('Attachment cloud • '):].removesuffix(' · mesh')
   if group not in groups:continue
   count=struct.unpack_from('<i',m,a+240)[0];assert count==counts[group] and group not in actual
   u,v=get(ptr(a+264),b'CustomDataLayer');assert (v-u)%120==0;found={}
   for i in range(u,v,120):
    k=m[i+32:i+100].split(b'\0',1)[0].decode('utf8')
    if k not in fields:continue
    assert k not in found
    u0,v0=get(ptr(i+104),size=count*4);q=m[u0:v0];assert byteshash(q)==e['sourceScalarAttributeHashes'][group][k];found[k]=np.frombuffer(q,dtype='<f4').copy()
   assert set(found)==set(fields);actual[group]=found
  if not name.startswith('Cercis fascicle '):continue
  j=int(name[len('Cercis fascicle ')])-1;assert 0<=j<3 and j not in donors
  count,edges,polys,corners=struct.unpack_from('<4i',m,a+240);assert count==1685+(0,674,1011)[j] and polys==(1295,1813,2072)[j]
  ka,kz=get(ptr(a+224),b'Key',312,1);data=[]
  for i,k0 in enumerate((ptr(ka+264),ptr(ka+272))):
   y,b=get(k0,b'KeyBlock',184,1);label=m[y+48:y+112].split(b'\0',1)[0];assert label==(b'Basis' if i==0 else b'Petal fold to true open pea corolla')
   p0,q0=get(ptr(y+40),size=count*12);data.append(np.frombuffer(m[p0:q0],dtype='<f4').reshape(count,3).copy())
  donors[j]=data
  aa,az=get(ptr(ka+208),b'AnimData',248,1);ac,ae=get(ptr(aa),b'bAction',352,1)
  assert ptr(ac+256)==ptr(ac+264)!=0;fa,fz=get(ptr(ac+256),b'FCurve',120,1);pn,pz=get(ptr(fa+88));assert m[pn:pz]==b'key_blocks["Petal fold to true open pea corolla"].value\0'
  n=struct.unpack_from('<i',m,fa+64)[0];assert n==6
  a0,z0=get(ptr(fa+48),b'BezTriple',n*72,n);v=np.asarray([struct.unpack_from('<9f',m,a0+i*72) for i in range(n)],dtype='<f4').reshape(n,3,3)
  assert np.array_equal(v[:,1,:2],np.asarray([(1,1.),(315+2*j,1.),(330+2*j,.71),(340+2*j,.18),(347,0.),(672,0.)],dtype='<f4'));curve[j]=v[:,:,:2].copy()
  witness[j]={'nativeMeshName':name,'nativeVertices':count,'nativePolygons':polys,'nativeCorners':corners,'actualOpenBasisSHA256':byteshash(data[0].tobytes()),'actualFoldedAlternateSHA256':byteshash(data[1].tobytes()),'actualFcurveBezierTriplesSHA256':byteshash(m[a0:z0]),'actualParentKeyActionChannelVerified':True,'actualKeyFramesAndHandles':v[:,:,:2].tolist()}
 assert set(actual)==set(groups) and set(donors)==set(curve)=={0,1,2}

def ease(t):
 x=np.clip(t,0,1);return x*x*(3-2*x)
# Same native own birth/open clock controls opening and old visible scale.
# A finite instancing bank is a disclosed bounded representation of this
# continuous original donor morph, not an exact arbitrary-time morph.
stages=(16,32,64,128);maxerr={n:0. for n in stages};maxstep={n:0. for n in stages};bound={n:0. for n in stages};bygroup=[];frames=np.arange(1.,672.001,.25);pv=np.zeros(len(frames),np.int64);pp=np.zeros_like(pv);pc=np.zeros_like(pv);allv=0;allp=0;allc=0
for j,g in enumerate(groups):
 a=actual[g];b=a['Start frame'].astype(float);op=a['Open span'].astype(float);x=a['Exit frame'].astype(float);cl=a['Senescence span'].astype(float);sc=a['Specimen scale'].astype(float);A,B=donors[j]
 delta=np.linalg.norm(A.astype(float)-B.astype(float),axis=1);v=int(witness[j]['nativeVertices']);p=int(witness[j]['nativePolygons']);c=int(witness[j]['nativeCorners']);allv+=v;allp+=p;allc+=c;d=float(delta.max());limit={n:d*float(sc.max())/(2*n) for n in stages};worst={n:0. for n in stages};worststep={n:0. for n in stages};peak=0;viscount=0
 for k in range(0,len(frames),24):
  f=frames[k:k+24,None];u=ease((f-b)/op);size=sc*u*ease((x-f)/cl);active=(f>b-.01)&(f<x)&(size>1e-8);partial=active&(u>0)&(u<1)
  n0=partial.sum(1);pv[k:k+len(f)]+=n0*v;pp[k:k+len(f)]+=n0*p;pc[k:k+len(f)]+=n0*c;peak=max(peak,int(n0.max()));viscount+=int(active.sum())
  for n in stages:
   m=np.floor(u*n+.5)/n;error=d*size*np.abs(m-u);worst[n]=max(worst[n],float(np.max(error[active],initial=0.)));worststep[n]=max(worststep[n],float(np.max((d*size/n)[active],initial=0.)))
 for n in stages:maxerr[n]=max(maxerr[n],worst[n]);maxstep[n]=max(maxstep[n],worststep[n]);bound[n]=max(bound[n],limit[n])
 # Exact stage endpoint hashes independently reconstruct from native donor.
 bank={}
 for n in stages:
  sha=[]
  for k in range(n+1):
   if k==0:y=B.copy()
   elif k==n:y=A.copy()
   else:y=(B.astype(float)*(1-k/n)+A.astype(float)*(k/n)).astype('<f4')
   sha.append(byteshash(y.tobytes()))
  bank[str(n)]={'actualContinuousOriginalDonorSampleShapeFloat32SHA256ByStage':sha,'actualMaximumObservedWorldGeometryVertexQuantizationM':worst[n],'actualAnalyticalWorldGeometryVertexQuantizationUpperM':limit[n],'actualMaximumPhysicalStageSwitchDisplacementM':worststep[n]}
 bygroup.append({'actualGroup':g,'actualOriginalActorCount':len(b),'actualPeakTrueOwnPartialOpeningCount':peak,'actualWorldVisibleQuarterSamples':viscount,'actualOpenClockFrameRange':[float(op.min()),float(op.max())],'actualOwnSourceScaleRange':[float(sc.min()),float(sc.max())],'actualNativeOriginalDonorVertices':v,'actualNativeOriginalDonorPolygons':p,'actualNativeOriginalDonorCorners':c,'actualOriginalDonorMaxLocalOpenFoldDisplacementM':d,'actualOriginalOpenBasisSHA256':witness[j]['actualOpenBasisSHA256'],'actualOriginalFoldedAlternateSHA256':witness[j]['actualFoldedAlternateSHA256'],'actualSourceStageBank':bank})
 # Exact analytical source opening follows own source size onset. Anchor,
 # scale, all original clock, donor topology/material and rest unchanged.
 assert sum(v0.size for v0 in (b,op,x,cl,sc))==5*len(b)
candidate=min(n for n in stages if bound[n]<.00005)
i=int(pv.argmax())
out={'kind':'Actual original native source organ-local corolla timing and bounded instancing representation audit','nativeStarted':False,'actualNativeRawSHA256':H(raw.RAW),'actualPriorNativeFascicleOpeningAuditSHA256':H(Q/'ACTUAL-C39-NATIVE-FASCICLE-OPENING-AUDIT.json'),'actualOriginalActorCount':sum(x['actualOriginalActorCount'] for x in bygroup),'actualAllSourceQuarterFramesConsidered':len(frames),'actualExactContinuousOwnOpeningLaw':'smoothstep(clamp((frame-original_start)/original_open_span))','actualNoSizeClockOwnerCountOrDonorEndpointChange':True,'actualCurrentSourceQuarterFrameExactRealizationPeak':{'frame':float(frames[i]),'vertices':int(pv[i]),'polygons':int(pp[i]),'corners':int(pc[i]),'maxPolygonsAnySample':int(pp.max()),'maxCornersAnySample':int(pc.max())},'actualCandidateInstancingRepresentations':{str(n):{'actualMaxObservedWorldVertexErrorM':maxerr[n],'actualWorldVertexErrorUpperM':bound[n],'actualMaxVisibleAdjacentShapeBankStepM':maxstep[n],'actualMaximumDistinctMeshVariantsVertices':(n+1)*allv,'actualMaximumDistinctMeshVariantsPolygons':(n+1)*allp,'actualMaximumDistinctMeshVariantsCorners':(n+1)*allc} for n in stages},'actualProposedSmallestBankUnderConservativeFiftyMicrometreWorldError':candidate,'actualGroups':bygroup,'limitation':'Exact continuous mathematical fold target; practical instancing candidate samples existing original donor morph at explicit equally spaced states. Native optical and actual runtime bank ordering are not established; no claim of arbitrary-time mathematical geometric continuity in the finite representation.'}
p=Q/'ACTUAL-C39-FASCICLE-OWN-OPENING-FIELD-BANK-BOUND-V1.json'
with p.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
print('OUTPUT',H(p),'peak',out['actualCurrentSourceQuarterFrameExactRealizationPeak'],'candidate',candidate,'bounds',bound,'observed',maxerr,flush=True)
