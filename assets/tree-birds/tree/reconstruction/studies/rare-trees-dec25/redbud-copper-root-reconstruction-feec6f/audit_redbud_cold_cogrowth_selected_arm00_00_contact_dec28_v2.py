#!/usr/bin/env python3
"""One bounded, exact nonadjacent source contact check on the actual cold
C3.9 f82 arm00/00 subtree, comparing old, prior co-growth and corrected
aperture-preserving source. No native or full chronology claim.
"""
from pathlib import Path
import ast,hashlib,json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=HERE/'audit_redbud_cold_cogrowth_aperture_preserving_dec28_v2.py';Q=HERE/'REDBUD-COLD-COGROWTH-APERTURE-PRESERVING-DEC28-V2.json';S=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py'
assert H(P)=='5f21bc128475c622250110e62c0d2572e69f6402f6a7ea6a052b694233ff8989';assert H(Q)=='b90c5a499d25004bd2cf28798b11b73008da24e644c2153cadf3b7f03f633bcd';assert H(S)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0'
source=P.read_text();env={'__file__':str(P),'__name__':'cold_setup'};exec(compile(source[:source.index('rows=[];held=[]')],str(P),'exec'),env)
cw,tree,L,faces,meta,shape,apply_wood,material_seat,ring,F=(env[n] for n in ('cw','tree','L','faces','meta','shape','apply_wood','material_seat','ring','F'))
from root_collar_fairing import exact_sat
module=ast.parse(S.read_text());pair=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='pairscan');ns={'np':np};exec(compile(ast.Module(body=[pair],type_ignores=[]),str(S),'exec'),ns);pairscan=ns['pairscan']
f=82;k='arm/00/00';x=cw.wood_at(tree,L,f);old,_,_=shape.apply(x,f);new,_,_=apply_wood(tree,L,meta,cw,x,f,material_seat,ring);rec=json.loads(Q.read_text())['rows'][0]
assert F(x)==rec['originalFactorySHA256'] and F(old)==rec['previousSourceStrategySHA256'] and F(new)==rec['newSourceSHA256']
T=[];TF=[]
for i,p in enumerate(faces):
    v=p[:-1]
    for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));TF.append(i)
T=np.asarray(T,int);TF=np.asarray(TF,int);active=(np.asarray(L.face_start)[TF]<=f)&(f<np.asarray(L.face_end)[TF]);ids=np.concatenate([shape.ids[z] for z in shape.desc[k]]);loc=np.flatnonzero(np.isin(T,ids).any(1))
results={}
for label,geo in (('original',x),('previous',old),('corrected',new)):
    hits,broad=pairscan(T,active,loc,geo,exact_sat);results[label]=({tuple(map(int,z)) for z in hits},broad);print('COLD_EXACT_SELECTED_POSE',label,len(hits),broad,flush=True)
base=results['original'][0];prior=results['previous'][0]-base;candidate=results['corrected'][0]-base
report={'kind':'Actual cold C3.9 factory f82 selected direct child source rest contact check; same original exact SAT and nonadjacent predicate, no relaxed caps','sourceContactPredicateSHA256':H(S),'candidateArithmeticReceiptSHA256':H(Q),'frame':f,'owner':k,'exactFactoryOriginalGeometrySHA256':F(x),'exactPriorCoGrowthSourceSHA256':F(old),'exactAperturePreservingSourceSHA256':F(new),'originalActiveSelectedTriangleCount':int(np.count_nonzero(active[loc])),'broadphasePairs':{k0:x[1] for k0,x in results.items()},'exactOriginalPairs':len(base),'priorIntroducedPairs':len(prior),'candidateIntroducedPairs':len(candidate),'priorIntroducedPairIDs':[list(z) for z in sorted(prior)],'candidateIntroducedPairIDs':[list(z) for z in sorted(candidate)],'held':bool(candidate),'nativeStarted':False,'fullSweptClearance':False,'artAccepted':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COLD_EXACT_CONTACT_OUT',H(p),flush=True)
