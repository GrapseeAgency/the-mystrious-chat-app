#!/usr/bin/env python3
"""Pure actual raw prior/current stock comparison. No native/scene mutation.
Block address/pointer renumbering is not considered geometry changed."""
from pathlib import Path
import collections,hashlib,json,mmap,struct,sys
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity';A=D/'native-local-leaf-transfer-stock-v8-ready'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
old=next((P/'sanitized-v1').glob('*.blend'));new=next((D/'sanitized-v1').glob('*.blend'));b=J(A/'NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json')
assert H(old)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73' and H(new)==b['neutralRawSHA256']
# Exact previous stock expected source hashes, stored geometry and organ scalar
# source independent of pointer layout. Match every raw data array directly.
ep=P/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';e=J(ep)
assert H(ep)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48'
hx={}
for n,x in [('woodShape',e['oldAndNewSourceWoodPoseHashes']['new']),('organPointPose',e['actualExpectedSourceMeasuredStationPoseHashes']),('organSourceScalar',e['sourceScalarAttributeHashes']),('oldReleaseGrade',e['sourceAllDetachedGroupReleaseAndGradeHashes'])]:
 def walk(v,parts):
  if isinstance(v,dict):
   for k,z in v.items():walk(z,[*parts,k])
  elif isinstance(v,str) and len(v)==64 and all(c in 'abcdef0123456789' for c in v):hx['/'.join(parts)]=v
 walk(x,[n])
x=J(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')
for g,z in x['actualAllOriginalDirectLeafSourceActorTransfers'].items():
 for k,v in z.items():
  if k.startswith('actualOld') and isinstance(v,str) and len(v)==64:hx['oldLeaf/'+g+'/'+k]=v
for k,v in x['actualOriginalTrueNativeTerrainSource'].items():
 if isinstance(v,str) and len(v)==64:hx['soil/'+k]=v
blocks={};pointerfree={}
for label,p in [('old',old),('new',new)]:
 with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  raw=collections.Counter();allb=collections.Counter();numeric=collections.Counter();shape={}
  i=12
  while i+24<=len(m):
   c,n,addr,sd,nr=struct.unpack_from('<4sIQii',m,i);u=i+24;v=u+n;assert v<=len(m);s=hashlib.sha256(m[u:v]).hexdigest()
   allb[(c.decode('ascii'),sd,n,nr)]+=1
   if c==b'DATA':
    raw[s]+=1;shape[s]=(sd,n,nr)
    if sd==0:numeric[(s,n,nr)]+=1
   if c==b'ENDB':assert v==len(m);break
   i=v
  blocks[label]=(raw,allb,shape);pointerfree[label]=numeric
O,N=blocks['old'],blocks['new'];rawonly=[(k,h,O[2].get(h),N[2].get(h)) for k,h in hx.items() if O[0][h] or N[0][h]]
groups={}
for k,h,oo,nn in rawonly:
 q=groups.setdefault(k.split('/')[0],{'actualRawMatchedInBoth':0,'onlyOriginal':[],'onlyCurrent':[]})
 if oo and nn:q['actualRawMatchedInBoth']+=1
 elif oo:q['onlyOriginal'].append({'key':k,'sha256':h,'block':oo})
 elif nn:q['onlyCurrent'].append({'key':k,'sha256':h,'block':nn})
compare=pointerfree['old']-pointerfree['new']
res={'kind':'Pure actual old/current neutral raw independent source array data block readback (not RNA, not native stock acceptance)','originalNeutralRawSHA256':H(old),'currentNeutralRawSHA256':H(new),'actualReadbackBySourceFieldCategory':groups,'unmatchedSourceHashesNotRawBlockEncodedCount':len(hx)-len(rawonly),'actualNumericSDNA0OriginalDataBlockCount':sum(pointerfree['old'].values()),'actualNumericSDNA0OriginalDataBlockMissingCount':sum(compare.values()),'actualSomeUnmatchedRawDataMayBeSerdePaddingOrPackedLayout':True,'actualPriorAuthorInventorySHA256':b['actualOriginalSourceInventorySHA256'],'actualFailedIndependentGuardLogSHA256':H(next((D/'proof-native-local-leaf-transfer-v8').glob('*.log'))),'nativeStarted':False}
with (Q/'ACTUAL-RAW-INDEPENDENT-OLD-SOURCE-ARRAY-READBACK.json').open('x') as h:json.dump(res,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps(res,sort_keys=True),flush=True)
