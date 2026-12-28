#!/usr/bin/env python3
"""Exact guarded f166 original 625 leaf roster, independent local opening
source for second-growth individuals. Read actual positions from original
source; conservative AABBs against actual source active wood and all peer
leaves. This is preliminary broadphase only; no strict contact result.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from fagus_f166_second_flush_actual_leaf_age_source_dec29_v1 import donor,placed,source_world,local_fold
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and H(a.receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.npz)=='9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc','exact original guarded f166 source')
 Q=json.loads(a.receipt.read_text());rows=Q['actualAttachedLeafRows'];need(len(rows)==625 and Q['secondGrowthBirth152OrLaterPositiveActors']==269,'actual original later source actor roster')
 O,C,faces,cat,blocks=donor();need(O.shape==C.shape==(2075,3) and len(faces)==2687,'prior exact true Fagus elliptical ciliate donor topology')
 # Body (blade only) source envelopes, not whole tubes.
 blade=blocks['blade'];O=O[blade[0]:blade[1]];C=C[blade[0]:blade[1]]
 with np.load(a.npz,allow_pickle=False) as d:ids=d['original_row_ids'];raw=d['source_xyz'];fids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices'];seats=d['actor_seat_xyz']
 need(np.array_equal(seats,np.asarray([r['physicalSeat'] for r in rows])),'actual original source actor seats exact')
 polys=[raw[np.searchsorted(ids,flat[l:r])].astype(float) for l,r in zip(off[:-1],off[1:])]
 wl=np.array([p.min(0) for p in polys]);wh=np.array([p.max(0) for p in polys])
 old=[];new=[];positive=[]
 for i,r in enumerate(rows):
  if r['originalScale']<=0:continue
  P,R,s=source_world(r);o=O.astype(float)*s@R.T+P;n=placed(r,O,C);u=local_fold(r)
  need(np.isfinite(o).all() and np.isfinite(n).all() and 0<=u<=1 and r['actualOwnerReach']>=r['originalRow']['seat'],'original source physical station and local clock')
  if u==0:need(np.array_equal(o,n),'untargeted/full open original donor pose exact')
  old.append((o.min(0),o.max(0)));new.append((n.min(0),n.max(0)));positive.append(i)
 old=np.asarray(old);new=np.asarray(new);out=[]
 for j,i in enumerate(positive):
  r=rows[i];u=local_fold(r)
  if u==0:continue
  def wood(A):return set(map(int,fids[((wl<=A[1]+1e-9)&(wh>=A[0]-1e-9)).all(1)]))
  def peer(A,k):
   m=((A[:,0]<=A[k,1]+1e-9)&(A[:,1]>=A[k,0]-1e-9)).all(1);m[k]=False;return {positive[t] for t in np.flatnonzero(m)}
  o=wood(old[j]);n=wood(new[j]);po=peer(old,j);pn=peer(new,j)
  out.append({'actualOriginalActor':[r['group'],r['index']],'originalReceiptRowIndex':i,'originalBirth':r['originalRow']['birth'],'originalOpenSpan':r['openSpan'],'originalScale':r['originalScale'],'actualPhysicalSeat':r['physicalSeat'],'candidateLocalFold':u,'oldCandidateBodyAABB':[old[j].tolist(),new[j].tolist()],'oldWoodAABBPossibleFaceCount':len(o),'newWoodAABBPossibleFaceCount':len(n),'introducedPotentialWoodFaceIDs':sorted(n-o),'oldPeerAABBPossibleCount':len(po),'newPeerAABBPossibleCount':len(pn),'introducedPotentialPeerReceiptIDs':sorted(pn-po)})
 report={'kind':'Actual original f166 second-growth leaf staging, existing true Fagus elliptical ciliate candidate donor old shared-open versus local actor fold, actual raw source physical seats and full active wood body envelope screen; not strict SAT','actualOriginalReceiptSHA256':H(a.receipt),'actualOriginalSourceBundleSHA256':H(a.npz),'actualAllActorRows':len(rows),'actualPositiveActors':len(positive),'actualSecondGrowthPositiveActors':269,'actualCurrentlyOpeningNewActors':len(out),'actualRows':out,'actualNewPotentialWoodFaceCount':sum(len(r['introducedPotentialWoodFaceIDs']) for r in out),'actualNewPotentialLeafPeerRowCount':sum(len(r['introducedPotentialPeerReceiptIDs']) for r in out),'nonSecondGrowthSourceIdentical':True,'actualSourceBodyOnly':True,'strictSATAndTubeAndNativePending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_F166_FLUSH_SOURCE',H(a.out),len(out),report['actualNewPotentialWoodFaceCount'],report['actualNewPotentialLeafPeerRowCount'])
if __name__=='__main__':main()
