#!/usr/bin/env python3
"""Exact actual f166 actor source clocks and pinned original nursery
swatches. Local pigment phase preserves native evaluated old phase after
opening (numerical representative phase used only to test identity).
No original native interpolation, new hue measurement or shader claim."""
import argparse,json
from pathlib import Path
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need
from cercis_fagus_f166_second_flush_pigment_source_dec29_v1 import evaluate,lin
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':('126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','revision-c3-9-true-root-collar-continuity','a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334',232),
       'copper-beech':('7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','revision-c2-9-persistent-spray-wood-node-leaves','94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f',269)}
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text());sp=q['species'];pin,rev,oldhash,num=CASES[sp];S=HERE.parent/sp/rev/'src/species_anatomy.py'
 need(not a.out.exists() and H(a.receipt)==pin and H(S)==oldhash and q['frame']==166,'actual exact source')
 text=S.read_text();need("'a37a62' if bee else 'a99954'" in text,'actual original nursery early swatches')
 rows=[];phase=lin('77934c' if sp=='rising-sun-redbud' else '773647')
 for r in q['actualAttachedLeafRows']:
  x=r['originalRow']
  if r['originalScale']<=0:continue
  c,s,o,d=evaluate(sp,r,166,phase)
  if x['birth']<152:
   need(c==phase and s is None and o==d==0,'all first-growth pigment exact')
   continue
  b=x['birth'];m=b+r['openSpan'];c0,_,o0,_=evaluate(sp,r,b,phase);cm,_,om,dm=evaluate(sp,r,m,phase)
  need(o0==1 and om==0 and dm==0 and cm==phase and c0==lin('a99954' if sp=='rising-sun-redbud' else 'a37a62'),'actual individual emergence/full pigment endpoints')
  need(0<=o<=1 and 0<=d<=1 and all(0<=v<=1 for v in c),'actual bounded pigment phase')
  rows.append({'actor':[r['group'],r['index']],'originalBirth':b,'originalOpenSpan':r['openSpan'],'originalSourceScale':r['originalScale'],'actualOpeningTintWeightF166':o,'actualDryingTintWeightF166':d,'actualArtistSurfaceSocketsF166':None if s is None else list(s)})
 need(len(rows)==num,'exact original positive later actor count')
 report={'kind':'Actual f166 individual young pigment staging on existing original species source, local age weights only','species':sp,'actualGuardedSourceReceiptSHA256':H(a.receipt),'originalMaterialSourceSHA256':H(S),'actualPositiveSecondFlushActors':len(rows),'actualCurrentOpeningTintActors':sum(r['actualOpeningTintWeightF166']>0 for r in rows),'actualCurrentDryingTintActors':sum(r['actualDryingTintWeightF166']>0 for r in rows),'actualRows':rows,'nativeEvaluatedOldPhasePassedThroughAfterOpening':True,'originalActorScaleAndClocksAndDonorGeometryUnchanged':True,'originalNativePhaseInterpolationNotClaimed':True,'nativeMaterialBridgePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('F166_ACTUAL_AGE_PIGMENT',sp,H(a.out),report['actualCurrentOpeningTintActors'],report['actualCurrentDryingTintActors'])
if __name__=='__main__':main()
