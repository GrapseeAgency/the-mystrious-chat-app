"""Recover only exact complete top-level values from sealed partial native JSON, no repair or fabrication."""
import json,hashlib,sys,numpy as np
from pathlib import Path
Q=Path(__file__).resolve().parent;D=Q.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
v=D/'proof-native-seasonal-v4-label-readback-v1';p=next(v.glob('*.inspect.json'));log=next(v.glob('*.inspect.log'))
assert H(p)=='4b06675320cccb04a7fd3cc4e31e88b6fb51ac1045326f4116d8abcd1660dfad' and p.stat().st_size==44553 and H(log)=='d6482fd99488cc5ec5d02eaf2a8ddb2ba10e1f10eca4c4c01b7ad4c288acbb91'
raw=p.read_text();d=json.JSONDecoder();ws=lambda i:i+len(raw[i:])-len(raw[i:].lstrip());i=ws(0);assert raw[i]=='{';i+=1
complete={};incomplete=None
while True:
 i=ws(i);k,j=d.raw_decode(raw,i);j=ws(j);assert raw[j]==':';j=ws(j+1)
 try:value,end=d.raw_decode(raw,j)
 except json.JSONDecodeError:
  incomplete=k;break
 complete[k]=value;i=ws(end)
 if i>=len(raw) or raw[i]!='\x2c':break
 i+=1
assert incomplete=='actualNewJuvenileInstanceFrames' and raw.rstrip().endswith('"actualAttachedToOriginalSourceNodes":')
assert len(complete['actualCultivarMatureNativeMaterial'])==4 and all(r['actualAllNativeSourceKeyValuesAndWiringExact'] for r in complete['actualCultivarMatureNativeMaterial'])
assert complete['actualNativeWoodDeck']['allStoredCoordinateHashesExact'] and complete['actualNativeWoodPoseCount']==35
s=log.read_bytes();last=json.loads(s.splitlines()[-1]);assert last['exit']==19 and last['outputExists'] is True and b'Object of type int64 is not JSON serializable' in s
# Demonstrate exact ordinary scalar conversion for every possible count
# range, with actual NumPy boolean expression semantics. No missing
# native value is inferred, and no partial file is completed or edited.
a=np.arange(439,dtype=np.float32);checks=[]
for f in range(440):
 x=sum(f>v for v in a);assert int(x)==f and json.loads(json.dumps(int(x)))==f;checks.append(int(x))
z={'kind':'Actual previous C3.7 stock readback reached report serialization; incomplete output preserved, not a completed independent stock proof','exactActualPartialReportSHA256':H(p),'exactActualPartialReportBytes':p.stat().st_size,'exactActualPrivateGuardLogSHA256':H(log),'actualGuardExit':last['exit'],'actualGuardWallSeconds':last['wallSeconds'],'actualLastIncompleteTopLevelKey':incomplete,'actualLastIncompleteField':'actualAttachedToOriginalSourceNodes','actualCompleteTopLevelFieldNames':list(complete),'actualCompleteMaturePigmentFieldsFromPartial':complete['actualCultivarMatureNativeMaterial'],'actualCompleteStoredWoodDeckFromPartial':complete['actualNativeWoodDeck'],'actualOtherCompleteFieldsNotFabricated':True,'nativeWholeStockProofCompleted':False,'sourceCause':'Python sum over numpy.bool_ comparisons returns numpy.int64 for nonzero counts. Cast three exact attached/airborne/landed integer counts explicitly to ordinary int before JSON. No assertion, stage, geometry, guard or source value changes.','pureExactIntegerConversionCheckCount':len(checks),'pureConversionFullCountRange':[min(checks),max(checks)],'noIncompleteValueReconstruction':True,'nativeStarted':False}
print(json.dumps(z,indent=2,sort_keys=True))
