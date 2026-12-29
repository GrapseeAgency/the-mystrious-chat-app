"""Actual original local mature redbud leaf release clock and terminal measured
rest point, original drift/flight and actual original paired donor. Distinct
source-only continuous rest trajectory; candidate monotone fold interpolation and
rotation, no native wind, no historical full-root/peer clearance claim.
Actual original terrain both triangulations and sampled complete mesh contact."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_mature_paired_lamina_source_bank_dec29_v1 import load_bank
from cercis_fagus_mature_original_leaf_abscission_handoff_dec29_v1 import ease,attached_transfer
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
R='0a90f4f3acbfce64fc031ee22e4de787862ee3269429f948ae4e525b30b39b47';S='52620d10f70076d22a69df81180be6c960cab5c36fe3d8a3d64d5b64dd38d5e2'
def unit(a):return a/np.linalg.norm(a)
def fold(keys,f):
 if f<=keys[0][0]:return keys[0][1]
 for a,b in zip(keys,keys[1:]):
  if f<=b[0]:return (1-ease((f-a[0])/(b[0]-a[0])))*a[1]+ease((f-a[0])/(b[0]-a[0]))*b[1]
 return keys[-1][1]
def faces(fan,fs):
 return np.asarray([z for q in fs for v in [q[fan:]+q[:fan]] for z in [[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]])
def main():
 p=argparse.ArgumentParser();p.add_argument('release',type=Path);p.add_argument('rest',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.release)==R and H(a.rest)==S,'actual exact original release and measured terminal rest proof');r=json.loads(a.release.read_text());s=json.loads(a.rest.read_text());rest={(x['group'],x['index']):x for x in s['actualRows']};don,_,pins=load_bank('rising-sun-redbud');bank={(z['group'],z['blade']):z for z in don}
 # True original triangulated Redbud terrain, not Copper terrain.
 source=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/build_species.py'
 manifest=D/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';need(H(manifest)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3','actual original source manifest');need(H(source)==json.loads(manifest.read_text())['rising-sun-redbud'][str(source.relative_to(D.parent))],'true exact original terrain author')
 src=ast.parse(source.read_text());defs=[v for v in src.body if isinstance(v,ast.FunctionDef) and v.name=='grade'];nodes=[v for v in src.body if 383<=v.lineno<=389];need(len(defs)==1 and nodes[0].lineno==383 and nodes[-1].lineno==389,'exact original terrain block');env={'np':np,'math':math,'bee':False};exec(compile(ast.Module(body=defs+nodes,type_ignores=[]),str(source),'exec'),env);V=np.asarray(env['gverts'],dtype='<f4');Q=[list(z) for z in env['gfaces']];rr=env['radii']
 G=D.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py';need(H(G)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact original terrain evaluator')
 gt=ast.parse(G.read_text());srcn=next(z for z in gt.body if isinstance(z,ast.ClassDef) and z.name=='ActualPolarGround');ge={'np':np,'math':math};exec(compile(ast.Module(body=[srcn],type_ignores=[]),str(G),'exec'),ge);gg=[ge['ActualPolarGround'](V,Q,rr),ge['ActualPolarGround'](V,[z[1:]+z[:1] if len(z)==4 else z for z in Q],rr)]
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict original source predicate');exact=onlyfn(sat,'exact_sat');terrain=[faces(k,Q) for k in (0,1)];T=[V[x].astype(float) for x in terrain]
 terrainlo=[x.min(1) for x in T];terrainhi=[x.max(1) for x in T];rows=[]
 for z in r['actualRows']:
  event=z['actualReleaseEvents'][0];row=z['actualOriginalRow'];k=(z['group'],z['index']);root=np.asarray(rest[k]['actualOriginalRestWorldXYZAllAdultDates']);need(rest[k]['actualOriginalRow']==row,'actual exact original local released actor identity');d=bank[z['group'],0];at=event['actualReleaseFrame'];flight=event['actualOriginalFlightFrames'];span=z['originalClockBirthOpeningExit'];sz=row['scale']*ease((at-row['birth'])/span[1])*ease((row['end']-at)/span[2]);w=fold(d['foldKeys'],at);base=(1-w)*d['open']+w*d['fold'];base*=sz
  Y=unit(np.asarray(row['axis']));X=unit(np.cross(Y,[0,0,1.]));Z=np.cross(X,Y);M=np.stack((X,Y,Z),axis=1);P=base@M.T+root
  hand=attached_transfer(P,d['color'],[z['group'],z['index']],at,d['originalUpperOpenSHA']);need(np.array_equal(hand['initialWorldXYZ'],P),'literal release world pose shared between attached and detached rest candidate')
  # Original source drift, flight length, and source age clock unchanged.
  # Continuous orientation tends to actual horizontal ground frame
  # while preserving leaf size. No random route or post hoc waypoint.
  yaw=math.atan2(Y[1],Y[0])-math.pi/2;end=Rotation.from_euler('z',yaw).as_matrix();rot=Slerp([0,1],Rotation.from_matrix(np.stack((M,end))))
  dx,dy,_=row['drift'];E=root.copy();E[:2]+=[dx,dy];last=base@end.T;last+=E*np.array([1.,1.,0.]);need(np.isfinite(last).all(),'actual finite landing geometry')
  # Source exact min vertex landing clearance both original diagonals.
  E[2]=max(float(np.max(g(last[:,0],last[:,1])-last[:,2])) for g in gg)+.00015
  ft=[faces(i,d['faces']) for i in (0,1)];checks=[];pts=[]
  # Complete trajectory XY radial envelope: every rotated leaf
  # vertex remains within its exact maximum rest-local norm.
  rho=float(np.linalg.norm(base,axis=1).max());lo=np.minimum(root[:2],E[:2])-rho-1e-9;hi=np.maximum(root[:2],E[:2])+rho+1e-9
  footprint=[np.flatnonzero(((lo<=terrainhi[k][:,:2])&(hi>=terrainlo[k][:,:2])).all(1)) for k in (0,1)]
  for u in np.linspace(0.,1.,21):
   Q0=rot([ease(u)]).as_matrix()[0];A0=root.copy();A0[:2]+=u*np.asarray([dx,dy]);A0[2]=(1-u**1.63)*root[2]+u**1.63*E[2];W=base@Q0.T+A0
   if u==0:need(np.max(np.abs(W-P))<1e-12,'continuous initial world rest release')
   min0=[float(np.min(W[:,2]-g(W[:,0],W[:,1]))) for g in gg];hits=[]
   for fan in (0,1):
    lo=W.min(0);hi=W.max(0);ii=footprint[fan];ix=ii[((lo<=terrainhi[fan][ii]+1e-9)&(hi>=terrainlo[fan][ii]-1e-9)).all(1)]
    if not len(ix):hits.append([]);continue
    AA=W[ft[fan]];B=T[fan][ix];mn=AA.min(1);mx=AA.max(1);I,J=np.nonzero(((mn[:,None]<=terrainhi[fan][ix][None]+1e-9)&(mx[:,None]>=terrainlo[fan][ix][None]-1e-9)).all(2));h=exact(AA[I],B[J]);hits.append([[int(i),int(ix[j])] for i,j in zip(I[h],J[h])])
   checks.append({'normalizedFlightTime':float(u),'actualMinimumVertexGradeClearanceM':min0,'actualStrictTerrainPairs':hits,'held':min(min0)<0 or bool(hits[0] or hits[1])})
   pts.append({'normalizedFlightTime':float(u),'actualRoot':A0.tolist(),'actualOrientationMatrix':Q0.tolist(),'actualWorldXYZSHA256':F(W,'<f8')})
  rows.append({'group':z['group'],'index':z['index'],'actualReleaseFrame':at,'actualOriginalFlightFrames':flight,'actualOriginalScaleAtRelease':sz,'actualSourceMonotoneFoldCandidate':w,'actualOriginalDrift':row['drift'],'actualOriginalRestSeat':root.tolist(),'actualInitialWorldXYZ':P.tolist(),'actualInitialWorldXYZSHA256':F(P,'<f8'),'actualLandingRoot':E.tolist(),'actualSourceTrajectory':pts,'actualChecks':checks,'held':any(v['held'] for v in checks),'actualPeerHostWindAndContinuousTerrainPending':True})
 out={'kind':'Actual mature Redbud original local rest actor release world geometry and original flight/drift, new continuous source candidate normalized motion toward true original terrain both diagonals. Exact sampled terrain checks only; historical native fold/wind/peer/host and continuous terrain not qualified.','actualReleaseSHA256':R,'actualRestSourceSHA256':S,'actualTerrainSourceSHA256':H(source),'actualRows':rows,'nativeStarted':False,'actualNoOriginalClockChange':True,'sourcePriorTimeoutSHA256':'2e0e5a9001dcd0174b8f74ceacdf095dbf779864200f3d5dd97b7d814ea6073e','actualConservativeCompleteTrajectoryXYBound':True,'directLiteralAABBNarrowPhasePriorTimeoutSHA256':'e863ed8cdfca01d68d1cafd2bdf206b531a209f3622458b84d5098ec095681ea'};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(x['held'] for x in rows))
if __name__=='__main__':main()
