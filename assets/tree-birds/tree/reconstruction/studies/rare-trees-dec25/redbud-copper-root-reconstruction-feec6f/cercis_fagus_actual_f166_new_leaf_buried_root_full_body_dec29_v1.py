"""Distinct body strict subset only after BOTH actual measured petiole
emergence seams qualify, using exact earlier world source and compact
original wood triangles. Same original strict predicate, no root cap
contact allowed, any non-root/peer body contact retains hold. Source
current static f166 only, original donor/actor/clock preserved."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_root_seat_compact_strict_dec29_v4 import P,C
from cercis_fagus_actual_f166_new_leaf_buried_root_material_seam_dec29_v1 import C as MC
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import fan_triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
S={'rising-sun-redbud':('5814c9b1293d18003cad4295bc94aa3c80c0040b2fb5618d2888462d16f2e0da','27e2c4d11e93770b8d124deaa433646da3688fddf78f7a1502ee9743bd54ac00'),
'copper-beech':('bb62e8dbdf56c915744c47e64ea51235f8e31c07b3353e9cb7e33c21603464e5','26e8ca5d2da32d8453ee14c8dd2554a9138cf2f61c6f3e06abe06efd34954cb9')}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for k in ('roster','source','preflight','world_bundle','compact','seam0','seam1','out'):p.add_argument(k,type=Path)
 p.add_argument('--fan',type=int,choices=(0,1),required=True);p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,required=True);a=p.parse_args();sp=a.species;fan=a.fan;rh,bh,root=P[sp]
 need(not a.out.exists() and tuple(H(x) for x in (a.roster,a.source,a.preflight,a.world_bundle,a.compact,a.seam0,a.seam1))==(rh,bh,*C[sp],MC[sp],*S[sp]),'actual source and both measured root seam proofs')
 q=json.loads(a.roster.read_text());pf=json.loads(a.preflight.read_text());c=json.loads(a.compact.read_text());proof=[{r['index']:r for r in json.loads(p.read_text())['actualRows']} for p in (a.seam0,a.seam1)]
 selected=sorted(j for j in proof[0] if not proof[0][j]['held'] and not proof[1][j]['held']);need(0<=a.start<a.end<=len(selected),'distinct bounded actually seam-qualified actor subset')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.world_bundle,allow_pickle=False) as z:w={k:z[k] for k in z.files}
 need(pf['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in w.items()},'literal original world source arrays')
 DT,DL=fan_triangles(d['donor_offsets'],d['donor_faces'],d['donor_material_tissue'],fan);rootids=set(range(root,root+5));ri=np.asarray([i for i,v in enumerate(DT) if DL[i][2]=='petiole' and rootids.intersection(v)],int);captri=np.all((DT>=root)&(DT<root+5),axis=1)
 need(len(ri)==13,'literal root region donor actual source topology')
 lookup={z['actualSourceRow']['newAppendGroupIndex']:i for i,z in enumerate(q['actualAppendCandidates'])};cmp={z['index']:z for z in c['actualRows']};peer={int(i):z for i,z in zip(w['existing_peer_rows'],w['existing_peer_world_xyz'])}
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact SAT');exact=onlyfn(sat,'exact_sat');rows=[]
 for index in selected[a.start:a.end]:
  i=lookup[index];r=q['actualAppendCandidates'][i];Y=w['new_source_world_xyz'][i];s=proof[fan][index];z=cmp[index]['actualFans'][fan];need(F(Y,'<f8')==r['actualWorldXYZSHA256']==s['actualOriginalWorldPoseSHA256'],'literal original new source world geometry')
  W=np.asarray(z['actualOriginalWoodTrianglesXYZ']);A=Y[DT];T=np.asarray(z['actualOriginalRootDonorTriangles']);need(np.array_equal(DT[ri],T) and np.array_equal(Y[T],np.asarray(z['actualRootDonorTrianglesXYZ'])),'literal originally measured root material geometry')
  # Actual earlier complete broadphase is pinned; source compact wood
  # contains every original full-face bbox in actual donor envelope.
  lo=A.min(1);hi=A.max(1);wl=W.min(1);wh=W.max(1);ii,jj=np.nonzero(((lo[:,None]<=wh[None]+1e-9)&(hi[:,None]>=wl[None]-1e-9)).all(2));hit=exact(A[ii],W[jj]);intended=[];bad=[]
  for u,v in zip(ii[hit],jj[hit]):
   pair={'actualDonorFace':list(DL[u]),'actualOriginalWoodFaceFanAndIDs':z['actualOriginalWoodTriangleLabels'][v]}
   (intended if u in ri and not captri[u] else bad).append(pair)
  need(len(intended)==s['actualRootRegionStrictHits'],'literal earlier measured basal emergence overlap, no changed root geometry')
  ph=[];peer_tests=0;need(not r['actualPotentialEarlierNewActorGroupIndices'],'actual original complete new peer broadphase zero')
  for pi in r['actualPotentialExistingActorRows']:
   B=peer[pi][DT];li,lj,broad=sweep(A,B,DT,DT+len(Y));h=exact(A[li],B[lj]);peer_tests+=len(li);ph.extend([{'actualExistingActorRow':pi,'actualDonorFace':list(DL[u]),'actualOldDonorFace':list(DL[v])} for u,v in zip(li[h],lj[h])])
  rows.append({'index':index,'held':bool(bad or ph),'actualOriginalSourceRow':r['actualSourceRow'],'actualWorldPoseSHA256':r['actualWorldXYZSHA256'],'actualOriginalSourcePoseMatrix':r['actualSourcePoseMatrix'],'actualRelativeFold':r['actualRelativeFold'],'actualWorldBoundsM':r['actualWorldBoundsM'],'actualMeasuredIntendedRootRegionStrictPairs':intended,'actualNonRootOriginalWoodStrictPairs':bad,'actualExistingPeerStrictPairs':ph,'actualWoodNarrowPairs':len(ii),'actualExistingPeerNarrowPairs':peer_tests,'actualBodyGeometryAndClockUnchanged':True})
 out={'kind':'Actual new f166 body source strict for distinct two-fan closed buried petiole emergence candidates. Only measured original root-region host overlap intended; old entire donor/body/peer contact exact checked. Current static source only, continuous age/wind/native and whole scene acceptance held.','species':sp,'fan':fan,'actualSelectedBothSeamActorIDs':selected,'actualBatch':[a.start,a.end],'actualRows':rows,'actualInputPins':[rh,bh,*C[sp],MC[sp],*S[sp]],'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),sum(not z['held'] for z in rows),sum(bool(z['actualNonRootOriginalWoodStrictPairs']) for z in rows),sum(bool(z['actualExistingPeerStrictPairs']) for z in rows))
if __name__=='__main__':main()
