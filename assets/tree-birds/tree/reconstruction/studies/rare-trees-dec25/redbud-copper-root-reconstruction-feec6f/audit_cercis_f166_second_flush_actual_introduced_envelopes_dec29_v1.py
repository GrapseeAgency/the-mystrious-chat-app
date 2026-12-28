#!/usr/bin/env python3
"""Only exact newly broadphase-admitted f166 leaf body/host and peer
identities from V1. Both actual original wood fans, same strict SAT.
Existing broadphase shared pairs, tubes and motion are explicitly pending.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_f166_second_flush_actual_leaf_age_source_dec29_v1 import donor,placed
from audit_cercis_calyx_axis_actual_peer_contacts_dec29_v1 import scan
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import triangulate
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'CERCIS-F166-SECOND-FLUSH-ACTUAL-LEAF-AGE-SOURCE-V1-DEC29.json';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.npz)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(prior)=='c00d24832840c624b7f10efdea9ba16f1bb2627acc18cefb9f8a924620cf45d6' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact source and prior identities')
 exact=onlyfn(sat,'exact_sat');Q=json.loads(a.receipt.read_text());actors=Q['actualAttachedLeafRows'];p0=json.loads(prior.read_text());O,C,F0,cat,b=donor();F0=[r for r,t in zip(F0,cat) if t=='blade'];T=np.asarray(F0,int);need(T.shape[1]==3,'explicit true cordate triangular body')
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 # New body geometry for exact introduced face/peer only.
 cached={}
 def body(i):
  if i not in cached:cached[i]=placed(actors[i],O,C)[T]
  return cached[i]
 rows=[]
 for r in p0['actualRows']:
  i=r['originalReceiptRowIndex']
  for f in r['introducedPotentialWoodFaceIDs']:
   k=np.searchsorted(fids,f);need(fids[k]==f,'exact source polygon ID');v=raw[np.searchsorted(ids,flat[off[k]:off[k+1]])].astype(float);checks=[]
   for fan in (0,1):
    q=v if fan==0 else np.roll(v,-1,axis=0);W=np.asarray([q[[0,j,j+1]] for j in range(1,len(q)-1)]);hit,n=scan(body(i),W,exact);checks.append({'fan':fan,'strictPairs':sorted(hit),'broadphase':n})
   rows.append({'actorReceiptIndex':i,'actualOriginalWoodFaceID':f,'checks':checks})
  for j in r['introducedPotentialPeerReceiptIDs']:
   hit,n=scan(body(i),body(j),exact);rows.append({'actorReceiptIndex':i,'actualOriginalPeerReceiptIndex':j,'checks':[{'fan':'explicit triangles','strictPairs':sorted(hit),'broadphase':n}]})
 report={'kind':'Actual introduced broadphase identities only, explicit true cordate body strict SAT; inherited broadphase identities untested','priorReceiptSHA256':H(prior),'actualRows':rows,'actualIntroducedWoodIdentities':sum('actualOriginalWoodFaceID' in r for r in rows),'actualIntroducedPeerIdentities':sum('actualOriginalPeerReceiptIndex' in r for r in rows),'actualStrictContactRows':sum(any(c['strictPairs'] for c in r['checks']) for r in rows),'held':any(c['strictPairs'] for r in rows for c in r['checks']),'allSharedPotentialRowsStillPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_F166_INTRODUCED_ENVELOPES',H(a.out),report['actualStrictContactRows'],report['held'])
if __name__=='__main__':main()
