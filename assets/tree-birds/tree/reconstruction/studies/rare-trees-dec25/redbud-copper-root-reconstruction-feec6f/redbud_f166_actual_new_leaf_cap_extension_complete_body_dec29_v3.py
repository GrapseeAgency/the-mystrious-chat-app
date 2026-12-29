"""Complete changed-envelope source checks for the actual 30 corrected
petiole-root candidates, separate from compact seam preflight. Actual
terminal-cap integrated original source, original leaf98 override, real
root-corrected full wood, all 711 previous living original actors and
five prior new plus all thirty new candidates. No donor/seat/clock change
outside original five cap vertices. Original strict SAT and source peer
bounds, changed-root self vs all nonincident body. Per-fan bounded batch;
no independent native or continuous-age claim."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import fan_triangles,world_existing
from cercis_fagus_f166_physical_root_soil_native_adapter_dec29_v1 import corrected_root_xyz
D=Path(__file__).resolve().parent
P=('eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32','3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2','b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8','259d3aabf272efe36ef15faa1c399257f07cbc8953d26694e3b0f6d7ecaec655','8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05','50addf012f147d3ccf0434b84b6ccebefac7f1634e3625e99e2667602fdea470')
def overlaps(l,h,L,H):return ((l<=H+1e-9)&(h>=L-1e-9)).all(1)
def broad(A,B):
 return np.nonzero(((A.min(1)[:,None]<=B.max(1)[None]+1e-9)&(A.max(1)[:,None]>=B.min(1)[None]-1e-9)).all(2))
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roster','world','candidate','override','root','out'):p.add_argument(k,type=Path)
 p.add_argument('--fan',type=int,choices=(0,1),required=True);p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);a=p.parse_args();f=a.fan;need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('source','roster','world','candidate','override','root'))==P,'exact prior actual all-source geometry and correction candidate')
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.world,allow_pickle=False) as z:w={k:z[k] for k in z.files}
 with np.load(a.override,allow_pickle=False) as z:o={k:z[k] for k in z.files}
 q=json.loads(a.candidate.read_text());rows={r['index']:r for r in q['actualRows'] if not r['held']};ids=sorted(rows);need(len(ids)==30 and 0<=a.start<a.end<=len(ids),'actual both-fan passed root material candidates only')
 R=json.loads(a.roster.read_text());lookup={z['actualSourceRow']['newAppendGroupIndex']:i for i,z in enumerate(R['actualAppendCandidates'])}
 # The old qualified five source actor identities, previous exact source
 # source body proof remains unchanged and contributes real peer geometry.
 oldqualified=(440,458,459,461,465)
 # Read actual old two-fan body receipts rather than assuming this roster.
 prior=[]
 for fan in (0,1):
  b=D/f'REDBUD-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN{fan}-DEC29.json';j=json.loads(b.read_text());prior.append(set(x['index'] for x in j['actualRows'] if not x['held']))
 need(set(oldqualified)==prior[0]&prior[1],'exact previously qualified five source actor identities')
 W0,changed=corrected_root_xyz(d['wood_original_ids'],d['wood_xyz'],json.loads(a.root.read_text()));need(len(changed)==552,'literal previous actual physical root changes')
 WT,WL=fan_triangles(d['wood_offsets'],d['wood_poly_vertices'],d['wood_face_ids'],f);ix=np.searchsorted(d['wood_original_ids'],WT);need(np.array_equal(d['wood_original_ids'][ix],WT),'literal actual original wood polygon source IDs mapped to compact rows');W=W0[ix].astype(float);lo=W.min(1);hi=W.max(1)
 DT,DL=fan_triangles(d['donor_offsets'],d['donor_faces'],d['donor_material_tissue'],f);ri=np.asarray([j for j,T in enumerate(DT) if DL[j][2]=='petiole' and np.any((T>=662)&(T<667))],int);captri=np.all((DT>=662)&(DT<667),axis=1);need(len(ri)==13,'literal previous source root material region')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict source SAT');exact=onlyfn(sat,'exact_sat')
 idx=int(o['actual_actor_payload_index'][0]);need(np.array_equal(o['actual_original_actor_matrix'],d['actor_matrix'][idx]),'exact original overridden leaf98 actor matrix')
 Olo=[];Ohi=[]
 def oldworld(j):return world_existing(d,j,o['actual_actor_local_override_xyz'].astype(float) if j==idx else None)
 for j in range(len(d['actor_group'])):
  V=oldworld(j);Olo.append(V.min(0));Ohi.append(V.max(0))
 Olo=np.asarray(Olo);Ohi=np.asarray(Ohi);need(len(Olo)==711,'full source original actor peer bounds')
 new={}
 for j in oldqualified+tuple(ids):
  i=lookup[j];r=R['actualAppendCandidates'][i];Y=w['new_source_world_xyz'][i].copy();need(F(Y,'<f8')==r['actualWorldXYZSHA256'],'exact original candidate source geometry')
  if j in rows:
   x=rows[j];need(np.array_equal(Y[662:667],x['actualOriginalRootFirstFiveWorldXYZ']) and F(Y[667:672],'<f8')==x['actualOriginalNeckWorldSHA256'],'exact actual changed five cap, original neck')
   old=Y.copy();Y[662:667]=x['actualNewRootFirstFiveWorldXYZ'];need(np.array_equal(Y[:662],old[:662]) and np.array_equal(Y[667:],old[667:]),'all actual original distal geometry exact')
  new[j]=Y
 Nids=sorted(new);Nlo=np.asarray([new[j].min(0) for j in Nids]);Nhi=np.asarray([new[j].max(0) for j in Nids]);out=[]
 for i in ids[a.start:a.end]:
  Y=new[i];A=Y[DT];l=Y.min(0);h=Y.max(0);pot=np.flatnonzero(overlaps(l,h,lo,hi));V=W[pot];ii,jj=broad(A,V);hit=exact(A[ii],V[jj]);bad=[];intended=[];observed_labels=set()
  for x,y in zip(ii[hit],jj[hit]):
   k=int(pot[y]);label=[int(d['wood_face_ids'][WL[k][0]]),WL[k][1],WT[k].tolist()];item={'actualDonorFace':list(DL[x]),'actualWoodFaceLabel':label}
   (intended if x in ri and not captri[x] else bad).append(item)
   if x in ri and not captri[x]:observed_labels.add((tuple(DT[x]),tuple(label[:2]),tuple(label[2])))
  measured=rows[i]['actualFanResults'][f];measured_labels={(tuple(z['actualPetioleTriangleIDs']),tuple(z['actualWoodTriangleLabel'][:2]),tuple(z['actualWoodTriangleLabel'][2])) for z in measured['actualMeasuredDualMaterialSeam']}
  # The compact source expected exact count; changed full bounds cannot
  # silently allow any newly encountered material beyond that seam.
  actualmatch=len(intended)==measured['actualRootStrictHits'] and observed_labels<=measured_labels
  # Self contacts involving changed first-ring petiole only; same nonincident rule.
  ai,aj=broad(A[ri],A);same=(DT[ri[ai],:,None]==DT[aj,None,:]).any((1,2));valid=~same;aa=ri[ai[valid]];bb=aj[valid];s0=exact(A[aa],A[bb]);selfbad=np.c_[aa[s0],bb[s0]].tolist()
  oldnear=np.flatnonzero(overlaps(l,h,Olo,Ohi));newnear=np.flatnonzero(overlaps(l,h,Nlo,Nhi));peerbad=[];cases=0
  for typ,k in [('old',int(j)) for j in oldnear]+[('new',Nids[j]) for j in newnear if Nids[j]!=i]:
   B=(oldworld(k) if typ=='old' else new[k])[DT];ii,jj=broad(A,B);cases+=len(ii);k0=exact(A[ii],B[jj]);peerbad.extend({'actualPeerClass':typ,'actualPeerIndex':k,'donorTrianglePair':[int(u),int(v)]} for u,v in zip(ii[k0],jj[k0]))
  out.append({'index':i,'actualCorrectedWorldPoseSHA256':F(Y,'<f8'),'actualOriginalSourceRow':rows[i]['actualOriginalSourceRow'],'actualFullWoodCandidateTriangles':len(pot),'actualFullWoodNarrowPairs':len(hit),'actualIntendedMeasuredRootStrictHitCount':len(intended),'actualRootCompactCountAndExactLabelsMatch':actualmatch,'actualFullIntendedRootLabels':intended,'actualOtherWoodStrictPairs':bad,'actualChangedRootSelfStrictPairs':selfbad,'actualChangedRootSelfNarrowPairs':len(aa),'actualPeerNarrowPairs':cases,'actualAllOldPeerBoundsCount':len(Olo),'actualAllPreviousAndCandidateNewPeersCount':len(Nids)-1,'actualFullNewBoundsPeerIDs':[Nids[j] for j in newnear if Nids[j]!=i],'actualFullOldBoundsPeerIDs':oldnear.tolist(),'actualPeerStrictPairs':peerbad,'held':bool(bad or selfbad or peerbad or not actualmatch)})
 result={'kind':'Actual fixed f166 full current original terminal/root wood and all old/new actor changed bounds, current cap-specific self strict source only. Original material/geometry/clocks retained outside new five cap vertices. No native, continuous growth/wind/other stages held.','fan':f,'actualBatch':[a.start,a.end],'actualInputPins':P,'actualPreviousQualifiedNewActors':list(oldqualified),'actualCandidateRoster':ids,'actualRows':out,'nativeStarted':False};a.out.write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),f,len(out),[(r['index'],len(r['actualOtherWoodStrictPairs']),len(r['actualChangedRootSelfStrictPairs']),len(r['actualPeerStrictPairs']),r['actualRootCompactCountAndExactLabelsMatch']) for r in out])
if __name__=='__main__':main()
