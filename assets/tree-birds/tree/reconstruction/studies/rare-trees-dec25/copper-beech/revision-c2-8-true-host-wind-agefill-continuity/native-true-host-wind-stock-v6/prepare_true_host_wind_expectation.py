#!/usr/bin/env python3
"""Exact new source expectation; pure source, no native process."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-7-deformed-host-continuity'
sys.path.insert(0,str(D/'src'));import cambial_wood as C
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
m=D/'SOURCE-CHECKPOINT-C2-8.json';j=J(m);assert all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in j['files'].items())
p=P/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json';assert H(p)=='aa19089d89f50c71d0815bbda8b74c5547e4f4abe7f8aba43b90e0d84d3552df'
x=J(p);proof=D/'proof/FINAL-TRUE-HOST-WIND-AGEFILL-SOURCE-PROOF.json';z=J(proof);assert H(proof)==j['actualMotionAndAgeFillSourceProofSHA256'] and z['allPotentialOutsideOriginalFourMicroMeterPredicate']==z['totalUnintendedNewSourceWindTriangleContacts']==0
assert z['allOriginalWoodAndOtherGroupRestSourceUnchanged'] and z['actualOldAgeFillOriginal16KeysByteExact'] and z['actualAgeFillFrozenReleaseAndGrade']['allOriginalReleaseGradeFieldsByteExact']
x.update({'kind':'Exact C2.8 current native stock expectation after prior C2.7 actual fail; shape and all original clocks intact','sourceManifestName':m.name,'sourceManifestSHA256':H(m),'nativeFileStem':'Copper-Beech-Cambial-Rootplate-C2-8-True-Host-Wind-Agefill-Continuity','priorC27ExpectationSHA256':H(p),'actualWindAgeFillSourceProofSHA256':H(proof),'actualWindPolicySHA256':H(D/'src/TRUE-HOST-WIND-MOTION-POLICY.json'),'actualFailedPriorSourceDiagnosticSHA256':H(D/'proof/ACTUAL-C27-FAILED-STOCK-SOURCE-DIAGNOSIS.json'),'actualOldSourceNativeFailedLogSHA256':'fd91805028319fa67468b98dbc946f1782c363796f3dae4c03ef2f18ccfb9172','newExactWindReferencePoseHashes':z['actualAllControlPoseFloat32SHA256'],'newExpectedWindRouteAxes':z['actualWindRiskAxes'],'newExactWoodRouteFieldSHA256':z['actualWoodRouteFieldSHA256'],'actualWindAffectedOrganRouteHashes':z['actualAffectedOrganRouteFieldHashes'],'actualWindAffectedOrganRouteCounts':z['actualOrgansRouteCounts'],'actualRouteWoodVertexCounts':z['actualWoodRouteVertexCounts'],'actualOriginalMatureWindControlPoints':114,'actualNativeContactOnlyMatureDates':[330,334,413,568,644],'actualNewAgeFillSourceKeys':[r['frame'] for r in z['actualAddedAgeFillKeys']],'actualNewAgeFillExactSourceMotionProofRows':z['actualAddedAgeFillKeys'],'nativeStarted':False})
x['actualExpectedSourceMeasuredStationPoseHashes']['age-fill leaf']=z['actualNewAgeFillExactStoredPoseSHA256']
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);rr=C.org('copper-beech',sp,a)['age-fill leaf'];pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');selected=pol['selectedStrictDetachedAxes']
def section(k,u,f):
 b,n,t=L[k];r=C.reach(a[k],f);mp=C.mapped(t,r);u=min(u,r);i=int(np.clip(np.searchsorted(mp,u,side='right')-1,0,len(mp)-2));z=float(np.clip((u-mp[i])/max(mp[i+1]-mp[i],1e-15),0,1));return int(b+i*n),int(n),z
f=254;q=[]
for k in sorted(selected):
 if C.birth_switch(a[k])>f:continue
 h=a[k]['host'];b,n,t=section(h,a[k]['seat'],f);c,nc,_=L[k];q.append({'axis':k,'parent':h,'parentBase':b,'parentSide':n,'parentSectionFraction':t,'childBase':int(c),'childSide':int(nc)})
assert len(q)==362
x['actualSelectedTargetNativeSampleWitnesses']['254']=q
x['actualIndividuallyCorrectedAgeFillNativeTargets']=[]
for f,i in [(148,0),(169,5)]:
 r=rr[i];h=r['owner'];b,n,t=section(h,r['seat'],f)
 x['actualIndividuallyCorrectedAgeFillNativeTargets'].append({'frame':f,'originalRow':i,'actualOwner':h,'ownerOrdinal':tuple(a).index(h),'parentBase':b,'parentSide':n,'parentSectionFraction':t,'birth':float(r['birth']),'release':float(r['drop'])})
p=Q/'EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json'
with p.open('x') as h:json.dump(x,h,indent=2,sort_keys=True);h.write(chr(10))
print('expected',H(p),p.stat().st_size)
