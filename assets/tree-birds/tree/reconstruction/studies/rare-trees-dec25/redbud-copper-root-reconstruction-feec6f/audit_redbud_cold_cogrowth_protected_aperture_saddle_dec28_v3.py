#!/usr/bin/env python3
"""Apply an existing true shared-host saddle to the distinct protected
aperture co-growth strategy on the cold f82 arm00/00 source. Strict original
non-adjacent pair identities. No native, no altered source ages/IDs.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=HERE/'audit_redbud_cold_cogrowth_selected_arm00_00_contact_dec28_v2.py';Q=HERE/'REDBUD-COLD-COGROWTH-SELECTED-ARM00-00-CONTACT-DEC28-V2.json'
assert H(P)=='8987a7db90944fc50ae7c1916c71cec6ef55b5e7c654a170ebcb87fcde2b9b63' and H(Q)=='59448b94741338a6d31fcf10e44670342afc006cb9fca533ce2bc733afd19a46'
src=P.read_text();env={'__file__':str(P),'__name__':'cold_selected_setup'};exec(compile(src[:src.index('results={}')] ,str(P),'exec'),env)
x,new,f,k,tree,L,faces,shape,ring,T,active,loc,exact_sat,pairscan,F=(env[n] for n in ('x','new','f','k','tree','L','faces','shape','ring','T','active','loc','exact_sat','pairscan','F'))
from root_collar_fairing import RootCollarGeometry
from redbud_cogrowth_measured_aerial_saddle_v1_3 import Saddle
q=json.loads(Q.read_text());base,broad=pairscan(T,active,loc,x,exact_sat);b={tuple(map(int,z)) for z in base};assert len(b)==q['exactOriginalPairs'];G=RootCollarGeometry(tree,L,faces);s=Saddle(tree,L,faces,shape,G,ring)
# Same original measured saddle geometry policies; now the actual parent
# aperture no longer has the old axial distortion. Try only the original
# bounded candidate family. Keep the least new pair identities, never
# exempt selected owners or inherited contacts.
policies=((.23,.24,0.,.004),(.17,.19,.25,.004),(.34,.24,.25,.004),(.22,.31,.45,.004),(.29,.31,.70,.004));rows=[];best=None
for params in policies:
    try:
        y,r=s.apply_child(x,new,k,f,*params);p,broad=pairscan(T,active,loc,y,exact_sat);introduced={tuple(map(int,z)) for z in p}-b;r.update({'actualIntroducedPairCount':len(introduced),'actualIntroducedPairIDs':[list(z) for z in sorted(introduced)],'actualBroadphasePairs':broad,'actualNewGeometrySHA256':F(y)});rows.append(r);print('EXACT_SADDLE',params,len(introduced),flush=True)
        if best is None or r['actualIntroducedPairCount']<best['actualIntroducedPairCount']:best=r
        if not introduced:break
    except (ValueError,RuntimeError,AssertionError) as e:
        rows.append({'policy':params,'heldReason':str(e)});print('HELD_SADDLE',params,str(e),flush=True)
report={'kind':'Actual cold C3.9 f82 selected protected aperture saddle, original strict local rest predicate only','priorSourceContactSHA256':H(Q),'actualOriginalContacts':q['exactOriginalPairs'],'priorOriginalCoGrowthIntroducedPairs':q['priorIntroducedPairs'],'priorProtectedApertureIntroducedPairs':q['candidateIntroducedPairs'],'allTrialRows':rows,'selectedBest':best,'held':best is None or bool(best['actualIntroducedPairCount']),'nativeStarted':False,'fullSweptClearance':False,'artAccepted':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COLD_SADDLE_OUT',H(p),flush=True)
