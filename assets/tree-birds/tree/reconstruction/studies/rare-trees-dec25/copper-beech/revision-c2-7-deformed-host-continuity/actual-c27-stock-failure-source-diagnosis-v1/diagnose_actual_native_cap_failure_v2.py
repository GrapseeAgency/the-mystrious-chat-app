#!/usr/bin/env python3
"""Actual exact C2.7 stock failure source diagnosis from neutral raw Blender
4.3 saved float32 coordinate blocks and exact author wind/shape arithmetic.
No bpy or native launch. Emulation distinct from an actual evaluated
depsgraph; do not identify runtime witness without exact logged/actual data.
"""
from pathlib import Path
import hashlib,json,struct,mmap,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;V=D/'native-deformed-host-stock-v5'
def need(c,m):
 if not c:raise AssertionError(m)
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
EP=V/'EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json';B=V/'NATIVE-DEFORMED-PINS.json';E=J(EP);b=J(B);N=E['nativeFileStem'];raw=D/'sanitized-v1'/(N+'.portable.blend');log=D/'proof-native-deformed'/(N+'.compact.inspect.log')
need(H(EP)=='aa19089d89f50c71d0815bbda8b74c5547e4f4abe7f8aba43b90e0d84d3552df' and b['originalNativeSHA256']=='d62673c88269c2d704b7b40338fc672f80afe938ca52bb2b8ad7b8cac648b69f' and H(raw)==b['neutralRawSHA256']=='596bd700ce428ae65d8ecbabd96e6225d8d088a6bf7010716322f64885eadc45','the exact actual locally neutral current native saved bytes')
need(H(D/'compressed-portable-v1'/(N+'.portable.blend'))==b['compactSHA256']=='2397e43b4fbaf2918e9f6bbc3b1248204a8c9d04c5ccc47de7c14cf879633b67' and H(log)=='fd91805028319fa67468b98dbc946f1782c363796f3dae4c03ef2f18ccfb9172' and not (D/'proof-native-deformed'/(N+'.compact.inspect.json')).exists(),'preserve exact actual failed native attempt, no report')
lines=log.read_text().splitlines();guard=json.loads(lines[0]);result=json.loads(lines[-1]);need(result['exit']==19 and not result['outputExists'] and 'actual native deformed selected cap point outside assigned physical parent ring' in '\n'.join(lines) and 'line 94' in '\n'.join(lines),'exact actual native root fail condition')
need(H(D/'src/build_species.py')==J(D/E['sourceManifestName'])['files']['src/build_species.py']['sha256'] and H(V/'probe_deformed_stock.py')==b['nativeProbeSHA256'],'exact actual author wind and failed native predicate')
frames=(1,193,282);hashes={E['oldAndNewSourceWoodPoseHashes']['new'][str(f)]:f for f in frames};poses={};block={}
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  need(mm[:12]==b'BLENDER-v403','stock Blender 4.3 little endian native raw')
  off=12;seen=0;endseen=False
  while off+24<=len(mm):
   k,n,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,off);p=off+24;end=p+n;need(end<=len(mm),'actual native block bounds')
   if k==b'DATA' and n==E['expectedWoodVertices']*12:
    z=hashlib.sha256(mm[p:end]).hexdigest();f=hashes.get(z)
    if f is not None:
     v=np.frombuffer(mm[p:end],dtype='<f4').reshape(-1,3).copy()
     if f in poses:
      need(np.array_equal(poses[f],v),'duplicate exact saved basis/mesh data must be byte identical');block[f]['allByteIdenticalNativeDataOffsets'].append(p)
     else:
      poses[f]=v;block[f]={'actualNativeDataBlockOffset':p,'allByteIdenticalNativeDataOffsets':[p],'actualBytes':n,'actualDataSHA256':z,'actualStoredSourceFloat32DeckHashMatched':True}
   seen+=1
   if k==b'ENDB':need(n==0 and end==len(mm),'complete native block readback');endseen=True;break
   off=end
  need(endseen and set(poses)==set(frames),'actual exact native stored coordinate blocks read directly')
# Exact same native node-level scalar order as unchanged source (each
# explicit arithmetic output float32) vs independent float64 evaluation.
def wind32(v,f):
 x,y,z=v.T;F=np.float32;sec=F(f/24.)
 lift=np.power(np.minimum(F(1),np.maximum(F(0),z/F(21.6))),F(1.52))
 ph=F(sec*F(1.79))+(x*F(.73)+z*F(-.38));sw=np.sin(ph)
 yy=np.sin(F(sec*F(3.73))+y*F(1.12))
 dx=lift*(sw*F(.157)+yy*F(.047));dy=lift*(sw*F(.058)+yy*F(.014));dz=lift*(yy*F(.008))
 # f>=193 makes the unchanged early-young field exactly zero.
 return (v+np.stack((dx,dy,dz),1)).astype('<f4')
def wind64(v,f):
 a=v.astype(float);x,y,z=a.T;t=f/24.;lift=np.clip(z/21.6,0.,1.)**1.52;sw=np.sin(t*1.79+x*.73+z*(-.38));yy=np.sin(t*3.73+y*1.12)
 return (a+np.stack((lift*(sw*.157+yy*.047),lift*(sw*.058+yy*.014),lift*yy*.008),1)).astype('<f4')
def m(v,q):
 # Exact same geometric predicate and threshold as actual failed stock.
 b,n=q['parentBase'],q['parentSide'];t=q['parentSectionFraction'];x=v.astype(float) if v.dtype!=np.dtype('float64') else v;r=(1.-t)*x[b:b+n]+t*x[b+n:b+2*n];C=r.mean(0);R=r-C;A=np.cross(R[0],R[max(1,n//4)]);A/=max(np.linalg.norm(A),1e-20);X=R[0]-A*np.dot(R[0],A);X/=max(np.linalg.norm(X),1e-20);Y=np.cross(A,X)
 cap=x[q['childBase']:q['childBase']+q['childSide']];p=cap.mean(0)-C;point=np.array((np.dot(p,X),np.dot(p,Y)));poly=np.column_stack((R@X,R@Y));nxt=np.roll(poly,-1,axis=0);den=nxt[:,1]-poly[:,1];ok=(poly[:,1]>point[1])!=(nxt[:,1]>point[1]);cross=poly[:,0]+np.divide((point[1]-poly[:,1])*(nxt[:,0]-poly[:,0]),den,out=np.zeros(len(poly)),where=np.abs(den)>1e-20);inside=np.count_nonzero(ok&(point[0]<cross))%2==1
 d=nxt-poly;t0=np.clip(np.sum((point-poly)*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-30),0,1);dist=float(np.min(np.linalg.norm(point-poly-d*t0[:,None],axis=1)))
 return {'inside':bool(inside),'signedProjectedMarginM':dist if inside else -dist,'planeDeviationM':float(abs(np.dot(p,A))),'actualCapCentreM':list(map(float,cap.mean(0))),'actualParentSectionCentreM':list(map(float,C))}
result=[]
for f in (193,282):
 target=E['actualSelectedTargetNativeSampleWitnesses'][str(f)]
 key=poses[f];basis=poses[1];rel=(basis+(key-basis)).astype('<f4')
 views={'actualStoredNativeSourceFloat32':key.astype(float),'relativeShapeFloat32BeforeWind':rel.astype(float),'storedPlusExactNodeOrderFloat32Wind':wind32(key,f).astype(float),'relativePlusExactNodeOrderFloat32Wind':wind32(rel,f).astype(float),'storedPlusIndependentFloat64WindThenFloat32':wind64(key,f).astype(float),'relativePlusIndependentFloat64WindThenFloat32':wind64(rel,f).astype(float)}
 rows=[]
 for q in target:
  z={n:m(v,q) for n,v in views.items()};rows.append({'axis':q['axis'],'parent':q['parent'],'sourceExactVertexRingWitness':q,'allAlternativePhysicalMarginChecks':z,'separateRelativeShapeArithmeticMaxVertexRoundoffM':float(max(np.max(np.linalg.norm(key[q['parentBase']:q['parentBase']+2*q['parentSide']].astype(float)-rel[q['parentBase']:q['parentBase']+2*q['parentSide']].astype(float),axis=1)),np.max(np.linalg.norm(key[q['childBase']:q['childBase']+q['childSide']].astype(float)-rel[q['childBase']:q['childBase']+q['childSide']].astype(float),axis=1))))})
 counts={n:sum(x['allAlternativePhysicalMarginChecks'][n]['signedProjectedMarginM']<-4.e-6 for x in rows) for n in views}
 minimum={n:min(x['allAlternativePhysicalMarginChecks'][n]['signedProjectedMarginM'] for x in rows) for n in views}
 culprit=[x for x in rows if min(v['signedProjectedMarginM'] for v in x['allAlternativePhysicalMarginChecks'].values())<-4e-6];critical=sorted(rows,key=lambda x:min(v['signedProjectedMarginM'] for v in x['allAlternativePhysicalMarginChecks'].values()))[:8]
 result.append({'sourceDate':f,'actualNativeStoredSelectedContactRows':len(target),'thresholdNeverChangedM':4.e-6,'actualExactBinaryStoredSourceNativeBlock':block[f],'allAlternativeOutsideBeyondSameThresholdCounts':counts,'allAlternativeMinimumSignedMarginsM':minimum,'possiblyFailedNativeWitnessesEmulationOnly':culprit,'closestAlternativeWitnesses':critical})
 print(f,counts,minimum,'possible selected identities',[(x['axis'],x['parent']) for x in culprit],flush=True)
out={'kind':'Actual exact C2.7 native stock fail and independent binary source-coordinate + arithmetic diagnostic, no native reevaluation','actualFailedGuardExit':result and 19,'actualSourceFailureWallSec':json.loads(lines[-1])['wallSeconds'],'actualFailedPrivateLogSHA256':H(log),'actualNativeReceiptAbsent':True,'actualNeutralNativeRawSHA256':H(raw),'actualExactNativeCompactSHA256':b['compactSHA256'],'sourceManifestSHA256':E['sourceManifestSHA256'],'actualBasisNativeBlock':block[1],'exactNativeWindSourceAuthorCodeSHA256':H(D/'src/build_species.py'),'exactFailedPredicateSHA256':H(V/'probe_deformed_stock.py'),'actualOriginalSourceFPS':24,'actualOriginalHeightM':21.6,'nativeFailLoggedFrameAndAxis':None,'frame132And161HaveZeroSelectedTargetRows':True,'possibleNativeFailFramesOnly':[193,282],'newNativeStarted':False,'sameThresholdM':4.e-6,'allFrameDiagnostics':result,'limitations':'Exact saved native float32 source blocks independently located by actual bytes. Math follows unchanged shape and GN field source with float32 storage and explicit node scalar order, plus independent float64 contrast. These are not actual evaluated native coordinates. Original failed log does not include date or individual target; a unique stable emulated failure is strong localization evidence, not runtime date/axis certification. No new proof or acceptance without actual separately approved distinct readback or corrected source.'}
p=Q/'ACTUAL-C27-FAILED-STOCK-SOURCE-DIAGNOSIS.json'
with p.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write('\n')
print('diagnosis',H(p),p.stat().st_size,flush=True)
