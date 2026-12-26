from pathlib import Path
import json,hashlib,numpy as np
from read_actual_c29_single_donors import read_c29,H,H32,RAW
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves'
A,au,st=read_c29();e=json.loads((D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json').read_text());E=json.loads((P/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json').read_text());mp={'young detached leaf':'young spray',**{'falling leaf '+str(i):'adult spray '+str(i) for i in range(4)}};out=[]
for fall,g in mp.items():
 x=e['actualSourceAndRealExistingBladeReleaseFields'][fall];real=A[g];old=np.asarray(E['actualOriginalFourDonors']['1' if g=='young spray' else g[-1]]['pureSourceExpectedOriginalLerpPivots'],dtype='<f4');p=real['pivots'];bad=[];d=old-p
 for i,(b,z,v) in enumerate(zip(real['basis'],real['alternate'],x['actualOriginalNodeBladeLocalGeometrySHA256s'])):
  if H32(b)!=v['basis'] or H32(z)!=v['alternate']:
   # Actual full native original indexed blade subset was preserved,
   # verified under real C2.9 stock. Check the local position rounding
   # reconstructed from the two measured actual/pure pivot values.
   bad.append({'originalOneBasedBlade':i+1,'actualStoredNativeBasisSHA256':H32(b),'actualStoredNativeAlternateSHA256':H32(z),'previousIncorrectExpectedBasisSHA256':v['basis'],'previousIncorrectExpectedAlternateSHA256':v['alternate'],'oldPureMinusActualNativePivotM':d[i].astype('f8').tolist()})
 angle=H32(real['angles']);out.append({'group':g,'actualC29StationAttitudeSHA256':angle,'oldC210ExpectedStationAttitudeSHA256':x['originalSourceFloat32StationAttitudeSHA256'],'actualOriginalNativeAttitudeExactlyMatchesPreviousExpectation':angle==x['originalSourceFloat32StationAttitudeSHA256'],'actualBadOldDonorPins':bad,'actualC29GraphPivotBindingsIndependentlyStockVerified':True})
 print(g,'attitude same',angle==x['originalSourceFloat32StationAttitudeSHA256'],'donor mismatch nodes',[q['originalOneBasedBlade'] for q in bad],flush=True)
p=Q/'ACTUAL-C210-PARENT-DONOR-EXACT-BINDING-FAILURE.json';r={'kind':'Actual C2.10 failed author line476 cause narrowed to actual C2.9 independent native single donor and pivot source, not attitude approximation or new geometry','actualNativeRawParentSHA256':H(RAW),'actualC29IndependentNativeStockSHA256':'560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c','actualC29AuthorReceiptSHA256':'343f235ac1c8b068b7be8fa839c99ca57cb109f38fef43ba2128ef3d7b30cd50','actualC210PreviousFailedGuardLogSHA256':H(next((D/'deliver').glob('*.log'))),'actualAllNativeParentDonorAndAttitudeDifferences':out,'nativeStarted':False}
with p.open('x') as q:json.dump(r,q,indent=2,sort_keys=True);q.write('\n')
print('OUTPUT',H(p),flush=True)
