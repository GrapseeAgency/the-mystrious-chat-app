#!/usr/bin/env python3
"""True combined actual Redbud root surface across exact saved source ages.
Preserve all prior indexed topology and exact outside proximal root geometry.
No native, no current author changes; fail if any new nonadjacent intersection.
"""
from pathlib import Path
import hashlib,json,sys,mmap,struct
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path[:0]=[str(D/'src'),str(D/'primary-root-collar-surface-study-v1'),str(D/'primary-root-collar-surface-study-v2'),str(D/'primary-root-collar-surface-study-v4'),str(Q)]
import cambial_wood as C
from root_loft import RootLoftGeometry
from root_mapped_loft import RootMappedLoft
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');B=J(D/'native-deformed-host-stock-v5/NATIVE-DEFORMED-PINS.json');raw=D/'sanitized-v1'/(E['nativeFileStem']+'.portable.blend');need(H(raw)==B['neutralRawSHA256'],'exact C3.8 actual stock saved source geometry')
pi=[(D/'primary-root-collar-surface-study-v2/ACTUAL-PROXIMAL-ROOT-LOFT-PILOT.json','58c117a2b734b5f9281543b6620d83d0e5f913ae2402f984a7dd2b0e953a94b3'),(D/'primary-root-collar-surface-study-v3/ACTUAL-TWO-UNRESOLVED-ROOT-SUPPORT-LOFT-PILOT.json','37f3f3a4e79275f4b30f7e15bbe4c522119f1637dc5e7fdde4e04d4a72eb77f7'),(D/'primary-root-collar-surface-study-v4/ACTUAL-ROOT01-MEASURED-ANGULAR-CORRESPONDENCE-PILOT.json','c821d5323fd49cc9564cba196440f6406e50b53ce4058dea0379b6513ecb4c89')]
policy={}
for p,h in pi:
 need(H(p)==h,'exact prior collision-clear mature root source candidate')
 for r in J(p)['rootCandidateResults']:
  q=r['collisionClearMaturePilotCandidate']
  if q:need(not q['newlyAddedSourceTriangleIntersections'],'exact real source candidate zero new crossing');policy[r['root']]=q['options']
need(set(policy)=={'root/00','root/01','root/02','root/03'},'all four real root source candidates, no omission')
p=D/'primary-root-collar-combined-continuity-source-v1/ACTUAL-ROOT02-LATE-TRANSITION-CONTACT-SOLUTION.json';h='65d4bb093730e60152cd67235199809dad1e453c923c183312ff34b56feef881';need(H(p)==h,'exact earlier six genuine root02 transition crossings and mature root02 source solved')
q=J(p)['acceptedTargetedMappedRoot02Candidate'];need(q and all(not x['actualNewUnintendedSourceContacts'] for x in q['actualTargetedSourceDateContacts']),'exact corrected root02 source actual selected dates');policy['root/02']=q['actualMappedLoftOptions'];pi.append((p,h))
n=E['expectedWoodVertices'];dates=E['expectedWoodDates'];want={v:int(f) for f,v in E['oldAndNewSourceWoodPoseHashes']['new'].items()};poses={}
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
  p=12
  while p+24<=len(mm):
   k,j,ptr,sd,nr=struct.unpack_from('<4sIQii',mm,p);i=p+24;end=i+j
   if k==b'DATA' and j==n*12:
    f=want.get(hashlib.sha256(mm[i:end]).hexdigest())
    if f is not None:
     v=np.frombuffer(mm[i:end],dtype='<f4').reshape(n,3).copy()
     if f in poses:need(np.array_equal(poses[f],v),'actual duplicate old mesh/basis source identical')
     else:poses[f]=v
   if k==b'ENDB':need(j==0 and end==len(mm),'complete actual raw exact native readback');break
   p=end
need(sorted(poses)==dates,'all 35 actual exact native original source keys')
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);G=RootMappedLoft(a,L,faces);A=G
changed=np.unique(np.concatenate([g['moved'] for g in G.roster.values()]));outside=np.ones(n,bool);outside[changed]=False;need(len(changed)==sum(len(g['moved']) for g in G.roster.values()),'distinct root physical proximal vertex rosters no shared ambiguity')
def radius(k,x):
 b,n0,t=L[k];v=x[b:b+n0].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
ref={k:radius(k,poses[282]) for k in policy}
def S(t):return float(np.clip(t,0.,1.)**2*(3.-2.*np.clip(t,0.,1.)))

from root_continuity_author_source import RootPlateContinuity
from bark_axis_texture import bark_axis_coordinates,ATTR
p=Q/'COMBINED-ACTUAL-ROOT-COLLAR-SOURCE-CONTINUITY-TRIAL-V2.json';need(H(p)=='dd1ccb34e4e8ec81f63b45310718b08c096145ca803bd4d07d0a3da39b1f07eb','exact full combined source proof')
full=J(p);z=full['acceptedCompleteSourceGate'];need(z is not None and len(z['allSourceDates'])==35,'all source dates independently collision clear');R=RootPlateContinuity(a,L,faces,poses[282],full['actualMatureRootPolicy'],z['sourceRootRadiusMaturityThresholdFraction'],('root/01','root/02'))
new={}
for rec in z['allSourceDates']:
 f=rec['frame'];x=poses[f];y,w=R.apply(x,f);need(F(y)==rec['actualNewWoodFloat32SHA256'],'exact bundled source author computed new true root positions f'+str(f));new[f]=y
 print('bundled root source',f,F(y),flush=True)
# All older organ point owners are on aerial source axes, so their exact
# prior physically measured source ring geometry is preserved by this
# genuinely root-only change.
rows=C.org('rising-sun-redbud',sp,a);need(all(not a[q['owner']]['root'] for rr in rows.values() for q in rr),'actual original organs not rooted on corrected root surface')
mature=new[282];field,shared=bark_axis_coordinates(a,L,mature);bark={'attribute':ATTR,'actualMatureFloat32SHA256':F(field),'actualRootAndAerialVertexCount':len(field),'actualSharedSourceGraftWitnessCount':len(shared)}
for k in a:
 if not a[k]['root']:continue
 b,n0,t=L[k];need(np.array_equal(poses[282][b+n0*(len(t)-1):b+n0*len(t)],mature[b+n0*(len(t)-1):b+n0*len(t)]),'exact all original buried root end rings unchanged')
# Matched original root camera, independent actual new proximal source
# projection. Never refit or replace the accepted prior root camera.
rp=E['previousExactRootCameraWitness'];rootR=a['stem']['R'];pts=[]
for k,x in a.items():
 if not x['root']:continue
 b,n0,t=L[k];tube=mature[b:b+n0*len(t)].reshape(len(t),n0,3).astype(float);xy=tube.mean(1)[:,:2];surf=np.asarray([max(float(v[2])-C.ground_grade('rising-sun-redbud',v[0],v[1]) for v in ring) for ring in tube]);visible=(surf>=.001)&(np.linalg.norm(xy,axis=1)>=rootR*.75)
 for ring,flag in zip(tube,visible):
  if flag:pts.extend(v for v in ring if v[2]>=C.ground_grade('rising-sun-redbud',v[0],v[1])-.003)
b,n0,t=L['stem'];pts.extend(v for v in mature[b:b+n0*len(t)] if -.005<=v[2]<=rootR*3.)
eye=np.array(rp['eye']);aim=np.array(rp['aim']);forward=C.unit(aim-eye);right=C.unit(np.cross(forward,(0.,0.,1.)));up=np.cross(right,forward);q=np.asarray(pts,float)-eye;z0=q@forward;need(z0.min()>0.,'actual same original root camera front');lens=rp['lensMM'];xx=.5+(q@right)*lens/(24.*9./16.*z0);yy=.5+(q@up)*lens/(24.*z0);bounds=[float(xx.min()),float(xx.max()),float(yy.min()),float(yy.max())]
need(bounds[0]>.08 and bounds[1]<.92 and bounds[2]>.09 and bounds[3]<.92,'new true root geometry still fits exact original camera no artificial crop')
out={'kind':'Bundled stock Python pure source true root continuity author parity, original current source native coordinate blocks exact, no bpy/native','python':sys.version.split()[0],'numpy':np.__version__,'sourceCombinedRootProofSHA256':H(p),'actualAll35NewWoodSourcePoseHashesExact':True,'actualExactRootOnlyVertexScope':len(R.moved),'actualAllOtherSourceVerticesExact':int(np.count_nonzero(R.outside)),'actualAllOriginalOrganOwnersAreAerialAndUnchanged':True,'actualOriginalOrganStationRows':sum(map(len,rows.values())),'actualAllOriginalRootTerminalRingsExact':True,'actualNewLocalBarkField':bark,'actualOriginalRootCameraExactNewSourceProjectionNDC':bounds,'actualOriginalRootCameraSourceWitnessPreserved':rp,'actualSourceRootAndBaseVisibleVertices':len(pts),'nativeStarted':False}
q=Q/'BUNDLED-PYTHON-ROOT-CONTINUITY-AUTHOR-PARITY.json'
with q.open('x') as h:json.dump(out,h,indent=2,sort_keys=True);h.write(chr(10))
print('FINAL',H(q),bark,bounds,flush=True)
