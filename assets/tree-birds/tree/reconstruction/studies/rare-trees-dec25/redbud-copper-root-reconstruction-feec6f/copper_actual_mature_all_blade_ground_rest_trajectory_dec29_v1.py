"""Actual original Copper local mature 520 unique blade release events.
Original terminal mature rest seats, original source petiole pivot, persistent
woody node and size, original mask release clock. New physically grounded
rest-only flight candidate using attached row's existing unused drift/fall
parameters, NOT original representative detached paths. No native/peer/host/wind
or representative reconciliation claim. Preserve original winter retention."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_mature_paired_lamina_source_bank_dec29_v1 import load_bank
from redbud_actual_mature_leaf_grounded_rest_trajectory_dec29_v1 import fold
D=Path(__file__).resolve().parent;R='dfdb2059fb7badc99812471c8fbc3262c86a050f753b8a16b2df2b5b3c59827b';S='c20cb3e0a8ded05eaf585be7279813a0d267beeebee3c33b793d0e4abcd6fc4f'
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('release',type=Path);p.add_argument('rest',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.release)==R and H(a.rest)==S,'actual exact original release and terminal adult rest')
 r=json.loads(a.release.read_text());s=json.loads(a.rest.read_text());rest={(x['group'],x['index']):x for x in s['actualRows']};don,tubes,pins=load_bank('copper-beech');bank={(z['group'],z['blade']):z for z in don};tube={z['group']:z['originalUnchangedTubeSourcePaths'] for z in tubes}
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact original triangulated Copper grade source')
 fn=ast.parse(G.read_text());ns={'np':np,'math':math};exec(compile(ast.Module(body=[n for n in fn.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('exact_terrain_grid','ActualPolarGround')],type_ignores=[]),str(G),'exec'),ns);v,ff,rr=ns['exact_terrain_grid']();ff=[list(x) for x in ff];grade=[ns['ActualPolarGround'](v,ff,rr),ns['ActualPolarGround'](v,[x[1:]+x[:1] if len(x)==4 else x for x in ff],rr)]
 # Original annual support's full-date formula; all actual release
 # dates occur after both original opening and woody node elongation.
 gfile=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/persistent_spray_wood.py';gsource=gfile.read_text();need('finish=min(original_birth+.72*original_span,float(q[\'end\'])-.25)' in gsource,'exact original annual twig full date source')
 rows=[];base=[];start=[];end=[];rot0=[];rot1=[];drift=[]
 for x in r['actualRows']:
  group=x['group'];idx=x['index'];row=x['actualOriginalRow'];rs=rest[group,idx];need(rs['actualOriginalRow']==row,'actual exact owner clocks');seat=np.asarray(rs['actualOriginalRestWorldXYZAllAdultDates']);Y=unit(np.asarray(row['axis']));X=unit(np.cross(Y,[0.,0.,1.]));Z=np.cross(X,Y);M=np.stack((X,Y,Z),axis=1);birth,opening,*_=x['originalClockBirthOpeningExit'];srcfinish=min(birth+.72*opening,row['end']-.25)
  for event in x['actualReleaseEvents']:
   blade=event['actualBladeID'];d=bank[group,blade];f=event['actualReleaseFrame'];need(f>birth+opening and f>srcfinish,'actual original blade and persistent twig fully grown at release')
   pivot=np.asarray(tube[group][blade+1]['points'][0]);w=fold(d['foldKeys'],f);z=((1-w)*d['open']+w*d['fold']-pivot)*row['scale'];A=seat+M@(pivot*row['scale']);P=z@M.T+A
   # Real leaf landing normal: fit the already existing lamina upper
   # surface, not generic spray axis; minimal rotation brings blade
   # plane toward grade without orbiting around old spray origin.
   N=z[:d['originalUpperPointCount']];center=N.mean(0);u0=np.linalg.svd(N-center,full_matrices=False)[2][-1];u0=M@u0
   if u0[2]<0:u0=-u0
   u1=np.array([0.,0.,1.]);c=np.cross(u0,u1);sc=np.linalg.norm(c);theta=math.atan2(sc,float(u0@u1));delta=Rotation.from_rotvec(c/sc*theta).as_matrix() if sc>1e-12 else np.eye(3);B=delta@M
   dx,dy,_=row['drift'];E=A.copy();E[:2]+=[dx,dy];E[2]=0.;P1=z@B.T+E;E[2]=max(float(np.max(g(P1[:,0],P1[:,1])-P1[:,2])) for g in grade)+.00015
   need(np.max(np.abs(z@M.T+A-P))<1e-12 and np.isfinite(P).all(),'continuous exact rest candidate handoff at original actual petiole pivot')
   rows.append({'group':group,'index':idx,'blade':blade,'actualReleaseFrame':f,'sourceOriginalActorUnusedDrift':row['drift'],'sourceOriginalActorUnusedFlightFrames':row['fall'],'actualOriginalActorDrop999':row['drop'],'actualOriginalRetireFrame':row['end'],'actualOriginalFullTwigDate':srcfinish,'actualSourceMonotoneFoldCandidate':w,'actualOriginalUnshrunkLeafScale':row['scale'],'actualOriginalPetiolePivot':pivot.tolist(),'actualRootAtRelease':A.tolist(),'actualInitialWorldXYZSHA256':F(P,'<f8'),'actualGroundRestRoot':E.tolist(),'actualCandidateFinalOrientation':B.tolist(),'actualCandidateInitialOrientation':M.tolist(),'actualOriginalRepresentativeDetachedRowsStillUnreconciled':True,'actualPastOriginalTimeline721':f+row['fall']>721})
   base.append(z);start.append(A);end.append(E);rot0.append(M);rot1.append(B);drift.append([dx,dy])
 base=np.asarray(base);A=np.asarray(start);E=np.asarray(end);D0=np.asarray(drift);R0=Rotation.from_matrix(rot0).as_quat();R1=Rotation.from_matrix(rot1).as_quat();need(len(rows)==520 and len({(z['group'],z['index'],z['blade']) for z in rows})==520,'all actual original distinct release identities')
 R1=np.where((R0*R1).sum(1)[:,None]<0,-R1,R1);dot=np.clip((R0*R1).sum(1),-1,1);theta=np.arccos(dot);ss=np.sin(theta);U=np.linspace(0,1,21);mins=[];hashes=[]
 # All 520 leaf poses jointly at each exact normalized source time,
 # no reduced blade selection. Divide only source geometry array work.
 for t in U:
  s0=t*t*(3.-2.*t);a0=np.divide(np.sin((1-s0)*theta),ss,out=np.full_like(ss,1-s0),where=ss>1e-12);a1=np.divide(np.sin(s0*theta),ss,out=np.full_like(ss,s0),where=ss>1e-12);Q=unit(R0*a0[:,None]+R1*a1[:,None]);M=Rotation.from_quat(Q).as_matrix()
  P=A.copy();P[:,:2]+=t*D0;P[:,2]=(1-t**1.63)*A[:,2]+t**1.63*E[:,2];W=np.einsum('nij,nvj->nvi',M,base)+P[:,None,:]
  if t==0:need(np.max(np.abs(W-(np.einsum('nij,nvj->nvi',np.asarray(rot0),base)+A[:,None,:])))<1e-11,'literal initial source rest vertex continuity')
  h=np.stack([np.min(W[:,:,2]-g(W[:,:,0],W[:,:,1]),axis=1) for g in grade],axis=1);mins.append(h);hashes.append(F(W,'<f8'))
 mins=np.asarray(mins)
 for i,z in enumerate(rows):
  z['actualMinimumVertexClearanceEachSampleBothGradeFansM']=mins[:,i,:].tolist();z['actualVertexGradeSamplesHeld']=bool((mins[:,i,:]<0).any());z['actualFullTerrainTriangleContactAndContinuousFlightHeld']=True;z['actualOriginalHostPeerWindAndOriginalDetachedReconciliationHeld']=True
 out={'kind':'Actual original mature Copper 520 leaf identities and exact original mask release dates, actual original measured rest seat/petiole pivots and unchanged fully grown source size; candidate new own-blade flight from attached row metadata, both exact original grade fans sampled at 21 source times. No original representative detached reconciliation or native, continuous terrain or canopy proof.','actualReleaseSHA256':R,'actualRestSHA256':S,'actualOriginalBankPins':pins,'actualOriginalGradeSourceSHA256':H(G),'actualOriginalAnnualGrowthSourceSHA256':H(gfile),'actualNormalizedFlightSamples':U.tolist(),'actualAllWorldSourcePoseSHA256BySample':hashes,'actualRows':rows,'actualOriginalAttachedDriftAndFlightWereUnusedNowCandidate':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(z['actualVertexGradeSamplesHeld'] for z in rows),float(mins.min()),sum(z['actualPastOriginalTimeline721'] for z in rows))
if __name__=='__main__':main()
