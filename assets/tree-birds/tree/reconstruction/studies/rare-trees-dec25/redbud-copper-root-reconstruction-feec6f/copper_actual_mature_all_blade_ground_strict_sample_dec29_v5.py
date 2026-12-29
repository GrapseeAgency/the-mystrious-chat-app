"""All actual candidate Copper mature leaf rest trajectories, exact original
terrain sampled full triangle contact under unchanged SAT; a conservative
complete swept XY footprint and height exclusion eliminate only provably
separated source faces. No representative actual detached/host/peer/native
or continuous-between-key collision acceptance."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_mature_paired_lamina_source_bank_dec29_v1 import load_bank
from redbud_actual_mature_leaf_grounded_rest_trajectory_dec29_v1 import faces
from copper_actual_mature_all_blade_ground_rest_trajectory_dec29_v1 import unit
D=Path(__file__).resolve().parent;PIN='b8d5c3cd9a094a0dbf12c858340951895e487b9bcdf60240f92dc61eb0c3f25b'
def main():
 p=argparse.ArgumentParser();p.add_argument('trajectory',type=Path);p.add_argument('out',type=Path);p.add_argument('mode',choices=('early','last'));a=p.parse_args();need(not a.out.exists() and H(a.trajectory)==PIN,'exact actual candidate trajectory')
 q=json.loads(a.trajectory.read_text());rows=q['actualRows'];need(all(not r['actualVertexGradeSamplesHeld'] for r in rows),'original actual source vertices sampled clear')
 # Exact prior original paired geometry and actual petiole receipts,
 # no duplicate AST source replay. Every complete world sample hash
 # must match the qualified source trajectory byte for byte.
 b=D/'COPPER-ACTUAL-MATURE-ORIGINAL-LAMINA-PAIRED-SOURCE-V2-DEC29.json';c=D/'COPPER-ACTUAL-MATURE-PAIRED-LAMINA-ORIGINAL-PETIOLE-CONTACT-V2-DEC29.json';need(H(b)=='fa7f0d01478f327ac225ebdf41d089b30981ddbe34ab37af7faae09300fcaa46' and H(c)=='d2a2ba3d4dce5e3bcacc2fac970c83eabd4cf0d544b0cb98500ab003f980071a','exact qualified original source receipts')
 pp={(z['group'],z['bladeIndex']):z for z in json.loads(c.read_text())['actualRows']};bank={}
 for z in json.loads(b.read_text())['actualRows']:
  key=z['group'],z['bladeIndex'];w=pp[key];need(not z['held'] and not w['held'],'exact qualified local source');X=np.asarray(z['actualPairedOpenXYZ']);Y=np.asarray(z['actualPairedFoldXYZ']);bank[key]={'open':np.r_[X,np.asarray(w['actualOriginalPetioleOpenXYZ'])],'fold':np.r_[Y,np.asarray(w['actualOriginalPetioleFoldXYZ'])],'faces':z['actualPairedFaces']+[[i+len(X) for i in f] for f in w['actualOriginalPetioleFaces']]}
 base=[];A=[];E=[];R0=[];R1=[];drift=[];ft=[]
 for x in rows:
  d=bank[x['group'],x['blade']];w=x['actualSourceMonotoneFoldCandidate'];root=np.asarray(x['actualOriginalPetiolePivot']);base.append(((1-w)*d['open']+w*d['fold']-root)*x['actualOriginalUnshrunkLeafScale']);A.append(x['actualRootAtRelease']);E.append(x['actualGroundRestRoot']);R0.append(x['actualCandidateInitialOrientation']);R1.append(x['actualCandidateFinalOrientation']);drift.append(x['sourceOriginalActorUnusedDrift'][:2]);ft.append([faces(k,d['faces']) for k in (0,1)])
 base=np.asarray(base);A=np.asarray(A);E=np.asarray(E);M0=np.asarray(R0);D0=np.asarray(drift);R0=Rotation.from_matrix(R0).as_quat();R1=Rotation.from_matrix(R1).as_quat();R1=np.where((R0*R1).sum(1)[:,None]<0,-R1,R1);dot=np.clip((R0*R1).sum(1),-1,1);theta=np.arccos(dot);ss=np.sin(theta)
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','actual original terrain source');fn=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in fn.body if isinstance(n,ast.FunctionDef) and n.name=='exact_terrain_grid'],type_ignores=[]),str(G),'exec'),ns);V,Q,_=ns['exact_terrain_grid']();V=V.astype(float);Q=[list(v) for v in Q];terrain=[faces(k,Q) for k in (0,1)];W=[V[x] for x in terrain];lo=[v.min(1) for v in W];hi=[v.max(1) for v in W]
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original exact SAT');exact=onlyfn(sat,'exact_sat')
 rho=np.linalg.norm(base,axis=2).max(1);lo0=np.minimum(A[:,:2],E[:,:2])-rho[:,None]-1e-9;hi0=np.maximum(A[:,:2],E[:,:2])+rho[:,None]+1e-9;foot=[]
 for k in (0,1):
  cen=(lo[k][:,:2]+hi[k][:,:2])*.5;rad=np.linalg.norm((hi[k][:,:2]-lo[k][:,:2])*.5,axis=1);bins=np.floor(np.log2(np.maximum(rad,1e-30))).astype(int);loc=(lo0+hi0)*.5;ra=np.linalg.norm((hi0-lo0)*.5,axis=1);acc=[[] for _ in rows]
  for b in np.unique(bins):
   ids=np.flatnonzero(bins==b);tree=cKDTree(cen[ids]);L=tree.query_ball_point(loc,ra+rad[ids].max()+1e-8,workers=1)
   for j,ix in enumerate(L):
    ii=ids[np.asarray(ix,int)];acc[j].extend(ii[((lo0[j]<=hi[k][ii,:2]+1e-9)&(hi0[j]>=lo[k][ii,:2]-1e-9)).all(1)].tolist())
  foot.append([np.asarray(sorted(x),int) for x in acc])
 top=np.asarray([[float(hi[k][ix,2].max()) for ix in foot[k]] for k in (0,1)]);checks=[[] for x in rows];counts=np.zeros((len(rows),2),int);broadcounts=np.zeros_like(counts);skips=np.zeros_like(counts)
 for n,t in enumerate(q['actualNormalizedFlightSamples']):
  if (a.mode=='early')!=(n<20):continue
  s0=t*t*(3.-2.*t);a0=np.divide(np.sin((1-s0)*theta),ss,out=np.full_like(ss,1-s0),where=ss>1e-12);a1=np.divide(np.sin(s0*theta),ss,out=np.full_like(ss,s0),where=ss>1e-12);Q0=unit(R0*a0[:,None]+R1*a1[:,None]);M=Rotation.from_quat(Q0).as_matrix();P=A.copy();P[:,:2]+=t*D0;P[:,2]=(1-t**1.63)*A[:,2]+t**1.63*E[:,2];Z=np.einsum('nij,nvj->nvi',M,base)+P[:,None,:];need(F(Z,'<f8')==q['actualAllWorldSourcePoseSHA256BySample'][n],'actual exact complete candidate sampled world mesh replay')
  low=Z.min(1);high=Z.max(1)
  for k in (0,1):
   # Entire trajectory footprint terrain vertex max is a guaranteed
   # bound on all terrain triangle interiors. Vectorized escape before
   # literal original candidate checks; no source pair omitted.
   far=low[:,2]>top[k]+1e-9;skips[:,k]+=far.astype(int);payloadA=[];payloadB=[];labels=[]
   if a.mode=='early':need(far.all(),'all first 20 actual source sample pose entire footprint terrain height separated');continue
   for i in np.flatnonzero(~far):
    ix=foot[k][i];need(len(ix)>0,'actual terrain footprint');ix=ix[((low[i]<=hi[k][ix]+1e-9)&(high[i]>=lo[k][ix]-1e-9)).all(1)]
    if not len(ix):skips[i,k]+=1;continue
    T=Z[i][ft[i][k]];mn=T.min(1);mx=T.max(1);I,J=np.nonzero(((mn[:,None]<=hi[k][ix][None]+1e-9)&(mx[:,None]>=lo[k][ix][None]-1e-9)).all(2));counts[i,k]+=len(I);broadcounts[i,k]+=len(ix)
    if len(I):payloadA.append(T[I]);payloadB.append(W[k][ix[J]]);labels.extend((i,int(j),int(ix[l])) for j,l in zip(I,J))
   if payloadA:
    hit=exact(np.concatenate(payloadA),np.concatenate(payloadB))
    for i,j,l in (labels[j] for j in np.flatnonzero(hit)):checks[i].append({'normalizedFlightTime':t,'fan':k,'actualLeafTriangleID':j,'actualOriginalTerrainTriangleID':l})
 out={'kind':'Actual complete 520 original Copper local rest trajectory candidate samples, strict true original terrain mesh intersection both fans with complete spatial swept envelope. Continuous terrain, peer/host/native/representative detached reconciliation held.','actualTrajectorySHA256':H(a.trajectory),'actualRows':[{'group':z['group'],'index':z['index'],'blade':z['blade'],'actualStrictPairsByFan':counts[i].tolist(),'actualTerrainBroadFacesByFan':broadcounts[i].tolist(),'actualAllTerrainSeparatedSampleCountByFan':skips[i].tolist(),'actualStrictTerrainContacts':checks[i],'held':bool(checks[i])} for i,z in enumerate(rows)],'nativeStarted':False,'actualContinuousTerrainContactPending':True,'actualWholeFootprintTerrainHeightVectorExclusion':True,'actualDistinctExactSATBatchSourceReceiptReplay':True,'actualSampleMode':a.mode,'priorV4TimeoutSHA256':'34916413a942963a5ed01d5116b7d9e919497badb2e372ad6f390d4691684f69','priorV3TimeoutSHA256':'33cc8823cbdcb5652bbf846bfe56608de5500396eed2520628a6312c0a8311ef','priorSourceTimeoutSHA256':'fa2a173731e3fe66c9a455dc2294a0afcfe7fe385c67bf8a2ef2e9e19c80ec4a'};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),int(counts.sum()),int(skips.sum()),sum(bool(x) for x in checks))
if __name__=='__main__':main()
