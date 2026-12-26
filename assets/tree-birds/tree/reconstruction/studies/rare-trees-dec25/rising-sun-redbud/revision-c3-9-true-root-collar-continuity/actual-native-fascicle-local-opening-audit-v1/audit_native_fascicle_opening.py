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
def ease(t):q=np.clip(t,0,1);return q*q*(3-2*q)
def bez(x,p):
 lo=np.zeros_like(x,dtype=float);hi=np.ones_like(lo);x=np.asarray(x,float)
 for _ in range(45):
  u=(lo+hi)*.5;v=1-u;bx=v**3*p[0,0]+3*v*v*u*p[1,0]+3*v*u*u*p[2,0]+u**3*p[3,0]
  lower=bx<x;lo=np.where(lower,u,lo);hi=np.where(lower,hi,u)
 t=(lo+hi)*.5;v=1-t
 return v**3*p[0,1]+3*v*v*t*p[1,1]+3*v*t*t*p[2,1]+t**3*p[3,1]
def value(x,triples):
 x=np.asarray(x,float);out=np.where(x<triples[0,1,0],triples[0,1,1],triples[-1,1,1])
 for i in range(len(triples)-1):
  L,R=triples[i],triples[i+1];p=np.asarray([L[1],L[2],R[0],R[1]],float)
  inside=(x>=L[1,0])&(x<R[1,0]);assert np.all(np.diff(p[:,0])>=-1e-5)
  if inside.any():out[inside]=bez(x[inside],p)
 return out
def quant(x):return [float(v) for v in np.quantile(x,[0,.1,.25,.5,.75,.9,1])]
tot=Counter();rows=[]
for j,group in enumerate(groups):
 a=actual[group];b=a['Start frame'].astype(float);op=a['Open span'].astype(float);exit=a['Exit frame'].astype(float);close=a['Senescence span'].astype(float)
 assert (exit-b>op+close).all() and (op>0).all()
 # Threshold relative to the actual source cohort local nominal size. All
 # bloom onset cases below happen before senescence in the old source.
 # Invert smoothstep analytically by monotonic numerical bisection.
 def at(pct):
  lo=0.;hi=1.
  for _ in range(50):
   t=(lo+hi)/2
   if ease(t)<pct:lo=t
   else:hi=t
  t=(lo+hi)/2
  f=b+op*t;assert np.allclose(ease((f-b)/op)*ease((exit-f)/close),pct,atol=1e-10)
  return f,1-value(f,curve[j])
 f10,o10=at(.1);f25,o25=at(.25);f50,o50=at(.5);f90,o90=at(.9)
 o0=1-value(b,curve[j]);full_before_10=curve[j][-2,1,0]<=f10
 counts0={'nativeExistingFascicleRows':len(b),'nativeRowsBeginningAlreadyAtLeastHalfOpenAtZeroSize':int((o0>=.5).sum()),'nativeRowsAt10PercentLocalNominalSizeAlreadyAtLeastHalfOpen':int((o10>=.5).sum()),'nativeRowsAt10PercentLocalNominalSizeAlreadyAtLeast90PercentOpen':int((o10>=.9).sum()),'nativeRowsAt10PercentLocalNominalSizeFullyOpen':int(full_before_10.sum()),'nativeRowsAt25PercentLocalNominalSizeAlreadyAtLeast90PercentOpen':int((o25>=.9).sum()),'nativeRowsAt50PercentLocalNominalSizeFullyOpen':int((curve[j][-2,1,0]<=f50).sum())}
 tot.update(counts0)
 A,B=donors[j];v=np.linalg.norm(A-B,axis=1);moving=v>1e-7
 rows.append({'actualGroup':group,**counts0,'actualLocalBirthFrameQuantiles':quant(b),'actualLocalOpenSpanQuantiles':quant(op),'actualLocalTenPercentSizeFrameQuantiles':quant(f10),'actualDonorUnfoldFractionAtBirthQuantiles':quant(o0),'actualDonorUnfoldFractionAtTenPercentLocalNominalSizeQuantiles':quant(o10),'actualDonorUnfoldFractionAt25PercentLocalNominalSizeQuantiles':quant(o25),'actualDonorUnfoldFractionAt50PercentLocalNominalSizeQuantiles':quant(o50),'actualDonorUnfoldFractionAt90PercentLocalNominalSizeQuantiles':quant(o90),'actualDonorPhysicallyMovingPetalVertices':int(moving.sum()),'actualDonorUnfoldDisplacementMQuantilesForMovingVertices':quant(v[moving]),'actualUnfoldDisplacementAtTenPercentNominalSizeMedianM':float(np.max(v)*np.median(o10)*.1*np.median(a['Specimen scale'])),'actualEverySourceScalarFieldSHA256':{k:byteshash(a[k].tobytes()) for k in fields},'actualDonorAndAnimation':witness[j]})
report={'kind':'Actual prior C3.9 native source records and donor-action-linked seasonal opening audit; not optical or new native evaluation','actualPinnedCurrentNeutralNativeRawSHA256':H(raw.RAW),'actualPriorNativeStockReceiptSHA256':H(stock),'actualSourceGeometryGraphSHA256':H(ng),'actualSourceSpeciesAnatomySHA256':H(src),'actualExpectedNativeScalarHashSourceSHA256':H(E),'actualPriorRawSDNAParserSHA256':H(parser),'actualStoredNativeFascicleSourceTotals':dict(tot),'actualStoredSourceGroups':rows,'nativeStarted':False,'limitations':'Actual local source scale rises from zero, and flowers may naturally partly open before full size. The separate stored donor action has one global fold value per original donor type, not per actual individual cluster developmental age. The counts measure that distinct fold geometry, not whether flowers cannot biologically open at these sizes. This establishes cohort-independent petal unfolding timing and quantifies the strongest late cohorts; assess whether a small local-clock repair preserves spring composition and actual sources before creating another revision.'}
with (Q/'ACTUAL-C39-NATIVE-FASCICLE-OPENING-AUDIT.json').open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(dict(tot),sort_keys=True));print('REPORT',H(Q/'ACTUAL-C39-NATIVE-FASCICLE-OPENING-AUDIT.json'))
