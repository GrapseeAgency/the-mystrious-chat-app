#!/usr/bin/env python3
"""Read exact original native adult point positions and exit fields from
actual saved bytes; no Blender and no season or camera edits."""
from pathlib import Path
import hashlib,json,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
E=P/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(E)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041';e=J(E)
raw=P/'sanitized-v1'/str(e['nativeFileStem']+'.portable.blend');assert H(raw)=='0162c2225f0207a3bea4a7bac96f62f80fb9b6666e3dc3e1ab5beca190c2b3d2'
G=[k for k in e['expectedOrgansByGroup'] if k.startswith('adult spray ')];lookup={};got={}
for g in G:
 n=e['expectedOrgansByGroup'][g]
 for k in ('Exit frame','Start frame','Support axis ordinal','Specimen scale'):
  lookup[(n*4,e['sourceScalarAttributeHashes'][g][k])]=(g,k)
 lookup[(n*12,e['actualExpectedSourceMeasuredStationPoseHashes'][g]['282'])]=(g,'actualMatureStoredPhysicalNodePosition')
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  pos=12;size={n for n,x in lookup}
  while pos+24<=len(mm):
   code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,pos);p=pos+24;end=p+n;assert end<=len(mm)
   if code==b'DATA' and n in size:
    x=mm[p:end];k=(n,hashlib.sha256(x).hexdigest())
    if k in lookup:
     q=lookup[k];v=np.frombuffer(x,dtype='<f4').copy()
     if q in got:assert np.array_equal(got[q],v)
     else:got[q]=v
   if code==b'ENDB':assert n==0 and end==len(mm);break
   pos=end
assert len(got)==len(lookup)
A=[];W=[];report=[]
for g in G:
 pos=got[g,'actualMatureStoredPhysicalNodePosition'].reshape(-1,3);end=got[g,'Exit frame'];start=got[g,'Start frame'];idx=np.flatnonzero((651>start-.01)&(651<end));assert np.all(end[idx]>672)
 A.extend(pos[:,2].tolist());W.extend(pos[idx,2].tolist())
 report.append({'group':g,'actualAllMatureStoredSourceNodes':len(pos),'actualRetainedWinterSprays':len(idx),'actualRetainedWinterPhysicalSourceNodeIndices':[int(i) for i in idx],'actualRetainedWinterHostAxisOrdinals':[int(got[g,'Support axis ordinal'][i]) for i in idx],'actualRetainedWinterStoredRestXYZM':[[float(v) for v in pos[i]] for i in idx],'actualRetainedSourceExitFrameValues':sorted(set(float(v) for v in end[idx])),'actualWinterRetainedNodeHeightRangeM':[float(pos[idx,2].min()),float(pos[idx,2].max())]})
A=np.asarray(A);W=np.asarray(W);assert len(A)==26955 and len(W)==201
from pathlib import Path
src=P/'src/species_anatomy.py';new=D/'src/species_anatomy.py';s=src.read_text();t=new.read_text();f=lambda x:x[x.index('def leaf_shader('):x.index('def slightly(',x.index('def leaf_shader('))];assert f(s)==f(t)
# Exact existing leaf_shader dry winter key colors, unchanged across C2.9;
# actual native key evaluation/optical appearance still need a guarded slot.
assert "(626,'926544'),(672,'78563e')" in f(s)
height=21.6;r={'kind':'Actual original stored native mature node and season scalar localization; unchanged candidate winter tissue source color, no optical/native claim','actualParentNeutralNativeRawSHA256':H(raw),'actualParentStockExpectationSHA256':H(E),'actualCurrentSourceManifestSHA256':H(D/'SOURCE-CHECKPOINT-C2-9.json'),'actualRetainedAdultSprays':len(W),'actualAllAdultSprays':len(A),'actualRetainedWinterSourceFraction':len(W)/len(A),'nominalSourceTreeHeightM':height,'actualAllAdultNodeHeightQuantilesM':[float(x) for x in np.quantile(A,[0,.25,.5,.75,1])],'actualRetainedWinterNodeHeightQuantilesM':[float(x) for x in np.quantile(W,[0,.25,.5,.75,1])],'actualRetainedWinterNodesAboveUpperHalfCount':int(np.count_nonzero(W>height*.5)),'actualRetainedWinterNodesAboveLowerCrownCriterion052Count':int(np.count_nonzero(W>height*.52)),'actualRetainedWinterNodesUpperThirdCount':int(np.count_nonzero(W>height*2/3)),'actualMatureAllSourceNodesUpperThirdCount':int(np.count_nonzero(A>height*2/3)),'actualPriorAndNewLeafShaderSourceByteExact':True,'unchangedOriginalDryWinterPigmentKeySRGBHex':{'626':'926544','672':'78563e'},'groupActualSourceLocalization':report,'reference':'Yale Nature Walk copper beech specimen, dry leaves may remain on lower portions of mature tree and saplings through winter; no change of original retention clock before actual optics.','limit':'Stored neutral parent point positions at the real mature source frame and exact native scalar Exit field (old true host/wind correction). Current native candidate and image not claimed. Actual per-blade extents can extend beyond seat height; optical and all-current native source readback remain needed.'}
p=Q/'ACTUAL-WINTER-MARCESCENCE-LOCALIZATION.json'
with p.open('x') as h:json.dump(r,h,sort_keys=True,indent=2);h.write('\n')
print('RESULT',H(p),'all height',r['actualAllAdultNodeHeightQuantilesM'],'winter height',r['actualRetainedWinterNodeHeightQuantilesM'],'upper half',r['actualRetainedWinterNodesAboveUpperHalfCount'],'upper third',r['actualRetainedWinterNodesUpperThirdCount'])
