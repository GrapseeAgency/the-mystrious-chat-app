#!/usr/bin/env python3
"""One full original-source parity check and compact V2 root transform parity.
No native. Run only in root-coordinated source lane with sufficient resources.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=HERE/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py';Q=HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json'
assert H(P)=='8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60' and H(Q)=='83fe61089ad27d4b6bbc464c411f30adb137f77810977b8985067a6be7eb50f5'
src=P.read_text();env={'__file__':str(P),'__name__':'cold_factory_setup'};exec(compile(src[:src.index('records=[];held=[]')],str(P),'exec'),env)
cw,g,L,grade,F=(env[n] for n in ('cw','g','L','grade','F'))
from copper_fagus_cold_root_only_original_index_kernel_dec28_v1 import prepare
from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import apply_weights
p=argparse.ArgumentParser();p.add_argument('--frame',choices=(1,9,48),type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();assert not a.out.exists()
q=json.loads(Q.read_text());expected=next(r for r in q['dates'] if r['frame']==a.frame);w=q['actualStableWeights']
fn,sub,CL,ids,remap=prepare(cw,g,L);compact=fn(a.frame);full=cw.wood_at(g,L,a.frame)
assert F(full)==expected['oldSHA256'] and np.array_equal(compact,full[ids]),'exact compact old source rows equal known full original factory geometry'
compact2,m=apply_weights(sub,CL,compact,grade,a.frame,w);full2,m2=apply_weights(g,L,full,grade,a.frame,w)
assert F(full2)==expected['candidateSHA256'] and np.array_equal(compact2,full2[ids]),'exact compact physically corrected V2 source rows equal earlier known full source candidate'
assert tuple(x.axis for x in m)==tuple(x.axis for x in m2)
report={'kind':'Actual exact source original and V2 corrected compact row parity against known full Git factory shape','frame':a.frame,'fullFactoryVertexCount':len(full),'actualSelectedOriginalRootAndHostRows':len(ids),'indicesSHA256':hashlib.sha256(ids.astype('<i4').tobytes()).hexdigest(),'fullOldSHA256':F(full),'fullV2SHA256':F(full2),'compactOldSHA256':F(compact),'compactV2SHA256':F(compact2),'selectedFullSourceExact':True,'selectedV2SourceExact':True,'compactKernelSourceSHA256':H(HERE/'copper_fagus_cold_root_only_original_index_kernel_dec28_v1.py'),'nativeStarted':False,'fullChronologyAccepted':False}
a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('ACTUAL_COMPACT_ROOT_SOURCE_PARITY',H(a.out),flush=True)
