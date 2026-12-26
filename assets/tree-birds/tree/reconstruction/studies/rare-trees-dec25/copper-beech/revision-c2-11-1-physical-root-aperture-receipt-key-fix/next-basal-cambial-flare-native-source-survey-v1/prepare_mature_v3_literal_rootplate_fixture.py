#!/usr/bin/env python3
"""Bind exact held mature candidate only for one reversible matched geometry diagnostic. No native launch."""
from pathlib import Path
import json
import numpy as np
Q=Path(__file__).resolve().parent
src=Q/'prove_actual_basal_host_transport_age_keys_v1.py'
ns={'__file__':str(src),'__name__':'exact_mature_source_geometry_diagnostic'}
exec(compile(src.read_text().split('new={};proof=[]')[0],str(src),'exec'),ns)
H,F,J=ns['H'],ns['F'],ns['J'];base,scope=ns['base'],ns['scope'];route,controls,deformed=ns['route'],ns['controls'],ns['deformed']
x=base[282];y,w=ns['apply'](x,282);assert F(y)==ns['selected']['actualNewStemRootPlateWholeSourceSHA256']
oldwind=deformed(x,route,controls[282],282);newwind=deformed(y,route,controls[282],282)
proof=Q/'ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-V1.json';z=J(proof);assert z['actualKeyGeometryHoldFrames']==[169,254] and z['actualOriginalSourceKeyProofs'][-1]['actualNewWholeWoodSHA256']==F(y)
csv=Q/'ACTUAL-MATURE-V3-F282-BASAL-LITERAL-SOURCE-AND-WIND-FIXTURE.csv'
v=np.column_stack((scope,x[scope],y[scope],oldwind[scope],newwind[scope]))
with csv.open('x') as f:np.savetxt(f,v,delimiter=',',fmt=['%d']+['%.9g']*12)
r=np.loadtxt(csv,delimiter=',');assert np.array_equal(r[:,0],scope) and np.array_equal(r[:,1:].astype('<f4'),v[:,1:].astype('<f4'))
p=Q/'MATURE-V3-F282-LITERAL-DIAGNOSTIC-FIXTURE.json'
with p.open('x') as f:json.dump({'kind':'Exact one mature f282 native geometry diagnostic, explicitly not accepted across whole lifecycle','actualPriorStockSHA256':z['actualPriorCurrentStockSHA256'],'actualExactHeldAllAgeProofSHA256':H(proof),'actualWholeLifeHeldOtherSourceFrames':[169,254],'actualOriginalF282ShapeKeyCount':len(x),'actualOriginalF282WholeKeySHA256':F(x),'actualTemporaryMatureCandidateF282WholeKeySHA256':F(y),'actualScopeRows':len(scope),'actualOldOriginalScopeSHA256':F(x[scope]),'actualNewCandidateScopeSHA256':F(y[scope]),'actualOldDeformedScopeSHA256':F(oldwind[scope]),'actualNewDeformedScopeSHA256':F(newwind[scope]),'actualCSVFileName':csv.name,'actualCSVSHA256':H(csv),'actualAllOtherOriginalSourceRowsExact':len(x)-len(scope),'actualSourceApertureAtF282':w,'nativeStarted':False},f,sort_keys=True,indent=2);f.write('\n')
print(H(p),H(csv),flush=True)
