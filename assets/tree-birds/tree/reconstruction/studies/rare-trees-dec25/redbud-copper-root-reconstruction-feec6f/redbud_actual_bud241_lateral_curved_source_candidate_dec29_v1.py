"""Distinct actual source developmental lateral Redbud bud with curved
radial basal growth transitioning toward the twig axis: not rigid rotation
or source seam exemption. Preserve two previous angle holds and every source
identity/clock. Actual material centerline arclength constant, new flattened
true growth shape with positive tubular chart Jacobian bound. Same 1nm strict
actual wood tests, same 15s per fan. Source-only. Other peer/full continuous
native holds unchanged. NRCan species note:
https://tidcf.nrcan.gc.ca/en/trees/factsheet/415
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_bud_scale_v3_self_continuous_dec29_v1 import triangles
D=Path(__file__).resolve().parent
P={'copper-beech':('419b4779b63f4dde4cc9008ad7403809be6867aa811427ad8b1ee7b56f670f3c','7fa8fe6a57cbb7b8a51e35b001994fa5e2ad748f44a51634e8881c3a1eba758c','1e26d51d62b5ebed5319e9bc5afbc72c900ac3217e8b5eefe39bc50e4a982532','835a16685b11430b2a2f4b899d14a814b6d7e56e87bedfddb9bf819e6f5ae3f5','1b63e5d8b19d5f8dc7c9423ebbe6f8eda6fc0b2e78e9dfb763ab2d6911369d99','3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943'),'rising-sun-redbud':('613e43a86eb79e8cfd7a94a65be05aad46db6f68fd4c64112dd1e30ef8852c30','c135cfa5778d8d7ee3677f7f15ab1703374e487c1d71c6efd173365eb43f058f','a197f79b9fdba751bcfb9a9076d99c0f2351273e3c3fdbb43926e3fb2565583c','fe7c48a24822cba3fefb48f44f7bd01fbacd85f6ff33a162f3d2fc84c1e608f9','0d1c361fae3ee64d052a6f0c2b54e653d4de84b8df3396e8708f9aabb3f8efeb','cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678')}
def smooth(u):u=np.clip(u,0,1);return float(u*u*(3-2*u))
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for k in ('scale','ledger','peer','allocation','donor','atlas','atlas_bundle','young','out'):p.add_argument(k,type=Path)
 p.add_argument('--fan',type=int,choices=(0,1),required=True);p.add_argument('--actor',type=int,choices=(241,),required=True);a=p.parse_args();sp=a.species;f=a.fan;need(sp=='rising-sun-redbud','species-scoped distinct remaining true lateral candidate; earlier actor241 and original terminal withdrawal holds retained')
 need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('scale','ledger','peer','allocation','donor','atlas','atlas_bundle','young'))==P[sp],'literal original current physical source and static mature atlas')
 q=json.loads(a.scale.read_text());l=json.loads(a.ledger.read_text());g=json.loads(a.peer.read_text());al=json.loads(a.allocation.read_text());d0=json.loads(a.donor.read_text());at=json.loads(a.atlas.read_text());young=json.loads(a.young.read_text());rec={x['owner']:x for x in young['originalBranchesAndMaterialApertureRows']}
 need(all(x['actualUncertifiedPairs']==0 for x in l['actualCompleteSourceRows']) and not g['held'],'actual all same-scale and continuous distinct peer source')
 with np.load(a.atlas_bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(at['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()} and all(np.array_equal(d['raw_282' if k=='raw' else k+'_282'],d['raw_506' if k=='raw' else k+'_506']) for k in ('raw','face_ids','polygon_offsets','polygon_vertices')) and at['actualAgeRows']['282']['actualBranchStationGeometry']==at['actualAgeRows']['506']['actualBranchStationGeometry'] and all(x['actualReach']==1.0 for x in at['actualAgeRows']['282']['actualBranchStationGeometry']),'actual mature local source raw geometry, face clocks, reachable station radii eternal unchanged 282/506')
 R=next(x for x in q['actualOriginalActorOwnHandoffRows'] if x['actualOriginalDormantActorIndex']==a.actor);A=next(x for x in al['actualOriginalActorRows'] if x['actualOriginalDormantActorIndex']==a.actor);B=next(x['actualOriginalActor'] for x in d0['actualOriginalSourceActorRows'] if x['actualOriginalActor']['index']==a.actor)
 b=B['originalRow'];key=b['owner'];ar=next(v for v in at['actualAgeRows']['282']['actualBranchStationGeometry'] if v['owner']==key);cl=A['actualSourceClockAndSeat'];actor=M=np.asarray(A['actualProposedSourceRestMatrix']);P0=np.asarray(A['actualOriginalPhysicalSeat'])
 need(np.array_equal(P0,B['physicalSeat']) and np.allclose(M.T@M,np.eye(3)*cl['sourceScale']**2,atol=1e-12,rtol=0),'actual original physical bud source rest orientation and scale')
 origM=M.copy();C=np.asarray(ar['actualMaterialStationCenters']);t=C[-1]-C[-2];t/=np.linalg.norm(t);n=np.asarray(b['normal'],float);n-=t*np.dot(n,t);n/=np.linalg.norm(n);seatdelta=P0-C[-1];actualRadialSeat=seatdelta-t*np.dot(seatdelta,t);need(np.linalg.norm(actualRadialSeat)>.60*ar['actualMaterialStationRadii'][-1] and np.dot(actualRadialSeat,n)>0,'actual measured lateral surface near terminal source station, not central terminal cap')
 L=d0['actualOriginalSourceBudLengthM'];startAngle=np.pi/2;endAngle=np.deg2rad(32.);bend=.42*L;kappa=(endAngle-startAngle)/bend;xx=np.cross(-t,n);xx/=np.linalg.norm(xx)
 def curved(X):
  z=X[:,2];u=np.clip(z,0,bend);ang=startAngle+kappa*u
  C0=(np.sin(ang)-np.sin(startAngle))/kappa;C1=(np.cos(startAngle)-np.cos(ang))/kappa
  C=C0[:,None]*t+C1[:,None]*n+np.minimum(z,0)[:,None]*n+np.maximum(z-bend,0)[:,None]*(np.cos(endAngle)*t+np.sin(endAngle)*n)
  Y=-np.sin(ang)[:,None]*t+np.cos(ang)[:,None]*n
  need(np.max(abs(kappa*X[:,1]*.55))<1,'positive local tubular chart Jacobian; no material inversion')
  return C+X[:,0,None]*.72*xx+X[:,1,None]*.55*Y
 tangentProof=t.copy(); M=np.eye(3)*cl['sourceScale']
 if key in rec:start=rec[key]['originalFirstShaftIDs'][0];side=len(rec[key]['originalFirstShaftIDs'])
 else:
  k=int(np.searchsorted(d['face_ids_282'],ar['actualOriginalBaseCapFaceID']));v=d['polygon_vertices_282'][d['polygon_offsets_282'][k]:d['polygon_offsets_282'][k+1]];start=int(v.min());side=len(v)
 end=start+side*len(ar['actualMaterialStationCenters'])
 faces=np.split(d['polygon_vertices_282'],d['polygon_offsets_282'][1:-1]);T=triangles([list(v) for v in faces],f);Z=d['raw_282'][np.searchsorted(d['original_ids'],T)].astype(float);owner=np.all((T>=start)&(T<end),axis=1)
 src=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(src)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact SAT');exact=onlyfn(src,'exact_sat')
 ss={k['scaleRegion']:k for k in R['actualIndividualScaleOpeningTimeline']};L=d0['actualOriginalSourceBudLengthM'];parts=[]
 for x in q['actualScaleRows']:
  z=[np.asarray(v['actualXYZ']) for v in x['actualLocalOpeningStages']];TT=triangles(x['actualPairedScaleFaces'],f);basal=np.max(z[0][TT,2],axis=1)<=.18*L+1e-15;parts.append((x['actualScaleRegion'],[curved(i) for i in z],TT,basal))
 lo,hi=R['actualOriginalSameShootLeafHandoff']['actualMaterialScaleOpeningWindow'];leafb,leafend=R['actualOriginalSameShootLeafHandoff']['actualOriginalSameShootLeafBirthFull'];frames=sorted(set([282.,lo,lo+.25*(hi-lo),lo+.5*(hi-lo),lo+.75*(hi-lo),min(hi,cl['sourceEnd']-1e-6),leafb]));frames=[v for v in frames if cl['sourceBirth']<v<cl['sourceEnd']]
 rows=[]
 for t in frames:
  scale=float(b['scale'])*smooth((t-cl['sourceBirth'])/cl['sourceOpeningSpan'])*smooth((cl['sourceEnd']-t)/cl['sourceExitSpan']);mt=M*(scale/cl['sourceScale']);narrow=0;intended=[];bad=[];opening=[]
  for k,v,TT,basal in parts:
   m=ss[k];u=smooth((t-m['actualOpeningSourceStart'])/(m['actualOpeningSourceEnd']-m['actualOpeningSourceStart']));j=min(3,int(np.floor(4*u)));w=4*u-j;X=(1-w)*v[j]+w*v[j+1];Y=X@mt.T+P0;U=Y[TT];bmin=U.min(1);bmax=U.max(1);pot=np.flatnonzero(((Z.min(1)<=bmax.max(0)+1e-9)&(Z.max(1)>=bmin.min(0)-1e-9)).all(1));W=Z[pot];ii,jj=np.nonzero(((bmin[:,None]<=W.max(1)[None]+1e-9)&(bmax[:,None]>=W.min(1)[None]-1e-9)).all(2));h=exact(U[ii],W[jj]);narrow+=len(ii)
   for i,j0 in zip(ii[h],jj[h]):
    pair={'actualScaleRegion':k,'actualScaleTriangle':int(i),'actualOriginalWoodTriangleIDs':T[pot[j0]].tolist()};(intended if basal[i] and owner[pot[j0]] else bad).append(pair)
   opening.append({'scaleRegion':k,'actualSourceOwnOpening':u,'actualWorldSourceXYZSHA256':F(Y,'<f8')})
  rows.append({'actualFrame':t,'actualOriginalScale':scale,'actualOriginalPhysicalHostSeat':P0.tolist(),'actualScaleOwnOpeningSources':opening,'actualLocalWoodNarrowPairs':narrow,'actualBasalOriginalOwnerMaterialPairs':intended,'actualAllOtherWoodContactPairs':bad,'held':bool(bad or not intended)})
 z={'kind':'Species-specific candidate appressed near-tip lateral bud; original measured host seat and growth dates exact, new physical source orientation/slender cross-section. Local strict sampled wood contacts only, continuous/self/material and all other peers/native held.', 'actualCurvedCandidateBasalToDistalAngleDeg':[90,32],'actualCurveTransitionMaterialLengthM':bend,'actualCurvaturePerM':kappa,'actualSourceMeasuredDistalTangent':tangentProof.tolist(),'actualSourceRadialNormal':n.tolist(),'actualExactOriginalMatrix':origM.tolist(),'actualPriorRigidCandidate35BothFanHolds':['04b846f7551754c4a5f79cdbfd6914f3d0011deb0a42b01c12ab290aa5abbb21','f7477d8dec73ec3418cdd94080487d923bc76abd021d526ecdc03ef1e1649b4c'],'actualPriorRigidCandidate50BothFanHolds':['2f76d0a2985490e8a846a7c202fcb99725ab168e6ef810ca8d694aa30595fe79','f570068afdfa919aa04fe4de70a92982a664e0aedd70be67f772c9e0ba42f893'],'actualSourceRadialDistanceToTipAxisM':float(np.linalg.norm(actualRadialSeat)),'actualSourceTipRadiusM':ar['actualMaterialStationRadii'][-1],'actualEvidence':'https://tidcf.nrcan.gc.ca/en/trees/factsheet/415','actualPriorActor241HoldRetained':True,'actualPriorCurvedActor7SampleBothFanReceiptSHA256':['392a1b0d53fdaf1ac0ea3d9d2ee6317022e323018750e256db46a06de41fde72','f04ee8c23dcafd310b5c2bf82cbb62952b45ffcdef8283e1063fc1fe116dba2d'],'actualPriorActor241EmbeddedTerminalRetirementSHA256':'2d3027f6892249448500e932003644d4bf90545db9f3d060c900a16c058bc2b2','species':sp,'fan':f,'actualOriginalDormantActorIndex':a.actor,'actualOriginalOwner':key,'actualLocalMatureWoodXYZSHA256':F(d['raw_282'],'<f4'),'actualRows':rows,'held':any(x['held'] for x in rows),'nativeStarted':False}
 a.out.write_text(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),a.actor,f,[(round(r['actualFrame'],2),len(r['actualBasalOriginalOwnerMaterialPairs']),len(r['actualAllOtherWoodContactPairs']),r['held']) for r in rows])
if __name__=='__main__':main()
