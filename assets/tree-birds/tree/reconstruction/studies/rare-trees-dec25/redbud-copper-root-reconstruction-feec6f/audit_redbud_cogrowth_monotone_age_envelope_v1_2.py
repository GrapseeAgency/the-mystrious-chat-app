#!/usr/bin/env python3
"""Pure source developmental envelope audit, no actual shape-date scan.
Preserve exact substantial two-date source age beta; bound target arc
derivative on high density analytic samples, and doorstop old-source
selected arc witnesses. Not a completed chronological geometry proof."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from redbud_juvenile_cogrowth_monotone_age_envelope_v1_2 import *
from redbud_juvenile_primary_co_growth_material_subtree_v1_1_chord import growth_beta as old
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--feasibility',type=Path,required=True);p.add_argument('--two-date',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 assert not a.out.exists() and H(a.feasibility)=='f70c2fa24f5f02da87ed80d574fe0ef8a21654129d5d21f5a7c5986fd75dbee9' and H(a.two_date)=='5b4544f678556ac9e889c1b8680200134ff95f441457ce03a51d4b005e28282c'
 q=json.loads(a.feasibility.read_text());r=json.loads(a.two_date.read_text());assert not r['held']
 # Analytic derivative worst-case zero protected prefix and unit age factor;
 # actual nonzero prefix and age retirement only increase it.
 x=np.linspace(0,1.,10001);mins={k:float(min(target_derivative(float(z),0.,k) for z in x)) for k in B}
 assert min(mins.values())>.1 and startup(A)==0 and startup(A+SPAN)==1 and startup_derivative(A)==startup_derivative(A+SPAN)==0
 exact=[]
 for rec in r['actualTwoDateSourceArithmetic']:
  for row in rec['actualOriginalPrimaryAgeRemaps']:
   f=rec['frame'];k=row['owner'];L=row['actualOriginalPhysicalArcM'];v=growth_beta(f,L,k,0);o=old(f,L,k,0);assert v==o==row['actualAgeBeta'];exact.append({'frame':f,'owner':k,'actualOriginalMeasuredArcM':L,'actualV1_1AndV1_2AgeBetaExact':v})
 y=[]
 for row in q['actualSelectedPrimarySourceRecords']:
  k=row['owner'];L=row['actualPrimaryPhysicalArcM'];f=row['frame'];be=growth_beta(f,L,k,0);y.append({'frame':f,'owner':k,'actualOriginalMeasuredArcM':L,'actualNewAgeBeta':be,'actualOldAgeBeta':old(f,L,k,0),'sourceZeroPrefixTargetArcProxyM':L*(1-be)})
 # This is conservative mathematical proxy, not actual shape key length;
 # original measured arc can shrink slightly with bark/radial growth.
 for k in B:
  z=[t['sourceZeroPrefixTargetArcProxyM'] for t in y if t['owner']==k];assert all(a<=b+1e-12 for a,b in zip(z,z[1:]))
 rec={'kind':'Actual selected source arc measurements and exact substantive two-date beta preserved, corrected developmental startup primitive analytic derivative samples and conservative zero-prefix target arc proxy monotonic; no actual full geometry/actor/contact chronological pass','actualOriginalFeasibilitySHA256':H(a.feasibility),'actualOriginalSubstantiveTwoDateArithmeticSHA256':H(a.two_date),'actualAgeEnvelopeCodeSHA256':H(HERE/'redbud_juvenile_cogrowth_monotone_age_envelope_v1_2.py'),'actualDistinctCoGrowthCodeSHA256':H(HERE/'redbud_juvenile_primary_co_growth_material_subtree_v1_2_monotone_age.py'),'actualWorstCaseDerivativeSampleCountPerPrimary':len(x),'actualWorstCaseSourceTargetArcDerivativeMinimumByOwner':mins,'actualAllFiveSubstantiveTwoDateOriginalAgeBetaExact':exact,'actualSelectedMeasuredSourceArcProxyMonotonic':True,'actualSelectedSourceArcWitnesses':y,'actualShapeContactChronologyPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),mins,flush=True)
if __name__=='__main__':main()
