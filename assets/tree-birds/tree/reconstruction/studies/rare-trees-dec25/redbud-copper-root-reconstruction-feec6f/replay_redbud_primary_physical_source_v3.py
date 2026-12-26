#!/usr/bin/env python3
"""Recover previously proven *physical* primary cambium and material-node
geometry from complete source, not missing historical .blend bytes.
No native, no render, no contact or seasonal acceptance claim. The
historical half-frame proof is linked only after every exact full old/new
indexed pose digest has matched, and all 47 living actor material seat
witnesses have been independently recomputed.
"""
import argparse,hashlib,json,sys,time
from pathlib import Path
import numpy as np
from replay_surviving_root_source_v2 import BASES, verify_base,rebuild,apply_redbud,f
P=Path(__file__).resolve().parent
PIN={
 'primary_coupled_candidate_v1.py':'e44b9dc032386b9fb04faeb1481a9c01705c1a5f4754d5a409176d3b7ad65b02',
 'primary_tiny_emergence_candidate_v2.py':'d48de07c087189864954c26786356da01a8901647ae248d0435b92d8a467f517',
 'primary_aperture_surface_candidate.py':'787f3eafa0e7266fc9df0b79f4306743fdbb9fa3e9afa35d9c59754293529ca3',
 'primary_aerial_candidate_v2.py':'3e245c271d453cb45f96736ba3580605e406817dec8bf2f06934d2fdc17787cb',
 'primary_aerial_geometry.py':'d82e234089956386996d791481b8e77f2a6dffcb4334aca31bec2387555cca2d',
 'primary_attachment_material.py':'76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6',
 'ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json':'67574e34b340f27cc08f1144a6b10da204700210346c760d1b90ac15335606fa',
 'ACTUAL-PRIMARY-GEOMETRY-ALL-LIFE-SOURCE-CONTACT-PASS-V1.json':'2c12067ceb24b1a4362782c19453d8474a4c20f47a0d853947e164096ba799a1',
 'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json':'808d31df286c136dbd0efab805bf219beccd1f4d791cf4d1177583de4acaf56f',
}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(q,msg):
 if not q:raise RuntimeError(msg)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);z=p.parse_args()
 need(not z.out.exists(),'fresh receipt only')
 sp='rising-sun-redbud';d,m=BASES[sp];base=z.root/sp/d;verify_base(base,m)
 q=base/'actual-f282-native-primary-junction-audit-v1';sys.path.insert(0,str(base/'src'));sys.path.insert(0,str(q))
 for name,want in PIN.items():need(H(q/name)==want,'wrong exact source '+name)
 from primary_coupled_candidate_v1 import PrimaryCoupledCandidate
 from primary_attachment_material import material_seat
 previous=J(q/'ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json')
 contact=J(q/'ACTUAL-PRIMARY-GEOMETRY-ALL-LIFE-SOURCE-CONTACT-PASS-V1.json')
 actor=J(q/'ACTUAL-PRIMARY-LIVING-MATERIAL-SEAT-KEY-AUDIT-V1.json')
 need(previous['actualRootCrestSourcePolicySHA256']=='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5','root source linkage')
 need(contact['actualAllOriginal35KeyProofSHA256']==PIN['ACTUAL-PRIMARY-DORMANT-COUPLED-ALL-KEY-TRIAL-V1.json'] and contact['actualNoNewLocalSourceContactsAllAffectedDevelopmentalAndMatureSamples'],'prior source contact linkage')
 cw,g,faces,meta,L,states,base_deck=rebuild(sp,base)
 old,root_source=apply_redbud(z.root,cw,g,faces,meta,L,states,base_deck)
 del base_deck
 policy=previous['actualPrimarySourcePolicy'];candidate=PrimaryCoupledCandidate(g,L,faces,meta,old[282],policy)
 wanted={x['frame']:x for x in previous['actualAllSourceKeyTrialWitnesses']};records=[];new={};allchanged=set()
 for frame,x in old.items():
  y,detail,ids,rosters=candidate.apply(x,frame);candidate.reset(rosters)
  r=wanted[frame];need(f(x)==r['actualExactParentRootCrestSourceWoodSHA256'] and f(y)==r['actualNewPrimaryGeometryWoodSHA256'],'exact actual old/new primary geometry source parity f'+str(frame))
  outside=np.ones(len(x),bool);outside[ids]=False;need(np.array_equal(x[outside],y[outside]) and len(ids)==r['actualExplicitPrimaryAndDormantSourceVertexScope'],'exact physical owner scope')
  changed=np.flatnonzero(np.any(x!=y,axis=1));allchanged.update(map(int,changed))
  records.append({'frame':frame,'old_source_sha256':f(x),'primary_source_sha256':f(y),'exact_index_scope':int(len(ids)),'changed':len(changed),'outside_exact':int(outside.sum())});new[frame]=y
 # All prior actual affected actors are existing real original row IDs, not
 # proxy objects. Recompute attachment seat and direction using same
 # physical conserved material edge on actual reconstructed mesh rings.
 spinfo,_=cw.grow_tree(sp);rows=cw.org(sp,spinfo,g);seat_result=[];expected_counts={}
 for a in actor['actualAllNewPhysicalMaterialSeatWitnesses']:
  group=a['actualSourceGroup'];i=a['actualOriginalRow'];row=rows[group][i]
  need(row['owner']==a['actualOwner'] and row['seat']==a['actualSeatOriginalParameter'] and abs(row['birth']-a['actualBirthFrame'])<1e-10 and abs(row['drop']-a['actualOriginalReleaseFrame'])<1e-10,'actual original actor row clock or ownership')
  expected_counts.setdefault(group,[]).append(i)
  row_receipts=[]
  for w in a['actualSourceKeyWitnesses']:
   t0=w['frame'];o,n,R,info=material_seat(old[t0],new[t0],g,L,row,t0)
   nf=n.astype('<f4');wf=np.asarray(w['actualNewPhysicalMaterialSeatM'],dtype='<f4');err=float(np.linalg.norm(nf.astype(float)-wf.astype(float)))
   need(np.array_equal(nf,wf) and info['actualOldSourceMaterialEdge']==w['actualSameOriginalSourceMaterialEdge'] and abs(info['actualSameMaterialEdgeInterpolationFraction']-w['actualMaterialEdgeFraction'])<1e-8,'existing exact stored float32 material seat physical parity: '+str((group,i,t0,err,info['actualOldSourceMaterialEdge'],w['actualSameOriginalSourceMaterialEdge'])))
   margin=info['actualPhysicalNewRingInsideRadialMarginM'];need(margin>0.,'new real source material outside ring')
   row_receipts.append({'frame':t0,'new_seat_m':n.tolist(),'same_material_edge':info['actualOldSourceMaterialEdge'],'inside_margin_m':margin,'prior_seat_error_m':err,'new_radial_direction':info['actualNewRadialDirection']})
  seat_result.append({'group':group,'row':i,'owner':row['owner'],'source_clock_unchanged':True,'witnesses':row_receipts})
 need({k:sorted(v) for k,v in expected_counts.items()}=={k:sorted(v) for k,v in actor['actualRealSourceActorsAffected'].items()},'all real living affected source actors')
 receipt={'kind':'New pure recovery of exact old source root-crest + primary cambium on reconstructed original model, all exact source dates; actual existing attached-node physical seats reproduced; no native or leaf flight acceptance','actualOriginalGitHubCommit':'feec6fed69040ee585a6f072eb1e638821e55fb1','species':sp,'records':records,'newPrimaryGeometryUniqueChangedVertexCount':len(allchanged),'actualSourceDateCount':len(records),'actualOriginalActorsMaterialSeatWitnessCount':len(seat_result),'actualLivingActorMaterialSeats':seat_result,
 'actualPriorExactContactReceiptSHA256':PIN['ACTUAL-PRIMARY-GEOMETRY-ALL-LIFE-SOURCE-CONTACT-PASS-V1.json'],'actualPriorSourceCoveredHalfDates':contact['actualUniqueCoveredHalfSourceFrames28Through672'],'actualPriorContactResultAppliesToExactSameKeyHashes':True,'contactRecomputedThisRun':False,'actualDenseLivingMaterialInterpolationAndGroundHandoffNativePatchStillHeld':True,'nativeStarted':False,'historicalNativeAssetRecovered':False,'numpy':np.__version__,'wallSeconds':round(time.monotonic()-t,3)}
 z.out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print('REPLAY_PRIMARY',json.dumps({'dates':len(records),'changed_unique':len(allchanged),'real_actors':len(seat_result),'receipt':H(z.out)}),flush=True)
if __name__=='__main__':main()
